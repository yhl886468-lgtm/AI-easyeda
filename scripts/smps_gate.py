"""Check review records only. No PCB geometry or authorization is inferred."""
import argparse
import json
from pathlib import Path
import re

SPEC = Path(__file__).resolve().parents[1] / "standards/pcb/smps-v13.md"


def required(stage):
    text = SPEC.read_text(encoding="utf8")
    ids = re.findall(r"^\| ([A-Z]+-(?:GATE|\d\d)) \|", text, re.M)
    placement = [k for k in ids if k.startswith("PLC-") and k != "PLC-GATE"]
    details = [k for k in ids if k.startswith("GND-") or
               k.startswith("STK-") and int(k[-2:]) >= 4 or
               k.startswith("PWR-") and int(k[-2:]) >= 6]
    evidence = ["CU-%02d" % i for i in range(1, 8)]
    if len(ids) != 58 or len(set(ids)) != 58 or len(placement) != 10 or len(details) != 26:
        raise ValueError("Unexpected V1.3 rule IDs")
    return {"placement": placement, "copper": details + evidence, "final": ids + evidence}[stage]


def check(data, stage, revision):
    if not isinstance(data, dict) or not revision.strip() or data.get("revision") != revision or data.get("stage") != stage:
        return ["基线或阶段不符"]
    rows = data.get("rows")
    if not isinstance(rows, list):
        return ["缺少 rows"]
    missing = set(required(stage))
    errors = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] not in missing:
            errors.append("重复、未知或无效 ID")
            continue
        key = row["id"]
        missing.remove(key)
        fields = ["evidence"]
        if row.get("status") in {"NA", "N/A"} and key in {"ANA-03", "ANA-05", "PWR-07", "PWR-08", "PWR-09", "PWR-10", "PWR-12", "GND-11", "GND-12", "GND-13", "PWR-04"}:
            fields += ["reason", "reviewer"]
        elif row.get("status") != "PASS":
            errors.append(key + " 未闭合")
        for field in fields:
            value = row.get(field)
            if not isinstance(value, str) or value.strip().upper() in {"", "TBD", "NA", "N/A", "待检查", "未知", "待定", "-"}:
                errors.append(key + " 缺少 " + field)
    return errors + sorted(missing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["placement", "copper", "final"])
    parser.add_argument("revision")
    parser.add_argument("file", nargs="?")
    args = parser.parse_args()
    if not args.file:
        rows = [dict(id=k, status="TBD", evidence="") for k in required(args.stage)]
        print(json.dumps(dict(stage=args.stage, revision=args.revision, rows=rows), indent=2))
    else:
        issues = check(json.loads(Path(args.file).read_text(encoding="utf-8-sig")), args.stage, args.revision)
        print(json.dumps({"issues": issues, "records_complete_only": not issues}, ensure_ascii=False))
        raise SystemExit(bool(issues))

