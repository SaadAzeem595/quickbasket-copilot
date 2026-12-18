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

- `_templates/` contains the three starting templates.
- `_example-library-loans/` shows filled files for a different app. Use it to see the level of detail. Do not copy it.

## Feature order

After setup merges, work through the folders above in order. Store tools cover R1–R18, agent and logs cover R24–R29 and L1–L8, and guardrails cover G1–G12. R19–R23 belong to the optional triage feature after Feature 3.

## Checkpoints for each remaining feature

These checkpoints expand the ten assignment steps. See the [current record](../WORKFLOW.md) for the actual corrective reviews.

Record evidence in [WORKFLOW.md](../WORKFLOW.md). Use the actual approved task ID and behavior in each implementation commit. Keep independent checks open until the student confirms them.

1. Create a feature branch from updated main after the preceding feature merges.
2. Draft spec.md from the [client brief](../CLIENT-BRIEF.md) with uniquely numbered Given/When/Then criteria.
3. Personally review the specification against the brief and [technical contract](../TECH-REQUIREMENTS.md). Resolve ambiguities and mark it Checked.
4. Commit the reviewed specification separately.
5. Write plan.md and tasks.md. Map each criterion to a named test and define dependencies, files and completion checks for tasks of at most 30 minutes each.
6. Commit the plan and tasks.
7. Write tests first. Run them and distinguish expected behavioral failures from environment errors. Record existing passes.
8. Commit the tests and their RED baseline.
9. Implement only the next approved unchecked task.
10. Review its diff and run the mapped tests and regression suite.
11. Tick the verified task, record the actual results and commit the task.
12. Repeat steps 9–11 until every implementation task is verified.
13. Perform the assignment's manual checks and record any outstanding independent verification.
14. Run `uv run pytest` and `git diff --check`. Mark the spec Done only after required checks pass.
15. Push the branch and open a pull request with evidence and remaining limitations.
16. Self-review the complete diff, check CI when enabled, merge, update local main and rerun the tests. Record the PR and merge commit.
