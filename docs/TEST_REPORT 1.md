# Test Report — FleetSense Phase 1 (v1.0.0)

**Date:** 3 December 2026  
**Branch:** `main`  
**Tested commit:** `3dca2ec`  
**Workflow:** FleetSense CI #9, attempt 2

## 1. Test environment

- Platform: Linux (GitHub Actions)
- Python: 3.11.18
- pytest: 9.2.0
- Command: `python -m pytest -v test_ingest.py`

## 2. Test results

| Test | Purpose | Result |
|---|---|---|
| `test_months_count` | Check the configured month count | PASS |
| `test_month_format` | Check month formatting | PASS |
| `test_month_url` | Check month URL generation | PASS |
| `test_all_months_are_unique` | Check for duplicate month entries | PASS |

All four tests passed in 0.11 seconds. The CI test job completed successfully in 31 seconds.

## 3. Coverage summary

The ingestion configuration tests achieved a 100% pass rate (4/4). Code coverage was not measured. These tests do not establish end-to-end ingestion correctness, data validation, warehouse transformation correctness, dashboard accuracy or full pipeline coverage.

## 4. CI warning

GitHub Actions reported a Node.js 20 deprecation warning for `actions/checkout@v4` and `actions/setup-python@v5`, which were forced to run on Node.js 24. The warning did not prevent the job from succeeding. Updating the affected actions to supported versions and rerunning CI is recommended.

## 5. Verification and release status

[GitHub Actions — FleetSense CI #9, test job](https://github.com/pranalindhabale/fleetsense-phase-1/actions/runs/47037776927/job/144019788890)

The tested main-branch commit is newer than the previously observed v1.0.0 tag (`8799257`). Passing CI on the final release commit and comprehensive transformation and feature tests remain to be verified. This report records the observed ingestion test results only.
