package model;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * FASE 1 DEL EXPERIMENTO: Establecer Línea Base
 * 
 * Esta clase ejecuta CPLEX puro sobre todas las instancias del experimento
 * para determinar el tiempo base (T_base) necesario para resolver cada instancia.
 * 
 * El T_base será usado para calcular los presupuestos de cada grupo experimental:
 * - Grupo 0: 0% de T_base (sin CPLEX)
 * - Grupo 1: 10% de T_base
 * - Grupo 2: 25% de T_base
 * - Grupo 3: 50% de T_base
 * - Grupo 4: 75% de T_base
 * - Grupo 5: 100% de T_base
 * 
 * IMPORTANTE: Ejecutar en la máquina dedicada del laboratorio
 */
public class CplexBaselineRunner {

    // Configuración
    private static final String EVOLUTION_INSTANCES_PATH = "data/evolution";
    private static final String EVALUATION_INSTANCES_PATH = "data/evaluation";
    private static final String DEFAULT_OUTPUT_PATH = "out/baseline/";
    // Carpeta de la linea base. Se cambia con -Dbaseline.dir=<carpeta> para medir o leer
    // un tiempo base nuevo sin tocar el de out/baseline/.
    private static final String OUTPUT_PATH = resolveOutputPath();
    private static final String RESULTS_FILE = "cplex_baseline_results.csv";
    private static final String SUMMARY_FILE = "cplex_baseline_summary.txt";
    private static final String BASELINE_MAP_FILE = "cplex_baseline_per_instance.csv";
    // El tiempo base por instancia se guarda en ticks del tiempo determinista de CPLEX
    private static final String BASELINE_MAP_HEADER = "Instance,BaselineDetTicks";
    // Hilos de CPLEX con que se midio el tiempo base. Los ticks hasta el optimo dependen
    // de ese numero, asi que el experimento debe usar el mismo.
    private static final String BASELINE_THREADS_FILE = "cplex_baseline_threads.txt";
    private static final int DEFAULT_CPLEX_THREADS = 2;

    /**
     * Hilos que usa CPLEX en cada llamada (tiempo base y terminal). Por defecto 2;
     * se cambia con -Dcplex.threads=N.
     */
    public static int cplexThreads() {
        int n = Integer.getInteger("cplex.threads", DEFAULT_CPLEX_THREADS);
        if (n < 1) {
            throw new IllegalStateException("cplex.threads debe ser 1 o mas (valor: " + n + ")");
        }
        return n;
    }

    /**
     * Comprueba que el tiempo base se midio con los mismos hilos de CPLEX que usa
     * esta ejecucion. Lanza IllegalStateException si falta el registro o no coincide.
     */
    public static void checkBaselineThreads() {
        File f = new File(OUTPUT_PATH + BASELINE_THREADS_FILE);
        String contenido;
        try {
            contenido = new String(java.nio.file.Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8).trim();
        } catch (IOException e) {
            throw new IllegalStateException("Falta " + f.getAbsolutePath()
                + ": no se sabe con cuantos hilos de CPLEX se midio el tiempo base."
                + " Mida de nuevo el tiempo base en otra carpeta con EXPERIMENT_BASELINE_DIR.");
        }
        int medidos;
        try {
            medidos = Integer.parseInt(contenido);
        } catch (NumberFormatException e) {
            throw new IllegalStateException("Contenido no valido en " + f.getAbsolutePath() + ": " + contenido);
        }
        if (medidos != cplexThreads()) {
            throw new IllegalStateException("El tiempo base se midio con " + medidos
                + " hilo(s) de CPLEX y esta ejecucion usa " + cplexThreads()
                + ". Use el mismo numero (EXPERIMENT_CPLEX_THREADS) o mida de nuevo el tiempo base.");
        }
    }
    
    // Map para almacenar baseline por instancia: nombre instancia -> tiempo baseline
    private static Map<String, Double> baselinePerInstance = new HashMap<>();
    
    // Límite de tiempo máximo para CPLEX (en segundos)
    // 1e75 es el valor máximo que acepta el parámetro TiLim de CPLEX (sin tope práctico)
    private static final double MAX_TIME_LIMIT = 1e75;

