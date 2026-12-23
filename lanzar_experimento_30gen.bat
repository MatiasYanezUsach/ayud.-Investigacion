@echo off
REM Lanza el experimento completo: 6 grupos x 5 repeticiones x 30 generaciones.
REM Resultados en out\results_v3_30gen (no toca out\results ni out\results_v2).
REM Con la misma EXPERIMENT_SEED el resultado se repite.
cd /d "%~dp0"
set "CPLEX_LIB_PATH=C:\Program Files\IBM\ILOG\CPLEX_Studio2212\cplex\bin\x64_win64"
set "CPLEX_JAR_PATH=C:\Program Files\IBM\ILOG\CPLEX_Studio2212\cplex\lib\cplex.jar"
set "EXPERIMENT_BASELINE_DIR=out/baseline_v2"
set "EXPERIMENT_OUTPUT_ROOT=out/results_v3_30gen"
set "EXPERIMENT_SEED=20261215"
set "EXPERIMENT_GENERATIONS=30"
set "EXPERIMENT_BASELINE_MAX="
set "EXPERIMENT_EVAL_THREADS="
set "EXPERIMENT_CPLEX_THREADS="
title Experimento tesis - NO CERRAR
call scripts\windows\run_experiment.bat all 5
