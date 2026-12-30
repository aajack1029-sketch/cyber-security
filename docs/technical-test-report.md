# Technical Test Report — Direction 10 (Incident Notification & Recovery)

## 1. Security Question
When Wazuh detects high-risk alerts on `ws01` (e.g., post-compromise reconnaissance rule `100120` or account enumeration rule `100103`), do the corresponding incident tickets contain complete records for notification, human approval, containment/isolation verification, patching, un-isolation approval, and recovery verification in valid chronological order?

## 2. Intelligence Source
- Course Lab dataset: `ai-bas-xdr-course(1).zip` (Lab 4 incident response workflow and exported Wazuh alerts).
- De-identified exported alerts file: `data/wazuh_alerts.jsonl` (captured `2026-12-30`).
- Sample referenced alerts (`ws01`, `agent_id: 002`):
  - `1798621125.2368750` — `rule_id: 100120` (`rule_level: 10`, MITRE `T1087`, `T1082`, `2026-12-30T08:58:45.948+0000`)
  - `1798621159.2369530` — `rule_id: 100103` (`rule_level: 6`, MITRE `T1087.001`, `2026-12-30T08:59:19.910+0000`)
  - `1798621197.2370714` — `rule_id: 100120` (`rule_level: 10`, MITRE `T1087`, `T1082`, `2026-12-30T08:59:57.963+0000`)
- Sensitive data (passwords, tokens, secrets, keys) was redacted prior to committing.

## 3. Hypothesis
1. A properly closed incident ticket must record notification, human approval, containment verification, patching, un-isolation approval, and recovery verification.
2. Recovery without human approval must not be marked compliant.
3. Any recovery verification timestamp earlier than approval or un-isolation timestamps indicates an ordering anomaly.
4. Missing required fields should be flagged as `INSUFFICIENT_DATA` with explicit `gaps` rather than silently accepted.

## 4. Environment and Version
- OS: Windows 11 with PowerShell
- Python: Python 3.13+ (`py`)
- Lab tooling: Docker Desktop + course Wazuh Lab environment (`ws01` alert export)

## 5. Implementation and Data Flow
`data/wazuh_alerts.jsonl` (de-identified `ws01` alerts) -> `data/sample_cases.jsonl` (simulated ticket workflow records linked by `alert_id` & `rule_id`) -> `src/audit_recovery.py` (stage/null/timestamp-order auditor) -> `outputs/audit_report.json` & `outputs/comparison_report.json`.

## 6. Test Design
### 6.1 Expected Hit
- `CASE-01` (`1798621125.2368750` / `rule 100120`): complete workflow from alert through notification, containment verification, approval, patch, un-isolation approval, and recovery verification (`09:20:00Z`). Expected: `COMPLIANT`.

### 6.2 Expected Exclusion
- `CASE-02` (`1798621159.2369530` / `rule 100103`): marked `excluded: true` with explicit `exclusion_reason` ("Baseline account enumeration during lab verification"). Expected: `EXCLUDED`.

### 6.3 Insufficient Data
- `CASE-03` (`1798621197.2370714` / `rule 100120`): missing `approved_by` and `approved_at`. Expected: `INSUFFICIENT_DATA`.
- `CASE-04` (`1798621125.2368750` / `rule 100120`): `recovery_verified_at` (`09:20:00Z`) earlier than `approved_at` (`09:30:00Z`). Expected: `INSUFFICIENT_DATA`.

### 6.4 Individual Controlled Pair
- Single-variable test using copies of the same underlying alert (`1798621125.2368750`):
  - `CASE-01`: `recovery_verified_at = 2026-12-30T09:20:00Z` -> Expected `COMPLIANT`.
  - `CASE-05`: only `recovery_verified_at` changed to `2026-12-30T09:04:00Z` (earlier than `approved_at` `09:05:00Z` and `unisolated_at` `09:15:00Z`) -> Expected `INSUFFICIENT_DATA`.

