"""Week 15 lab: data and models (do not edit).

Everything is generated from fixed seeds, the same way as scripts/bootstrap.py, so every laptop
gets the same numbers. Nothing in data/, models/ or metrics.json of the project is touched.

  payments()        -> 1000 payments, f0..f9 + target (fraud if f0 + f1 > 0)
  split()           -> (train, test) 800 / 200, stratified
  production_model()-> the model that is in production now
  candidate_model() -> new model v2: trained on data where the pipeline silently dropped rows with f0 > 0.7
  bad_batches()     -> broken data your contract must reject
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

FEATURES = [f"f{i}" for i in range(10)]
OUT = Path(__file__).resolve().parent / "out"
SEED = 42


def payments() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    x = rng.standard_normal((1000, len(FEATURES)))
    df = pd.DataFrame(x, columns=FEATURES)
    df["target"] = ((x[:, 0] + x[:, 1]) > 0).astype(int)
    return df


def split() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = payments()
    return train_test_split(df, test_size=0.2, random_state=SEED, stratify=df["target"])


def _rf(train: pd.DataFrame) -> RandomForestClassifier:
    return RandomForestClassifier(n_estimators=50, max_depth=5, random_state=SEED).fit(train[FEATURES], train["target"])


def _cached(name: str, build):
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{name}.joblib"
    if path.exists():
        return joblib.load(path)
    model = build()
    joblib.dump(model, path)
    return model


def production_model():
    return _cached("production", lambda: _rf(split()[0]))


def candidate_model():
    def build():
        train = split()[0]
        return _rf(train[train["f0"] <= 0.7])     # ingestion bug: rows with f0 > 0.7 never reached training
    return _cached("candidate", build)


def bad_batches() -> dict[str, pd.DataFrame]:
    test = split()[1].reset_index(drop=True)
    cents = test.copy();      cents["f1"] = cents["f1"] * 100
    nulls = test.copy();      nulls.loc[:9, "target"] = np.nan
    labels = test.copy();     labels.loc[:4, "target"] = 2
    missing = test.drop(columns=["f9"])
    tiny = test.head(50)
    return {
        "f1 in cents (x100)": cents,
        "target has nulls": nulls,
        "target has value 2": labels,
        "column f9 missing": missing,
        "only 50 rows": tiny,
    }


def accuracy(model, df: pd.DataFrame) -> float:
    return float((model.predict(df[FEATURES]) == df["target"]).mean())
