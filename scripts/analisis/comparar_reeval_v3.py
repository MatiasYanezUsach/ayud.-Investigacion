#!/usr/bin/env python3
"""Compara la reevaluacion de los mejores individuos (out/reeval_v3_30gen/<modo>)
con el BestERP registrado en out/results_v3_30gen.

Uso: python scripts/analisis/comparar_reeval_v3.py [con|sin]
  con: reevaluacion con el presupuesto de la condicion (debe reproducir el registro
       en el mismo equipo y con la misma version de CPLEX)
  sin: presupuesto cero (ablacion del terminal exacto)
Escribe reportes/analisis_v3_30gen/18_reeval_<modo>.csv
"""
import csv
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODO = sys.argv[1] if len(sys.argv) > 1 else "con"
REE = os.path.join(RAIZ, "out", "reeval_v3_30gen", MODO)
RES = os.path.join(RAIZ, "out", "results_v3_30gen")
COND = ["B0", "B10", "B25", "B50", "B75", "B100"]


def num(s):
    return float(s.replace(",", "."))


def registrado(g, e):
    f = os.path.join(RES, "grupo%d" % g, "evolution%d" % e, "job.%d.BestFitness.csv" % e)
    with open(f, encoding="latin-1") as fh:
        fila = list(csv.DictReader(fh, delimiter=";"))[-1]
    return num(fila["Standarized"]), int(fila["Hits"])


def reevaluado(g, e):
    d = os.path.join(REE, "grupo%d_ejec%d" % (g, e), "evolution0")
    f = os.path.join(d, "MISPResults.out")
    if not os.path.exists(f):
        return None
    with open(f, encoding="latin-1") as fh:
        filas = [l.split() for l in fh if len(l.split()) >= 12][:8]
    if len(filas) < 8:
        return None
    err = [float(x[5]) for x in filas]
    ticks = 0.0
    llamadas = 0
    det = os.path.join(d, "job.0.CplexUsage.detailed.csv")
    if os.path.exists(det):
        with open(det, encoding="latin-1") as fh:
            for r in csv.DictReader(fh):
                ticks += float(r["TimeUsed"])
                llamadas += 1
    return {"erp": sum(err) / 8, "hits": sum(1 for x in filas if x[3] == x[4]), "err": err,
            "pared": sum(float(x[2]) for x in filas) / 1000.0, "ticks": ticks, "llamadas": llamadas}


def main():
    filas = []
    iguales = 0
    total = 0
    print("%-5s %-3s %-12s %-5s %-12s %-5s %-8s %-10s %-12s %s" % (
        "Cond", "Ej", "Registrado", "Hits", "Reevaluado", "Hits", "Igual", "Pared(s)", "Ticks", "Llamadas"))
    for g, c in enumerate(COND):
        for e in range(5):
            reg, rh = registrado(g, e)
            d = reevaluado(g, e)
            if d is None:
                print("%-5s %-3d %-12.7f %-5d falta" % (c, e + 1, reg, rh))
                continue
            igual = abs(d["erp"] - reg) < 5e-8 and d["hits"] == rh
            total += 1
            iguales += igual
            print("%-5s %-3d %-12.7f %-5d %-12.7f %-5d %-8s %-10.3f %-12.1f %d" % (
                c, e + 1, reg, rh, d["erp"], d["hits"], "si" if igual else "NO", d["pared"], d["ticks"], d["llamadas"]))
            filas.append([c, e + 1, ("%.7f" % reg).replace(".", ","), rh, ("%.7f" % d["erp"]).replace(".", ","), d["hits"],
                          "si" if igual else "no", ("%.3f" % d["pared"]).replace(".", ","),
                          ("%.1f" % d["ticks"]).replace(".", ","), d["llamadas"]] +
                         [("%.4f" % (100 * v)).replace(".", ",") for v in d["err"]])
    print("\nCorridas reevaluadas: %d; reproducen el registro: %d" % (total, iguales))
    salida = os.path.join(RAIZ, "reportes", "analisis_v3_30gen", "18_reeval_%s.csv" % MODO)
    with open(salida, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Condicion", "Ejecucion", "BestERP_registrado", "Hits_registrado", "ERP_reevaluado", "Hits_reevaluado",
                    "Reproduce", "SegundosPared_8inst", "TicksCPLEX_8inst", "Llamadas"] + ["ErrorPct_inst%d" % (i + 1) for i in range(8)])
        w.writerows(filas)
    print("Guardado: " + salida)


if __name__ == "__main__":
    main()
