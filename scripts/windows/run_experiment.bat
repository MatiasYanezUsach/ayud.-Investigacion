@echo off
REM Ejecutar siempre desde la raiz del repositorio (dos niveles arriba de scripts\windows)
cd /d "%~dp0..\.."
REM ================================================================
REM FASE 2: Ejecutar Experimentos con Diferentes Presupuestos
REM ================================================================
REM 
REM Este script ejecuta todos los grupos experimentales en secuencia.
REM Cada grupo se ejecuta 30 veces para obtener resultados estadísticamente
REM significativos.
REM 
REM GRUPOS EXPERIMENTALES:
REM   Grupo 0: 0% de T_base (sin CPLEX)
REM   Grupo 1: 10% de T_base
REM   Grupo 2: 25% de T_base
REM   Grupo 3: 50% de T_base
REM   Grupo 4: 75% de T_base
REM   Grupo 5: 100% de T_base
REM 
REM IMPORTANTE:
REM - Antes de ejecutar, actualizar los archivos de parámetros con T_base
REM - Ejecutar en la máquina dedicada del laboratorio
REM - El experimento completo puede tardar varios días
REM ================================================================

if "%1"=="" (
    echo ERROR: Debe especificar el grupo experimental
    echo.
    echo Uso: run_experiment.bat [grupo] [repeticiones]
    echo.
    echo Grupos disponibles:
    echo   0 = Sin CPLEX (0%% de T_base^)
    echo   1 = Presupuesto minimo (10%% de T_base^)
    echo   2 = Presupuesto bajo (25%% de T_base^)
    echo   3 = Presupuesto moderado (50%% de T_base^)
    echo   4 = Presupuesto alto (75%% de T_base^)
    echo   5 = Presupuesto completo (100%% de T_base^)
    echo   all = Ejecutar todos los grupos
    echo.
    echo Ejemplos:
    echo   run_experiment.bat 0 30    - Ejecutar Grupo 0, 30 repeticiones
    echo   run_experiment.bat all 30  - Ejecutar todos los grupos, 30 repeticiones cada uno
    echo.
    pause
    exit /b 1
)

set GROUP=%1
set REPETITIONS=%2

if "%REPETITIONS%"=="" set REPETITIONS=30

REM Generaciones por corrida: 100 en el experimento. EXPERIMENT_GENERATIONS las cambia
REM solo para un ensayo corto de los scripts.
set GENERATIONS=100
if defined EXPERIMENT_GENERATIONS set GENERATIONS=%EXPERIMENT_GENERATIONS%

REM Semilla base de todo el experimento (ver la funcion run_group)
if not defined EXPERIMENT_SEED set /a EXPERIMENT_SEED=%RANDOM%*32768+%RANDOM%+1

REM Un "set EXPERIMENT_OUTPUT_ROOT=valor " deja un espacio al final: se quita aqui.
:trim_output_root
if not defined EXPERIMENT_OUTPUT_ROOT goto output_root_ready
if not "%EXPERIMENT_OUTPUT_ROOT:~-1%"==" " goto output_root_ready
set "EXPERIMENT_OUTPUT_ROOT=%EXPERIMENT_OUTPUT_ROOT:~0,-1%"
goto trim_output_root
:output_root_ready

REM Carpeta del tiempo base. Con EXPERIMENT_BASELINE_DIR se usa una linea base
REM medida aparte, sin tocar out/baseline.
set "BASELINE_DIR=out/baseline"
if defined EXPERIMENT_BASELINE_DIR set "BASELINE_DIR=%EXPERIMENT_BASELINE_DIR%"
:trim_baseline_dir
if not "%BASELINE_DIR:~-1%"==" " goto baseline_dir_ready
set "BASELINE_DIR=%BASELINE_DIR:~0,-1%"
goto trim_baseline_dir
:baseline_dir_ready
set "BASELINE_FILE=%BASELINE_DIR%/cplex_baseline_per_instance.csv"
if not exist "%BASELINE_FILE%" (
    echo ERROR: no existe el tiempo base %BASELINE_FILE%
    exit /b 1
)
echo Tiempo base: %BASELINE_FILE%

REM El verificador de presupuesto corre despues de cada grupo: se comprueba ahora
REM que Python responde, y no despues de horas de corrida.
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: no se encontro Python, necesario para verificar el presupuesto de cada grupo
    pause
    exit /b 1
)

REM Cargar configuración desde .env
call "%~dp0load_env.bat"
if errorlevel 1 (
    echo ERROR: No se pudo cargar la configuración desde .env
    pause
    exit /b 1
)

echo ================================================================
echo FASE 2: EXPERIMENTOS CON DIFERENTES PRESUPUESTOS DE CPLEX
echo ================================================================
echo.

echo Configuración cargada:
echo   CPLEX_LIB_PATH: %CPLEX_LIB_PATH%
echo   CPLEX_JAR: %CPLEX_JAR%
echo.

