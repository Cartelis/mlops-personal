"""M1 - your data contract (Great Expectations, GX Core 1.x).

Add expectations to the list until  python testing/lab/check.py  shows M1 PASS.
The contract must PASS on clean data and FAIL on every broken batch (see lab_data.bad_batches()).

Useful expectations (gx.expectations.*):
  ExpectTableColumnsToMatchSet(column_set=[...])
  ExpectTableRowCountToBeBetween(min_value=..., max_value=...)
  ExpectColumnValuesToNotBeNull(column=...)
  ExpectColumnValuesToBeInSet(column=..., value_set=[...])
  ExpectColumnValuesToBeBetween(column=..., min_value=..., max_value=...)
Full list: https://greatexpectations.io/expectations/
"""
import great_expectations as gx

E = gx.expectations
FEATURES = [f"f{i}" for i in range(10)]


def expectations() -> list:
    return [
        # 1. all columns are present (example - already done)
        E.ExpectTableColumnsToMatchSet(column_set=FEATURES + ["target"]),

        # TODO 2. target is never empty
        # TODO 3. target is only 0 or 1
        # TODO 4. every feature f0..f9 is between -10 and 10   (hint: a for loop, or a list comprehension + "*")
        # TODO 5. at least 100 rows
    ]
