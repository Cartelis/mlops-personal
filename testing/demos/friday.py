"""Week 15 demo D0 - "Penktadienis, 16:40": the CI pipeline that let v8 into production, and the one that stops it.

    python testing/demos/friday.py --ci old    # lecture start: the CI we had -> all green, v8 ships
    python testing/demos/friday.py --ci new    # lecture end: same v8, CI with this lecture's tests -> blocked
    python testing/demos/friday.py --ci new --pace 0.8   # pause between steps (for the projector)

Every check is computed for real on the demo world (see world.py); nothing is hard-coded.
Exit code: 0 = deploy allowed, 1 = blocked (like a real CI job).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world  # noqa: E402

TTY = sys.stdout.isatty()
ACC_GATE = 0.95          # week 6 gate: overall accuracy
SLICE_MIN = 0.85         # every country must reach this
MAX_DROP_OVERALL = 0.01  # v8 may lose at most 1 p.p. overall vs production (v7)
MAX_DROP_SLICE = 0.03    # ... and at most 3 p.p. in any country


def c(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if TTY else text


PASS, FAIL = c("PASS", "32"), c("FAIL", "31;1")


class Pipeline:
    def __init__(self, pace: float):
        self.pace, self.failed, self.n = pace, [], 0

    def step(self, title: str, ok: bool, lines: list[str] = ()) -> None:
        self.n += 1
        print(f"[{self.n}] {title:<52} {PASS if ok else FAIL}", flush=True)
        for line in lines:
            print(f"      {line}", flush=True)
        if not ok:
            self.failed.append(title)
        time.sleep(self.pace)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ci", choices=["old", "new"], default="old", help="old = what we had on Friday, new = after this lecture")
    ap.add_argument("--pace", type=float, default=0.0, help="seconds to pause after each step")
    args = ap.parse_args()

    v7, v8 = world.models()
    test, batch = world.test_set(), world.partner_batch()
    p = Pipeline(args.pace)

    print(c(f"PR #208  fraud-model v8  ->  production      CI: {args.ci}", "1"))
    print("-" * 66, flush=True)

    # 1. smoke test: what most ML repos have (our tests/test_api.py is similar)
    sample = v8.predict(test[world.FEATURES].head(5))
    p.step("Smoke test: model loads, answers 0/1", set(sample) <= {0, 1})

    # 2. data: old CI only checks that the columns exist; new CI runs the GX data contract
    if args.ci == "old":
        cols_ok = set(world.FEATURES) <= set(batch.columns)
        p.step("Schema: partner batch has all columns", cols_ok)
    else:
        import gx_contract
        result, _ = gx_contract.validate(batch, "partner_batch")
        ok, total = gx_contract.summary(result)
        p.step("Data contract (Great Expectations)", result.success,
               [f"{ok}/{total} expectations met"] + [f"- {f}" for f in gx_contract.failures(result)])

    # 3. accuracy gate from week 6
    acc8 = world.accuracy(v8, test)
    p.step(f"Accuracy gate: overall >= {ACC_GATE:.0%}", acc8 >= ACC_GATE, [f"v8 overall accuracy {acc8:.1%}"])

    if args.ci == "new":
        per7, per8 = world.by_country(v7, test), world.by_country(v8, test)
        # 4. slice test
        bad = [k for k, v in per8.items() if v < SLICE_MIN]
        rows = ["  ".join(f"{k} {c(f'{v:.0%}', '31;1') if k in bad else f'{v:.0%}'}" for k, v in per8.items())]
        p.step(f"Slice test: every country >= {SLICE_MIN:.0%}", not bad, rows)

        # 5. regression vs the model in production
        acc7 = world.accuracy(v7, test)
        drops = {k: per7[k] - per8[k] for k in world.COUNTRIES}
        worst = max(drops, key=drops.get)
        overall_ok = acc7 - acc8 <= MAX_DROP_OVERALL
        slice_ok = drops[worst] <= MAX_DROP_SLICE
        p.step("Regression gate vs production (v7)", overall_ok and slice_ok, [
            f"overall: v7 {acc7:.1%} -> v8 {acc8:.1%}  ({(acc8 - acc7) * 100:+.1f} p.p.)  "
            f"{'ok' if overall_ok else 'too much'}",
            f"worst country: {worst}  v7 {per7[worst]:.0%} -> v8 {per8[worst]:.0%}  "
            f"({(per8[worst] - per7[worst]) * 100:+.0f} p.p.)  {'ok' if slice_ok else c('too much', '31;1')}",
        ])

    print("-" * 66)
    if p.failed:
        print(c(f"BLOCKED: {len(p.failed)} checks failed, v8 is not deployed.", "31;1"))
        return 1
    print(c("ALL GREEN -> v8 can be deployed.", "32;1"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
