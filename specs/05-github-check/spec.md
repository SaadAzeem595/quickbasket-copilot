# Spec: GitHub test check

- Feature: 05 GitHub test check
- Status: Checked (hosted run pending)

## 1. Goal
Catch regressions on every push and pull request without using a model key.

## 2. User stories
As a reviewer, I want the same offline suite to run for each proposed change.

## 3. Rules
S8 requires installation and pytest for both GitHub events without credentials.

## 4. Acceptance criteria
S8-a — Given a push or pull request, when the job runs, it installs locked packages and runs the complete offline suite without .env or secrets.

## 5. Edge cases
A dependency mismatch or failed test must fail the job.

## 6. Not included
Deployment and real evaluations.

## 7. Questions and client answers
S8 explicitly excludes API keys.

## 8. Change log
2026-12-17 — First version.
