"""Fictional retrieval evaluation. Run from the repository root."""
import argparse
import json
import logging
import math
import re
import statistics
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, sleep
from unittest.mock import patch
from uuid import uuid4

from copilot import config, rag
from copilot.help_search import HelpSearch, render
from tests.test_rag import FakeIndex

ROOT = Path(__file__).parent


def dataset(name: str) -> list[dict]:
    return [json.loads(line) for line in (ROOT / "datasets" / f"{name}.jsonl").read_text().splitlines()]


def save(name: str, data: dict) -> None:
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


def latency(times: list[float]) -> dict:
    result = {"n": len(times), "mean_ms": round(statistics.mean(times), 2)}
    if len(times) >= 20:
        result.update(median_ms=round(statistics.median(times), 2),
                      p95_ms=round(sorted(times)[math.ceil(len(times)*.95)-1], 2))
    return result


def metrics(rows: list[dict], threshold: float) -> dict:
    positives = negatives = yes = false = partial = correct = 0
    ranks = []
    for row in rows:
        ids = [key for key, score in row["hits"] if score >= threshold][:3]
        if row["kind"] == "partial":
            partial += bool(ids)
        elif row["kind"] == "unsupported":
            negatives += 1
            false += bool(ids)
        else:
            positives += 1
            yes += bool(ids)
            gold = row["expected"][0]
            if gold in ids:
                correct += 1
                ranks.append(1 / (ids.index(gold) + 1))
    precision = yes / max(1, yes + false)
    recall = yes / positives
    return dict(threshold=threshold, supported_accepted=yes, supported_rejected=positives-yes,
                unsupported_accepted=false, unsupported_rejected=negatives-false,
                rejection_rate=round(1-false/negatives, 4), partial_accepted=partial,
                precision=round(precision, 4), recall=round(recall, 4),
                f1=round(2*yes/(positives+yes+false), 4), hit_at_3=correct/positives,
                recall_at_3=correct/positives, precision_at_3=round(correct/(3*positives), 4),
                mrr=round(sum(ranks)/positives, 4))


class Lexical:
    """Corpus vocabulary cosine baseline. FakeIndex divides dot product by 768."""
    def __init__(self, pages: dict) -> None:
        self.words = sorted(self.tokens(" ".join(pages.values())))

    @staticmethod
    def tokens(text: str) -> set[str]:
        return set(re.findall(r"\w+", text.lower())) - set("a the is for in of and at to are do i".split())

    def embed_query(self, text: str) -> list[float]:
        words = self.tokens(text)
        weight = math.sqrt(768/max(1, len(words))) * (1-1e-9)
        return [weight if word in words else 0. for word in self.words] + [0.]*(768-len(self.words))

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(t) for t in texts]


def evaluate(index: object, embed: object, ns: str, live: bool, report: dict) -> None:
    pages = {r["id"]: r["text"] for r in dataset("fiction")}
    with TemporaryDirectory() as tmp:
        for key, text in pages.items():
            (Path(tmp)/f"{key}.md").write_text(f"# {key}\n## Fictional demo\n{text}", encoding="utf8")
        rag.rebuild_index(index, embed, ns, Path(tmp), 40)
    cases = dataset("retrieval")
    if live:
        subset = "pickup0 pickup2 bikes1 bikes3 bags4 bags5 receipts4 receipts5 bottles6 bottles7"
        cases = [r for r in cases if r["id"] in subset.split()]
        sleep(3)
    raw = {}
    for split in ("cal", "held"):
        rows = report[split] = []
        for c in cases:
            if c["split"] != split:
                continue
            if live:
                sleep(5)
            start = perf_counter()
            docs = rag.search_help(c["query"], index, embed, ns, -1)
            elapsed = (perf_counter()-start)*1000
            raw[c["id"]] = docs
            rows.append({**c, "ms": round(elapsed, 3),
                         "hits": [[d.metadata["title"], d.metadata["score"]] for d in docs]})
        if split == "cal":
            report["grid"] = [metrics(rows, t) for t in (.05, .12, .2, .3, .4, .5, .6, .7, .8, .9)]
            threshold = max(report["grid"], key=lambda m: (m["f1"], m["precision"], m["threshold"]))["threshold"]
    report["held_metrics"] = metrics(rows, threshold)
    report["latency"] = latency([r["ms"] for r in report["cal"]+rows])
    valid = count = successes = supported = fallback = 0
    for row in rows:
        docs = raw[row["id"]]
        selected = rag.select_chunks([(d, d.metadata["score"]) for d in docs], threshold)
        # Replay this exact retrieval through the application's citation and rendering boundary.
        with patch.object(rag, "search_help", return_value=selected):
            evidence = HelpSearch(index, embed, ns, threshold).search(row["query"])
        answer = render(evidence, row["query"])
        row["sources"] = [c.title for c in evidence.citations]
        for c in evidence.citations:
            count += 1
            valid += int(pages.get(c.title) == c.excerpt and c.heading == "Fictional demo"
                         and c.excerpt in answer and f"[{c.title} - {c.heading}]" in answer
                         and any(d.metadata["title"] == c.title and d.page_content == c.excerpt for d in selected))
        if row["kind"] == "supported":
            supported += 1
            row["fact_match"] = row["sources"] == row["expected"] and row["fact"] in answer
            successes += row["fact_match"]
        elif row["kind"] == "unsupported":
            fallback += not row["sources"] and "support" in answer
    report.update(valid_citations=[valid, count], exact_supported=[successes, supported],
                  english_support_fallbacks=fallback)


def exists(base: object, ns: str) -> bool:
    try:
        base.namespaces.describe(name=ns, timeout=12)
        return True
    except Exception as e:
        if type(e).__name__ == "NotFoundError" or getattr(e, "status", None) == 404:
            return False
        raise


def live_run(report: dict) -> None:
    index = config.get_pinecone(timeout=20)
    base = getattr(index, "index", index) if isinstance(index, rag.DocumentIndex) else index
    ns = "qb-eval-" + uuid4().hex
    report.update(namespace=ns, cleanup="no writes")
    try:
        if ns == config.get_help_namespace() or exists(base, ns):
            raise ValueError("Namespace conflict")
        embed = config.get_embeddings(timeout=20)
        report["cleanup"] = "unverified"
        try:
            evaluate(index, embed, ns, True, report)
        finally:
            for _ in range(4):
                sleep(2)
                if not exists(base, ns):
                    report["cleanup"] = "verified absent"
                    break
                base.namespaces.delete(name=ns, timeout=15)
    finally:
        index.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    live = parser.parse_args().live
    results = {"synthetic": True, "mode": "Gemini/Pinecone" if live else "lexical/FakeIndex"}
    if live:
        logging.disable(logging.CRITICAL)
        warnings.filterwarnings("ignore")
        try:
            live_run(results)
        except Exception as exc:
            results["failure"] = type(exc).__name__
    else:
        evaluate(FakeIndex(), Lexical({r["id"]: r["text"] for r in dataset("fiction")}), "help", False, results)
    save("live_rag" if live else "offline_rag", results)
    print({k: v for k, v in results.items() if k not in ("grid", "cal", "held")})