REM Compilar código fuente
echo Compilando codigo fuente...
javac -encoding UTF-8 -d bin -cp "%CLASSPATH%" src/model/*.java src/terminals/*.java src/functions/*.java

if errorlevel 1 (
    echo ERROR: Fallo la compilacion
    pause
    exit /b 1
)

REM Si un grupo falla, el experimento se detiene: no se sigue con los demas.
if "%GROUP%"=="all" (
    for %%g in (0 1 2 3 4 5) do (
        call :run_group %%g %REPETITIONS%
        if errorlevel 1 goto experiment_failed
    )
) else (
    call :run_group %GROUP% %REPETITIONS%
    if errorlevel 1 goto experiment_failed
)

echo.
echo ================================================================
echo TODOS LOS EXPERIMENTOS COMPLETADOS
echo ================================================================
echo.

REM Los reportes leen las carpetas de EXPERIMENT_OUTPUT_ROOT y EXPERIMENT_BASELINE_DIR
REM y, con otra carpeta de salida, escriben en ^<carpeta de salida^>/reportes
REM (o en EXPERIMENT_REPORTS_DIR): los de reportes/ no se tocan.

REM Generar reporte Excel consolidado de todos los grupos
echo.
echo Generando reporte Excel consolidado...
python scripts\analisis\generate_consolidated_report.py
if errorlevel 1 (
    echo ADVERTENCIA: No se pudo generar el reporte Excel consolidado
) else (
    echo Reporte Excel consolidado generado exitosamente
    echo.
    echo Generando graficos comparativos...
    python scripts\analisis\generate_comparative_charts.py
    if errorlevel 1 (
        echo ADVERTENCIA: No se pudieron generar los graficos comparativos
    ) else (
        echo Graficos comparativos generados exitosamente
    )
)

echo.
pause
exit /b 0

:experiment_failed
echo.
echo ================================================================
echo EXPERIMENTO DETENIDO: un grupo fallo. Los grupos siguientes NO se ejecutaron.
echo ================================================================
echo.
pause
exit /b 1

REM ================================================================
REM Función para ejecutar un grupo experimental
REM ================================================================
:run_group
setlocal
set G=%1
set R=%2

set BUDGET_PCT=
if "%G%"=="0" (
    set PARAMS_FILE=pdp_group0_nocplex.params
    set GROUP_NAME=Grupo 0 - Sin CPLEX
) else if "%G%"=="1" (
    set PARAMS_FILE=pdp_group1_10pct.params
    set GROUP_NAME=Grupo 1 - 10%% T_base
    set BUDGET_PCT=0.10
) else if "%G%"=="2" (
    set PARAMS_FILE=pdp_group2_25pct.params
    set GROUP_NAME=Grupo 2 - 25%% T_base
    set BUDGET_PCT=0.25
) else if "%G%"=="3" (
    set PARAMS_FILE=pdp_group3_50pct.params
    set GROUP_NAME=Grupo 3 - 50%% T_base
    set BUDGET_PCT=0.50
) else if "%G%"=="4" (
    set PARAMS_FILE=pdp_group4_75pct.params
    set GROUP_NAME=Grupo 4 - 75%% T_base
    set BUDGET_PCT=0.75
) else if "%G%"=="5" (
    set PARAMS_FILE=pdp_group5_100pct.params
    set GROUP_NAME=Grupo 5 - 100%% T_base
    set BUDGET_PCT=1.00
) else (
    echo ERROR: Grupo invalido: %G%
    exit /b 1
)

echo.
echo ================================================================
echo EJECUTANDO: %GROUP_NAME%
echo Archivo de parametros: %PARAMS_FILE%
echo Repeticiones: %R%
echo ================================================================
echo.

REM Ejecutar ECJ con el archivo de parámetros correspondiente
REM Agregar -p experiment.group=%G% para separar resultados por grupo
REM Si la variable EXPERIMENT_OUTPUT_ROOT esta definida, los resultados van a
REM %EXPERIMENT_OUTPUT_ROOT%/grupoN/evolutionM y NO se sobrescribe out/results.
REM Ejemplo:  set EXPERIMENT_OUTPUT_ROOT=out/results_v2
REM Hilos: EXPERIMENT_EVAL_THREADS hilos de evaluacion (6 por defecto) y
REM EXPERIMENT_CPLEX_THREADS hilos de CPLEX por llamada (2 por defecto). El tiempo base
REM debe haberse medido con el mismo numero de hilos de CPLEX.
REM Semillas: una por hilo, distintas en cada grupo. ECJ suma el numero de hilos por
REM cada repeticion, asi que la repeticion j del grupo G usa
REM EXPERIMENT_SEED + 1000*G + HILOS*j + k (k = 0..HILOS-1). Quedan en job.M.Semillas.csv.
REM Con 1000 por grupo y 6 hilos no hay semillas repetidas entre grupos hasta 166 repeticiones.
REM Si EXPERIMENT_SEED no esta definida, se sortea una al inicio del script.
set "EVAL_THREADS=6"
if defined EXPERIMENT_EVAL_THREADS set "EVAL_THREADS=%EXPERIMENT_EVAL_THREADS%"
set "CPLEX_THREADS=2"
if defined EXPERIMENT_CPLEX_THREADS set "CPLEX_THREADS=%EXPERIMENT_CPLEX_THREADS%"
echo Hilos de evaluacion = %EVAL_THREADS%, hilos de CPLEX por llamada = %CPLEX_THREADS%
echo Semilla base del experimento, EXPERIMENT_SEED = %EXPERIMENT_SEED%
set /a S0=%EXPERIMENT_SEED%+1000*%G%
set /a LAST_THREAD=%EVAL_THREADS%-1
set "SEED_ARGS=-p evalthreads=%EVAL_THREADS% -p breedthreads=%EVAL_THREADS%"
setlocal EnableDelayedExpansion
for /L %%k in (0,1,%LAST_THREAD%) do (
    set /a SK=%S0%+%%k
    set "SEED_ARGS=!SEED_ARGS! -p seed.%%k=!SK!"
)
for /f "delims=" %%s in ("!SEED_ARGS!") do endlocal & set "SEED_ARGS=%%s"
set "RESULTS_ROOT=out/results"
if defined EXPERIMENT_OUTPUT_ROOT set "RESULTS_ROOT=%EXPERIMENT_OUTPUT_ROOT%"
set "GROUP_DIR=%RESULTS_ROOT%/grupo%G%"
set "RESULTS_ROOT_WIN=%RESULTS_ROOT:/=\%"
set "GROUP_DIR_WIN=%GROUP_DIR:/=\%"

REM Nunca se escribe sobre resultados existentes: cada corrida empieza en job 0
REM y reemplazaria los archivos de la anterior.
if exist "%GROUP_DIR_WIN%\" (
    echo ERROR: ya existe la carpeta %GROUP_DIR%. No se sobrescriben resultados.
    echo Defina otra carpeta con EXPERIMENT_OUTPUT_ROOT, o mueva la existente.
    exit /b 1
)
if not exist "%RESULTS_ROOT_WIN%\" mkdir "%RESULTS_ROOT_WIN%"

REM La salida de la consola se guarda en un archivo: trae las semillas, los avisos
REM de CPLEX y cualquier error. Para seguirla desde otra ventana de PowerShell:
REM   Get-Content <archivo> -Wait -Tail 20
set "CONSOLE_LOG=%RESULTS_ROOT_WIN%\consola_grupo%G%.log"
echo Inicio: %DATE% %TIME%
echo Salida de la corrida en: %CONSOLE_LOG%
set OUTPUT_DIR_ARG=
if defined EXPERIMENT_OUTPUT_ROOT set OUTPUT_DIR_ARG=-p "experiment.output.dir=%GROUP_DIR%"
java -cp "%CLASSPATH%" -Djava.library.path="%CPLEX_LIB_PATH%" "-Dbaseline.dir=%BASELINE_DIR%" -Dcplex.threads=%CPLEX_THREADS% ec.Evolve -file src/model/params/%PARAMS_FILE% -p experiment.group=%G% -p jobs=%R% -p generations=%GENERATIONS% -p pop.subpop.0.size=50 -p experiment.max.instances=8 %SEED_ARGS% %OUTPUT_DIR_ARG% > "%CONSOLE_LOG%" 2>&1

if errorlevel 1 (
    echo ERROR: Fallo la ejecucion del grupo %G%. Revise %CONSOLE_LOG%
    exit /b 1
)
echo Termino: %DATE% %TIME%

REM Comprobar que cada llamada a CPLEX respeto el presupuesto de su instancia.
if defined BUDGET_PCT (
    echo Verificando el presupuesto del grupo %G%...
    python scripts\analisis\verificar_presupuesto.py --pct %BUDGET_PCT% --baseline "%BASELINE_FILE%" "%GROUP_DIR%/evolution*/job.*.CplexUsage.detailed.csv" > "%RESULTS_ROOT_WIN%\verificacion_presupuesto_grupo%G%.txt" 2>&1
    if errorlevel 1 (
        echo ERROR: el grupo %G% no paso la verificacion del presupuesto.
        echo Revise %RESULTS_ROOT_WIN%\verificacion_presupuesto_grupo%G%.txt
        exit /b 1
    )
    echo Presupuesto verificado: OK
)

echo.
echo ================================================================
echo COMPLETADO: %GROUP_NAME%
echo ================================================================
echo.

REM Generar reporte Excel automáticamente
echo.
echo Generando reporte Excel...
python scripts\analisis\generate_excel_report.py %G%
if errorlevel 1 (
    echo ADVERTENCIA: No se pudo generar el reporte Excel
    echo Continuando...
) else (
    echo Reporte Excel generado exitosamente
    echo.
    echo Generando graficos...
    python scripts\analisis\generate_charts.py %G%
    if errorlevel 1 (
        echo ADVERTENCIA: No se pudieron generar los graficos
    ) else (
        echo Graficos generados exitosamente
    )
)

endlocal
exit /b 0

