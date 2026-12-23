#!/usr/bin/env python3
"""Full statistical analysis of one experiment root (all groups, all runs).

Reads only raw experiment output:
  <base>/grupoN/evolutionM/job.M.EstadisticaProm&Mej.csv   -> BestERP, AvgERP, hits, sizes per generation
  <base>/grupoN/evolutionM/job.M.CplexUsage.detailed.csv   -> one row per CPLEX call (ticks and wall seconds)
  <base>/grupoN/evolutionM/job.M.CplexUsage.summary.csv    -> one row per evaluation (individual x instance)
  <base>/grupoN/evolutionM/job.M.MISPResults.out           -> per-instance result and wall time of each evaluation
  <base>/grupoN/evolutionM/job.M.BestIndividual.in         -> final best tree
  <baseline>/cplex_baseline_results.csv                    -> pure CPLEX reference (wall seconds and ticks)

Writes CSV tables, PNG figures and a Markdown report under --out.

Usage (from the repository root):
  python scripts/analisis/analisis_experimento.py --base out/results_v3_30gen \
      --baseline out/baseline_v2 --out reportes/analisis_v3_30gen
"""
import argparse
import csv
import itertools
import math
import os
import re
from collections import OrderedDict, defaultdict

import numpy as np
from scipy import stats

try:
    from statsmodels.stats.diagnostic import lilliefors
except ImportError:  # the normality test is skipped, everything else still runs
    lilliefors = None

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GROUPS = OrderedDict([(0, ("B0", 0)), (1, ("B10", 10)), (2, ("B25", 25)),
                      (3, ("B50", 50)), (4, ("B75", 75)), (5, ("B100", 100))])
INSTANCES = ["3C_20_50-02.txt", "3C_20_50-03.txt", "3C_20_66-01.txt", "3C_20_66-02.txt",
             "3C_20_66-03.txt", "3C_20_80-01.txt", "3C_20_80-02.txt", "3C_20_80-03.txt"]
NUM = r"-?\d+(?:\.\d+)?(?:E-?\d+)?"
MISP = re.compile(r"(\d+) (ec\.gp\.GPIndividual@\d+\{-?\d+\}) (%s) (%s) (%s) (%s) (\d+) (\d+) (%s) (%s) (%s) (\d+)"
                  % (NUM, NUM, NUM, NUM, NUM, NUM, NUM))


def pf(text):
    return float(text.replace(",", "."))


