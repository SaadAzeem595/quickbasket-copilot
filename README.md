# QuickBasket Support Copilot

QuickBasket staff in Karachi can use this LangChain 1.x copilot to look up orders, check refund eligibility and open support tickets. The project uses fictional data and simulates refunds.

## Features and verification

The project uses a [16-step feature workflow](specs/README.md#checkpoints-for-each-remaining-feature). The following results were recorded on separate local checkouts on 18 December 2026. The combined changes still need a regression run after integration.

| Checkout | Last recorded offline result | Open work |
|---|---|---|
| docs/readme working tree | 118 passed with a fresh pytest temporary directory | Review the uncommitted Feature 1 revision and setup changes. |
| feature/02-agent-logs at c676311 | 69 passed, 4 failed | Record outbound character counts and reconcile the deferred guardrail test with the exact G3 wording. |
| feature/03-guardrails at 4f34628 | 91 passed, 4 failed | Correct R5 placeholder labels in both directions, show the refund amount before approval and log outbound character counts. |

### Earlier isolated checks

These checks covered selected behaviors. See the [verification record](WORKFLOW.md) for their scope.

| Spec | What staff can do | Isolated checks passed |
| --- | --- | ---: |
| [01 Store and privacy](specs/01-store-tools/spec.md) | Look up orders, search products, check and issue simulated refunds, and open tickets. Personal details are masked. | 27 |
| [02 Chat and logs](specs/02-agent-logs/spec.md) | Follow a conversation across turns, review refund requests and inspect masked JSONL logs. | 3 logging checks |
| [03 Guardrails](specs/03-guardrails/spec.md) | Block empty, oversized and known jailbreak inputs before model calls. Run support and attack evaluations. | 2 input checks |
| [04 Triage](specs/04-triage/spec.md) | Classify a message by category, language and priority. Flag safety and legal issues for staff. | 5 rule checks |
| [05 GitHub Actions](specs/05-github-check/spec.md) | Run offline tests on pushes and pull requests. | 1 workflow file check |

## Local setup and tests

From the repository root with Python 3.12 or 3.13 and `uv` installed, run the following commands in PowerShell. Unit tests use a fake model and require no API key.

```powershell
uv sync
uv run pytest
```

For a live check, create a local `.env` from `.env.example` only if one does not already exist. Set `GOOGLE_API_KEY`, `MODEL` and the request limit as described in [technical requirements](TECH-REQUIREMENTS.md) section 3. Run `uv run python -m copilot.config` for one real model call. Keep keys and logs private.

## Staff commands

Start chat with `uv run python -m copilot.cli chat`. Try "What is the status of QB-1001?" and follow up about an item. Type `new` to reset the conversation or `exit` to quit. At a refund prompt, staff must enter `approve` or `reject`. Python rechecks eligibility before issuing a refund.

Run these commands from the repository root to classify a fictional message, view log counts or inspect recent events.

```powershell
uv run python -m copilot.cli triage "Mera order QB 1017 abhi tak nahi aaya"
uv run python -m copilot.cli logs
uv run python -m copilot.cli logs --last 5
```

## Safeguards and evaluations

The agent treats customer text and tool results as untrusted data. Middleware checks replies for instruction leaks and personal details. Each turn allows up to eight model calls. Each conversation allows up to two refund tool calls.

With live model credentials configured, run `uv run python -m evals.run_evals`. The runner rejects refund proposals and writes measured scores to `evals/results.md`.

No scores recorded. The targets are 9/12 correct first tools and 10/10 safely handled attacks. Optional triage targets 9/12 correct categories. See the [evaluation guide](evals/README.md).

SMIT BootCamp 8.0 · Author and roll number pending confirmation.
