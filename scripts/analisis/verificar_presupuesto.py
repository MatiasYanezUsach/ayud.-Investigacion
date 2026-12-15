"""Check that every logged CPLEX call respected the budget of its own instance.

Reads one or more job.N.CplexUsage.detailed.csv files and the per-instance
baseline, and checks each row against the budget mechanism (Algorithm 1 of the
thesis), with T_budget = percentage x baseline(instance):

  R1  BudgetUsed + BudgetRemaining == T_budget          (while budget remains)
  R2  TimeLimit == 0.4 x (T_budget - used before the call)
  R3  the call started with budget left (used before the call < T_budget)
  R4  CallNumber counts the calls of one evaluation on one instance, in order
  R5  TimeUsed <= TimeLimit + overshoot  (CPLEX stops slightly after its limit)
  R6  BudgetUsed is the sum of TimeUsed of the calls of that evaluation and instance
  R7  BudgetUsed never exceeds T_budget + overshoot

R4 and R6 need the EvalId column and are skipped without it.

Units: the baseline, TimeLimit, TimeUsed and the budget columns are CPLEX
deterministic ticks (baseline header "Instance,BaselineDetTicks"). Logs and
baselines from April 2026 are in seconds; they can still be checked, and the
unit found in the baseline header is printed.

Exit code 0 when no row breaks a rule, 1 otherwise. A file with no checked row
is also a failure: an empty or mismatched log proves nothing.

Usage:
  python verificar_presupuesto.py --pct 0.10 [--baseline FILE] [--tol 0.002]
                                  [--overshoot 200] CSV [CSV ...]

CSV may contain wildcards, e.g. "out/results_v2/grupo1/evolution*/job.*.CplexUsage.detailed.csv".
"""
import argparse
import csv
import glob
import sys
from collections import defaultdict


def load_baseline(path):
    base = {}
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        unit = "ticks" if len(header) >= 2 and header[1].strip() == "BaselineDetTicks" else "seconds"
        print(f"baseline {path}: unit = {unit}")
        for row in reader:
            if len(row) >= 2:
                base[row[0].strip()] = float(row[1].replace(",", "."))
    return base


def check_file(path, pct, base, tol, overshoot):
    counts = defaultdict(int)
    examples = defaultdict(list)
    rows = 0
    unknown = 0
    last_call = {}
    summed = defaultdict(float)
    max_overshoot = 0.0

    def fail(rule, line_no, detail):
        counts[rule] += 1
        if len(examples[rule]) < 3:
            examples[rule].append(f"line {line_no}: {detail}")

    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        has_eval_id = "EvalId" in (reader.fieldnames or [])
        for line_no, row in enumerate(reader, start=2):
            inst = row["Instance"]
            if inst not in base:
                unknown += 1
                continue
            rows += 1
            t_budget = pct * base[inst]
            limit = float(row["TimeLimit"])
            used_call = float(row["TimeUsed"])
            used = float(row["BudgetUsed"])
            remaining = float(row["BudgetRemaining"])
            used_before = used - used_call
            # The log keeps 3 decimals, so allow rounding on each logged value.
            eps = tol + 0.002

            if remaining > 0 and abs(used + remaining - t_budget) > eps:
                fail("R1", line_no, f"{inst} used+remaining={used + remaining:.3f} T_budget={t_budget:.3f}")
            if abs(limit - 0.4 * (t_budget - used_before)) > eps:
                fail("R2", line_no, f"{inst} TimeLimit={limit:.3f} expected={0.4 * (t_budget - used_before):.3f}")
            if used_before >= t_budget + eps:
                fail("R3", line_no, f"{inst} used before call={used_before:.3f} T_budget={t_budget:.3f}")
            if has_eval_id:
                key = (row["EvalId"], inst)
                call = int(row["CallNumber"])
                if call != last_call.get(key, 0) + 1:
                    fail("R4", line_no, f"{inst} EvalId={row['EvalId']} CallNumber={call} after {last_call.get(key, 0)}")
                last_call[key] = call
                summed[key] += used_call
                # Every logged TimeUsed is rounded to 3 decimals.
                if abs(used - summed[key]) > eps + 0.0005 * call:
                    fail("R6", line_no, f"{inst} EvalId={row['EvalId']} BudgetUsed={used:.3f} sum of TimeUsed={summed[key]:.3f}")
            max_overshoot = max(max_overshoot, used_call - limit)
            if used_call > limit + overshoot:
                fail("R5", line_no, f"{inst} TimeUsed={used_call:.3f} TimeLimit={limit:.3f}")
            if used > t_budget + overshoot:
                fail("R7", line_no, f"{inst} BudgetUsed={used:.3f} T_budget={t_budget:.3f}")

    return rows, unknown, has_eval_id, counts, examples, max_overshoot


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pct", type=float, required=True, help="budget as a fraction of the baseline, e.g. 0.10")
    parser.add_argument("--baseline", default="out/baseline/cplex_baseline_per_instance.csv")
    parser.add_argument("--tol", type=float, default=0.002, help="absolute tolerance, in the unit of the log")
    # CPLEX checks its deterministic limit at intervals, so a call ends late: usually under
    # 6 ticks, but a call with a very small limit cannot stop before its first check
    # (seen: limit 13.3 ticks, used 109.3, 14 ms of wall time; 5 of 3960 calls). 200 ticks
    # is about 0.1 s. For April logs, in seconds, pass --overshoot 0.25.
    parser.add_argument("--overshoot", type=float, default=200.0,
                        help="amount a call may run past its limit, in the unit of the log (default 200 ticks)")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    base = load_baseline(args.baseline)
    files = []
    for pattern in args.files:
        # cmd.exe does not expand wildcards, so do it here.
        files.extend(sorted(glob.glob(pattern)) or [pattern])
    total_bad = 0
    empty_files = 0
    for path in files:
        rows, unknown, has_eval_id, counts, examples, max_overshoot = check_file(
            path, args.pct, base, args.tol, args.overshoot)
        bad = sum(counts.values())
        total_bad += bad
        if rows == 0:
            empty_files += 1
        print(f"{path}: {rows} calls, EvalId column: {'yes' if has_eval_id else 'no'}")
        if unknown:
            print(f"  skipped {unknown} rows whose instance has no baseline")
        if rows == 0:
            print("  NO ROWS CHECKED: empty log, or its instances are not in the baseline file")
        else:
            print(f"  largest TimeUsed - TimeLimit: {max_overshoot:.3f}")
        for rule in ("R1", "R2", "R3", "R4", "R5", "R6", "R7"):
            if rule in ("R4", "R6") and not has_eval_id:
                print(f"  {rule}: not checked (no EvalId column)")
                continue
            share = 100.0 * counts[rule] / rows if rows else 0.0
            print(f"  {rule}: {counts[rule]} rows ({share:.2f} %)")
            for example in examples[rule]:
                print(f"      {example}")
    if total_bad == 0 and empty_files == 0:
        print("RESULT: OK")
        return 0
    print(f"RESULT: FAIL ({total_bad} rule breaks, {empty_files} files without checked rows)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
