"""Run and check the synthetic inventory import on Python 3.9+."""

import argparse
import csv
import hashlib
import json
from pathlib import Path


SCRIPT = Path(__file__).resolve()
FIXTURE = SCRIPT.with_suffix(".csv")
CHECK = "INV-01"


def candidate_id(variant):
    sources = (variant.encode(), SCRIPT.read_bytes(), FIXTURE.read_bytes())
    digest = hashlib.sha256()
    for source in sources:
        digest.update(len(source).to_bytes(8, "big"))
        digest.update(source)
    return f"{variant}@{digest.hexdigest()}"


def run(variant):
    with FIXTURE.open(encoding="utf-8", newline="") as stream:
        rows = [(row["sku"], int(row["quantity"])) for row in csv.DictReader(stream)]

    stock = {}
    imported_batches = set()
    batch = hashlib.sha256(FIXTURE.read_bytes()).hexdigest()

    def import_sheet():
        if variant == "fixed" and batch in imported_batches:
            return
        for sku, quantity in rows:
            stock[sku] = stock.get(sku, 0) + quantity
        imported_batches.add(batch)

    import_sheet()
    first = stock.get("A-100", 0)
    import_sheet()
    return {
        "check": CHECK,
        "candidate": candidate_id(variant),
        "after_first_import": first,
        "after_retry": stock.get("A-100", 0),
    }


def verify(variant, evidence):
    expected_candidate = candidate_id(variant)
    if not isinstance(evidence, dict) or evidence.get("check") != CHECK:
        return "UNVERIFIED [INV-01] Invalid or missing check ID", 2
    if evidence.get("candidate") != expected_candidate:
        return "UNVERIFIED [INV-01] Evidence belongs to a different candidate", 2
    first = evidence.get("after_first_import")
    retry = evidence.get("after_retry")
    if type(first) is not int or type(retry) is not int:
        return "UNVERIFIED [INV-01] Missing or invalid observed quantities", 2
    observed = f"first={first}, retry={retry} (expected 10, 10)"
    if (first, retry) != (10, 10):
        return f"FAIL [INV-01] {observed}", 1
    return f"PASS [INV-01] {observed}", 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "verify"))
    parser.add_argument("variant", choices=("broken", "fixed"))
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()

    if args.action == "run":
        result = run(args.variant)
        args.evidence.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Recorded {args.variant}: first={result['after_first_import']}, "
              f"retry={result['after_retry']}")
        return 0

    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("UNVERIFIED [INV-01] Evidence could not be read")
        return 2
    message, status = verify(args.variant, evidence)
    print(message)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
