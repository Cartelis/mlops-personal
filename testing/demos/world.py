"""Week 15 demo world: synthetic payments from 5 countries, two model versions, one bad partner batch.

Everything is generated from fixed seeds, so every run (and every laptop) shows the same numbers.
It does not touch data/, models/ or metrics.json of the main project.

  - Fraud scheme is the same in LT, PL, DE, FI (f0 + f1 > 0), but Latvia (LV, ~4 % of payments)
    has its own scheme (f2 > 0) and its payments look a bit different (f9 shifted).
  - v7 (production): trained last year on data that included LV  -> good everywhere.
  - v8 (candidate):  trained on a bigger, newer set, but the new ingestion pipeline silently
                     dropped LV -> better on paper, bad for LV.
  - partner batch:   new payments from a partner bank that started sending f1 ("amount") in cents.
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

FEATURES = [f"f{i}" for i in range(10)]
COUNTRIES = ["LT", "PL", "DE", "FI", "LV"]
SHARE = [0.45, 0.25, 0.15, 0.11, 0.04]
OUT = Path(__file__).resolve().parent / "out"


def payments(n: int, seed: int, countries: list[str] | None = None) -> pd.DataFrame:
    """n synthetic payments with features f0..f9, a country and the true label (1 = fraud)."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n, len(FEATURES)))
    country = rng.choice(COUNTRIES, size=n, p=SHARE)
    lv = country == "LV"
    x[lv, 9] += 4.0                                   # LV payments look different ...
    y = ((x[:, 0] + x[:, 1]) > 0).astype(int)
    y[lv] = (x[lv, 2] > 0).astype(int)                # ... and fraud there works differently
    df = pd.DataFrame(x, columns=FEATURES)
    df["country"] = country
    df["target"] = y
    if countries is not None:
        df = df[df["country"].isin(countries)].reset_index(drop=True)
    return df


def test_set() -> pd.DataFrame:
    """Held-out payments from all countries (what production really looks like)."""
    return payments(4000, seed=2)


def partner_batch() -> pd.DataFrame:
    """New batch from a partner bank: same payments, but f1 (amount) arrives in cents."""
    df = payments(1000, seed=7)
    df["f1"] = df["f1"] * 100
    return df


def _train(df: pd.DataFrame) -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(random_state=0).fit(df[FEATURES], df["target"])


def models() -> tuple:
    """(v7, v8), cached in out/ so repeated runs during the lecture are instant."""
    OUT.mkdir(exist_ok=True)
    path = OUT / "models.joblib"
    if path.exists():
        return joblib.load(path)
    v7 = _train(payments(2000, seed=3))                                       # last year, all countries
    v8 = _train(payments(4000, seed=1, countries=["LT", "PL", "DE", "FI"]))   # newer, LV silently dropped
    joblib.dump((v7, v8), path)
    return v7, v8


def accuracy(model, df: pd.DataFrame) -> float:
    return float((model.predict(df[FEATURES]) == df["target"]).mean())


def by_country(model, df: pd.DataFrame) -> dict[str, float]:
    return {c: accuracy(model, df[df["country"] == c]) for c in COUNTRIES}


if __name__ == "__main__":
    v7, v8 = models()
    t = test_set()
    for name, m in [("v7", v7), ("v8", v8)]:
        per = "  ".join(f"{c} {a:.0%}" for c, a in by_country(m, t).items())
        print(f"{name}: overall {accuracy(m, t):.1%}   {per}")
    print(f"v8 on partner batch (f1 in cents): {accuracy(v8, partner_batch()):.1%}")
