# Traceability matrix - my team project (M3)

One row per critical requirement. "Test" = a concrete test (file::function or script), not just a folder.
Status: Pass / Fail / Exception (+ reason below the table). At least 5 rows.

| NFR ID | Requirement (measurable) | Test | CI job | Status |
|--------|--------------------------|------|--------|--------|
| NFR-01 | Held-out model accuracy >= 0.95 | `tests/test_model_slices.py::test_overall_accuracy_gate` | test | N/A |
| NFR-02 | Recall >= 0.92 on held-out test set | `tests/test_model_slices.py::test_recall_gate` | test | Pass |
| NFR-03 | Accuracy >= 0.85 in every evaluated model slice | `tests/test_model_slices.py::test_slice_accuracy_floor` | test | N/A |
| NFR-04 | Data contract succeeds with at least 10 expectations | `tests/test_data_contract.py::test_train_test_contract_passes` | test | N/A |
| NFR-05 | Prediction request missing required features returns HTTP 422 | `tests/test_api.py::test_predict_missing_features` | test | N/A |

N/A: These tests are configured in the ML Pipeline `test` job, but were not run while preparing this matrix. Their status awaits a CI run.
