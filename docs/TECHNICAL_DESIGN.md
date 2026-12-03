# Technical Design — FleetSense Phase 1

**Target release:** v1.0.0  
**Date:** 3 December 2026  
**Status:** Implementation review; outstanding acceptance checks listed below.

## 1. Objective and scope

FleetSense provides a data foundation and operational analytics for NYC TLC yellow taxi trips. The ingestion configuration covers January–December 2024. The current dashboard covers January 2024, while the separate tagging analysis uses a 50-record sample with 2025 timestamps. These are distinct analytical inputs and should not be presented as a single validated dataset.

## 2. Architecture

```mermaid
flowchart TD
    A[NYC TLC 2024 Parquet] --> B[ingest.py]
    Z[Taxi zone lookup CSV] --> B
    B --> C[(fleetsense.duckdb)]
    A --> D[app.py: January 2024 queries]
    D --> E[Streamlit dashboard]
    F[fleetsense.csv] --> G[src/metrics.py]
    G --> H[Tagged CSV and metrics CSV]
    H --> I[Findings report]
    J[test_ingest.py] --> K[GitHub Actions]
```

The three data paths are separate in the reviewed code. A warehouse-to-dashboard or warehouse-to-tagging integration has not been demonstrated.

## 3. Ingestion and storage

`ingest.py` constructs twelve monthly Parquet URLs from the NYC TLC distribution endpoint and loads the zone lookup CSV. DuckDB persists the results in `fleetsense.duckdb`.

| Table | Purpose |
|---|---|
| trips | Source trip records, with schema inferred from the first month |
| zones | Taxi zone lookup, inferred from CSV |
| loaded_months | Month identifier (VARCHAR primary key) used to skip previously loaded months |

Month tracking supports repeat runs after successful loads. Trip insertion and month tracking are not wrapped in an explicit shared transaction, so interruption between statements can cause duplicate loading on retry. Schema evolution, checksum verification and actual full-year execution are not verified. The current counter reports months loaded, not rows added per month. Calendar and hourly demand tables are not shown in the reviewed script.

## 4. Data quality

The repository contains `docs/DATA_QUALITY_REPORT.md`. Its visible excerpt describes timestamp, fare, distance and zone checks. The reviewed ingestion script does not execute those checks or quarantine invalid records before insertion. Validation integration, reason-coded quarantine and monthly row reconciliation remain to be demonstrated. The dashboard excludes null pickup timestamps and, for KPI and zone queries, null fares and pickup zones; this is not a complete validation suite.

## 5. Metrics and client tagging

`src/metrics.py` reads `fleetsense.csv` relative to the working directory and classifies each record. Business trips are Monday–Friday with pickup hour in [7,10) or [16,19); all others are Personal.

| Metric | Definition in metrics.py |
|---|---|
| Trips | Count of non-null trip_id values per tag |
| Revenue | Sum of fare per tag |
| Average fare | Revenue divided by trip count |
| Duration | Mean trip_duration per tag |
| Utilisation proxy | Tag trip count divided by distinct pickup-hour values across the input |

The proxy is not actual vehicle utilisation. Weekday values must be English weekday names; numeric codes can incorrectly produce Personal tags. Validate weekday and hour against pickup timestamps before operational use. Output files are `metrics_by_tag.csv` and `fleetsense_tagged.csv`. The separate findings sample contains 50 Personal tags; classification validity and representative coverage are not established.

## 6. Dashboard

`app.py` uses Streamlit and in-memory DuckDB to query the January 2024 remote Parquet file. Cached functions provide total trips, sum of fare_amount, distinct pickup zones, top ten zones ranked by trips, and daily trip counts. Filters offer All, Last 30 days and Last 7 days relative to February 1, 2024, plus a minimum-trip slider.

KPI and zone queries apply minimum trips per zone; daily queries apply the threshold per day and do not apply the same null-fare/zone filters. Consequently the daily chart may not reconcile with the KPI total. The revenue chart shares an axis with trip counts, which have different units. Zone-specific selection, hourly demand profiles, full-year coverage and revenue with/without tolls and surcharges are not demonstrated by this code. The deployment URL and performance remain unverified.

## 7. Execution and testing

From the repository root, install dependencies and run the relevant component:

```bash
pip install -r requirements.txt
python ingest.py
streamlit run app.py
python -m pytest -v test_ingest.py
```

For the sample metrics workflow, run `python metrics.py` from `src` if the expected CSV is present there. Outputs are written to the current working directory. No single-command full rebuild has been verified.

GitHub Actions uses Python 3.11. Run #9, attempt 2, tested commit `3dca2ec` on Linux with Python 3.11.18 and pytest 9.2.0. Four ingestion configuration tests passed in 0.11 seconds (31-second job). Tests cover month count, format, URL and uniqueness. Code coverage, integration tests and release-tag CI are not established. A Node.js deprecation warning affects checkout v4 and setup-python v5.

CI evidence: https://github.com/pranalindhabale/fleetsense-phase-1/actions/runs/47037776927/job/144019788890

## 8. Decision log

The following records describe observed implementation choices; rationales are design interpretations, not historical approvals.

| Decision | Rationale / trade-off | Follow-up |
|---|---|---|
| DuckDB and Parquet | Local analytical SQL without a separate database server | Verify full-year runtime and storage |
| Month tracking | Avoid repeated successful monthly loads | Add atomic transactions and row reconciliation |
| Direct remote dashboard queries | Avoid shipping a large database to hosting | Integrate validated warehouse or consistent curated data |
| Rule-based trip tags | Transparent client rule | Normalize weekday/hour and test boundaries |
| Cached dashboard functions | Reduce repeated query work | Measure cold and warm latency |
| Sample findings | Demonstrate metrics with available output | Reconcile timestamps and expand coverage |
| GitHub Actions and pytest | Repeatable configuration checks | Expand tests and measure coverage |

## 9. Release risks and outstanding checks

- Verify the full 2024 ingestion run, file integrity, validation/quarantine and warehouse models.
- Verify client-specific tagging against source timestamps; reconcile the separate sample and dashboard data.
- Confirm CR-1 revenue with/without tolls and surcharges per zone; not shown in reviewed code.
- Deploy dashboard and record URL, user guide and query performance; teammate is handling deployment.
- Review `src/status.api.py` separately; its functionality has not been inspected. Correct the unrelated ticket-management README in `src`.
- Expand automated tests and verify CI on the final release commit. Coordinate release tag changes with the repository owner.

## 10. References

- [Ingestion](../ingest.py), [dashboard](../app.py), [metrics](../src/metrics.py), [ingestion tests](../test_ingest.py)
- [Data quality report](DATA_QUALITY_REPORT.md), [metric definitions](metric_definitions.md), [runbook](RUNBOOK.md), [release notes](RELEASE_NOTES.md)
- [Findings report](FleetSense_Phase1_Findings_Final.pdf)

This document describes the reviewed source and observed CI evidence, not certification that all Phase 1 acceptance criteria have been met.
