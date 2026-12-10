# Traceability matrix - my team project (M3)

One row per critical requirement. "Test" = a concrete test (file::function or script), not just a folder.
Status: Pass / Fail / Exception (+ reason below the table). At least 5 rows.

| NFR ID | Requirement (measurable) | Test | CI job | Status |
|--------|--------------------------|------|--------|--------|
| NFR-02 | Recall >= 0.92 on held-out test set | `tests/test_model_slices.py::test_recall_gate` | test | Pass |
