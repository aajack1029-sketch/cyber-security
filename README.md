# Wazuh Incident Notification & Recovery Audit (Direction 10)

## 1. Project Overview
Audits simulated incident tickets linked to exported, de-identified Wazuh alerts (`ws01`) to verify whether notification, containment, human approval, patching, un-isolation approval, and recovery verification are complete and chronologically valid.

## 2. Security Question
When Wazuh detects high-risk alerts (`rule_id: 100120` / `100103`), do incident tickets preserve complete, ordered evidence for notification, approval, and recovery verification?

## 3. Features
- Checks required fields and reports exact missing `gaps` without crashing batch runs (`src/audit_recovery.py`)
- Validates chronological stage ordering (`alert_time <= notified_at <= contained_at <= approved_at <= patched_at <= unisolated_at <= recovery_verified_at`)
- Outputs machine-readable results (`outputs/audit_report.json`) and baseline comparison (`outputs/comparison_report.json`)

## 4. Environment Requirements
- Python 3.13+ (`py` on Windows)
- No third-party Python packages required

## 5. Project Structure
- `src/audit_recovery.py` — main audit script
- `data/wazuh_alerts.jsonl` — de-identified exported `ws01` Wazuh alerts
- `data/sample_cases.jsonl` — 5 re-runnable ticket test cases (`CASE-01` to `CASE-05`)
- `outputs/audit_report.json` — audit output JSON
- `outputs/comparison_report.json` — baseline vs improved comparison JSON
- `docs/technical-test-report.md` — full technical test report
- `docs/evidence/` — screenshots and evidence

## 6. Input Data Format
JSONL lines with `case_id`, `alert_id`, `host`, `rule_id`, `excluded`, optional `exclusion_reason`, and ISO-8601 timestamps for each response stage.

## 7. How to Run
```powershell
py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json
```

## 8. Expected Output
```text
Summary: {'COMPLIANT': 1, 'EXCLUDED': 1, 'INSUFFICIENT_DATA': 3}
```
And updates `outputs/audit_report.json`.

## 9. Test Cases
- `CASE-01`: Complete valid workflow (`COMPLIANT`)
- `CASE-02`: Documented exclusion (`EXCLUDED`)
- `CASE-03`: Missing `approved_by` / `approved_at` (`INSUFFICIENT_DATA`)
- `CASE-04`: `approved_at > recovery_verified_at` (`INSUFFICIENT_DATA`)
- `CASE-05`: Controlled pair vs `CASE-01` (`recovery_verified_at` moved to `09:04:00Z`) (`INSUFFICIENT_DATA`)

## Report
- [Technical Test Report](docs/technical-test-report.md)

## Scope Note
Offline audit against exported ws01 alerts (data/wazuh_alerts.jsonl) and simulated ticket JSONL; live Wazuh Manager collection is out of scope for this run.

