"""Week 15 demo D1 - silent failure, then a Great Expectations data contract that catches it.

  1. v8 scores the partner batch (f1 "amount" arrives in cents): no exception, every request "works",
     but accuracy drops. Nothing in the system complains.
  2. The same batch goes through a GX data contract (GX Core 1.x): FAIL, with the exact column and % of bad rows.
  3. GX writes Data Docs - an HTML report you can open in the browser (--open).

Run from tutorial/fraud-detection:
    python testing/demos/gx_contract.py --part 1          # only the silent failure (slide "Tylus gedimas")
    python testing/demos/gx_contract.py --part 2 --open   # only GX + Data Docs in the browser
    python testing/demos/gx_contract.py                   # both
"""
from __future__ import annotations

import argparse
import contextlib
import io
import shutil
import sys
import warnings
import webbrowser
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world  # noqa: E402

warnings.filterwarnings("ignore")
GX_ROOT = world.OUT / "gx_project"
TTY = sys.stdout.isatty()


def color(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if TTY else text


def expectations():
    """The data contract: what 'correct payments' look like (15 expectations)."""
    import great_expectations as gx
    E = gx.expectations
    exps = [
        E.ExpectTableColumnsToMatchSet(column_set=world.FEATURES + ["country", "target"]),
        E.ExpectTableRowCountToBeBetween(min_value=100),
        E.ExpectColumnValuesToNotBeNull(column="target"),
        E.ExpectColumnValuesToBeInSet(column="target", value_set=[0, 1]),
        E.ExpectColumnValuesToBeInSet(column="country", value_set=world.COUNTRIES),
    ]
    exps += [E.ExpectColumnValuesToBeBetween(column=f, min_value=-10, max_value=10) for f in world.FEATURES]
    return exps


def validate(df: pd.DataFrame, asset: str, data_docs: bool = False):
    """Run the contract on one DataFrame. Returns the GX CheckpointResult (and builds Data Docs if asked)."""
    import great_expectations as gx
    shutil.rmtree(GX_ROOT, ignore_errors=True)            # fresh project each run -> no name clashes
    with contextlib.redirect_stderr(io.StringIO()):       # hide GX progress bars
        ctx = gx.get_context(mode="file", project_root_dir=str(GX_ROOT))
        batch = (ctx.data_sources.add_pandas("fraud")
                 .add_dataframe_asset(asset)
                 .add_batch_definition_whole_dataframe("all"))
        suite = ctx.suites.add(gx.ExpectationSuite(name="payments_contract"))
        for e in expectations():
            suite.add_expectation(e)
        vd = ctx.validation_definitions.add(gx.ValidationDefinition(name=f"{asset}_vd", data=batch, suite=suite))
        actions = [gx.checkpoint.UpdateDataDocsAction(name="data_docs")] if data_docs else []
        cp = ctx.checkpoints.add(gx.Checkpoint(name="ci", validation_definitions=[vd], actions=actions))
        result = cp.run(batch_parameters={"dataframe": df})
    return result, ctx


def failures(result) -> list[str]:
    out = []
    for vr in result.run_results.values():
        for r in vr.results:
            if not r.success:
                cfg = r.expectation_config
                col = cfg.kwargs.get("column", "")
                pct = r.result.get("unexpected_percent")
                extra = f"  {pct:.1f}% of rows" if pct is not None else ""
                out.append(f"{cfg.type}  {col}{extra}")
    return out


def summary(result) -> tuple[int, int]:
    stats = next(iter(result.run_results.values())).statistics
    return int(stats["successful_expectations"]), int(stats["evaluated_expectations"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--open", action="store_true", help="open the Data Docs HTML report in the browser")
    ap.add_argument("--part", choices=["1", "2", "all"], default="all",
                    help="1 = silent failure only, 2 = GX contract + Data Docs only")
    args = ap.parse_args()

    _, v8 = world.models()
    clean = world.payments(1000, seed=7)
    batch = world.partner_batch()

    if args.part in ("1", "all"):
        silent_failure(v8, clean, batch)
    if args.part == "1":
        return 0
    return run_contract(batch, args.open)


def silent_failure(v8, clean: pd.DataFrame, batch: pd.DataFrame) -> None:
    print("[1/2] v8 scores the new partner batch (f1 = amount, now sent in cents)")
    preds = v8.predict(batch[world.FEATURES])
    print(f"      requests scored : {len(preds)}   exceptions: 0   every answer is 0 or 1: {set(preds) <= {0, 1}}")
    print(f"      accuracy, same payments in euros : {world.accuracy(v8, clean):.1%}")
    print(f"      accuracy, partner batch in cents : {color(f'{world.accuracy(v8, batch):.1%}', '31')}"
          "   <- nobody gets an alert\n")


def run_contract(batch: pd.DataFrame, open_docs: bool) -> int:
    print("[2/2] Same batch through the Great Expectations data contract")
    result, ctx = validate(batch, "partner_batch", data_docs=True)
    ok, total = summary(result)
    status = color("PASS", "32") if result.success else color("FAIL", "31")
    print(f"      {status}  {ok}/{total} expectations met")
    for f in failures(result):
        print(f"      - {f}")

    url = ctx.get_docs_sites_urls()[0]["site_url"]
    print(f"\nData Docs: {url}")
    if open_docs:
        webbrowser.open(url)
    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
