# Week 15 lecture demos — "Penktadienis, 16:40"

Run from `tutorial/fraud-detection` (needs `requirements-testing.txt`: pandas, scikit-learn, great-expectations 1.x).
Self-contained: synthetic data from fixed seeds, nothing in `data/`, `models/` or `metrics.json` is touched.
Generated files go to `testing/demos/out/` (git-ignored).

| Script | What it shows | Time |
|---|---|---|
| `python testing/demos/friday.py --ci old` | The CI we had: smoke test, schema, accuracy ≥ 95 % → **ALL GREEN**, v8 ships | ~3 s |
| `python testing/demos/friday.py --ci new` | Same v8, CI with this lecture's tests → GX contract, slice test, regression gate **FAIL** → BLOCKED | ~4 s |
| `python testing/demos/gx_contract.py --open` | Silent failure (amount in cents: 97 % → 76 %, no errors), then GX contract FAIL + Data Docs in the browser | ~3 s |
| `python testing/demos/world.py` | v7 vs v8 accuracy per country (the "trap" model) | ~1 s |

`--pace 0.8` on `friday.py` pauses between steps, so the room can read along.

The demo world (`world.py`): payments from LT, PL, DE, FI, LV. Latvia (~4 %) has its own fraud pattern.
v7 (production) was trained on all countries; v8 is newer and trained on more data, but its ingestion pipeline silently
dropped Latvia. v8 overall: 96.5 % (passes the 95 % gate); v8 for LV: 46 % (v7: 91 %).
The partner batch sends `f1` (amount) in cents (×100).
