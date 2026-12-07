# Blueprint · A copyable acceptance check

**Same CSV, same retry. Wrong build: 10 → 20. Right build: 10 → 10.**

[Copy the acceptance template](acceptance-template.md) · [Watch the 30-second demo](demo.mp4)

Paste the template into the task issue in your own repository. Replace the starting state and input, expected result, and evidence requirements with your own.

## The check that catches it

| INV-01 | Filled example |
|---|---|
| Outcome | Importing the same file again leaves inventory unchanged. |
| Starting state and input | Empty stock. The synthetic CSV adds 10 units of A-100. |
| Steps | Import the CSV once, record the quantity, and import the same CSV again. |
| Expected | A-100 is 10 after both steps. A success message with quantity 20 fails. |
| Evidence | Record both quantities and the exact candidate fingerprint. |

## Reproduce it locally

From this folder, use Python 3.9+ with its standard library. The evidence files are written to the current folder. On Windows, substitute `py -3` for `python3` if needed.

```sh
python3 examples/inventory.py run broken broken.json
python3 examples/inventory.py verify broken broken.json
# FAIL, exit 1. First import 10, retry 20.

python3 examples/inventory.py run fixed fixed.json
python3 examples/inventory.py verify fixed fixed.json
# PASS, exit 0. First import 10, retry 10.

# Simulate an older candidate even though it also passed.
# Edit inventory.csv to add an unused SKU (for example B-200,1),
# then check the old PASS evidence against the changed candidate.
python3 examples/inventory.py verify fixed fixed.json
# UNVERIFIED, exit 2 after the fixture change. Restore the CSV afterward.
```

Each candidate fingerprint includes the implementation, input fixture, and selected variant. The verifier checks the report's candidate and observed quantities. For independent acceptance, rerun the case from the candidate and retain the fresh output.
