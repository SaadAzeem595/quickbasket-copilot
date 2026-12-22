"""Terminal staff interface."""

import argparse
import json
from collections import deque
from contextlib import closing
from pathlib import Path
from typing import Any
from uuid import uuid4

from langgraph.types import Command

from copilot import config
from copilot.agent import build_agent
from copilot.config import get_model
from copilot.logs import log_event, sanitize, summarize_logs
from copilot.store import Store
from copilot.triage import triage_message


def show_logs(path: Path, last: int) -> None:
    if last <= 0:
        print(json.dumps(summarize_logs(path), indent=2))
    elif path.exists():
        with path.open(encoding="utf8") as stream:
            for line in deque(stream, maxlen=last):
                print(json.dumps(json.loads(line), indent=2, ensure_ascii=False))


def review(requests: list[dict], thread: str, path: Path) -> Command:
    decisions = []
    for action in requests:
        print("Refund request", sanitize(action["args"]))
        print(sanitize(action["description"]))
        choice = ""
        while choice not in ("approve", "reject"):
            choice = input("Approve or reject? ").strip().lower()
        reason = ""
        while not reason:
            reason = input("Reason? ").strip()
        log_event(path, "approval", thread_id=thread, tool=action["name"],
                  decision=choice, reason=reason)
        decision = {"type": choice}
        if choice == "reject":
            decision["message"] = sanitize(reason)
        decisions.append(decision)
    return Command(resume={"decisions": decisions})


def run_turn(bot: Any, text: str, thread: str, path: Path) -> None:
    config = {"configurable": {"thread_id": thread}}
    payload = {"messages": [("user", text)]}
    while True:
        for update in bot.stream(payload, config, stream_mode="updates"):
            for node, change in update.items():
                if node == "model" and change:
                    for message in change.get("messages", []):
                        for call in message.tool_calls:
                            print("Using", call["name"])
        snapshot = bot.get_state(config)
        if not snapshot.interrupts:
            print("Copilot:", snapshot.values["messages"][-1].text)
            return
        payload = review(snapshot.interrupts[0].value["action_requests"], thread, path)


def run_chat(path: Path) -> None:
    bot = build_agent(get_model(), Store(), log_path=path)
    thread = uuid4().hex
    while True:
        try:
            text = input("Customer (new/exit): ")
            if text.strip().lower() == "exit":
                return
            if text.strip().lower() == "new":
                thread = uuid4().hex
                continue
            run_turn(bot, text, thread, path)
        except (EOFError, KeyboardInterrupt):
            return
        except Exception as exc:
            log_event(path, "error", "ERROR", thread_id=thread, where="chat",
                      error=type(exc).__name__)
            print("Sorry, this turn failed. Start a new chat or try again.")


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("chat")
    commands.add_parser("rebuild-index")
    commands.add_parser("triage").add_argument("message")
    commands.add_parser("logs").add_argument("--last", type=int, default=0)
    args = parser.parse_args()
    path = Path("logs/copilot.jsonl")
    if args.command == "rebuild-index":
        from copilot.rag import rebuild_index

        try:
            folder, namespace, overlap = config.index_settings()
            embeddings = config.get_embeddings()
            with closing(config.get_pinecone()) as client:
                count = rebuild_index(client, embeddings, namespace, folder, overlap)
        except config._ConfigurationError as exc:
            parser.error(str(exc))
        except Exception:
            parser.error("Index rebuild failed. Check Markdown files, Gemini and Pinecone access.")
        print(f"Indexed {count} chunk(s).")
    elif args.command == "logs":
        show_logs(path, args.last)
    else:
        try:
            if args.command == "triage":
                print(triage_message(args.message, get_model()).model_dump_json(indent=2))
            else:
                run_chat(path)
        except ValueError as exc:
            parser.error(sanitize(str(exc)))


if __name__ == "__main__":
    main()
