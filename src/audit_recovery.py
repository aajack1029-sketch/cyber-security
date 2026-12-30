import json
import sys
from datetime import datetime
from pathlib import Path

STAGES = [
    "alert_time",
    "notified_at",
    "contained_at",
    "approved_at",
    "patched_at",
    "unisolated_at",
    "recovery_verified_at",
]

def parse_ts(value):
    if not value:
        return None
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))

def audit_case(row):
    case_id = row.get("case_id", "UNKNOWN")
    if row.get("excluded"):
        reason = row.get("exclusion_reason")
        if not reason:
            return case_id, "INSUFFICIENT_DATA", "Excluded without documented reason", ["exclusion_reason"]
        return case_id, "EXCLUDED", reason, []

    missing = []
    for field in ("alert_time", "notified_at", "approved_at", "recovery_verified_at"):
        if not row.get(field):
            missing.append(field)
    if not row.get("approved_by"):
        missing.append("approved_by")
    if row.get("unisolated_at") and not row.get("unisolate_approved_by"):
        missing.append("unisolate_approved_by")

    if missing:
        return case_id, "INSUFFICIENT_DATA", "Missing required fields: " + ", ".join(missing), missing

    parsed = {}
    for k in STAGES:
        raw_val = row.get(k)
        if raw_val:
            dt = parse_ts(raw_val)
            if dt is None:
                return case_id, "INSUFFICIENT_DATA", f"Invalid timestamp format: {k}", [k]
            parsed[k] = dt

    ordered_keys = [k for k in STAGES if k in parsed]
    for i in range(len(ordered_keys) - 1):
        a, b = ordered_keys[i], ordered_keys[i + 1]
        if parsed[a] > parsed[b]:
            return case_id, "INSUFFICIENT_DATA", f"Timestamp order invalid: {a} > {b}", [a, b]

    if row.get("contained_at") and not row.get("containment_verified"):
        return case_id, "INSUFFICIENT_DATA", "Containment not verified", ["containment_verified"]

    return case_id, "COMPLIANT", "Notification, approval, containment/patch, and recovery verified", []

def main():
    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sample_cases.jsonl")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("outputs/audit_report.json")
    results = []
    summary = {"COMPLIANT": 0, "EXCLUDED": 0, "INSUFFICIENT_DATA": 0}

    with in_path.open("r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            cid, status, reason, gaps = audit_case(row)
            summary[status] = summary.get(status, 0) + 1
            results.append({
                "case_id": cid,
                "alert_id": row.get("alert_id"),
                "host": row.get("host"),
                "rule_id": row.get("rule_id"),
                "status": status,
                "reason": reason,
                "gaps": gaps,
            })

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"summary": summary, "results": results}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Summary: {summary}")
    for r in results:
        print(f"[{r['status']}] {r['case_id']} ({r['host']} / {r['alert_id']} / rule {r['rule_id']}) -> {r['reason']}")

if __name__ == "__main__":
    main()