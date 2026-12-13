# PFEP Analyzer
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
