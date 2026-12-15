package model;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.*;

/**
 * Sistema de logging para registrar el uso detallado de CPLEX
 * durante los experimentos.
 * 
 * Registra:
 * - Cada llamada individual a CPLEX
 * - Tiempo usado por llamada
 * - Presupuesto usado vs asignado
 * - Estadísticas agregadas por individuo, generación y experimento
 * 
 * Los logs permiten analizar:
 * - ¿Cuántas veces se llamó CPLEX por algoritmo?
 * - ¿Cuánto presupuesto se utilizó realmente?
 * - ¿En qué momento del algoritmo se usa CPLEX?
 * - ¿Qué tan eficiente es el uso del presupuesto?
 */
public class CplexUsageLogger {

    private static CplexUsageLogger instance = null;
    private PrintWriter detailedLog = null;
    private PrintWriter summaryLog = null;
    private String outputPath = "";
    private int jobNumber = -1;
    
    // Estadísticas acumulativas del experimento completo
    private int totalIndividualsEvaluated = 0;
    private int totalCplexCalls = 0;
    private double totalCplexTimeUsed = 0.0;
    private double totalBudgetAssigned = 0.0;
    
    // Estadísticas por generación
    private Map<Integer, GenerationStats> generationStats = new HashMap<>();
    
    // Estadísticas de la evaluación actual. Cada hilo de evaluación lleva la suya:
    // con evalthreads > 1 se evalúan varios individuos a la vez y un único contexto
    // compartido atribuía llamadas al individuo o a la instancia de otro hilo.
    private final ThreadLocal<EvaluationStats> currentEvaluationByThread = new ThreadLocal<>();

    // Número correlativo de evaluación dentro del job; identifica las filas de una
    // misma evaluación aunque dos individuos tengan la misma estructura.
    private long evaluationCounter = 0;

    private CplexUsageLogger() {}

    /**
     * Obtiene la instancia singleton del logger
     */
    public static synchronized CplexUsageLogger getInstance() {
        if (instance == null) {
            instance = new CplexUsageLogger();
        }
        return instance;
    }
    
    /**
     * Verifica si el logger está inicializado
     */
    public boolean isInitialized() {
        return detailedLog != null && summaryLog != null;
    }

    /**
     * Inicializa el logger para un experimento
     */
    public synchronized void initialize(String outputPath, int jobNumber, double budget) {
        try {
            this.outputPath = outputPath;
            this.jobNumber = jobNumber;
            this.totalBudgetAssigned = budget;
            // Un job nuevo parte con sus estadísticas en cero
            this.totalIndividualsEvaluated = 0;
            this.totalCplexCalls = 0;
            this.totalCplexTimeUsed = 0.0;
            this.generationStats = new HashMap<>();
            this.evaluationCounter = 0;
            
            // Crear directorio si no existe
            File dir = new File(outputPath);
            dir.mkdirs();
            
            // Abrir archivo de log detallado
            detailedLog = new PrintWriter(
                new OutputStreamWriter(
                    new FileOutputStream(outputPath + "job." + jobNumber + ".CplexUsage.detailed.csv"), 
                    StandardCharsets.UTF_8
                )
            );
            
            // Escribir encabezado CSV del log detallado
            detailedLog.println("Timestamp,Generation,Individual,Instance,CallNumber,TimeLimit," +
                              "TimeUsed,BudgetUsed,BudgetRemaining,BudgetUtilization,EvalId,WallSeconds");
            detailedLog.flush();
            
            // Abrir archivo de log de resumen
            summaryLog = new PrintWriter(
                new OutputStreamWriter(
                    new FileOutputStream(outputPath + "job." + jobNumber + ".CplexUsage.summary.csv"), 
                    StandardCharsets.UTF_8
                )
            );
            
            // Escribir encabezado CSV del log de resumen
            summaryLog.println("Generation,Individual,Instance,BaselineTime,BudgetPercentage," +
                              "BudgetCalculated,TotalCalls,TotalTimeUsed,BudgetUtilization," +
                              "AvgTimePerCall,MaxTimePerCall,MinTimePerCall,EvalId");
            summaryLog.flush();
            
            System.out.println("CplexUsageLogger inicializado: " + outputPath);
            
        } catch (IOException e) {
            System.err.println("Error al inicializar CplexUsageLogger: " + e.getMessage());
            e.printStackTrace();
        }
    }

    /**
     * Inicia el registro de una nueva evaluación de individuo
     */
    public synchronized void startEvaluation(int generation, String individualId, double budgetAssigned) {
        EvaluationStats currentEvaluation = new EvaluationStats();
        currentEvaluation.evalId = ++evaluationCounter;
        currentEvaluationByThread.set(currentEvaluation);
        currentEvaluation.generation = generation;
        currentEvaluation.individualId = individualId;
        currentEvaluation.budgetAssigned = budgetAssigned;
        currentEvaluation.startTime = System.currentTimeMillis();
    }

