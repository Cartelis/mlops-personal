"""Run your contract (my_contract.py) on clean data or on one of the broken batches.

    python testing/lab/run_contract.py            # clean test data -> should PASS
    python testing/lab/run_contract.py --bad      # every broken batch -> each should FAIL
"""
from __future__ import annotations

import argparse
import contextlib
import io
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_data  # noqa: E402

warnings.filterwarnings("ignore")


def validate(df):
    """Returns (success, n_ok, n_total, list of failed expectations)."""
    import great_expectations as gx
    import my_contract
    with contextlib.redirect_stderr(io.StringIO()):
        ctx = gx.get_context(mode="ephemeral")
        batch = (ctx.data_sources.add_pandas("lab").add_dataframe_asset("payments")
                 .add_batch_definition_whole_dataframe("all"))
        suite = ctx.suites.add(gx.ExpectationSuite(name="my_contract"))
        for e in my_contract.expectations():
            suite.add_expectation(e)
        vd = ctx.validation_definitions.add(gx.ValidationDefinition(name="vd", data=batch, suite=suite))
        res = vd.run(batch_parameters={"dataframe": df})
    failed = [f"{r.expectation_config.type} {r.expectation_config.kwargs.get('column', '')}".strip()
              for r in res.results if not r.success]
    st = res.statistics
    return bool(res.success), int(st["successful_expectations"]), int(st["evaluated_expectations"]), failed


def show(name, df):
    ok, n_ok, n, failed = validate(df)
    print(f"{name:<22} {'PASS' if ok else 'FAIL'}  ({n_ok}/{n} expectations met)")
    for f in failed:
        print(f"    - {f}")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bad", action="store_true", help="run on every broken batch")
    args = ap.parse_args()
    if not args.bad:
        return 0 if show("clean test data", lab_data.split()[1]) else 1
    for name, df in lab_data.bad_batches().items():
        show(name, df)
    return 0


if __name__ == "__main__":
    sys.exit(main())
