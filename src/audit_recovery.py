import json
import sys
from datetime import datetime
from pathlib import Path


def parse_ts(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def audit_case(row):
    case_id = row.get("case_id", "UNKNOWN")
    if row.get("excluded"):
        return case_id, "EXCLUDED", "Marked as excluded/non-actionable"

    alert_t = parse_ts(row.get("alert_time"))
    notif_t = parse_ts(row.get("notified_at"))
    appr_t = parse_ts(row.get("approved_at"))
    rec_t = parse_ts(row.get("recovery_verified_at"))
    approver = row.get("approved_by")

    missing = []
    if not notif_t:
        missing.append("notified_at")
    if not approver or not appr_t:
        missing.append("approved_by/approved_at")
    if not rec_t:
        missing.append("recovery_verified_at")
    if missing:
        return case_id, "INSUFFICIENT_DATA", "Missing: " + ", ".join(missing)

    if not (alert_t <= notif_t <= appr_t <= rec_t):
        return case_id, "INSUFFICIENT_DATA", "Timestamp order invalid (alert -> notify -> approve -> recovery)"

    return case_id, "COMPLIANT", "Notification, approval, and recovery verification complete"


def main():
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sample_cases.jsonl")
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("outputs/audit_report.json")

    results = []
    summary = {"COMPLIANT": 0, "EXCLUDED": 0, "INSUFFICIENT_DATA": 0}

    with input_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            case_id, status, reason = audit_case(row)
            summary[status] = summary.get(status, 0) + 1
            results.append({
                "case_id": case_id,
                "alert_id": row.get("alert_id"),
                "host": row.get("host"),
                "status": status,
                "reason": reason,
            })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "results": results}
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Summary: {summary}")
    for r in results:
        print(f"[{r['status']}] {r['case_id']} ({r['host']} / {r['alert_id']}) -> {r['reason']}")


if __name__ == "__main__":
    main()
