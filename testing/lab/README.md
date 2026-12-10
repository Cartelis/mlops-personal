# Week 15 lab — "Kad penktadienis nepasikartotų"

Full instructions: `lab/15-testing.tex`. Run everything from `tutorial/fraud-detection`. No cluster needed.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-testing.txt
python testing/lab/check.py            # start: 6/14, goal: 14/14
```

| Task | File you edit | Check |
|---|---|---|
| M1 Data contract (Great Expectations) | `my_contract.py` | `python testing/lab/run_contract.py` (clean → PASS), `--bad` (5 broken batches → FAIL) |
| M2 Slice test + regression gate | `my_quality.py` | `check.py` M2 |
| M3 Traceability matrix (your project) | `my_traceability.md` | `check.py` M3, then copy to your project's `docs/traceability.md` |

`lab_data.py` generates data and the two models (production, candidate v2) from fixed seeds into `testing/lab/out/`
(git-ignored). Nothing in the project's `data/`, `models/` or `metrics.json` is touched.
