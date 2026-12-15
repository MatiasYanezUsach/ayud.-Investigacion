#!/bin/bash
# Ejecutar siempre desde la raiz del repositorio (dos niveles arriba de scripts/linux)
cd "$(dirname "$0")/../.." || exit 1
# ================================================================
# FASE 2: Ejecutar Experimentos con Diferentes Presupuestos
# ================================================================
# 
# Este script ejecuta todos los grupos experimentales en secuencia.
# Cada grupo se ejecuta 30 veces para obtener resultados estadísticamente
# significativos.
# 
# GRUPOS EXPERIMENTALES:
#   Grupo 0: 0% de T_base (sin CPLEX)
#   Grupo 1: 10% de T_base
#   Grupo 2: 25% de T_base
#   Grupo 3: 50% de T_base
#   Grupo 4: 75% de T_base
#   Grupo 5: 100% de T_base
# 
# IMPORTANTE:
# - Antes de ejecutar, actualizar los archivos de parámetros con T_base
# - Ejecutar en la máquina dedicada del laboratorio
# - El experimento completo puede tardar varios días
# ================================================================

if [ $# -eq 0 ]; then
    echo "ERROR: Debe especificar el grupo experimental"
    echo ""
    echo "Uso: ./run_experiment.sh [grupo] [repeticiones]"
    echo ""
    echo "Grupos disponibles:"
    echo "  0 = Sin CPLEX (0% de T_base)"
    echo "  1 = Presupuesto minimo (10% de T_base)"
    echo "  2 = Presupuesto bajo (25% de T_base)"
    echo "  3 = Presupuesto moderado (50% de T_base)"
    echo "  4 = Presupuesto alto (75% de T_base)"
    echo "  5 = Presupuesto completo (100% de T_base)"
    echo "  all = Ejecutar todos los grupos"
    echo ""
    echo "Ejemplos:"
    echo "  ./run_experiment.sh 0 30    - Ejecutar Grupo 0, 30 repeticiones"
    echo "  ./run_experiment.sh all 30  - Ejecutar todos los grupos, 30 repeticiones cada uno"
    echo ""
    exit 1
fi

GROUP=$1
REPETITIONS=${2:-30}
# Generaciones por corrida: 100 en el experimento. EXPERIMENT_GENERATIONS las cambia
# solo para un ensayo corto de los scripts.
GENERATIONS=${EXPERIMENT_GENERATIONS:-100}

# Configurar classpath
CLASSPATH="bin:ecj:lib/cplex.jar:lib/commons-math3-3.6.1.jar"

# Configurar ruta de bibliotecas nativas de CPLEX
# AJUSTAR ESTA RUTA SEGÚN LA INSTALACIÓN DE CPLEX
CPLEX_LIB_PATH="/opt/ibm/ILOG/CPLEX_Studio2212/cplex/bin/x86-64_linux"

# Carpeta del tiempo base. Con EXPERIMENT_BASELINE_DIR se usa una linea base
# medida aparte, sin tocar out/baseline.
BASELINE_DIR="${EXPERIMENT_BASELINE_DIR:-out/baseline}"
BASELINE_DIR="${BASELINE_DIR%/}"
BASELINE_FILE="$BASELINE_DIR/cplex_baseline_per_instance.csv"
if [ ! -f "$BASELINE_FILE" ]; then
    echo "ERROR: no existe el tiempo base $BASELINE_FILE"
    exit 1
fi
echo "Tiempo base: $BASELINE_FILE"

echo "================================================================"
echo "FASE 2: EXPERIMENTOS CON DIFERENTES PRESUPUESTOS DE CPLEX"
echo "================================================================"
echo ""

# Compilar código fuente
echo "Compilando codigo fuente..."
javac -encoding UTF-8 -d bin -cp "$CLASSPATH" src/model/*.java src/terminals/*.java src/functions/*.java

if [ $? -ne 0 ]; then
    echo "ERROR: Fallo la compilacion"
    exit 1
fi

# Función para ejecutar un grupo experimental
run_group() {
    local G=$1
    local R=$2
    
    BUDGET_PCT=""
    case $G in
        0)
            PARAMS_FILE="pdp_group0_nocplex.params"
            GROUP_NAME="Grupo 0 - Sin CPLEX"
            ;;
        1)
            PARAMS_FILE="pdp_group1_10pct.params"
            GROUP_NAME="Grupo 1 - 10% T_base"
            BUDGET_PCT="0.10"
            ;;
        2)
            PARAMS_FILE="pdp_group2_25pct.params"
            GROUP_NAME="Grupo 2 - 25% T_base"
            BUDGET_PCT="0.25"
            ;;
        3)
            PARAMS_FILE="pdp_group3_50pct.params"
            GROUP_NAME="Grupo 3 - 50% T_base"
            BUDGET_PCT="0.50"
            ;;
        4)
            PARAMS_FILE="pdp_group4_75pct.params"
            GROUP_NAME="Grupo 4 - 75% T_base"
            BUDGET_PCT="0.75"
            ;;
        5)
            PARAMS_FILE="pdp_group5_100pct.params"
            GROUP_NAME="Grupo 5 - 100% T_base"
            BUDGET_PCT="1.00"
            ;;
        *)
            echo "ERROR: Grupo invalido: $G"
            return 1
            ;;
    esac
    
    echo ""
    echo "================================================================"
    echo "EJECUTANDO: $GROUP_NAME"
    echo "Archivo de parametros: $PARAMS_FILE"
    echo "Repeticiones: $R"
    echo "================================================================"
    echo ""
    
    # Hilos: EXPERIMENT_EVAL_THREADS hilos de evaluación (6 por defecto) y
    # EXPERIMENT_CPLEX_THREADS hilos de CPLEX por llamada (2 por defecto). El tiempo base
    # debe haberse medido con el mismo número de hilos de CPLEX.
    # Semillas: una por hilo, distintas en cada grupo. ECJ suma el número de hilos por
    # cada repetición, así que la repetición j del grupo G usa
    # EXPERIMENT_SEED + 1000*G + HILOS*j + k (k = 0..HILOS-1). Quedan en job.M.Semillas.csv.
    # Con 1000 por grupo y 6 hilos no hay semillas repetidas entre grupos hasta 166 repeticiones.
    local EVAL_THREADS="${EXPERIMENT_EVAL_THREADS:-6}"
    local CPLEX_THREADS="${EXPERIMENT_CPLEX_THREADS:-2}"
    echo "Hilos de evaluación = $EVAL_THREADS, hilos de CPLEX por llamada = $CPLEX_THREADS"
    # Si EXPERIMENT_SEED no está definida, se sortea una y se informa.
    if [ -z "$EXPERIMENT_SEED" ]; then
        EXPERIMENT_SEED=$(( (RANDOM * 32768 + RANDOM) % 1000000000 + 1 ))
    fi
    echo "Semilla base del experimento (EXPERIMENT_SEED): $EXPERIMENT_SEED"
    SEED_ARGS="-p evalthreads=$EVAL_THREADS -p breedthreads=$EVAL_THREADS"
    for k in $(seq 0 $(( EVAL_THREADS - 1 ))); do
        SEED_ARGS="$SEED_ARGS -p seed.$k=$(( EXPERIMENT_SEED + 1000 * G + k ))"
    done

    # Si EXPERIMENT_OUTPUT_ROOT está definida, los resultados van a
    # $EXPERIMENT_OUTPUT_ROOT/grupoN/evolutionM. Nunca se escribe sobre resultados
    # existentes: cada corrida empieza en job 0 y reemplazaría los de la anterior.
    local RESULTS_ROOT="${EXPERIMENT_OUTPUT_ROOT:-out/results}"
    local GROUP_DIR="$RESULTS_ROOT/grupo$G"
    if [ -e "$GROUP_DIR" ]; then
        echo "ERROR: ya existe la carpeta $GROUP_DIR. No se sobrescriben resultados."
        echo "Defina otra carpeta con EXPERIMENT_OUTPUT_ROOT, o mueva la existente."
        return 1
    fi
    mkdir -p "$RESULTS_ROOT"

    # La salida de la consola se guarda en un archivo (semillas, avisos de CPLEX, errores).
    local CONSOLE_LOG="$RESULTS_ROOT/consola_grupo$G.log"
    echo "Inicio: $(date)"
    echo "Salida de la corrida en: $CONSOLE_LOG  (para seguirla: tail -f)"
    local OUTPUT_DIR_ARGS=()
    if [ -n "$EXPERIMENT_OUTPUT_ROOT" ]; then
        OUTPUT_DIR_ARGS=(-p "experiment.output.dir=$GROUP_DIR")
    fi
    java -cp "$CLASSPATH" -Djava.library.path="$CPLEX_LIB_PATH" -Dbaseline.dir="$BASELINE_DIR" -Dcplex.threads="$CPLEX_THREADS" ec.Evolve \
        -file src/model/params/$PARAMS_FILE \
        -p experiment.group=$G \
        -p jobs=$R \
        -p generations=$GENERATIONS \
        -p pop.subpop.0.size=50 \
        -p experiment.max.instances=8 \
        $SEED_ARGS \
        "${OUTPUT_DIR_ARGS[@]}" > "$CONSOLE_LOG" 2>&1

    if [ $? -ne 0 ]; then
        echo "ERROR: Fallo la ejecucion del grupo $G. Revise $CONSOLE_LOG"
        return 1
    fi
    echo "Termino: $(date)"

    # Comprobar que cada llamada a CPLEX respetó el presupuesto de su instancia.
    if [ -n "$BUDGET_PCT" ]; then
        echo "Verificando el presupuesto del grupo $G..."
        if ! python3 scripts/analisis/verificar_presupuesto.py --pct "$BUDGET_PCT" \
                --baseline "$BASELINE_FILE" \
                "$GROUP_DIR/evolution*/job.*.CplexUsage.detailed.csv" \
                > "$RESULTS_ROOT/verificacion_presupuesto_grupo$G.txt" 2>&1; then
            echo "ERROR: el grupo $G no paso la verificacion del presupuesto."
            echo "Revise $RESULTS_ROOT/verificacion_presupuesto_grupo$G.txt"
            return 1
        fi
        echo "Presupuesto verificado: OK"
    fi

    echo ""
    echo "================================================================"
    echo "COMPLETADO: $GROUP_NAME"
    echo "================================================================"
    echo ""

    echo "Generando reporte Excel..."
    python3 scripts/analisis/generate_excel_report.py $G
    if [ $? -ne 0 ]; then
        echo "ADVERTENCIA: No se pudo generar el reporte Excel"
    else
        echo "Reporte Excel generado exitosamente"
        echo "Generando graficos..."
        python3 scripts/analisis/generate_charts.py $G
        if [ $? -ne 0 ]; then
            echo "ADVERTENCIA: No se pudieron generar los graficos"
        else
            echo "Graficos generados exitosamente"
        fi
    fi

    return 0
}

# Ejecutar grupos
# Si un grupo falla, el experimento se detiene: no se sigue con los demás.
detener() {
    echo ""
    echo "================================================================"
    echo "EXPERIMENTO DETENIDO: un grupo fallo. Los grupos siguientes NO se ejecutaron."
    echo "================================================================"
    exit 1
}
if [ "$GROUP" = "all" ]; then
    for g in 0 1 2 3 4 5; do
        run_group $g $REPETITIONS || detener
    done
else
    run_group $GROUP $REPETITIONS || detener
fi

echo ""
echo "================================================================"
echo "TODOS LOS EXPERIMENTOS COMPLETADOS"
echo "================================================================"
echo ""

echo "Generando reporte Excel consolidado..."
python3 scripts/analisis/generate_excel_report.py
if [ $? -ne 0 ]; then
    echo "ADVERTENCIA: No se pudo generar el reporte Excel consolidado"
else
    echo "Reporte Excel consolidado generado exitosamente"
fi
echo ""

