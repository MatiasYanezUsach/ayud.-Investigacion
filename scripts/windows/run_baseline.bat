@echo off
REM Ejecutar siempre desde la raiz del repositorio (dos niveles arriba de scripts\windows)
cd /d "%~dp0..\.."
REM ================================================================
REM FASE 1: Establecer Línea Base con CPLEX Puro
REM ================================================================
REM 
REM Este script ejecuta CPLEX puro sobre todas las instancias para
REM calcular el tiempo base (T_base) necesario para cada grupo.
REM 
REM IMPORTANTE: 
REM - Ejecutar en la máquina dedicada del laboratorio
REM - Configurar las rutas en el archivo .env
REM ================================================================

echo ================================================================
echo FASE 1: ESTABLECIMIENTO DE LINEA BASE CON CPLEX PURO
echo ================================================================
echo.

REM Cargar configuración desde .env
call "%~dp0load_env.bat"
if errorlevel 1 (
    echo ERROR: No se pudo cargar la configuración desde .env
    pause
    exit /b 1
)

echo Configuración cargada:
echo   CPLEX_LIB_PATH: %CPLEX_LIB_PATH%
echo   CPLEX_JAR: %CPLEX_JAR%
echo.

echo Compilando codigo fuente...
javac -encoding UTF-8 -d bin -cp "%CLASSPATH%" src/model/*.java src/terminals/*.java src/functions/*.java

if errorlevel 1 (
    echo ERROR: Fallo la compilacion
    pause
    exit /b 1
)

echo.
echo Ejecutando experimento de linea base...
REM Con EXPERIMENT_BASELINE_DIR la linea base se guarda en otra carpeta.
REM El programa se niega a sobrescribir una linea base existente.
set "BASELINE_DIR=out/baseline"
if defined EXPERIMENT_BASELINE_DIR set "BASELINE_DIR=%EXPERIMENT_BASELINE_DIR%"
REM Con EXPERIMENT_BASELINE_MAX=N solo se miden las primeras N instancias de evolucion
REM (8 = las del experimento). El tiempo base queda en ticks deterministas de CPLEX.
set "BASELINE_ARGS="
if defined EXPERIMENT_BASELINE_MAX set "BASELINE_ARGS=-maxInstances %EXPERIMENT_BASELINE_MAX%"
REM El tiempo base se mide con los mismos hilos de CPLEX que usara el experimento.
set "CPLEX_THREADS=2"
if defined EXPERIMENT_CPLEX_THREADS set "CPLEX_THREADS=%EXPERIMENT_CPLEX_THREADS%"
java -cp "%CLASSPATH%" -Djava.library.path="%CPLEX_LIB_PATH%" "-Dbaseline.dir=%BASELINE_DIR%" -Dcplex.threads=%CPLEX_THREADS% model.CplexBaselineRunner %BASELINE_ARGS%
if errorlevel 1 (
    echo ERROR: la linea base no se completo
    pause
    exit /b 1
)

echo.
echo ================================================================
echo EXPERIMENTO COMPLETADO
echo ================================================================
echo.
echo Resultados guardados en: %BASELINE_DIR%/
echo.
echo SIGUIENTE PASO:
echo 1. Revisar el archivo %BASELINE_DIR%/cplex_baseline_summary.txt
echo 2. Tomar nota del valor T_base calculado
echo 3. Actualizar los archivos de parametros en src/model/params/
echo    reemplazando TBASE_VALUE con el valor calculado
echo.
pause

