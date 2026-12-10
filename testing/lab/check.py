"""Week 15 lab self-check (read-only: it only reads your files and prints a score).

    python testing/lab/check.py
"""
from __future__ import annotations

import importlib
import re
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab_data  # noqa: E402

TTY = sys.stdout.isatty()
score = {"ok": 0, "total": 0}


def c(t, code):
    return f"\033[{code}m{t}\033[0m" if TTY else t


def check(name, fn, hint=""):
    score["total"] += 1
    try:
        ok = bool(fn())
        err = ""
    except Exception as exc:  # show the student's error instead of crashing
        ok, err = False, f"{type(exc).__name__}: {exc}"
    print(f"  {c('PASS', '32') if ok else c('FAIL', '31')}  {name}")
    if not ok:
        if err:
            print(f"        error: {err.splitlines()[0][:150]}")
        if hint:
            print(f"        hint: {hint}")
    score["ok"] += ok
    return ok


def m1():
    print("M1. Data contract (Great Expectations)  - edit testing/lab/my_contract.py")
    import my_contract
    import run_contract
    check(">= 10 expectations in the contract", lambda: len(my_contract.expectations()) >= 10,
          "add expectations to the list in expectations(); a loop over f0..f9 gives 10 at once")
    check("clean test data PASSES", lambda: run_contract.validate(lab_data.split()[1])[0],
          "your contract is too strict - run: python testing/lab/run_contract.py")
    hints = {
        "f1 in cents (x100)": "ExpectColumnValuesToBeBetween for every feature",
        "target has nulls": "ExpectColumnValuesToNotBeNull(column='target')",
        "target has value 2": "ExpectColumnValuesToBeInSet(column='target', value_set=[0, 1])",
        "column f9 missing": "ExpectTableColumnsToMatchSet (it is in the starter file)",
        "only 50 rows": "ExpectTableRowCountToBeBetween(min_value=100)",
    }
    for name, df in lab_data.bad_batches().items():
        check(f"rejects broken batch: {name}", lambda df=df: not run_contract.validate(df)[0], hints[name])


def m2():
    print("M2. Slice test and regression gate  - edit testing/lab/my_quality.py")
    import my_quality
    test = lab_data.split()[1]
    prod, cand = lab_data.production_model(), lab_data.candidate_model()
    print(f"        (overall accuracy: production {lab_data.accuracy(prod, test):.1%}, "
          f"candidate v2 {lab_data.accuracy(cand, test):.1%} - both look fine)")
    check("slice_test(production) is True", lambda: my_quality.slice_test(prod, test),
          "production is healthy in every slice - is your condition too strict?")
    check("slice_test(candidate v2) is False", lambda: not my_quality.slice_test(cand, test),
          "implement the check, and slice by a feature the model actually uses (feature_importances_)")
    check("regression_gate(production, production) is True",
          lambda: my_quality.regression_gate(prod, prod, test),
          "a model compared with itself must pass")
    check("regression_gate(candidate v2, production) is False",
          lambda: not my_quality.regression_gate(cand, prod, test),
          "compare per slice: old - new > MAX_DROP in any slice -> False")


def m3():
    print("M3. Traceability matrix  - edit testing/lab/my_traceability.md")
    text = (HERE / "my_traceability.md").read_text(encoding="utf-8")
    rows = [r for r in text.splitlines() if re.match(r"^\|\s*NFR-\d+", r)]
    check(">= 5 requirement rows", lambda: len(rows) >= 5, f"found {len(rows)}; add rows for your project's NFRs")
    check("every row names a concrete test (.py or ::)",
          lambda: rows and all((".py" in r or "::" in r) for r in rows),
          "the Test column must point to a file/function, e.g. tests/test_x.py::test_y")
    check("every row has a status (Pass / Fail / Exception / N/A)",
          lambda: rows and all(re.search(r"\|\s*(Pass|Fail|Exception|N/A)\b[^|]*\|\s*$", r) for r in rows),
          "last column: Pass, Fail, Exception or N/A")


def main() -> int:
    for section in (m1, m2, m3):
        try:
            section()
        except Exception:
            print(c("  could not run this section:", "31"))
            print("  " + traceback.format_exc().strip().splitlines()[-1])
        print()
    ok, total = score["ok"], score["total"]
    colour = "32" if ok == total else "33"
    print(c(f"Score: {ok}/{total}", colour))
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