## 7. Baseline Comparison
See `outputs/comparison_report.json`.
| Method | Total | Correct | False Positives | False Negatives | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| Manual alert-only review (baseline) | 5 | 1 | 0 | 3 | Cannot verify approval or timestamp order from raw alerts alone |
| `src/audit_recovery.py` | 5 | 5 | 0 | 0 | Automatically validates fields, gaps, and stage ordering |

## 8. Actual Test Results
Command: `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json`
Summary: `COMPLIANT: 1, EXCLUDED: 1, INSUFFICIENT_DATA: 3` (matches `outputs/audit_report.json`):
- `CASE-01`: `COMPLIANT` — all stages valid.
- `CASE-02`: `EXCLUDED` — documented baseline exclusion.
- `CASE-03`: `INSUFFICIENT_DATA` — missing `approved_at`, `approved_by`.
- `CASE-04`: `INSUFFICIENT_DATA` — `approved_at > recovery_verified_at`.
- `CASE-05`: `INSUFFICIENT_DATA` — `unisolated_at > recovery_verified_at`.

## 9. Observed / Inferred / Unknown
- **Observed**: Exported `ws01` alerts confirm rule `100120` and `100103` events on `2026-12-30`; `audit_recovery
- **Inferred**: `CASE-03`, `CASE-04`, and `CASE-05` must not be closed until missing approvals or timestamp anomalies are remediated and re-verified.
- **Unknown**: Whether any real approval or containment actions exist outside the simulated ticket JSONL file.

## 10. Incident Response and Recommendations
- **Notification**: SOC analyst confirms alert receipt and documents target channel.
- **Containment**: Incident responder isolates `ws01` and records verification evidence.
- **Investigation**: Analyst correlates `100120` / `100103` activity across host logs.
- **Remediation & Verification**: System owner patches, obtains `soc_lead` un-isolation approval, and re-runs `audit_recovery.py` to confirm `COMPLIANT`.
- **Review**: Update ticket templates to enforce required timestamps before closure.

## 11. Individual Verification
- Operator: 陳宥諭 (`aajack1029-sketch`)
- Verified command: `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json`
- Verified controlled pair: `CASE-01` vs `CASE-05` (`alert_id: 1798621125.2368750`).

## 12. Evidence
- Wazuh alert screenshot: `evidence/01-wazuh-alert.png`
- Script run & JSON output screenshot: `evidence/02-audit-run.png` (confirm saved in `docs/evidence/`)
- Prior run screenshots: `evidence/run-01-sample-audit.png`, `evidence/run-02-controlled-pair.png`
- Re-runnable files: `data/wazuh_alerts.jsonl`, `data/sample_cases.jsonl`, `outputs/audit_report.json`, `outputs/comparison_report.json`

## 13. AI Usage
AI was used to assist with drafting the Python audit script structure, formatting JSONL test cases, and organizing the report outline. All Wazuh alert exports, de-identification, command executions, evidence screenshots, and final analytical judgments were performed and verified manually.
## Addendum — Final Rubric Alignment (2026-12-30)
- **Normal-behavior explanation**: Scheduled maintenance, administrator account audits, or authorized verification commands can trigger discovery-style records; single alerts alone cannot confirm compromise or closure readiness.
- **False negatives / false positives**: Alert-only triage suffers compliance false negatives (blind spots) when human approval is absent (`CASE-03`) or recovery timestamps invert (`CASE-04`, `CASE-05`). No false positives were observed on the 5-case fixture.
- **Offline boundary**: This audit validates exported `ws01` alerts (`data/wazuh_alerts.jsonl`) and simulated ticket records (`data/sample_cases.jsonl`); live Wazuh Manager ingestion was not exercised in this run.
- **Manual field verification (陳宥諭)**: Verified `id="1798621125.2368750"`, `agent_name="ws01"`, `rule_id="100120"`, `timestamp="2026-12-30T08:58:45.948+0000"`, `command="cat /etc/os-release"` via `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json`.
- **Owner & re-test criteria**: `soc_lead` and ticket owner must attach missing approval/timestamps for `CASE-03`–`CASE-05`, then re-run `py .\src\audit_recovery.py .\data\sample_cases.jsonl .\outputs\audit_report.json` and confirm `COMPLIANT` with `gaps: []`.
