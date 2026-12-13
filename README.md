# PFEP Analyzer

### Full-scale synthetic example

[Eight inputs](scale/inputs) · [Ten reports](scale/outputs) · [Row counts](scale/counts.json) · [Generator](scale/generate.js)

A fictional bicycle factory has 16 stations and 16,000 component IDs. The BOM has 22,540 rows. Filtering out 120 rows with inactive parents leaves 22,420 active traces. A trace links a component to a parent. Multiple parents can use the same component at the same station.

**Follow one exception** — F0 appears under an unmapped assembly and two mapped stations. Compare the BOM, routing and center mapping with the Active PFEP report. A historical proposal alone never counts as an active plan.

The generator creates all eight sources in memory, then derives the reports from them. Warehouse and kit destinations are checked against the bin reference. Parent Overflow lists additional traces beyond the first per part and station. All identifiers, volumes and rules are illustrative. CSVs stand in for database and spreadsheet exports.

After downloading and extracting the repository, run from its root:

```sh
node scale/generate.js --verify
python -m pip install openpyxl
python scale/export.py
```

The Node check compares the committed CSVs with a fresh run. Omit --verify to replace the CSVs and count manifest. The Python exporter reads those CSVs and creates outputs/PFEP.xlsx and outputs/analysis.sqlite inside scale. It checks the row count for every worksheet. Use only the supplied synthetic files.

---

## Small interactive walkthrough
**Plan for Every Part · Python + SQLite · Synthetic bicycle assembly**

A bolt is delivered to Steering and Frame. A lookup by part number finds a valid Kanban plan at Steering. Frame still has no delivery plan. This example shows how checking each **part and station together** exposes that gap.

## Sample run

| Delivery readiness | Mapped pairs | Delivery gaps | Unmapped records |
| --- | --- | --- | --- |
| **71.4%** | 5 of 7 ready | 2 | 1 |

| Part | Station | Action |
| --- | --- | --- |
| Bolt | Frame | Create a delivery plan |
| Light | Electrical | Assign a destination bin |
| Bell | Unknown | Map operation 40 before counting readiness |

## Run locally

Download and extract the repository. In that folder, run these commands with Python 3.9 or newer. On Windows use `py` in place of `python3`.

```sh
python3 pfep.py
python3 -m unittest -v
```

Open **output/index.html** in a browser and select **Show exceptions only**. The same rows are available in **output/review.csv**. Running the script again replaces both generated files.

## How it works

1. Join each bill of materials row to a routing by assembly and operation. Keep missing routes visible.
2. Collapse repeated demand for the same component at the same station. Match each pair to its delivery plan.
3. Require a method and a destination bin for every mapped pair in this simplified model. Reject duplicate plans and ambiguous routing keys.
4. Divide ready pairs by all mapped pairs. Unmapped demand is reported separately. If no stations are mapped, readiness is undefined.

## Try a change

Add this row inside the `PLANS` list in [pfep.py](pfep.py) and run the script again.

```python
("Bolt", "Frame", "Kit", "F03"),
```

Readiness rises to **85.7% (6 of 7)**. The missing bin and unmapped operation remain open. Restore the original sample before running the baseline tests.

---

This standalone teaching example uses fictional records and an in-memory database. It assumes exact identifiers and one plan per part and station. It has no ERP connection and does not measure inventory availability.
