# Technical Test Report — Direction 10 (Incident Notification & Recovery)

## 1. Question & Intelligence Source
- Target hosts: WS01, SRV01 (synthetic/sample Wazuh-aligned records; offline verification only, no live Wazuh manager queried).
- Question: Whether simulated incident tickets contain complete notification, human approval, and recovery verification records in valid chronological order.

## 2. Implementation & Data Flow
- Script: `src/audit_recovery.py`
- Input: `data/sample_cases.jsonl`
- Output: `outputs/audit_report.json`
- Re-run command: `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json`

## 3. Test Cases & Controlled Pair Comparison
- Baseline (alert-only manual review): 0/4 non-excluded cases can verify approval and recovery ordering.
- Script results: `CASE-01` (COMPLIANT), `CASE-02` (EXCLUDED), `CASE-03` (INSUFFICIENT_DATA - missing approval), `CASE-04` (INSUFFICIENT_DATA - recovery before approval), `CASE-05` (INSUFFICIENT_DATA - controlled pair).
- Single-variable controlled pair: `CASE-01` (`recovery_verified_at=08:25:00Z`, expected COMPLIANT) vs `CASE-05` (`recovery_verified_at=08:08:00Z`, expected INSUFFICIENT_DATA). Both matched expectations.

## 4. Analysis (Observed / Inferred / Unknown)
- Observed: `CASE-01` satisfies alert -> notify -> approve -> recovery; `CASE-03` lacks approval; `CASE-04` and `CASE-05` have `recovery_verified_at` earlier than `approved_at`.
- Inferred: `CASE-03`, `CASE-04`, and `CASE-05` require ticket remediation and re-verification before closure.
- Unknown: Whether unexported live WS01/SRV01 records in the lab contain additional approval logs.

## 5. Individual Verification, Screenshot & AI Usage
- Operator: 陳宥諭 (`aajack1029-sketch`)
- Verified command & case: `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json` (`CASE-05` / `WAZUH-1001`)
- Screenshot: `evidence/run-02-controlled-pair.png` (place screenshot at `docs/evidence/run-02-controlled-pair.png` before final push)
- AI usage: Used AI to draft script skeleton, JSONL fixtures, and report structure; manually executed commands, verified BOM/encoding issues, checked case outputs, and authored final judgment.