    // Con -maxInstances N solo se miden las primeras N instancias de evolucion (orden
    // alfabetico, el mismo de experiment.max.instances) y ninguna de evaluacion.
    private static int maxInstances = -1;

    private static String resolveOutputPath() {
        String dir = System.getProperty("baseline.dir");
        if (dir == null || dir.trim().isEmpty()) {
            return DEFAULT_OUTPUT_PATH;
        }
        dir = dir.trim().replace('\\', '/');
        return dir.endsWith("/") ? dir : dir + "/";
    }

    public static void main(String[] args) {
        try {
            // Parsear argumentos de línea de comandos
            String instancesPath = EVOLUTION_INSTANCES_PATH;
            String outputPath = OUTPUT_PATH;
            double timeLimit = MAX_TIME_LIMIT;
            boolean singleInstance = false;
            
            for (int i = 0; i < args.length; i++) {
                if (args[i].equals("-instances") && i + 1 < args.length) {
                    instancesPath = args[i + 1];
                } else if (args[i].equals("-output") && i + 1 < args.length) {
                    outputPath = args[i + 1];
                } else if (args[i].equals("-timeLimit") && i + 1 < args.length) {
                    timeLimit = Double.parseDouble(args[i + 1]);
                } else if (args[i].equals("-singleInstance")) {
                    singleInstance = true;
                } else if (args[i].equals("-maxInstances") && i + 1 < args.length) {
                    maxInstances = Integer.parseInt(args[i + 1]);
                }
            }
            
            System.out.println("================================================================");
            System.out.println("FASE 1: ESTABLECIMIENTO DE LINEA BASE CON CPLEX PURO");
            System.out.println("================================================================");
            System.out.println();
            
            // Crear directorio de salida
            File outputDir = new File(outputPath);
            outputDir.mkdirs();
            
            // Ejecutar experimento
            if (singleInstance) {
                runSingleInstanceTest(instancesPath, outputPath, timeLimit);
            } else {
                File existing = new File(OUTPUT_PATH + BASELINE_MAP_FILE);
                if (existing.exists()) {
                    System.err.println("ERROR: ya existe una linea base en " + existing.getPath());
                    System.err.println("No se sobrescribe. Use -Dbaseline.dir=<carpeta nueva>.");
                    System.exit(1);
                }
                runBaselineExperiment();
            }
            
            System.out.println();
            System.out.println("================================================================");
            System.out.println("EXPERIMENTO COMPLETADO");
            System.out.println("================================================================");
            System.out.println("Resultados guardados en: " + OUTPUT_PATH);
            
        } catch (Exception e) {
            System.err.println("Error durante la ejecución del experimento:");
            e.printStackTrace();
            System.exit(1);
        }
    }
    
