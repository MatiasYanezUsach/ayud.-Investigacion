@echo off
REM ================================================================
REM Reevalua el mejor individuo de cada una de las 30 corridas de
REM out\results_v3_30gen, de a una evaluacion a la vez (sin concurrencia).
REM
REM   lanzar_reevaluacion_30gen.bat        con el presupuesto de su condicion
REM   lanzar_reevaluacion_30gen.bat sin    con presupuesto cero (ablacion)
REM
REM Salida: out\reeval_v3_30gen\con\  o  out\reeval_v3_30gen\sin\
REM No toca out\results_v3_30gen ni ninguna otra carpeta de resultados.
REM Compila en una carpeta temporal: no modifica bin\.
REM Con presupuesto dura cerca de una hora; la ablacion, menos de un minuto.
REM ================================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"
if not defined CPLEX_LIB_PATH set "CPLEX_LIB_PATH=C:\Program Files\IBM\ILOG\CPLEX_Studio2212\cplex\bin\x64_win64"
if not defined CPLEX_JAR_PATH set "CPLEX_JAR_PATH=C:\Program Files\IBM\ILOG\CPLEX_Studio2212\cplex\lib\cplex.jar"
set "MODO=%~1"
if "%MODO%"=="" set "MODO=con"
if not "%MODO%"=="con" if not "%MODO%"=="sin" (
    echo ERROR: modo desconocido "%MODO%". Use "con" o "sin".
    exit /b 1
)
if exist "out\reeval_v3_30gen\%MODO%" (
    echo ERROR: ya existe out\reeval_v3_30gen\%MODO%. Renombre o borre esa carpeta para repetir.
    exit /b 1
)
if not exist "%CPLEX_JAR_PATH%" (
    echo ERROR: no se encuentra "%CPLEX_JAR_PATH%". Defina CPLEX_JAR_PATH y CPLEX_LIB_PATH.
    exit /b 1
)
set "BIN=%TEMP%\reeval_v3_bin"
if exist "%BIN%" rmdir /s /q "%BIN%"
mkdir "%BIN%"
echo Compilando en %BIN% ...
javac -nowarn -encoding UTF-8 -d "%BIN%" -cp "ecj;%CPLEX_JAR_PATH%;lib/commons-math3-3.6.1.jar" src/model/*.java src/terminals/*.java src/functions/*.java
if errorlevel 1 (
    echo ERROR: fallo la compilacion.
    exit /b 1
)
set "B0=0.00"
set "B1=0.10"
set "B2=0.25"
set "B3=0.50"
set "B4=0.75"
set "B5=1.00"
echo Inicio: %DATE% %TIME%
for %%G in (0 1 2 3 4 5) do (
    set "BUD=!B%%G!"
    if "%MODO%"=="sin" set "BUD=0.00"
    for %%E in (0 1 2 3 4) do (
        echo grupo %%G, ejecucion %%E, presupuesto !BUD!
        mkdir "out\reeval_v3_30gen\%MODO%\grupo%%G_ejec%%E"
        java -cp "%BIN%;ecj;%CPLEX_JAR_PATH%;lib/commons-math3-3.6.1.jar" "-Djava.library.path=%CPLEX_LIB_PATH%" -Dbaseline.dir=out/baseline_v2 -Dcplex.threads=2 ec.Evolve -file src/model/params/pdp_group1_10pct.params -p jobs=1 -p generations=1 -p evalthreads=1 -p breedthreads=1 -p seed.0=1 -p pop.subpop.0.size=1 -p pop.subpop.0.extra-behavior=truncate -p pop.file=$out/results_v3_30gen/grupo%%G/evolution%%E/job.%%E.BestIndividual.in -p breed.elite.0=0 -p gp.fs.0.func.6.cplex-budget=!BUD! -p experiment.max.instances=8 -p experiment.output.dir=out/reeval_v3_30gen/%MODO%/grupo%%G_ejec%%E > "out\reeval_v3_30gen\%MODO%\grupo%%G_ejec%%E\consola.log" 2>&1
        if errorlevel 1 echo   FALLO: revisar out\reeval_v3_30gen\%MODO%\grupo%%G_ejec%%E\consola.log
    )
)
echo Fin: %DATE% %TIME%
python scripts\analisis\comparar_reeval_v3.py %MODO%
pause
