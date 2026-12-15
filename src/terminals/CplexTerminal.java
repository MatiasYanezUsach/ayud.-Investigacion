package terminals;

import ec.EvolutionState;
import ec.Problem;
import ec.gp.ADFStack;
import ec.gp.GPData;
import ec.gp.GPIndividual;
import ec.gp.GPNode;
import ec.util.Parameter;
import model.PDPData;
import model.Terminal;

public class CplexTerminal extends GPNode {

    private static final long serialVersionUID = -2534468795456857335L;

    // ========== SISTEMA DE CONTROL DE PRESUPUESTO ==========
    // Unidad: ticks del tiempo determinista de CPLEX, tanto para el tiempo base de cada
    // instancia como para el limite y el consumo de cada llamada. No son segundos.
    // Variables estáticas para control de presupuesto de CPLEX por instancia
    private static double budgetPercentage = 0.0;   // Porcentaje del baseline de cada instancia (ej: 0.10 para 10%)

    /**
     * Estado del presupuesto de UNA evaluacion (un individuo sobre una instancia).
     * Cada hilo de evaluacion tiene el suyo: ECJ evalua un individuo completo en
     * un mismo hilo, de modo que el presupuesto, el tiempo consumido y el contador
     * de llamadas de una evaluacion no se mezclan con los de las que corren en
     * paralelo (evalthreads > 1).
     */
    private static final class BudgetState {
        double totalBudget = 0.0;        // Presupuesto total de CPLEX en ticks para la instancia actual
        double usedBudget = 0.0;         // Acumulador del presupuesto usado en la instancia actual
        int callCount = 0;               // Contador de llamadas a CPLEX en la instancia actual
        String currentInstanceName = ""; // Nombre de la instancia actual
    }

    private static final ThreadLocal<BudgetState> STATE = ThreadLocal.withInitial(BudgetState::new);

    // Candado de las estadisticas globales, compartidas por todos los hilos
    private static final Object STATS_LOCK = new Object();

    // Variables para estadísticas y logging
    private static double totalCplexTimeUsed = 0.0;     // Tiempo total de CPLEX usado en todas las instancias
    private static int totalCplexCalls = 0;              // Total de llamadas a CPLEX en todas las instancias
    private static double maxTimePerCall = 0.0;          // Tiempo máximo usado en una sola llamada
    private static double minTimePerCall = Double.MAX_VALUE; // Tiempo mínimo usado en una sola llamada

    /**
     * Configura el porcentaje del baseline que se usará como presupuesto
     * Este método es llamado desde PDPProblemEvo.setup()
     * El presupuesto real se calculará por instancia usando: baseline_instancia × porcentaje
     * 
     * @param percentage Porcentaje del baseline (ej: 0.10 para 10%, 0.25 para 25%, etc.)
     */
    public static void configureBudgetPercentage(double percentage) {
        budgetPercentage = percentage;
        System.out.println("CplexTerminal: Porcentaje de baseline configurado = " + 
                         String.format("%.1f", percentage * 100) + "%");
        System.out.println("El presupuesto se calculará por instancia como: baseline_instancia × " + 
                         String.format("%.1f", percentage * 100) + "%");
        
        // Resetear contadores globales
        resetGlobalStats();
    }
    
    /**
     * Método legacy para compatibilidad - ahora interpreta el valor como porcentaje
     * @deprecated Usar configureBudgetPercentage en su lugar
     */
    @Deprecated
    public static void configureBudget(double budget) {
        // Si el valor es <= 1.0, asumir que es un porcentaje (0.10 = 10%)
        // Si es > 1.0, asumir que es un valor fijo antiguo y advertir
        if (budget > 1.0) {
            System.err.println("ADVERTENCIA: Se recibió un valor de presupuesto fijo (" + budget + 
                             " segundos). El sistema ahora usa porcentaje del baseline por instancia.");
            System.err.println("Por favor, actualiza los archivos de parámetros para usar porcentajes (0.10, 0.25, etc.)");
        }
        configureBudgetPercentage(budget);
    }

    /**
     * Resetea el presupuesto para una nueva instancia
     * Calcula el presupuesto basado en el baseline de esa instancia específica
     * Debe llamarse al inicio de cada evaluación de instancia
     */
    public static void resetInstanceBudget(String instanceName) {
        BudgetState st = STATE.get();
        st.usedBudget = 0.0;
        st.callCount = 0;
        st.currentInstanceName = instanceName;
        
        // Sin presupuesto (B0) no hace falta el tiempo base
        if (budgetPercentage <= 0) {
            st.totalBudget = 0.0;
            return;
        }

        // Calcular presupuesto para esta instancia: baseline_instancia × porcentaje
        Double baselineTime = model.CplexBaselineRunner.getBaselineForInstance(instanceName);
        if (baselineTime != null) {
            st.totalBudget = baselineTime * budgetPercentage;
            //System.out.println("CplexTerminal: Instancia " + instanceName + 
            //                 " - Baseline: " + String.format("%.3f", baselineTime) + "s, " +
            //                 "Presupuesto (" + String.format("%.1f", budgetPercentage * 100) + "%): " + 
            //                 String.format("%.3f", totalBudget) + "s");
        } else {
            System.err.println("ADVERTENCIA: No se encontró baseline para instancia: " + instanceName);
            System.err.println("No se puede calcular presupuesto específico. Usando 0.0.");
            st.totalBudget = 0.0;
        }
    }