    /**
     * Inicia el registro de una nueva instancia dentro de la evaluación actual
     */
    public synchronized void startInstance(String instanceName) {
        EvaluationStats currentEvaluation = currentEvaluationByThread.get();
        if (currentEvaluation != null) {
            currentEvaluation.currentInstance = instanceName;
            currentEvaluation.instanceCallCount = 0;
            currentEvaluation.instanceTimeUsed = 0.0;
            
            // Obtener baseline para esta instancia
            Double baseline = CplexBaselineRunner.getBaselineForInstance(instanceName);
            if (baseline != null) {
                currentEvaluation.instanceBaseline = baseline;
            } else {
                currentEvaluation.instanceBaseline = 0.0;
            }
        }
    }

    /**
     * Registra una llamada a CPLEX. Limite, tiempo usado y presupuesto van en ticks del
     * tiempo determinista de CPLEX; wallSeconds es el tiempo de pared de la resolucion
     * (informativo: depende de la carga de la maquina).
     */
    public synchronized void logCplexCall(double timeLimit, double timeUsed, 
                            double budgetUsed, double budgetRemaining, double wallSeconds) {
        EvaluationStats currentEvaluation = currentEvaluationByThread.get();
        if (currentEvaluation == null || detailedLog == null) {
            return;
        }
        
        currentEvaluation.totalCalls++;
        currentEvaluation.totalTimeUsed += timeUsed;
        currentEvaluation.instanceCallCount++;
        currentEvaluation.instanceTimeUsed += timeUsed;
        
        if (timeUsed > currentEvaluation.maxTimePerCall) {
            currentEvaluation.maxTimePerCall = timeUsed;
        }
        if (timeUsed < currentEvaluation.minTimePerCall) {
            currentEvaluation.minTimePerCall = timeUsed;
        }
        
        // Calcular utilización del presupuesto
        // Porcentaje usado del presupuesto de la instancia (tiempo base x porcentaje configurado)
        double instanceBudget = currentEvaluation.instanceBaseline * currentEvaluation.budgetAssigned;
        double utilization = (instanceBudget > 0) ?
            (budgetUsed / instanceBudget) * 100.0 : 0.0;
        
        // Escribir en log detallado
        String timestamp = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date());
        detailedLog.println(String.format(Locale.US, "%s,%d,%s,%s,%d,%.3f,%.3f,%.3f,%.3f,%.2f,%d,%.3f",
            timestamp,
            currentEvaluation.generation,
            currentEvaluation.individualId,
            currentEvaluation.currentInstance,
            currentEvaluation.instanceCallCount,
            timeLimit,
            timeUsed,
            budgetUsed,
            budgetRemaining,
            utilization,
            currentEvaluation.evalId,
            wallSeconds
        ));
        detailedLog.flush();
    }

    /**
     * Finaliza el registro de la instancia actual
     */
    public synchronized void endInstance() {
        EvaluationStats currentEvaluation = currentEvaluationByThread.get();
        if (currentEvaluation != null && summaryLog != null) {
            // Calcular estadísticas de la instancia
            double avgTime = (currentEvaluation.instanceCallCount > 0) ? 
                currentEvaluation.instanceTimeUsed / currentEvaluation.instanceCallCount : 0.0;
            
            double budgetUsed = currentEvaluation.instanceTimeUsed; // Tiempo usado en esta instancia
            double budgetCalculated = currentEvaluation.instanceBaseline * currentEvaluation.budgetAssigned;
            double utilization = (budgetCalculated > 0) ? 
                (budgetUsed / budgetCalculated) * 100.0 : 0.0;
            
            // Escribir en log de resumen (incluye baseline por instancia)
            summaryLog.println(String.format(Locale.US, "%d,%s,%s,%.3f,%.3f,%.3f,%d,%.3f,%.2f,%.3f,%.3f,%.3f,%d",
                currentEvaluation.generation,
                currentEvaluation.individualId,
                currentEvaluation.currentInstance,
                currentEvaluation.instanceBaseline,  // Baseline de esta instancia
                currentEvaluation.budgetAssigned,    // Porcentaje configurado
                budgetCalculated,                     // Presupuesto calculado (baseline × porcentaje)
                currentEvaluation.instanceCallCount,
                currentEvaluation.instanceTimeUsed,
                utilization,
                avgTime,
                currentEvaluation.maxTimePerCall,
                (currentEvaluation.minTimePerCall == Double.MAX_VALUE ? 0.0 : currentEvaluation.minTimePerCall),
                currentEvaluation.evalId
            ));
            summaryLog.flush();
        }
    }

    /**
     * Finaliza el registro de la evaluación actual
     */
    public synchronized void endEvaluation() {
        EvaluationStats currentEvaluation = currentEvaluationByThread.get();
        if (currentEvaluation == null) {
            return;
        }
        
        // Actualizar estadísticas globales
        totalIndividualsEvaluated++;
        totalCplexCalls += currentEvaluation.totalCalls;
        totalCplexTimeUsed += currentEvaluation.totalTimeUsed;
        
        // Actualizar estadísticas por generación
        int gen = currentEvaluation.generation;
        if (!generationStats.containsKey(gen)) {
            generationStats.put(gen, new GenerationStats());
        }
        GenerationStats genStats = generationStats.get(gen);
        genStats.individualsEvaluated++;
        genStats.totalCalls += currentEvaluation.totalCalls;
        genStats.totalTimeUsed += currentEvaluation.totalTimeUsed;
        
        currentEvaluationByThread.remove();
    }

    /**
     * Cierra los archivos de log y escribe estadísticas finales
     */
    public synchronized void close() {
        try {
            if (detailedLog != null) {
                detailedLog.close();
            }
            if (summaryLog != null) {
                summaryLog.close();
            }
            
            // Escribir estadísticas finales
            writeFinalStatistics();
            
        } catch (Exception e) {
            System.err.println("Error al cerrar CplexUsageLogger: " + e.getMessage());
        }
    }

    /**
     * Escribe las estadísticas finales del experimento
     */
    private void writeFinalStatistics() {
        try {
            PrintWriter statsWriter = new PrintWriter(
                new OutputStreamWriter(
                    new FileOutputStream(outputPath + "job." + jobNumber + ".CplexUsage.statistics.txt"), 
                    StandardCharsets.UTF_8
                )
            );
            
            statsWriter.println("================================================================");
            statsWriter.println("ESTADISTICAS DE USO DE CPLEX");
            statsWriter.println("Job: " + jobNumber);
            statsWriter.println("================================================================");
            statsWriter.println();
            
            statsWriter.println("ESTADISTICAS GLOBALES:");
            statsWriter.println("  Individuos evaluados:     " + totalIndividualsEvaluated);
            statsWriter.println("  Llamadas totales a CPLEX: " + totalCplexCalls);
            statsWriter.println("  Tiempo total usado:       " + String.format("%.3f", totalCplexTimeUsed) + " ticks");
            statsWriter.println("  Porcentaje configurado:   " + String.format("%.1f", totalBudgetAssigned * 100) + "% del baseline por instancia");
            statsWriter.println("  NOTA: El presupuesto se calcula por instancia como: baseline_instancia × " + 
                             String.format("%.1f", totalBudgetAssigned * 100) + "%");
            
            if (totalIndividualsEvaluated > 0) {
                double avgCallsPerInd = (double) totalCplexCalls / totalIndividualsEvaluated;
                double avgTimePerInd = totalCplexTimeUsed / totalIndividualsEvaluated;
                statsWriter.println("  Promedio llamadas/indiv:  " + String.format("%.2f", avgCallsPerInd));
                statsWriter.println("  Promedio tiempo/indiv:    " + String.format("%.3f", avgTimePerInd) + " ticks");
            }
            
            if (totalCplexCalls > 0) {
                double avgTimePerCall = totalCplexTimeUsed / totalCplexCalls;
                statsWriter.println("  Promedio tiempo/llamada:  " + String.format("%.3f", avgTimePerCall) + " ticks");
            }
            
            statsWriter.println();
            statsWriter.println("ESTADISTICAS POR GENERACION:");
            statsWriter.println(String.format("%-10s %-15s %-15s %-20s %-20s",
                "Gen", "Individuos", "Llamadas", "Tiempo Total (s)", "Prom. Tiempo/Indiv"));
            statsWriter.println("--------------------------------------------------------------------------------");
            
            List<Integer> sortedGens = new ArrayList<>(generationStats.keySet());
            Collections.sort(sortedGens);
            
            for (int gen : sortedGens) {
                GenerationStats stats = generationStats.get(gen);
                double avgTime = stats.individualsEvaluated > 0 ? 
                    stats.totalTimeUsed / stats.individualsEvaluated : 0.0;
                
                statsWriter.println(String.format("%-10d %-15d %-15d %-20.3f %-20.3f",
                    gen, stats.individualsEvaluated, stats.totalCalls, stats.totalTimeUsed, avgTime));
            }
            
            statsWriter.println();
            statsWriter.println("================================================================");
            
            statsWriter.close();
            
            System.out.println("Estadísticas de uso de CPLEX guardadas en: " + 
                             outputPath + "job." + jobNumber + ".CplexUsage.statistics.txt");
            
        } catch (IOException e) {
            System.err.println("Error al escribir estadísticas finales: " + e.getMessage());
        }
    }

    /**
     * Clase para almacenar estadísticas de una evaluación
     */
    private static class EvaluationStats {
        long evalId;
        int generation;
        String individualId;
        String currentInstance;
        double budgetAssigned;  // Porcentaje del baseline (ej: 0.10 para 10%)
        long startTime;
        
        int totalCalls = 0;
        double totalTimeUsed = 0.0;
        
        int instanceCallCount = 0;
        double instanceTimeUsed = 0.0;
        double instanceBaseline = 0.0;  // Baseline tiempo para la instancia actual
        
        double maxTimePerCall = 0.0;
        double minTimePerCall = Double.MAX_VALUE;
    }

    /**
     * Clase para almacenar estadísticas por generación
     */
    private static class GenerationStats {
        int individualsEvaluated = 0;
        int totalCalls = 0;
        double totalTimeUsed = 0.0;
    }
}

