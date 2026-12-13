#!/bin/bash
# Pruebas de factibilidad de los terminales (heuristicas, movimientos y terminal exacto).
# No escribe en out/. Uso: scripts/linux/run_pruebas.sh [--sin-cplex]
cd "$(dirname "$0")/../.." || exit 1

CPLEX_HOME="${CPLEX_HOME:-/opt/ibm/ILOG/CPLEX_Studio2212/cplex}"
CLASSPATH="lib/commons-math3-3.6.1.jar:$CPLEX_HOME/lib/cplex.jar:ecj"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

javac -nowarn -encoding UTF-8 -d "$TMP" -cp "$CLASSPATH" \
    src/model/*.java src/terminals/*.java src/functions/*.java pruebas/PruebaFactibilidad.java || exit 1

OPCION="--cplex"
[ "$1" = "--sin-cplex" ] && OPCION=""
java -Djava.library.path="$CPLEX_HOME/bin/x86-64_linux" -cp "$TMP:$CLASSPATH" \
    PruebaFactibilidad $OPCION data/evolution/3C_20_*.txt | grep -E "^(OK|FALLA|Soluciones)"
exit "${PIPESTATUS[0]}"