    /**
     * Resetea las estadísticas globales
     */
    public static void resetGlobalStats() {
        synchronized (STATS_LOCK) {
            totalCplexTimeUsed = 0.0;
            totalCplexCalls = 0;
            maxTimePerCall = 0.0;
            minTimePerCall = Double.MAX_VALUE;
        }
    }

    /**
     * Obtiene el presupuesto restante para la instancia actual
     */
    public static double getRemainingBudget() {
        BudgetState st = STATE.get();
        return Math.max(0.0, st.totalBudget - st.usedBudget);
    }

    /**
     * Calcula el límite de tiempo para la próxima llamada
     * Estrategia: Distribuir el presupuesto restante entre las llamadas restantes
     */
    private static double calculateTimeLimit() {
        double remainingBudget = getRemainingBudget();
        
        if (remainingBudget <= 0.0) {
            return 0.0; // Sin presupuesto disponible
        }
        
        // Estrategia de distribución:
        // Limitar cada llamada a un máximo del 40% del presupuesto restante
        // Esto permite múltiples llamadas estratégicas
        double limit = Math.min(remainingBudget, remainingBudget * 0.4);
        
        return limit;
    }

    /**
     * Registra el tiempo usado en una llamada a CPLEX
     */
    public static void registerTimeUsed(double timeUsedInTicks) {
        double timeUsedInSeconds = timeUsedInTicks; // nombre historico: el valor esta en ticks
        BudgetState st = STATE.get();
        st.usedBudget += timeUsedInSeconds;
        st.callCount++;

        synchronized (STATS_LOCK) {
            totalCplexCalls++;
            totalCplexTimeUsed += timeUsedInSeconds;
            if (timeUsedInSeconds > maxTimePerCall) {
                maxTimePerCall = timeUsedInSeconds;
            }
            if (timeUsedInSeconds < minTimePerCall) {
                minTimePerCall = timeUsedInSeconds;
            }
        }
    }

    /**
     * Obtiene estadísticas de uso de CPLEX para logging
     */
    public static String getUsageStats() {
        BudgetState st = STATE.get();
        synchronized (STATS_LOCK) {
            return String.format(
                "CPLEX Stats - Total Budget: %.2f ticks, Used: %.2f ticks (%.1f%%), Calls: %d, Avg/call: %.2f, Max/call: %.2f, Min/call: %.2f",
                st.totalBudget, st.usedBudget, (st.totalBudget > 0 ? (st.usedBudget / st.totalBudget) * 100 : 0),
                st.callCount, (st.callCount > 0 ? st.usedBudget / st.callCount : 0),
                maxTimePerCall, (minTimePerCall == Double.MAX_VALUE ? 0 : minTimePerCall)
            );
        }
    }

    /**
     * Obtiene estadísticas globales de uso de CPLEX
     */
    public static String getGlobalUsageStats() {
        synchronized (STATS_LOCK) {
            return String.format(
                "CPLEX Global Stats - Total Time Used: %.2f ticks, Total Calls: %d, Avg/call: %.2f ticks",
                totalCplexTimeUsed, totalCplexCalls,
                (totalCplexCalls > 0 ? totalCplexTimeUsed / totalCplexCalls : 0)
            );
        }
    }

    // Getters para estadísticas (útiles para análisis posterior)
    public static double getBudgetPercentage() { return budgetPercentage; }
    public static double getTotalBudget() { return STATE.get().totalBudget; }
    public static double getUsedBudget() { return STATE.get().usedBudget; }
    public static int getCallCount() { return STATE.get().callCount; }
    public static double getTotalCplexTimeUsed() { synchronized (STATS_LOCK) { return totalCplexTimeUsed; } }
    public static int getTotalCplexCalls() { synchronized (STATS_LOCK) { return totalCplexCalls; } }

    // ========== FIN SISTEMA DE CONTROL DE PRESUPUESTO ==========

    public String toString() { return "CplexTerminal"; }

    public void checkConstraints(
            final EvolutionState state, final int tree,
            final GPIndividual typicalIndividual, final Parameter individualBase) {
        super.checkConstraints(state, tree, typicalIndividual, individualBase);

        if (children.length != 0) {
            state.output.error("Incorrect number of children for node " + toStringForError() + " at " + individualBase);
        }
    }

    @Override
    public void eval(final EvolutionState state, final int thread,
                     final GPData input, final ADFStack stack,
                     final GPIndividual individual, final Problem problem) {

        PDPData pdpd = (PDPData) input;
        
        // Calcular el límite de tiempo para esta llamada
        double timeLimit = calculateTimeLimit();
        
        if (timeLimit <= 0.0) {
            // Sin presupuesto disponible, no ejecutar CPLEX
            pdpd.setResult(false);
            return;
        }
        
        // Ejecutar CPLEX con el límite calculado
        double timeUsed = Terminal.cplex_terminal_with_limit(
            pdpd.getInstance().getPdpInstance(), timeLimit);
        
        // Registrar el tiempo usado
        registerTimeUsed(timeUsed);
        
        // Registrar en el logger solo si está inicializado
        if (model.CplexUsageLogger.getInstance().isInitialized()) {
            model.CplexUsageLogger.getInstance().logCplexCall(
                timeLimit, 
                timeUsed, 
                getUsedBudget(), 
                getRemainingBudget(),
                pdpd.getInstance().getPdpInstance().getLastCplexWallSeconds()
            );
        }
        
        // El resultado ya fue establecido por cplex_terminal_with_limit
        pdpd.setResult(timeUsed > 0);
    }
}