    /**
     * Ejecuta una prueba con una sola instancia para verificar que el sistema funciona
     */
    private static void runSingleInstanceTest(String instancePath, String outputPath, double timeLimit) {
        try {
            System.out.println("PRUEBA RAPIDA: Procesando 1 instancia");
            System.out.println("Instancia: " + instancePath);
            System.out.println("Límite de tiempo: " + timeLimit + " segundos");
            System.out.println();
            
            // Crear instancia PDP
            Instance instance = new Instance();
            FileIO.readFile(instance, instancePath);
            PDPInstance pdpi = instance.getPdpInstance();
            
            // Configurar flags para que CPLEX se ejecute
            pdpi.setLastChange(true);
            pdpi.setCplexLastChange(true);
            
            // Verificar configuración
            System.out.println("Configuración de la instancia:");
            System.out.println("  - Nodos: " + pdpi.getCostMatrix().size());
            System.out.println("  - Capacidad vehículo: " + pdpi.getVehicleCapacity());
            System.out.println("  - lastChange: " + pdpi.isLastChange());
            System.out.println("  - cplexLastChange: " + pdpi.isCplexLastChange());
            System.out.println("  - optimal: " + pdpi.getOptimal());
            
            // Ejecutar CPLEX con límite de tiempo
            System.out.println("Ejecutando CPLEX...");
            long startTime = System.currentTimeMillis();
            double timeUsed = pdpi.cplex_terminal_with_limit(timeLimit);
            long endTime = System.currentTimeMillis();
            
            double actualTime = (endTime - startTime) / 1000.0;
            
            // Mostrar resultados
            System.out.println("================================================================");
            System.out.println("RESULTADOS DE LA PRUEBA");
            System.out.println("================================================================");
            System.out.println("Instancia: " + instancePath);
            System.out.println("Tiempo CPLEX: " + String.format("%.3f", timeUsed) + " ticks");
            System.out.println("Tiempo total: " + String.format("%.3f", actualTime) + " segundos");
            System.out.println("Costo: " + String.format("%.2f", pdpi.getTotalCost()));
            System.out.println("Óptimo: " + (pdpi.getOptimal() ? "Sí" : "No"));
            System.out.println("Estado: " + (timeUsed > 0 ? "Exitoso" : "Falló"));
            System.out.println();
            
            // Guardar resultados
            String resultsFile = outputPath + "/cplex_baseline_results.csv";
            String summaryFile = outputPath + "/cplex_baseline_summary.txt";
            
            // Crear archivo de resultados
            try (PrintWriter writer = new PrintWriter(new FileWriter(resultsFile, StandardCharsets.UTF_8))) {
                writer.println("Instancia,Tiempo_CPLEX,Costo,Optimo,Estado");
                writer.println(instancePath + "," + String.format("%.3f", timeUsed) + "," + 
                             String.format("%.2f", pdpi.getTotalCost()) + "," + 
                             (pdpi.getOptimal() ? "Optimal" : "Feasible") + "," + 
                             (timeUsed > 0 ? "Success" : "Failed"));
            }
            
            // Crear archivo de resumen
            try (PrintWriter writer = new PrintWriter(new FileWriter(summaryFile, StandardCharsets.UTF_8))) {
                writer.println("================================================================");
                writer.println("RESUMEN ESTADISTICO - PRUEBA RAPIDA");
                writer.println("================================================================");
                writer.println();
                writer.println("INSTANCIAS PROCESADAS:");
                writer.println("  Total: 1");
                writer.println("  Exitosas: " + (timeUsed > 0 ? "1" : "0"));
                writer.println("  Fallidas: " + (timeUsed > 0 ? "0" : "1"));
                writer.println();
                writer.println("ESTADISTICAS:");
                writer.println("  Tiempo promedio: " + String.format("%.3f", timeUsed) + " segundos");
                writer.println("  T_base calculado: " + String.format("%.3f", timeUsed) + " segundos");
                writer.println();
                writer.println("RESULTADO: " + (timeUsed > 0 ? "SISTEMA FUNCIONA CORRECTAMENTE" : "SISTEMA FALLA"));
            }
            
            System.out.println("Resultados guardados en:");
            System.out.println("- " + resultsFile);
            System.out.println("- " + summaryFile);
            
        } catch (Exception e) {
            System.err.println("ERROR en prueba rápida: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static void runBaselineExperiment() throws IOException {
        // Leer instancias de evolución
        System.out.println("Leyendo instancias de evolución desde: " + EVOLUTION_INSTANCES_PATH);
        ArrayList<PDPData> evolutionData = new ArrayList<>();
        FileIO.readInstances(evolutionData, EVOLUTION_INSTANCES_PATH);
        System.out.println("  Instancias de evolución leídas: " + evolutionData.size());
        
        // Leer instancias de evaluación
        System.out.println("Leyendo instancias de evaluación desde: " + EVALUATION_INSTANCES_PATH);
        ArrayList<PDPData> evaluationData = new ArrayList<>();
        FileIO.readInstances(evaluationData, EVALUATION_INSTANCES_PATH);
        System.out.println("  Instancias de evaluación leídas: " + evaluationData.size());

        if (maxInstances > 0) {
            while (evolutionData.size() > maxInstances) {
                evolutionData.remove(evolutionData.size() - 1);
            }
            evaluationData.clear();
            System.out.println("  -maxInstances " + maxInstances + ": se miden solo las primeras "
                + evolutionData.size() + " instancias de evolución");
        }
        
        int totalInstances = evolutionData.size() + evaluationData.size();
        System.out.println("Total de instancias a resolver: " + totalInstances);
        System.out.println();
        
        // Crear archivo CSV de resultados
        PrintWriter csvWriter = new PrintWriter(
            new OutputStreamWriter(
                new FileOutputStream(OUTPUT_PATH + RESULTS_FILE), 
                StandardCharsets.UTF_8
            )
        );
        
        // Encabezado CSV
        csvWriter.println("Type,Instance,Optimal,Cost,TimeSeconds,DetTicks,Status,Gap");
        
        // Listas para estadísticas
        List<Double> evolutionTimes = new ArrayList<>();
        List<Double> evaluationTimes = new ArrayList<>();
        List<Double> allTimes = new ArrayList<>();
        
        // Procesar instancias de evolución
        System.out.println("================================================================");
        System.out.println("PROCESANDO INSTANCIAS DE EVOLUCIÓN");
        System.out.println("================================================================");
        for (int i = 0; i < evolutionData.size(); i++) {
            PDPData data = evolutionData.get(i);
            String instanceName = data.getInstance().getName();
            
            System.out.println("  [" + (i + 1) + "/" + evolutionData.size() + "] " + instanceName);
            
            BaselineResult result = solvePDPWithCplex(data, MAX_TIME_LIMIT);
            
            // Escribir resultado en CSV
            csvWriter.println(String.format(Locale.US, "Evolution,%s,%.2f,%.2f,%.3f,%.6f,%s,%.4f",
                instanceName,
                result.optimalValue,
                result.solutionCost,
                result.timeSeconds,
                result.detTicks,
                result.status,
                result.gap
            ));
            csvWriter.flush();
            
            // Agregar a estadísticas y al mapa de baseline por instancia
            if (result.status.equals("Optimal") || result.status.equals("Feasible")) {
                evolutionTimes.add(result.timeSeconds);
                allTimes.add(result.timeSeconds);
                baselinePerInstance.put(instanceName, result.detTicks);
            }
            
            System.out.println("    Tiempo: " + String.format("%.3f", result.timeSeconds) + "s, " +
                             "Ticks: " + String.format("%.3f", result.detTicks) + ", " +
                             "Costo: " + String.format("%.2f", result.solutionCost) + ", " +
                             "Estado: " + result.status);
        }
        
        // Procesar instancias de evaluación
        System.out.println();
        System.out.println("================================================================");
        System.out.println("PROCESANDO INSTANCIAS DE EVALUACIÓN");
        System.out.println("================================================================");
        for (int i = 0; i < evaluationData.size(); i++) {
            PDPData data = evaluationData.get(i);
            String instanceName = data.getInstance().getName();
            
            System.out.println("  [" + (i + 1) + "/" + evaluationData.size() + "] " + instanceName);
            
            BaselineResult result = solvePDPWithCplex(data, MAX_TIME_LIMIT);
            
            // Escribir resultado en CSV
            csvWriter.println(String.format(Locale.US, "Evaluation,%s,%.2f,%.2f,%.3f,%.6f,%s,%.4f",
                instanceName,
                result.optimalValue,
                result.solutionCost,
                result.timeSeconds,
                result.detTicks,
                result.status,
                result.gap
            ));
            csvWriter.flush();
            
            // Agregar a estadísticas y al mapa de baseline por instancia
            if (result.status.equals("Optimal") || result.status.equals("Feasible")) {
                evaluationTimes.add(result.timeSeconds);
                allTimes.add(result.timeSeconds);
                baselinePerInstance.put(instanceName, result.detTicks);
            }
            
            System.out.println("    Tiempo: " + String.format("%.3f", result.timeSeconds) + "s, " +
                             "Costo: " + String.format("%.2f", result.solutionCost) + ", " +
                             "Estado: " + result.status);
        }
        
        csvWriter.close();
        
        // Guardar baseline por instancia en un archivo separado para fácil acceso
        saveBaselinePerInstance();
        
        // Calcular y escribir estadísticas
        writeStatistics(evolutionTimes, evaluationTimes, allTimes, totalInstances);
    }

    /**
     * Resuelve una instancia PDP usando CPLEX puro
     */
    private static BaselineResult solvePDPWithCplex(PDPData data, double timeLimit) {
        BaselineResult result = new BaselineResult();
        
        PDPInstance pdpi = data.getInstance().getPdpInstance();
        Instance instance = data.getInstance();
        
        // Obtener valor óptimo conocido
        result.optimalValue = instance.isOptimalKnown() ? 
            instance.getOptimal() : instance.getFeasible();
        
        try {
            // Configurar flags para que CPLEX se ejecute
            pdpi.setLastChange(true);
            pdpi.setCplexLastChange(true);
            pdpi.setBaselineMode(true);

            // Medir tiempo de inicio
            double startTime = System.nanoTime();

            // Ejecutar CPLEX en modo baseline: sin limite de soluciones, enfasis en optimalidad
            double timeUsed = pdpi.cplex_terminal_with_limit(timeLimit);
            
            // Medir tiempo total (incluyendo overhead)
            double totalTime = (System.nanoTime() - startTime) / 1_000_000_000.0; // nanosegundos a segundos
            
            result.timeSeconds = totalTime;
            // Tiempo base del presupuesto: ticks deterministas de la resolucion
            result.detTicks = timeUsed;
            result.solutionCost = pdpi.getTotalCost();
            
            // Determinar estado
            if (pdpi.getOptimal()) {
                result.status = "Optimal";
                result.gap = 0.0;
            } else if (timeUsed >= timeLimit * 0.95) { // Si usó el 95% o más del límite (en ticks)
                result.status = "Timeout";
                result.gap = Math.abs(result.optimalValue - result.solutionCost) / result.optimalValue;
            } else if (result.solutionCost > 0) {
                result.status = "Feasible";
                result.gap = Math.abs(result.optimalValue - result.solutionCost) / result.optimalValue;
            } else {
                result.status = "Failed";
                result.gap = 1.0;
            }
            
        } catch (Exception e) {
            System.err.println("    ERROR al resolver instancia: " + e.getMessage());
            result.status = "Error";
            result.timeSeconds = 0.0;
            result.detTicks = 0.0;
            result.solutionCost = 0.0;
            result.gap = 1.0;
        }
        
        return result;
    }

    /**
     * Calcula y escribe estadísticas del experimento
     */
    private static void writeStatistics(List<Double> evolutionTimes, 
                                       List<Double> evaluationTimes, 
                                       List<Double> allTimes,
                                       int totalInstances) throws IOException {
        
        PrintWriter writer = new PrintWriter(
            new OutputStreamWriter(
                new FileOutputStream(OUTPUT_PATH + SUMMARY_FILE), 
                StandardCharsets.UTF_8
            )
        );
        
        writer.println("================================================================");
        writer.println("RESUMEN ESTADISTICO - LINEA BASE CPLEX PURO");
        writer.println("================================================================");
        writer.println();
        
        writer.println("INSTANCIAS PROCESADAS:");
        writer.println("  Total: " + totalInstances);
        writer.println("  Evolución: " + evolutionTimes.size() + " resueltas");
        writer.println("  Evaluación: " + evaluationTimes.size() + " resueltas");
        writer.println();
        
        // Estadísticas de evolución
        if (!evolutionTimes.isEmpty()) {
            writer.println("ESTADISTICAS - INSTANCIAS DE EVOLUCION:");
            writeTimeStats(writer, evolutionTimes);
            writer.println();
        }
        
        // Estadísticas de evaluación
        if (!evaluationTimes.isEmpty()) {
            writer.println("ESTADISTICAS - INSTANCIAS DE EVALUACION:");
            writeTimeStats(writer, evaluationTimes);
            writer.println();
        }
        
        // Estadísticas globales
        if (!allTimes.isEmpty()) {
            writer.println("ESTADISTICAS GLOBALES:");
            writeTimeStats(writer, allTimes);
            writer.println();
        }
        
        // Calcular T_base (tiempo promedio por instancia)
        double tBase = calculateMean(allTimes);
        writer.println("================================================================");
        writer.println("T_base (Tiempo Promedio por Instancia): " + String.format("%.3f", tBase) + " segundos");
        writer.println("================================================================");
        writer.println();
        writer.println("PRESUPUESTOS PARA GRUPOS EXPERIMENTALES:");
        writer.println("NOTA: Los presupuestos se calculan POR INSTANCIA usando el baseline");
        writer.println("      de cada instancia individual, no el promedio.");
        writer.println("  Grupo 0 (0%):    0.000 segundos (sin CPLEX)");
        writer.println("  Grupo 1 (10%):   Cada instancia usa 10% de su propio baseline");
        writer.println("  Grupo 2 (25%):   Cada instancia usa 25% de su propio baseline");
        writer.println("  Grupo 3 (50%):   Cada instancia usa 50% de su propio baseline");
        writer.println("  Grupo 4 (75%):   Cada instancia usa 75% de su propio baseline");
        writer.println("  Grupo 5 (100%):  Cada instancia usa 100% de su propio baseline");
        writer.println();
        writer.println("REFERENCIA - Promedio global T_base: " + String.format("%.3f", tBase) + " segundos");
        writer.println("(Este valor es solo para referencia; el presupuesto se calcula por instancia)");
        writer.println();
        writer.println("================================================================");
        writer.println("SIGUIENTE PASO:");
        writer.println("El sistema ahora carga el baseline por instancia automáticamente.");
        writer.println("Los archivos de parámetros deben contener el porcentaje (ej: 0.10 para 10%),");
        writer.println("y el presupuesto se calculará por instancia usando: baseline_instancia × porcentaje");
        writer.println("================================================================");
        
        writer.close();
        
        // También imprimir en consola
        System.out.println();
        System.out.println("================================================================");
        System.out.println("T_base calculado: " + String.format("%.3f", tBase) + " segundos por instancia");
        System.out.println("================================================================");
        System.out.println("Ver resumen completo en: " + OUTPUT_PATH + SUMMARY_FILE);
    }

    private static void writeTimeStats(PrintWriter writer, List<Double> times) {
        double mean = calculateMean(times);
        double min = calculateMin(times);
        double max = calculateMax(times);
        double stdDev = calculateStdDev(times, mean);
        double total = calculateSum(times);
        
        writer.println("  Promedio: " + String.format("%.3f", mean) + " segundos");
        writer.println("  Mínimo:   " + String.format("%.3f", min) + " segundos");
        writer.println("  Máximo:   " + String.format("%.3f", max) + " segundos");
        writer.println("  Desv.Est: " + String.format("%.3f", stdDev) + " segundos");
        writer.println("  Total:    " + String.format("%.3f", total) + " segundos");
    }

    // Métodos auxiliares para cálculos estadísticos
    private static double calculateMean(List<Double> values) {
        if (values.isEmpty()) return 0.0;
        return values.stream().mapToDouble(Double::doubleValue).average().orElse(0.0);
    }

    private static double calculateMin(List<Double> values) {
        if (values.isEmpty()) return 0.0;
        return values.stream().mapToDouble(Double::doubleValue).min().orElse(0.0);
    }

    private static double calculateMax(List<Double> values) {
        if (values.isEmpty()) return 0.0;
        return values.stream().mapToDouble(Double::doubleValue).max().orElse(0.0);
    }

    private static double calculateSum(List<Double> values) {
        if (values.isEmpty()) return 0.0;
        return values.stream().mapToDouble(Double::doubleValue).sum();
    }

    private static double calculateStdDev(List<Double> values, double mean) {
        if (values.size() <= 1) return 0.0;
        double variance = values.stream()
            .mapToDouble(v -> Math.pow(v - mean, 2))
            .sum() / (values.size() - 1);
        return Math.sqrt(variance);
    }

    /**
     * Guarda el baseline por instancia en un archivo CSV simple
     */
    private static void saveBaselinePerInstance() throws IOException {
        PrintWriter writer = new PrintWriter(
            new OutputStreamWriter(
                new FileOutputStream(OUTPUT_PATH + BASELINE_MAP_FILE), 
                StandardCharsets.UTF_8
            )
        );
        
        writer.println(BASELINE_MAP_HEADER);
        for (Map.Entry<String, Double> entry : baselinePerInstance.entrySet()) {
            // Usar Locale.US para asegurar punto decimal (no coma)
            writer.println(String.format(Locale.US, "%s,%.6f", entry.getKey(), entry.getValue()));
        }
        
        writer.close();
        try (PrintWriter hilos = new PrintWriter(new OutputStreamWriter(
                new FileOutputStream(OUTPUT_PATH + BASELINE_THREADS_FILE), StandardCharsets.UTF_8))) {
            hilos.println(cplexThreads());
        }
        System.out.println("Baseline por instancia guardado en: " + OUTPUT_PATH + BASELINE_MAP_FILE);
        System.out.println("Hilos de CPLEX del tiempo base: " + cplexThreads());
        System.out.println("Total instancias con baseline: " + baselinePerInstance.size());
    }
    
    /**
     * Carga el baseline por instancia desde el archivo CSV
     * Retorna un Map: nombre instancia -> tiempo baseline
     */
    public static Map<String, Double> loadBaselinePerInstance() {
        Map<String, Double> baselineMap = new HashMap<>();
        
        try {
            File baselineFile = new File(OUTPUT_PATH + BASELINE_MAP_FILE);
            if (!baselineFile.exists()) {
                System.err.println("ADVERTENCIA: Archivo de baseline por instancia no encontrado: " + 
                                baselineFile.getAbsolutePath());
                System.err.println("Asegúrate de ejecutar CplexBaselineRunner primero (FASE 1)");
                return baselineMap;
            }
            
            BufferedReader reader = new BufferedReader(
                new InputStreamReader(
                    new FileInputStream(baselineFile), 
                    StandardCharsets.UTF_8
                )
            );
            
            // Saltar encabezado
            String line = reader.readLine();
            if (line == null || !line.trim().equals(BASELINE_MAP_HEADER)) {
                reader.close();
                // Un tiempo base en segundos no sirve como presupuesto en ticks: se aborta
                // en vez de seguir con unidades mezcladas.
                throw new IllegalStateException("El tiempo base de " + baselineFile.getAbsolutePath()
                    + " no esta en ticks deterministas (encabezado esperado: " + BASELINE_MAP_HEADER
                    + "). Mida de nuevo el tiempo base en otra carpeta con EXPERIMENT_BASELINE_DIR.");
            }
            
            // Leer líneas de datos
            while ((line = reader.readLine()) != null) {
                line = line.trim();
                if (line.isEmpty()) continue;
                
                // Encontrar la PRIMERA coma (separador entre nombre y tiempo)
                // NOTA: Usamos la primera coma porque el tiempo puede tener comas decimales
                int firstCommaIndex = line.indexOf(',');
                if (firstCommaIndex < 0) continue;
                
                String instanceName = line.substring(0, firstCommaIndex).trim();
                String timeValueStr = line.substring(firstCommaIndex + 1).trim();
                
                try {
                    // Reemplazar coma decimal por punto si es necesario (formato europeo -> US)
                    timeValueStr = timeValueStr.replace(',', '.');
                    double baselineTime = Double.parseDouble(timeValueStr);
                    baselineMap.put(instanceName, baselineTime);
                } catch (NumberFormatException e) {
                    System.err.println("ADVERTENCIA: Error al parsear tiempo baseline para " + 
                                    instanceName + ": " + timeValueStr);
                }
            }
            
            reader.close();
            System.out.println("Baseline por instancia cargado: " + baselineMap.size() + " instancias");
            
        } catch (IOException e) {
            System.err.println("ERROR al cargar baseline por instancia: " + e.getMessage());
            e.printStackTrace();
        }
        
        return baselineMap;
    }
    
    /**
     * Obtiene el baseline para una instancia específica
     * Retorna null si no se encuentra
     */
    public static synchronized Double getBaselineForInstance(String instanceName) {
        if (baselinePerInstance.isEmpty()) {
            baselinePerInstance = loadBaselinePerInstance();
        }
        return baselinePerInstance.get(instanceName);
    }

    /**
     * Clase para almacenar resultados de una ejecución
     */
    private static class BaselineResult {
        double optimalValue;
        double solutionCost;
        double timeSeconds; // reloj de pared de toda la llamada (informativo)
        double detTicks;    // ticks deterministas de la resolucion: tiempo base del presupuesto
        String status; // "Optimal", "Feasible", "Timeout", "Failed", "Error"
        double gap;
    }
}

