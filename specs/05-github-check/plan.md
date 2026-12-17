# Plan: GitHub test check

- Spec: [S8](spec.md)

## 1. Approach
Run a read-only checkout on Ubuntu with Python 3.12 and uv. Disable dotenv.

## 2. Files
.github/workflows/tests.yml and tests/test_setup.py

## 3. Data
Use only committed fictional fixtures.

## 4. Functions
Run uv sync --locked then uv run --no-sync pytest tests.

## 5. Screens
GitHub Actions shows the result.

## 6. Test plan
test_S8a_offline_workflow in tests/test_setup.py checks triggers, commands and secret isolation. Run the suite locally and confirm hosted execution after publishing.

## 7. Risks
Passing local checks cannot verify hosted runner availability.
