"""Input and output folders of the report scripts, and the unit of the CPLEX time.

Defaults are the folders of the April 2026 experiment (out/results, out/baseline,
reportes). A new experiment sets the same variables the launchers use:

  EXPERIMENT_OUTPUT_ROOT   results folder, e.g. out/results_v2
  EXPERIMENT_BASELINE_DIR  baseline folder, e.g. out/baseline_v2
  EXPERIMENT_REPORTS_DIR   reports folder; when EXPERIMENT_OUTPUT_ROOT is set and this
                           one is not, reports go to <results folder>/reportes, so the
                           April reports in reportes/ are never overwritten

The unit comes from the header of cplex_baseline_per_instance.csv: BaselineDetTicks
means CPLEX deterministic ticks, anything else means seconds (April 2026).
"""
import csv
import os
import sys


def _folder(name, default):
    value = os.environ.get(name, "").strip().replace("\\", "/").rstrip("/")
    return value or default


RESULTS_DIR = _folder("EXPERIMENT_OUTPUT_ROOT", "out/results")
BASELINE_DIR = _folder("EXPERIMENT_BASELINE_DIR", "out/baseline")
REPORTS_DIR = _folder(
    "EXPERIMENT_REPORTS_DIR",
    "reportes" if RESULTS_DIR == "out/results" else RESULTS_DIR + "/reportes")
BASELINE_FILE = BASELINE_DIR + "/cplex_baseline_per_instance.csv"
# A new reports folder does not exist yet. Scripts import this module after moving to
# the repository root, so a relative folder lands there.
os.makedirs(REPORTS_DIR, exist_ok=True)


def _unit():
    try:
        with open(BASELINE_FILE, newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh), [])
    except OSError:
        return "s"
    return "ticks" if len(header) >= 2 and header[1].strip() == "BaselineDetTicks" else "s"


UNIDAD = _unit()
UNIDAD_LARGA = "ticks deterministas" if UNIDAD == "ticks" else "segundos"


def comprobar_unidad(detailed_csv):
    """Stop when a usage log and the baseline are in different units."""
    try:
        with open(detailed_csv, newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh), [])
    except OSError:
        return
    log_unit = "ticks" if "WallSeconds" in header else "s"
    if log_unit != UNIDAD:
        sys.exit(f"ERROR: {detailed_csv} esta en {log_unit} y el tiempo base {BASELINE_FILE} "
                 f"esta en {UNIDAD}. Defina EXPERIMENT_BASELINE_DIR con el tiempo base de esa corrida.")


def solo_segundos(script):
    """For reports written around the April clocks (CPU seconds against wall seconds)."""
    if UNIDAD != "s":
        sys.exit(f"ERROR: {script} describe los relojes de abril de 2026 (segundos de CPU y de pared) "
                 f"y no sirve con un tiempo base en ticks ({BASELINE_FILE}).")
