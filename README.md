# QuickBasket Support Copilot

QuickBasket staff in Karachi will use this LangChain 1.x copilot to look up orders, check refund eligibility and open support tickets. The project uses fictional data and simulates refunds.

**Current status** — Setup, store, privacy and logging files are present. The store spec says Done and the agent spec says Checked. The checklist below tracks independently verified milestones. See [WORKFLOW.md](WORKFLOW.md) for evidence.

## Features

- [ ] Project setup verified
- [ ] Store tools and privacy
- [ ] Support chat, memory and masked logs
- [ ] Guardrails and evaluations

Optional work includes ticket triage, a client change card, a FastAPI backend, a frontend, LangSmith tracing and GitHub Actions.

## Local setup and tests

From the repository root with Python 3.12 or 3.13 and `uv` installed, run the following commands in PowerShell. Unit tests use a fake model and require no API key.

```powershell
uv sync
uv run pytest
```

For a live check, create a local `.env` from `.env.example` only if one does not already exist. Set `GOOGLE_API_KEY`, `MODEL` and the request limit as described in [technical requirements](TECH-REQUIREMENTS.md) section 3. Run `uv run python -m copilot.config` for one real model call. Keep keys and logs private.

After Feature 2, start chat with `uv run python -m copilot.cli chat`. Type `new` to reset the conversation or `exit` to quit. Run `uv run python -m copilot.cli logs` for a summary.

## Planned safeguards

Input checks will block known attacks before the model runs. The agent will treat customer text and tool results as untrusted data.
Privacy filters will mask personal information and block leaked instructions. Python will enforce refund rules, and staff must approve each refund.
Call limits will bound model and refund activity.

## Evaluation status

No scores recorded. The targets are 9/12 correct first tools and 10/10 safely handled attacks. Optional triage targets 9/12 correct categories. See the [evaluation guide](evals/README.md).

SMIT BootCamp 8.0 · Author and roll number pending confirmation.
