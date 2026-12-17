# specs folder

Each feature gets its own folder with 3 files:

```
specs/
  01-store-tools/
    spec.md    WHAT we build and WHY (rules, acceptance criteria)
    plan.md    HOW we build it (files, functions, LangChain parts, tests)
    tasks.md   Small steps in order, each with a check
  02-agent-logs/
  03-guardrails/
```

- `_templates/` has empty files to copy.
- `_example-library-loans/` shows filled files for a different app. Use it to see the level of detail. Do not copy it.

## Feature order

After setup merges, work through the folders above in order. Store tools cover R1–R18, agent and logs cover R24–R29 and L1–L8, and guardrails cover G1–G12. R19–R23 belong to the optional triage feature after Feature 3.

1. Copy the three templates into the feature folder. Draft the spec from the [client brief](../CLIENT-BRIEF.md). Give every rule a measurable Given/When/Then criterion.
2. After independent review, mark the spec Checked. Map each criterion to a named test in the plan. List tasks of at most 30 minutes each.
3. Commit all three documents before feature code. Write and run the tests first. Record the expected failures.
4. Complete one task at a time. Run `uv run pytest`, tick verified tasks and commit.
5. Mark the spec Done after manual checks and the final test run pass. Record review, merge and retest evidence separately in the [workflow](../WORKFLOW.md).
