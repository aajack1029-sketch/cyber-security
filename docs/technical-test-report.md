# Technical Test Report — Direction 10 (Incident Notification & Recovery)

## 1. Question & Intelligence Source
- Target hosts: WS01, SRV01 (synthetic/sample Wazuh-aligned records; no live manager queried in this offline run).
- Question: Whether simulated incident tickets contain complete notification, human approval, and recovery verification records in valid chronological order.

## 2. Implementation & Data Flow
- Script: `src/audit_recovery.py`
- Input: `data/sample_cases.jsonl`
- Output: `outputs/audit_report.json`

## 3. Test Cases & Comparison Baseline
- Baseline (alert-only manual check): cannot verify approval or recovery completeness (0/3 non-excluded cases reliably audited).
- Current script (`audit_recovery.py`): 1 COMPLIANT, 1 EXCLUDED, 2 INSUFFICIENT_DATA (`CASE-03`, `CASE-04`).

## 4. Analysis (Observed / Inferred / Unknown)
- Observed: `CASE-01` has all timestamps in order; `CASE-03` lacks `approved_by/approved_at`; `CASE-04` has `recovery_verified_at` earlier than `approved_at`.
- Inferred: `CASE-03` and `CASE-04` require follow-up before closing the incident.
- Unknown: Whether real WS01/SRV01 logs in the lab contain unexported approval records.

## 5. Individual Verification & Evidence
- Operator: 陳宥諭 (`aajack1029-sketch`)
- Command: `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json`
- Screenshot: `evidence/run-01-sample-audit.png`
