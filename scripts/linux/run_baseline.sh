#!/bin/bash
# Ejecutar siempre desde la raiz del repositorio (dos niveles arriba de scripts/linux)
cd "$(dirname "$0")/../.." || exit 1
# ================================================================
# FASE 1: Establecer Línea Base con CPLEX Puro
# ================================================================
# 
# Este script ejecuta CPLEX puro sobre todas las instancias para
# calcular el tiempo base (T_base) necesario para cada grupo.
# 
# IMPORTANTE: 
# - Ejecutar en la máquina dedicada del laboratorio
# - Asegurarse de que CPLEX esté correctamente configurado
# ================================================================

echo "================================================================"
echo "FASE 1: ESTABLECIMIENTO DE LINEA BASE CON CPLEX PURO"
echo "================================================================"
echo ""

# Configurar classpath
CLASSPATH="bin:ecj:lib/cplex.jar:lib/commons-math3-3.6.1.jar"

# Configurar ruta de bibliotecas nativas de CPLEX
# AJUSTAR ESTA RUTA SEGÚN LA INSTALACIÓN DE CPLEX
CPLEX_LIB_PATH="/opt/ibm/ILOG/CPLEX_Studio2212/cplex/bin/x86-64_linux"

echo "Compilando codigo fuente..."
javac -encoding UTF-8 -d bin -cp "$CLASSPATH" src/model/*.java src/terminals/*.java src/functions/*.java

if [ $? -ne 0 ]; then
    echo "ERROR: Fallo la compilacion"
    exit 1
fi

echo ""
echo "Ejecutando experimento de linea base..."
# Con EXPERIMENT_BASELINE_DIR la linea base se guarda en otra carpeta.
# El programa se niega a sobrescribir una linea base existente.
BASELINE_DIR="${EXPERIMENT_BASELINE_DIR:-out/baseline}"
BASELINE_DIR="${BASELINE_DIR%/}"
# Con EXPERIMENT_BASELINE_MAX=N solo se miden las primeras N instancias de evolucion
# (8 = las del experimento). El tiempo base queda en ticks deterministas de CPLEX.
BASELINE_ARGS=()
[ -n "$EXPERIMENT_BASELINE_MAX" ] && BASELINE_ARGS=(-maxInstances "$EXPERIMENT_BASELINE_MAX")
java -cp "$CLASSPATH" -Djava.library.path="$CPLEX_LIB_PATH" -Dbaseline.dir="$BASELINE_DIR" -Dcplex.threads="${EXPERIMENT_CPLEX_THREADS:-2}" model.CplexBaselineRunner "${BASELINE_ARGS[@]}"
if [ $? -ne 0 ]; then
    echo "ERROR: la linea base no se completo"
    exit 1
fi

echo ""
echo "================================================================"
echo "EXPERIMENTO COMPLETADO"
echo "================================================================"
echo ""
echo "Resultados guardados en: $BASELINE_DIR/"
echo ""
echo "SIGUIENTE PASO:"
echo "1. Revisar el archivo $BASELINE_DIR/cplex_baseline_summary.txt"
echo "2. Tomar nota del valor T_base calculado"
echo "3. Actualizar los archivos de parametros en src/model/params/"
echo "   reemplazando TBASE_VALUE con el valor calculado"
echo ""

