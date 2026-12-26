#!/bin/bash
# Ablacion del terminal exacto: evalua el mejor individuo de cada corrida de
# out/results_v3_30gen con presupuesto cero (CplexTerminal no ejecuta CPLEX).
# Salida: out/ablacion_v3_30gen/grupoG/evolutionE/. Uso: ./scripts/linux/run_ablacion.sh
cd "$(dirname "$0")/../.."
CPLEX_HOME="${CPLEX_HOME:-/opt/ibm/ILOG/CPLEX_Studio2212/cplex}"
BIN=$(mktemp -d)
CP="ecj:$CPLEX_HOME/lib/cplex.jar:lib/commons-math3-3.6.1.jar"
javac -nowarn -encoding UTF-8 -d "$BIN" -cp "$CP" src/model/*.java src/terminals/*.java src/functions/*.java || exit 1
for G in 0 1 2 3 4 5; do for E in 0 1 2 3 4; do
  O=out/ablacion_v3_30gen/grupo$G/evolution$E; TMP=$(mktemp -d)
  java -cp "$BIN:$CP" -Djava.library.path="$CPLEX_HOME/bin/x86-64_linux" -Dbaseline.dir=out/baseline_v2 -Dcplex.threads=2 ec.Evolve \
    -file src/model/params/pdp_group1_10pct.params -p jobs=1 -p generations=1 -p evalthreads=1 -p breedthreads=1 -p seed.0=1 \
    -p pop.subpop.0.size=1 -p pop.subpop.0.extra-behavior=truncate \
    -p pop.file="\$out/results_v3_30gen/grupo$G/evolution$E/job.$E.BestIndividual.in" -p breed.elite.0=0 \
    -p gp.fs.0.func.6.cplex-budget=0.00 -p experiment.max.instances=8 -p experiment.output.dir="$TMP" > /dev/null 2>&1
  mkdir -p "$O" && cp "$TMP/evolution0/MISPResults.out" "$O/"
done; done
