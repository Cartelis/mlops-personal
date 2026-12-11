"""M2 - slice test and regression gate.

Fill in the two functions until  python testing/lab/check.py  shows M2 PASS.
check.py will call them with the production model and with the new candidate model (v2).

slice_metrics(df, model, feature, n_bins=4) is ready for you (validation/model_quality.py):
it returns one dict per slice, e.g. {"slice": "(-0.67, 0.01]", "rows": 50, "accuracy": 0.94, "recall": 0.95}.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # tutorial/fraud-detection
from validation.model_quality import slice_metrics  # noqa: E402

SLICE_MIN = 0.85      # every slice must reach this accuracy
MAX_DROP = 0.03       # new model may be at most 3 p.p. worse than the old one in any slice

# TODO: which feature do you slice by? Hint: look at model.feature_importances_ - slice by what the model relies on.
SLICE_FEATURE = "f1"


def slice_test(model, df) -> bool:
    """True if EVERY slice of SLICE_FEATURE has accuracy >= SLICE_MIN."""
    slices = slice_metrics(df, model, feature=SLICE_FEATURE)
    return all(slice_["accuracy"] >= SLICE_MIN for slice_ in slices)


def regression_gate(new_model, old_model, df) -> bool:
    """True if in EVERY slice the new model is at most MAX_DROP worse than the old one."""
    new = {s["slice"]: s["accuracy"] for s in slice_metrics(df, new_model, feature=SLICE_FEATURE)}
    old = {s["slice"]: s["accuracy"] for s in slice_metrics(df, old_model, feature=SLICE_FEATURE)}
    return all(abs(old[slice_name] - accuracy) <= MAX_DROP for slice_name, accuracy in new.items())