def es(value, dec=6):
    """Number with decimal comma, as the thesis writes it."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "n/d"
    return f"{value:.{dec}f}".replace(".", ",")


def read_prom(path):
    rows = []
    with open(path, encoding="latin-1") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for row in reader:
            rows.append({k: pf(v) for k, v in row.items() if k and v not in (None, "")})
    return rows


def read_run(base, group, run):
    folder = os.path.join(base, f"grupo{group}", f"evolution{run}")
    prefix = os.path.join(folder, f"job.{run}.")
    prom = read_prom(prefix + "EstadisticaProm&Mej.csv")
    data = {"group": group, "run": run, "folder": folder, "prefix": prefix, "prom": prom}
    last = prom[-1]
    data["gens"] = int(last["Gen"])
    for key in ("BestERP", "AvgERP", "BestHits", "AvgHits", "BestSize", "AvgSize"):
        data[key] = last[key]
    series = [r["BestERP"] for r in prom]
    best = min(series)
    data["first_gen_min"] = next(int(r["Gen"]) for r in prom if r["BestERP"] <= best + 1e-12)
    data["first_gen_zero"] = next((int(r["Gen"]) for r in prom if r["BestERP"] == 0.0), None)
    # CPLEX usage, one row per call
    calls, ticks, wall = 0, 0.0, 0.0
    per_call = []
    first_ts = last_ts = None
    detailed = prefix + "CplexUsage.detailed.csv"
    if os.path.exists(detailed):
        with open(detailed, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                calls += 1
                used = float(row["TimeUsed"])
                ticks += used
                wall += float(row.get("WallSeconds") or 0.0)
                per_call.append(used)
                if first_ts is None:
                    first_ts = row["Timestamp"]
                last_ts = row["Timestamp"]
    data.update(calls=calls, ticks=ticks, cplex_wall=wall, per_call=np.array(per_call),
                first_ts=first_ts, last_ts=last_ts)
    # per-evaluation budget use
    evals = []
    summary = prefix + "CplexUsage.summary.csv"
    if os.path.exists(summary):
        with open(summary, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                evals.append((int(row["Generation"]), row["Individual"], row["Instance"],
                              int(row["TotalCalls"]), float(row["TotalTimeUsed"]),
                              float(row["BudgetCalculated"]), int(row["EvalId"])))
    data["evals"] = evals
    tree_file = prefix + "BestIndividual.in"
    tree = ""
    if os.path.exists(tree_file):
        with open(tree_file, encoding="latin-1") as fh:
            lines = fh.read().splitlines()
        for i, line in enumerate(lines):
            if line.startswith("Tree 0:"):
                tree = " ".join(lines[i + 1:]).strip()
    data["tree"] = tree
    return data


def describe(values):
    arr = np.array(values, dtype=float)
    q1, med, q3 = np.percentile(arr, [25, 50, 75])
    sd = arr.std(ddof=1) if len(arr) > 1 else 0.0
    mean = arr.mean()
    return {"n": len(arr), "mean": mean, "sd": sd, "median": med, "q1": q1, "q3": q3,
            "min": arr.min(), "max": arr.max(), "iqr": q3 - q1,
            "cv": (sd / mean) if mean > 0 else float("nan")}


def mwu_exact_permutation(x, y):
    """Two-sided exact permutation p-value of the Mann-Whitney U statistic, valid with ties."""
    pooled = np.concatenate([x, y])
    ranks = stats.rankdata(pooled)
    n1, n2 = len(x), len(y)
    centre = n1 * n2 / 2.0
    u_obs = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    hits = total = 0
    for combo in itertools.combinations(range(n1 + n2), n1):
        u = ranks[list(combo)].sum() - n1 * (n1 + 1) / 2.0
        total += 1
        if abs(u - centre) >= abs(u_obs - centre) - 1e-12:
            hits += 1
    return u_obs, hits / total


def compare(x, y):
    x, y = np.array(x, float), np.array(y, float)
    u1, p_exact = mwu_exact_permutation(x, y)
    u_big = max(u1, len(x) * len(y) - u1)
    if np.ptp(np.concatenate([x, y])) == 0:
        p_asym = 1.0
    else:
        p_asym = stats.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic", use_continuity=True).pvalue
    # A12: probability that a value of x is larger than a value of y (ties count one half)
    a12 = u1 / (len(x) * len(y))
    return {"U": u_big, "U_x": u1, "p_asym": p_asym, "p_exact": p_exact, "A12": a12,
            "rank_biserial": 2 * a12 - 1}


def holm(pvalues):
    order = np.argsort(pvalues)
    adjusted = [0.0] * len(pvalues)
    running = 0.0
    for position, index in enumerate(order):
        value = min(1.0, (len(pvalues) - position) * pvalues[index])
        running = max(running, value)
        adjusted[index] = running
    return adjusted


def first_crossing(series, threshold):
    for gen, value in enumerate(series, start=1):
        if value <= threshold:
            return gen
    return None


def tree_stats(tree):
    tokens = re.findall(r"[A-Za-z_]+", tree)
    depth = best = 0
    for ch in tree:
        if ch == "(":
            depth += 1
            best = max(best, depth)
        elif ch == ")":
            depth -= 1
    return {"nodes": len(tokens), "cplex_nodes": tokens.count("CplexTerminal"), "depth": best + 1 if tokens else 0}


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(header)
        for row in rows:
            writer.writerow([es(c) if isinstance(c, float) else c for c in row])


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(out)


INCOMPLETE = 0.5  # relative error from which a solution is taken as incomplete (each unvisited client adds about 0.5)


def load_misp(run, baseline):
    """MISPResults.out as {generation: {individual: {instance: [(wall ms, cost, relative error), ...]}}}."""
    if "misp" in run:
        return run["misp"]
    opt_to_inst = {round(v["optimal"]): k for k, v in baseline.items()}
    with open(run["prefix"] + "MISPResults.out", encoding="latin-1") as fh:
        text = fh.read()
    records = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for m in MISP.finditer(text):
        inst = opt_to_inst.get(round(float(m.group(5))))
        if inst is not None:
            records[int(m.group(1))][m.group(2)][inst].append((float(m.group(3)), float(m.group(4)), float(m.group(6))))
    run["misp"] = records
    return records


def best_individual_times(run, baseline):
    """Per-instance CPLEX ticks, CPLEX wall and tree wall time of the run's best individual
    in the generation where the minimum BestERP was first reached."""
    gen0 = run["first_gen_min"] - 1
    target = min(r["BestERP"] for r in run["prom"])
    records = load_misp(run, baseline)[gen0]
    candidates = []
    for indiv, per_inst in records.items():
        if len(per_inst) != len(INSTANCES):
            continue
        erp = np.mean([per_inst[i][-1][2] for i in INSTANCES])
        if abs(erp - target) <= 5e-7:
            candidates.append(indiv)
    if not candidates:
        return None
    indiv = candidates[0]
    usage = defaultdict(list)
    for gen, name, inst, calls, used, budget, eval_id in run["evals"]:
        if gen == gen0 and name == indiv:
            usage[inst].append((eval_id, calls, used, budget))
    wall_cplex = defaultdict(lambda: defaultdict(float))
    detailed = run["prefix"] + "CplexUsage.detailed.csv"
    if os.path.exists(detailed):
        with open(detailed, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if int(row["Generation"]) == gen0 and row["Individual"] == indiv:
                    wall_cplex[row["Instance"]][int(row["EvalId"])] += float(row.get("WallSeconds") or 0.0)
    out = {"individual": indiv, "gen": gen0 + 1, "candidates": len(candidates), "rows": []}
    for inst in INSTANCES:
        rec = records[indiv][inst][-1]
        use = sorted(usage.get(inst, []))
        eval_id, calls, used, budget = use[-1] if use else (None, 0, 0.0, 0.0)
        out["rows"].append({"instance": inst, "tree_wall_s": rec[0] / 1000.0, "cost": rec[1], "relerr": rec[2],
                            "calls": calls, "ticks": used, "budget": budget, "duplicates": len(use),
                            "cplex_wall_s": wall_cplex[inst].get(eval_id, 0.0) if eval_id is not None else 0.0})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="out/results_v3_30gen")
    ap.add_argument("--baseline", default="out/baseline_v2")
    ap.add_argument("--out", default="reportes/analisis_v3_30gen")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    baseline = {}
    with open(os.path.join(args.baseline, "cplex_baseline_results.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            baseline[row["Instance"]] = {"optimal": float(row["Optimal"]), "seconds": float(row["TimeSeconds"]),
                                         "ticks": float(row["DetTicks"])}

    runs = defaultdict(list)
    for group in GROUPS:
        run = 0
        while os.path.isdir(os.path.join(args.base, f"grupo{group}", f"evolution{run}")):
            runs[group].append(read_run(args.base, group, run))
            run += 1
    names = {g: GROUPS[g][0] for g in GROUPS}
    report = []
    add = report.append
    add(f"# Análisis del experimento `{args.base}`\n")
    gens = sorted({r["gens"] for g in runs for r in runs[g]})
    add(f"Corridas leídas: " + ", ".join(f"{names[g]} = {len(runs[g])}" for g in GROUPS) +
        f". Generaciones por corrida: {gens}. Tiempo base: `{args.baseline}` "
        f"(total {es(sum(b['seconds'] for b in baseline.values()), 3)} s de pared, "
        f"{es(sum(b['ticks'] for b in baseline.values()), 3)} ticks).\n")

    # ---------------------------------------------------------------- per-run table
    header = ["Condicion", "Ejecucion", "BestERP", "AvgERP", "BestHits", "AvgHits", "BestSize", "GenPrimerMinimo",
              "GenPrimerCero", "LlamadasCPLEX", "TicksCPLEX", "SegundosParedCPLEX", "TicksPorLlamada",
              "NodosArbol", "NodosCplexTerminal", "ProfundidadArbol", "InicioRegistroCPLEX", "FinRegistroCPLEX"]
    rows = []
    for g in GROUPS:
        for r in runs[g]:
            ts = tree_stats(r["tree"])
            r["tree_stats"] = ts
            rows.append([names[g], r["run"] + 1, r["BestERP"], r["AvgERP"], int(r["BestHits"]), r["AvgHits"],
                         int(r["BestSize"]), r["first_gen_min"], r["first_gen_zero"] or "", r["calls"], r["ticks"],
                         r["cplex_wall"], (r["ticks"] / r["calls"]) if r["calls"] else 0.0, ts["nodes"],
                         ts["cplex_nodes"], ts["depth"], r["first_ts"] or "", r["last_ts"] or ""])
    write_csv(os.path.join(args.out, "01_por_ejecucion.csv"), header, rows)
    add("## 1. Valores por ejecución (generación final)\n")
    add(md_table(["Condición", "Ejec.", "BestERP", "AvgERP", "BestHits", "AvgHits", "Gen 1.er mínimo", "Llamadas",
                  "Ticks CPLEX", "s pared CPLEX", "Nodos", "CplexTerminal"],
                 [[row[0], row[1], es(row[2], 7), es(row[3]), row[4], es(row[5], 4), row[7], row[9], es(row[10], 1),
                   es(row[11], 1), row[13], row[14]] for row in rows]) + "\n")

    # ---------------------------------------------------------------- descriptives
    def block(metric, dec, title, fname):
        out_rows, md_rows = [], []
        for g in GROUPS:
            d = describe([r[metric] for r in runs[g]])
            out_rows.append([names[g], d["n"], d["mean"], d["sd"], d["median"], d["q1"], d["q3"], d["min"], d["max"],
                             d["iqr"], d["cv"]])
            md_rows.append([names[g], f"{es(d['mean'], dec)} ± {es(d['sd'], dec)}", es(d["median"], dec),
                            f"{es(d['q1'], dec)}-{es(d['q3'], dec)}", f"{es(d['min'], dec)}-{es(d['max'], dec)}",
                            es(d["iqr"], dec), es(d["cv"], 4)])
        write_csv(os.path.join(args.out, fname), ["Condicion", "n", "Media", "DE", "Mediana", "Q1", "Q3", "Min", "Max",
                                                  "IQR", "CV"], out_rows)
        add(f"### {title}\n")
        add(md_table(["Condición", "Media ± DE", "Mediana", "Q1-Q3", "Mín-Máx", "IQR", "CV"], md_rows) + "\n")

    add("## 2. Estadísticos descriptivos (Tablas 4.1, 4.2, 4.4, 4.5 y 4.7)\n")
    add("DE muestral (n − 1). Cuartiles por interpolación lineal, igual que en la tesis.\n")
    block("BestERP", 6, "BestERP final", "02_bestERP_descriptivo.csv")
    block("AvgERP", 6, "AvgERP final", "03_avgERP_descriptivo.csv")
    block("BestHits", 4, "BestHits final", "04_bestHits_descriptivo.csv")
    block("AvgHits", 6, "AvgHits final", "05_avgHits_descriptivo.csv")
    zero_rows = [[names[g], sum(1 for r in runs[g] if r["BestERP"] == 0.0), len(runs[g]),
                  sum(1 for r in runs[g] if r["BestHits"] == 8)] for g in GROUPS]
    add("### Corridas que igualan la referencia en las 8 instancias\n")
    add(md_table(["Condición", "Corridas con BestERP = 0", "Corridas", "Corridas con 8 hits"], zero_rows) + "\n")

    # ---------------------------------------------------------------- inference
    add("## 3. Contrastes estadísticos\n")
    add("### 3.1 Normalidad (KS-Lilliefors, statsmodels, p por tabla)\n")
    norm_rows = []
    for g in GROUPS:
        vals = np.array([r["BestERP"] for r in runs[g]])
        if lilliefors is None or vals.std() == 0:
            norm_rows.append([names[g], "n/d", "n/d", "sin variación o sin statsmodels"])
            continue
        d_stat, p_val = lilliefors(vals, dist="norm", pvalmethod="table")
        norm_rows.append([names[g], es(d_stat, 3), es(p_val, 4),
                          "Se rechaza normalidad" if p_val < 0.05 else "No se rechaza normalidad"])
    add(md_table(["Condición", "D", "p", "Conclusión (α = 0,05)"], norm_rows) + "\n")
    write_csv(os.path.join(args.out, "06_normalidad.csv"), ["Condicion", "D", "p", "Conclusion"], norm_rows)

    add("### 3.1b Shapiro-Wilk y contraste paramétrico de B0 frente a B10\n")
    sw_rows = []
    for g in GROUPS:
        vals = np.array([r["BestERP"] for r in runs[g]])
        if vals.std() == 0:
            sw_rows.append([names[g], "n/d", "n/d"])
        else:
            sw = stats.shapiro(vals)
            sw_rows.append([names[g], es(sw.statistic, 3), es(sw.pvalue, 4)])
    add(md_table(["Condición", "W", "p"], sw_rows) + "\n")
    b0 = np.array([r["BestERP"] for r in runs[0]])
    b10 = np.array([r["BestERP"] for r in runs[1]])
    welch = stats.ttest_ind(b0, b10, equal_var=False)
    student = stats.ttest_ind(b0, b10, equal_var=True)
    levene = stats.levene(b0, b10, center="median")
    par_rows = [["t de Welch (varianzas distintas)", f"t = {es(welch.statistic, 3)}; gl = {es(welch.df, 2)}",
                 es(welch.pvalue, 4)],
                ["t de Student (varianzas iguales)", f"t = {es(student.statistic, 3)}; gl = {es(student.df, 0)}",
                 es(student.pvalue, 4)],
                ["Levene (igualdad de varianzas, mediana)", f"W = {es(levene.statistic, 3)}", es(levene.pvalue, 4)]]
    add(md_table(["Contraste B0 vs B10", "Estadístico", "p"], par_rows) + "\n")
    write_csv(os.path.join(args.out, "06b_shapiro_y_t.csv"), ["Contraste", "Estadistico", "p"], sw_rows + par_rows)

    add("### 3.2 Mann-Whitney U bilateral, todos los pares (BestERP final)\n")
    add("`p asint.` es la aproximación normal con corrección de continuidad y de empates (la que reporta la tesis). "
        "`p exacto` es el valor exacto por permutación, válido con empates. Con n = 5 por condición el menor "
        "p exacto bilateral posible es 2/252 = 0,0079. A12 es la probabilidad de que una corrida de la primera "
        "condición tenga mayor error que una de la segunda.\n")
    pairs, results = [], []
    for a, b in itertools.combinations(GROUPS, 2):
        res = compare([r["BestERP"] for r in runs[a]], [r["BestERP"] for r in runs[b]])
        pairs.append((a, b))
        results.append(res)
    adj = holm([r["p_exact"] for r in results])
    pair_rows = []
    for (a, b), res, p_adj in zip(pairs, results, adj):
        pair_rows.append([f"{names[a]} vs {names[b]}", es(res["U"], 1), es(res["p_asym"], 4), es(res["p_exact"], 4),
                          es(p_adj, 4), es(res["A12"], 2),
                          "Sí" if res["p_exact"] < 0.05 else "No"])
    add(md_table(["Par", "U", "p asint.", "p exacto", "p exacto (Holm, 15 pares)", "A12", "Significativo sin corregir"],
                 pair_rows) + "\n")
    write_csv(os.path.join(args.out, "07_mann_whitney_pares.csv"),
              ["Par", "U", "p_asintotico", "p_exacto", "p_exacto_Holm", "A12", "Significativo_sin_corregir"], pair_rows)

    add("### 3.3 Contrastes globales y de tendencia\n")
    all_groups = [[r["BestERP"] for r in runs[g]] for g in GROUPS]
    kw_all = stats.kruskal(*all_groups)
    kw_hyb = stats.kruskal(*all_groups[1:])
    budgets = [GROUPS[g][1] for g in GROUPS for _ in runs[g]]
    flat = [v for grp in all_groups for v in grp]
    sp_all = stats.spearmanr(budgets, flat)
    hyb_b = [GROUPS[g][1] for g in list(GROUPS)[1:] for _ in runs[g]]
    hyb_v = [v for grp in all_groups[1:] for v in grp]
    sp_hyb = stats.spearmanr(hyb_b, hyb_v)
    hyb_t = [r["ticks"] for g in list(GROUPS)[1:] for r in runs[g]]
    sp_cost = stats.spearmanr(hyb_t, hyb_v)
    glob_rows = [["Kruskal-Wallis, 6 condiciones", f"H = {es(kw_all.statistic, 3)}", es(kw_all.pvalue, 6)],
                 ["Kruskal-Wallis, 5 condiciones híbridas", f"H = {es(kw_hyb.statistic, 3)}", es(kw_hyb.pvalue, 6)],
                 ["Spearman presupuesto vs BestERP, 30 corridas", f"ρ = {es(sp_all.correlation, 3)}", es(sp_all.pvalue, 6)],
                 ["Spearman presupuesto vs BestERP, 25 corridas híbridas", f"ρ = {es(sp_hyb.correlation, 3)}",
                  es(sp_hyb.pvalue, 6)],
                 ["Spearman ticks de CPLEX vs BestERP, 25 corridas híbridas", f"ρ = {es(sp_cost.correlation, 3)}",
                  es(sp_cost.pvalue, 6)]]
    add(md_table(["Contraste", "Estadístico", "p"], glob_rows) + "\n")
    write_csv(os.path.join(args.out, "08_contrastes_globales.csv"), ["Contraste", "Estadistico", "p"], glob_rows)

    # ---------------------------------------------------------------- best individual per condition
    add("## 4. Mejor individuo por condición (Tabla 4.6)\n")
    add("Regla: menor BestERP; si hay empate, la corrida que lo alcanza en la generación más temprana y, "
        "si persiste, la de menor número de ejecución.\n")
    best_rows, best_runs = [], {}
    for g in GROUPS:
        ordered = sorted(runs[g], key=lambda r: (r["BestERP"], r["first_gen_min"], r["run"]))
        b = ordered[0]
        best_runs[g] = b
        ties = [str(r["run"] + 1) for r in runs[g] if r["BestERP"] == b["BestERP"]]
        best_rows.append([names[g], b["run"] + 1, b["first_gen_min"], es(b["BestERP"], 7), int(b["BestHits"]),
                          b["calls"], es(b["ticks"], 3), es(b["cplex_wall"], 1), ", ".join(ties)])
    add(md_table(["Condición", "Ejec.", "Gen", "BestERP mín", "BestHits", "Llamadas", "Ticks CPLEX (corrida)",
                  "s pared CPLEX (corrida)", "Ejecuciones empatadas en el mínimo"], best_rows) + "\n")
    write_csv(os.path.join(args.out, "09_mejor_individuo.csv"),
              ["Condicion", "Ejecucion", "Gen", "BestERPmin", "BestHits", "Llamadas", "TicksCPLEX", "SegParedCPLEX",
               "Empates"], best_rows)

    # ---------------------------------------------------------------- cost
    add("## 5. Costo computacional de CPLEX (Tabla 4.8 y Sección 4.5)\n")
    add("El reloj del presupuesto es el tiempo determinista de CPLEX (ticks). Los segundos de pared son la suma "
        "de la columna `WallSeconds` de cada llamada, medidos con seis evaluaciones concurrentes.\n")
    cost_rows, cost_md = [], []
    for g in GROUPS:
        c = describe([r["calls"] for r in runs[g]])
        t = describe([r["ticks"] for r in runs[g]])
        w = describe([r["cplex_wall"] for r in runs[g]])
        per = describe([(r["ticks"] / r["calls"]) if r["calls"] else 0.0 for r in runs[g]])
        per_w = describe([(r["cplex_wall"] / r["calls"]) if r["calls"] else 0.0 for r in runs[g]])
        cost_rows.append([names[g], c["mean"], c["sd"], t["mean"], t["sd"], w["mean"], w["sd"], per["mean"], per["sd"],
                          per_w["mean"], per_w["sd"]])
        cost_md.append([names[g], f"{es(c['mean'], 1)} ± {es(c['sd'], 1)}", f"{es(t['mean'], 0)} ± {es(t['sd'], 0)}",
                        f"{es(w['mean'], 0)} ± {es(w['sd'], 0)}", f"{es(per['mean'], 1)} ± {es(per['sd'], 1)}",
                        f"{es(per_w['mean'], 3)} ± {es(per_w['sd'], 3)}"])
    add(md_table(["Condición", "Llamadas", "Ticks totales", "s pared en CPLEX", "Ticks por llamada",
                  "s pared por llamada"], cost_md) + "\n")
    write_csv(os.path.join(args.out, "10_costo_cplex.csv"),
              ["Condicion", "Llamadas_media", "Llamadas_DE", "Ticks_media", "Ticks_DE", "SegPared_media", "SegPared_DE",
               "TicksPorLlamada_media", "TicksPorLlamada_DE", "SegPorLlamada_media", "SegPorLlamada_DE"], cost_rows)

    add("### Uso del presupuesto por evaluación (individuo × instancia)\n")
    use_rows = []
    for g in list(GROUPS)[1:]:
        total = with_calls = over = 0
        util, zero_time_calls, all_calls = [], 0, 0
        for r in runs[g]:
            for _, _, _, calls, used, budget, _ in r["evals"]:
                total += 1
                if calls > 0:
                    with_calls += 1
                    util.append(used / budget if budget > 0 else 0.0)
                    if used > budget * (1 + 1e-9):
                        over += 1
            zero_time_calls += int((r["per_call"] == 0).sum())
            all_calls += len(r["per_call"])
        util = np.array(util) if util else np.array([0.0])
        use_rows.append([names[g], total, es(100 * with_calls / total, 1), es(100 * util.mean(), 1),
                         es(100 * np.median(util), 1), es(100 * (util >= 0.99).mean(), 1), es(100 * over / total, 2),
                         es(100 * util.max(), 1), es(100 * zero_time_calls / all_calls, 1)])
    add(md_table(["Condición", "Evaluaciones", "% que llaman a CPLEX", "Uso medio del presupuesto (%)",
                  "Uso mediano (%)", "% que usa ≥ 99 %", "% que sobrepasa el presupuesto", "Uso máximo (%)",
                  "% de llamadas con 0 ticks"], use_rows) + "\n")
    add("Los porcentajes de uso se calculan sobre las evaluaciones que hicieron al menos una llamada.\n")
    write_csv(os.path.join(args.out, "11_uso_presupuesto.csv"),
              ["Condicion", "Evaluaciones", "PctConLlamadas", "UsoMedioPct", "UsoMedianoPct", "PctUso99",
               "PctSobrepasa", "UsoMaximoPct", "PctLlamadasCeroTicks"], use_rows)

    # ---------------------------------------------------------------- convergence
    add("## 6. Convergencia (Figuras 4.5, 4.6, 4.10 y 4.11)\n")
    n_gen = min(gens)
    mean_best, mean_avg = {}, {}
    for g in GROUPS:
        mean_best[g] = np.mean([[row["BestERP"] for row in r["prom"][:n_gen]] for r in runs[g]], axis=0)
        mean_avg[g] = np.mean([[row["AvgERP"] for row in r["prom"][:n_gen]] for r in runs[g]], axis=0)
    conv_header = ["Gen"] + [f"BestERP_{names[g]}" for g in GROUPS] + [f"AvgERP_{names[g]}" for g in GROUPS]
    conv_rows = [[i + 1] + [float(mean_best[g][i]) for g in GROUPS] + [float(mean_avg[g][i]) for g in GROUPS]
                 for i in range(n_gen)]
    write_csv(os.path.join(args.out, "12_convergencia_promedio.csv"), conv_header, conv_rows)
    thr_rows = []
    for g in GROUPS:
        increases = int(np.sum(np.diff(mean_avg[g]) > 0))
        thr_rows.append([names[g], es(float(mean_best[g][0]), 6), es(float(mean_best[g][-1]), 6),
                         first_crossing(mean_best[g], 0.10) or "no", first_crossing(mean_best[g], 0.05) or "no",
                         first_crossing(mean_best[g], 0.01) or "no", first_crossing(mean_best[g], 0.005) or "no",
                         first_crossing(mean_best[g], 0.001) or "no",
                         es(float(mean_avg[g][-1]), 6), increases])
    add(md_table(["Condición", "BestERP medio Gen 1", f"BestERP medio Gen {n_gen}", "Cruza 0,10", "Cruza 0,05",
                  "Cruza 0,01", "Cruza 0,005", "Cruza 0,001", f"AvgERP medio Gen {n_gen}",
                  "Alzas locales de AvgERP"], thr_rows) + "\n")
    add("Generación (1 a N) en que el promedio de las cinco corridas queda en el umbral o bajo él.\n")
    write_csv(os.path.join(args.out, "13_umbrales.csv"),
              ["Condicion", "BestERP_Gen1", "BestERP_GenFinal", "Cruza_0.10", "Cruza_0.05", "Cruza_0.01",
               "Cruza_0.005", "Cruza_0.001", "AvgERP_GenFinal", "AlzasAvgERP"], thr_rows)
    last_rows = []
    for g in GROUPS:
        last = [r["first_gen_min"] for r in runs[g]]
        last_rows.append([names[g], ", ".join(str(v) for v in last), es(float(np.mean(last)), 1), max(last)])
    add("### Generación de la última mejora del mejor individuo, por corrida\n")
    add(md_table(["Condición", "Generación por ejecución (1 a 5)", "Media", "Máxima"], last_rows) + "\n")

    add("### Soluciones incompletas y AvgERP sin penalización\n")
    add(f"Desde la corrección del error relativo, cada cliente sin visitar suma el costo máximo de la instancia, "
        f"lo que eleva el AvgERP a valores mayores que 1. Se toma como incompleta toda evaluación con error "
        f"relativo de {es(INCOMPLETE, 1)} o más (criterio aproximado: un cliente sin visitar agrega cerca de 0,5).\n")
    inc_rows = []
    for g in GROUPS:
        first, final, clean = [], [], []
        for r in runs[g]:
            misp = load_misp(r, baseline)
            for gen0, store in ((0, first), (r["gens"] - 1, final)):
                errs = [rec[2] for per in misp[gen0].values() for recs in per.values() for rec in recs]
                store.append(100 * np.mean([e >= INCOMPLETE for e in errs]) if errs else float("nan"))
            means = []
            for per in misp[r["gens"] - 1].values():
                if len(per) == len(INSTANCES):
                    vals = [per[i][-1][2] for i in INSTANCES]
                    if max(vals) < INCOMPLETE:
                        means.append(np.mean(vals))
            clean.append(np.mean(means) if means else float("nan"))
        d1, d2, d3 = describe(first), describe(final), describe([c for c in clean if not math.isnan(c)])
        inc_rows.append([names[g], f"{es(d1['mean'], 1)} ± {es(d1['sd'], 1)}", f"{es(d2['mean'], 1)} ± {es(d2['sd'], 1)}",
                         f"{es(d3['mean'], 6)} ± {es(d3['sd'], 6)}"])
    add(md_table(["Condición", "% de evaluaciones incompletas, Gen 1", f"% de evaluaciones incompletas, Gen {n_gen}",
                  f"AvgERP de individuos completos, Gen {n_gen}"], inc_rows) + "\n")
    write_csv(os.path.join(args.out, "13b_soluciones_incompletas.csv"),
              ["Condicion", "PctIncompletasGen1", "PctIncompletasGenFinal", "AvgERPCompletosGenFinal"], inc_rows)

    add("### Duración de cada corrida (primer y último registro de CPLEX)\n")
    from datetime import datetime
    dur_rows = []
    for g in list(GROUPS)[1:]:
        hours = []
        for r in runs[g]:
            a = datetime.strptime(r["first_ts"], "%Y-%m-%d %H:%M:%S")
            b = datetime.strptime(r["last_ts"], "%Y-%m-%d %H:%M:%S")
            hours.append((b - a).total_seconds() / 3600.0)
        d = describe(hours)
        dur_rows.append([names[g], ", ".join(es(h, 2) for h in hours), es(sum(hours), 1), es(d["mean"], 2), es(d["sd"], 2)])
    add(md_table(["Condición", "Horas por ejecución (1 a 5)", "Total (h)", "Media (h)", "DE (h)"], dur_rows) + "\n")
    write_csv(os.path.join(args.out, "13c_duracion_corridas.csv"),
              ["Condicion", "HorasPorEjecucion", "TotalHoras", "MediaHoras", "DEHoras"], dur_rows)

    # ---------------------------------------------------------------- best individual, per instance
    add("## 7. Tiempo del mejor individuo por instancia (Tablas 4.9 y 4.10)\n")
    add("Evaluación registrada durante la evolución, en la generación en que apareció el mejor individuo. "
        "`Ticks` es el tiempo determinista de CPLEX; `s pared árbol` es el tiempo de pared de toda la evaluación "
        "del árbol en esa instancia (`MISPResults.out`), medido con seis evaluaciones concurrentes.\n")
    per_inst = {}
    for g in list(GROUPS):
        info = best_individual_times(best_runs[g], baseline)
        per_inst[g] = info
    hyb = [g for g in GROUPS if per_inst[g] is not None]
    t_rows, w_rows, c_rows, e_rows = [], [], [], []
    for i, inst in enumerate(INSTANCES):
        base = baseline[inst]
        t_rows.append([inst.replace(".txt", ""), es(base["ticks"], 3)] +
                      [es(per_inst[g]["rows"][i]["ticks"], 3) for g in hyb if g != 0])
        w_rows.append([inst.replace(".txt", ""), es(base["seconds"], 3)] +
                      [es(per_inst[g]["rows"][i]["tree_wall_s"], 3) for g in hyb])
        c_rows.append([inst.replace(".txt", "")] + [per_inst[g]["rows"][i]["calls"] for g in hyb if g != 0])
        e_rows.append([inst.replace(".txt", "")] + [es(100 * per_inst[g]["rows"][i]["relerr"], 4) for g in hyb])
    tot_ticks = sum(b["ticks"] for b in baseline.values())
    tot_secs = sum(b["seconds"] for b in baseline.values())
    sum_t = {g: sum(r["ticks"] for r in per_inst[g]["rows"]) for g in hyb}
    sum_w = {g: sum(r["tree_wall_s"] for r in per_inst[g]["rows"]) for g in hyb}
    t_rows.append(["Total", es(tot_ticks, 3)] + [es(sum_t[g], 3) for g in hyb if g != 0])
    t_rows.append(["Ganancia (%)", ""] + [es(100 * (1 - sum_t[g] / tot_ticks), 1) for g in hyb if g != 0])
    w_rows.append(["Total", es(tot_secs, 3)] + [es(sum_w[g], 3) for g in hyb])
    w_rows.append(["Ganancia (%)", ""] + [es(100 * (1 - sum_w[g] / tot_secs), 1) for g in hyb])
    add("### Ticks de CPLEX del mejor individuo frente al tiempo base en ticks\n")
    add(md_table(["Instancia", "Tiempo base (ticks)"] + [names[g] for g in hyb if g != 0], t_rows) + "\n")
    add("### Tiempo de pared de la evaluación del árbol frente al tiempo base en segundos\n")
    add(md_table(["Instancia", "Tiempo base (s)"] + [names[g] for g in hyb], w_rows) + "\n")
    add("### Llamadas a CPLEX del mejor individuo por instancia\n")
    add(md_table(["Instancia"] + [names[g] for g in hyb if g != 0], c_rows) + "\n")
    add("### Error relativo del mejor individuo por instancia (%)\n")
    add(md_table(["Instancia"] + [names[g] for g in hyb], e_rows) + "\n")
    id_rows = [[names[g], best_runs[g]["run"] + 1, per_inst[g]["gen"], per_inst[g]["individual"],
                per_inst[g]["candidates"], max(r["duplicates"] for r in per_inst[g]["rows"])] for g in hyb]
    add("### Identificación de la evaluación usada\n")
    add(md_table(["Condición", "Ejec.", "Gen", "Individuo", "Individuos con ese BestERP en la generación",
                  "Registros de uso por instancia (máx.)"], id_rows) + "\n")
    add("### Mejor individuo de cada una de las 30 corridas: totales sobre las 8 instancias\n")
    add("Misma medición, aplicada al mejor individuo de cada corrida en la generación de su última mejora.\n")
    each_rows, gain_by_group = [], defaultdict(list)
    for g in GROUPS:
        for r in runs[g]:
            info = best_individual_times(r, baseline)
            if info is None:
                each_rows.append([names[g], r["run"] + 1, "n/d", "n/d", "n/d", "n/d", "n/d", "n/d", "n/d"])
                continue
            ticks = sum(x["ticks"] for x in info["rows"])
            wall = sum(x["tree_wall_s"] for x in info["rows"])
            cwall = sum(x["cplex_wall_s"] for x in info["rows"])
            calls = sum(x["calls"] for x in info["rows"])
            gain_by_group[g].append((100 * (1 - ticks / tot_ticks), 100 * (1 - wall / tot_secs)))
            each_rows.append([names[g], r["run"] + 1, info["gen"], es(r["BestERP"], 7), calls, es(ticks, 1),
                              es(100 * (1 - ticks / tot_ticks), 1), es(wall, 3), es(100 * (1 - wall / tot_secs), 1),
                              es(cwall, 3)])
    add(md_table(["Condición", "Ejec.", "Gen", "BestERP", "Llamadas", "Ticks CPLEX", "Ganancia en ticks (%)",
                  "s pared árbol", "Ganancia en pared (%)", "s pared dentro de CPLEX"], each_rows) + "\n")
    gain_rows = []
    for g in GROUPS:
        if gain_by_group[g]:
            gt = describe([x[0] for x in gain_by_group[g]])
            gw = describe([x[1] for x in gain_by_group[g]])
            gain_rows.append([names[g], f"{es(gt['mean'], 1)} ± {es(gt['sd'], 1)}", f"{es(gt['min'], 1)}-{es(gt['max'], 1)}",
                              f"{es(gw['mean'], 1)} ± {es(gw['sd'], 1)}", f"{es(gw['min'], 1)}-{es(gw['max'], 1)}"])
    add("### Ganancia frente a la resolución exacta, resumen por condición (5 corridas)\n")
    add(md_table(["Condición", "Ganancia en ticks (%) media ± DE", "Mín-Máx", "Ganancia en pared (%) media ± DE",
                  "Mín-Máx"], gain_rows) + "\n")
    write_csv(os.path.join(args.out, "14b_mejor_individuo_por_corrida.csv"),
              ["Condicion", "Ejecucion", "Gen", "BestERP", "Llamadas", "Ticks", "GananciaTicksPct", "SegParedArbol",
               "GananciaParedPct", "SegParedCPLEX"], each_rows)
    write_csv(os.path.join(args.out, "14_mejor_individuo_ticks.csv"),
              ["Instancia", "TiempoBaseTicks"] + [names[g] for g in hyb if g != 0], t_rows)
    write_csv(os.path.join(args.out, "15_mejor_individuo_pared.csv"),
              ["Instancia", "TiempoBaseSeg"] + [names[g] for g in hyb], w_rows)

    # ---------------------------------------------------------------- structure
    add("## 8. Estructura de los árboles finales (Sección 4.7)\n")
    st_rows = []
    for g in GROUPS:
        n = describe([r["tree_stats"]["nodes"] for r in runs[g]])
        c = describe([r["tree_stats"]["cplex_nodes"] for r in runs[g]])
        d = describe([r["tree_stats"]["depth"] for r in runs[g]])
        st_rows.append([names[g], f"{es(n['mean'], 1)} ± {es(n['sd'], 1)}", f"{int(n['min'])}-{int(n['max'])}",
                        f"{es(c['mean'], 1)} ± {es(c['sd'], 1)}", f"{int(c['min'])}-{int(c['max'])}",
                        f"{es(d['mean'], 1)} ± {es(d['sd'], 1)}"])
    add(md_table(["Condición", "Nodos (media ± DE)", "Nodos mín-máx", "CplexTerminal (media ± DE)",
                  "CplexTerminal mín-máx", "Profundidad (media ± DE)"], st_rows) + "\n")
    add("### Árbol del mejor individuo de cada condición\n")
    for g in GROUPS:
        b = best_runs[g]
        add(f"**{names[g]}**, ejecución {b['run'] + 1} (BestERP = {es(b['BestERP'], 7)}, "
            f"{b['tree_stats']['nodes']} nodos, {b['tree_stats']['cplex_nodes']} CplexTerminal):\n")
        add("```\n" + b["tree"] + "\n```\n")
    with open(os.path.join(args.out, "16_arboles_finales.txt"), "w", encoding="utf-8") as fh:
        for g in GROUPS:
            for r in runs[g]:
                fh.write(f"{names[g]} ejecucion {r['run'] + 1} BestERP={r['BestERP']:.7f}\n{r['tree']}\n\n")

    # ---------------------------------------------------------------- figures
    colors = {0: "#444444", 1: "#1f77b4", 2: "#2ca02c", 3: "#ff7f0e", 4: "#9467bd", 5: "#d62728"}
    x_gen = np.arange(1, n_gen + 1)

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.boxplot([[r["BestERP"] for r in runs[0]], [r["BestERP"] for r in runs[1]]], tick_labels=["B0", "B10"])
    ax.set_ylabel("BestERP (decimal)")
    ax.set_title(f"BestERP final (Gen = {n_gen})")
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "fig_boxplot_B0_B10.png"), dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot([[r["BestERP"] for r in runs[g]] for g in GROUPS], tick_labels=[names[g] for g in GROUPS])
    ax.set_ylabel("BestERP (decimal)")
    ax.set_title(f"BestERP final (Gen = {n_gen}) por condición")
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "fig_boxplot_todas.png"), dpi=200); plt.close(fig)

    for metric, label, fname in (("BestERP", "BestERP final promedio (decimal)", "fig_bestERP_vs_presupuesto.png"),
                                 ("BestHits", "BestHits final promedio", "fig_bestHits_vs_presupuesto.png")):
        fig, ax = plt.subplots(figsize=(6, 4))
        xs = [GROUPS[g][1] for g in GROUPS]
        ds = [describe([r[metric] for r in runs[g]]) for g in GROUPS]
        ax.errorbar(xs, [d["mean"] for d in ds], yerr=[d["sd"] for d in ds], marker="o", capsize=4, color="#1f77b4")
        ax.set_xticks(xs)
        ax.set_xlabel("Presupuesto de CPLEX (%)")
        ax.set_ylabel(label)
        fig.tight_layout(); fig.savefig(os.path.join(args.out, fname), dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    for g in list(GROUPS)[1:]:
        ax.scatter([r["ticks"] for r in runs[g]], [r["BestERP"] for r in runs[g]], label=names[g], color=colors[g])
    ax.set_xlabel("Tiempo total de CPLEX por ejecución (ticks)")
    ax.set_ylabel(f"BestERP final (Gen = {n_gen})")
    ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "fig_costo_calidad.png"), dpi=200); plt.close(fig)

    for data, label, fname, groups, log in (
            (mean_best, "BestERP promedio (decimal)", "fig_convergencia_bestERP_B0_B10.png", [0, 1], False),
            (mean_best, "BestERP promedio (decimal)", "fig_convergencia_bestERP_todas.png", list(GROUPS), False),
            (mean_best, "BestERP promedio (decimal, escala log)", "fig_convergencia_bestERP_todas_log.png",
             list(GROUPS), True),
            (mean_avg, "AvgERP promedio (decimal)", "fig_convergencia_avgERP_todas.png", list(GROUPS), False)):
        fig, ax = plt.subplots(figsize=(7, 4))
        for g in groups:
            series = np.array(data[g], dtype=float)
            if log:
                series = np.where(series <= 0, np.nan, series)
            ax.plot(x_gen, series, label=names[g], color=colors[g])
        if log:
            ax.set_yscale("log")
        ax.set_xlabel("Generación")
        ax.set_ylabel(label)
        ax.legend()
        fig.tight_layout(); fig.savefig(os.path.join(args.out, fname), dpi=200); plt.close(fig)

    with open(os.path.join(args.out, "INFORME_ANALISIS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    print(f"Informe escrito en {os.path.join(args.out, 'INFORME_ANALISIS.md')}")


if __name__ == "__main__":
    main()
