"""Check that every logged CPLEX call respected the budget of its own instance.

Reads one or more job.N.CplexUsage.detailed.csv files and the per-instance
baseline, and checks each row against the budget mechanism (Algorithm 1 of the
thesis), with T_budget = percentage x baseline(instance):

  R1  BudgetUsed + BudgetRemaining == T_budget          (while budget remains)
  R2  TimeLimit == 0.4 x (T_budget - used before the call)
  R3  the call started with budget left (used before the call < T_budget)
  R4  CallNumber counts the calls of one evaluation on one instance, in order
      (only checked when the log has the EvalId column)

Exit code 0 when no row breaks a rule, 1 otherwise.

Usage:
  python verificar_presupuesto.py --pct 0.10 [--baseline FILE] [--tol 0.002] CSV [CSV ...]
"""
import argparse
import csv
import sys
from collections import defaultdict


def load_baseline(path):
    base = {}
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        next(reader)
        for row in reader:
            if len(row) >= 2:
                base[row[0].strip()] = float(row[1].replace(",", "."))
    return base


def check_file(path, pct, base, tol):
    counts = defaultdict(int)
    examples = defaultdict(list)
    rows = 0
    unknown = 0
    last_call = {}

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

    return rows, unknown, has_eval_id, counts, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pct", type=float, required=True, help="budget as a fraction of the baseline, e.g. 0.10")
    parser.add_argument("--baseline", default="out/baseline/cplex_baseline_per_instance.csv")
    parser.add_argument("--tol", type=float, default=0.002, help="absolute tolerance in seconds")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    base = load_baseline(args.baseline)
    total_bad = 0
    for path in args.files:
        rows, unknown, has_eval_id, counts, examples = check_file(path, args.pct, base, args.tol)
        bad = sum(counts.values())
        total_bad += bad
        print(f"{path}: {rows} calls, EvalId column: {'yes' if has_eval_id else 'no'}")
        if unknown:
            print(f"  skipped {unknown} rows whose instance has no baseline")
        for rule in ("R1", "R2", "R3", "R4"):
            if rule == "R4" and not has_eval_id:
                print("  R4: not checked (no EvalId column)")
                continue
            share = 100.0 * counts[rule] / rows if rows else 0.0
            print(f"  {rule}: {counts[rule]} rows ({share:.2f} %)")
            for example in examples[rule]:
                print(f"      {example}")
    print("RESULT:", "OK" if total_bad == 0 else f"FAIL ({total_bad} rule breaks)")
    return 0 if total_bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
