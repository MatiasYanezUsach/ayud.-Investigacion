import model.FileIO;
import model.Instance;
import model.PDPInstance;
import model.PDPProblemEvo;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.Set;

/**
 * Pruebas de factibilidad de los terminales sobre las instancias del experimento.
 * Cada solución se revisa con un verificador propio, que no usa las estructuras
 * internas de PDPInstance (solo rutas, demandas, capacidad y matriz de costos).
 *
 * Uso: java PruebaFactibilidad [--cplex] instancia.txt [instancia.txt ...]
 * Termina con código 1 si alguna prueba falla.
 */
public class PruebaFactibilidad {

    private static final double TOL_COSTO = 0.5;
    // Límite de una llamada de prueba, en ticks deterministas de CPLEX (unos segundos de pared)
    private static final double LIMITE_TICKS = 9000.0;
    // Ticks que CPLEX puede pasarse de su límite antes de detenerse: lo habitual es menos
    // de 6, pero con un límite muy pequeño se ha visto un exceso de 96
    private static final double TOL_TICKS = 200.0;
    private static double mayorExceso = 0.0;
    private static int fallas = 0;
    private static int revisadas = 0;

    public static void main(String[] args) throws Exception {
        boolean conCplex = false;
        List<String> archivos = new ArrayList<>();
        for (String a : args) {
            if (a.equals("--cplex")) conCplex = true;
            else archivos.add(a);
        }
        if (archivos.isEmpty()) {
            System.err.println("Uso: java PruebaFactibilidad [--cplex] instancia.txt [...]");
            System.exit(2);
        }

        pruebaLecturaDeSolucionCplex();
        for (String archivo : archivos) {
            Instance inst = new Instance();
            FileIO.readFile(inst, archivo);
            PDPInstance base = inst.getPdpInstance();
            pruebaSecuenciasAleatorias(archivo, base);
            pruebaMovimiento(archivo, base, true);
            pruebaMovimiento(archivo, base, false);
            pruebaErrorRelativo(archivo, inst, base);
            if (conCplex) {
                pruebaCplex(archivo, base, inst.getOptimal());
                pruebaTiempoDeterminista(archivo, base);
            }
        }

        if (conCplex) {
            System.out.printf(Locale.US, "Mayor exceso sobre el limite de una llamada: %.3f ticks.%n", mayorExceso);
        }
        System.out.printf(Locale.US, "Soluciones revisadas: %d. Fallas: %d.%n", revisadas, fallas);
        System.exit(fallas == 0 ? 0 : 1);
    }

    // ---------------------------------------------------------------- pruebas

    /** Tras cada terminal de una secuencia aleatoria la solución debe ser factible. */
    private static void pruebaSecuenciasAleatorias(String archivo, PDPInstance base) {
        Random rnd = new Random(20261213L);
        int malas = 0;
        String ejemplo = null;
        for (int t = 0; t < 300; t++) {
            PDPInstance p = base.clone();
            StringBuilder traza = new StringBuilder();
            for (int paso = 0; paso < 60; paso++) {
                int h = rnd.nextInt(8);
                aplicar(p, h);
                traza.append(h);
                String error = revisar(p);
                revisadas++;
                if (error != null) {
                    malas++;
                    if (ejemplo == null) ejemplo = "secuencia " + traza + ": " + error;
                    break;
                }
            }
        }
        informar("secuencias aleatorias", archivo, malas, ejemplo);
    }

    /**
     * El error relativo debe castigar cada cliente sin visitar con cuatro veces el
     * mayor costo de la matriz, y no cambiar cuando la solución es completa.
     */
    private static void pruebaErrorRelativo(String archivo, Instance inst, PDPInstance base) {
        double mayor = 0;
        for (List<Float> fila : base.getCostMatrix()) {
            for (Float c : fila) mayor = Math.max(mayor, c);
        }
        int malas = 0;
        String ejemplo = null;
        PDPInstance p = base.clone();
        for (int paso = 0; paso <= 40; paso++) {
            int sinVisitar = p.getNotVisited().size();
            double esperado = Math.abs(inst.getOptimal() - (p.getTotalCost() + sinVisitar * 4 * mayor))
                    / inst.getOptimal();
            inst.setPdpInstance(p);
            double obtenido = PDPProblemEvo.Relative_Error(inst);
            revisadas++;
            if (Math.abs(obtenido - esperado) > 1e-6 * Math.max(1, esperado)) {
                malas++;
                if (ejemplo == null) {
                    ejemplo = sinVisitar + " clientes sin visitar: esperado " + esperado + ", obtenido " + obtenido;
                }
            }
            p.nearest_insertion();
        }
        inst.setPdpInstance(base);
        informar("error relativo con penalizacion", archivo, malas, ejemplo);
    }

    /**
     * best_move (o worst_move) debe dejar la reubicación factible de menor (mayor)
     * costo entre todas las de un cliente, o no cambiar nada si ninguna mejora (empeora).
     */
    private static void pruebaMovimiento(String archivo, PDPInstance base, boolean mejor) {
        Random rnd = new Random(mejor ? 7L : 11L);
        int malas = 0;
        String ejemplo = null;
        for (int t = 0; t < 200; t++) {
            PDPInstance p = base.clone();
            int pasos = 5 + rnd.nextInt(40);
            for (int paso = 0; paso < pasos; paso++) aplicar(p, rnd.nextInt(6));
            if (revisar(p) != null || p.getRoutes().size() < 2) continue;

            double esperado = extremoReubicacion(p, mejor);
            if (mejor) p.best_move(); else p.worst_move();
            revisadas++;
            String error = revisar(p);
            if (error == null && Math.abs(p.getTotalCost() - esperado) > TOL_COSTO) {
                error = String.format(Locale.US, "costo %.2f, esperado %.2f", p.getTotalCost(), esperado);
            }
            if (error != null) {
                malas++;
                if (ejemplo == null) ejemplo = error;
            }
        }
        informar(mejor ? "best_move" : "worst_move", archivo, malas, ejemplo);
    }

    /** Un valor 0,999999999995 en un arco de salida del depósito no debe borrar la ruta. */
    private static void pruebaLecturaDeSolucionCplex() {
        PDPInstance p = PDPInstance.createRandomPDP(5, 1);
        int n = p.getCostMatrix().size();
        double[][] x = new double[n][n];
        // rutas 0-1-2-0 y 0-3-4-0, con ruido numérico como el que devuelve CPLEX
        x[0][1] = 0.999999999995; x[1][2] = 1.0; x[2][0] = 1.000000000002;
        x[0][3] = 1.000000000002; x[3][4] = 0.999999999995; x[4][0] = 1.0;
        List<ArrayList<Integer>> rutas = p.transformSolutionToPDPFormat(x);
        Set<Integer> clientes = new HashSet<>();
        for (ArrayList<Integer> r : rutas) for (Integer v : r) if (v != 0) clientes.add(v);
        revisadas++;
        boolean mal = rutas.size() != 2 || clientes.size() != 4;
        informar("lectura de la solución de CPLEX", "(sintética)", mal ? 1 : 0, mal ? "rutas leídas: " + rutas : null);
    }

    /** La solución que deja CPLEX debe ser completa y factible leída hacia adelante. */
    private static void pruebaCplex(String archivo, PDPInstance base, double optimo) {
        Random rnd = new Random(3L);
        int malas = 0;
        String ejemplo = null;
        for (int t = 0; t < 6; t++) {
            PDPInstance p = base.clone();
            // t = 0: solución vacía; el resto, soluciones parciales o completas de las heurísticas
            int pasos = t == 0 ? 0 : 3 + rnd.nextInt(30);
            for (int paso = 0; paso < pasos; paso++) aplicar(p, rnd.nextInt(6));
            p.setLastChange(true);
            p.setCplexLastChange(true);
            p.cplex_terminal_with_limit(LIMITE_TICKS);
            revisadas++;
            String error = revisar(p);
            if (error == null && !p.getNotVisited().isEmpty() && pasos == 0) {
                error = "CPLEX no dejó solución completa desde la solución vacía";
            }
            if (error == null && p.getNotVisited().isEmpty() && p.getTotalCost() < optimo - TOL_COSTO) {
                error = String.format(Locale.US, "costo %.2f menor que el óptimo %.2f", p.getTotalCost(), optimo);
            }
            if (error != null) {
                malas++;
                if (ejemplo == null) ejemplo = error;
            }
        }
        informar("terminal CPLEX", archivo, malas, ejemplo);
    }

    /**
     * Con límite en ticks deterministas, la misma llamada sobre la misma solución debe
     * consumir los mismos ticks y dejar la misma solución, y no pasarse del límite.
     */
    private static void pruebaTiempoDeterminista(String archivo, PDPInstance base) {
        Random rnd = new Random(11L);
        double[] limites = {40.0, 400.0, 4000.0};
        int malas = 0;
        String ejemplo = null;
        for (int t = 0; t < 6; t++) {
            PDPInstance origen = base.clone();
            int pasos = t == 0 ? 0 : 3 + rnd.nextInt(30);
            for (int paso = 0; paso < pasos; paso++) aplicar(origen, rnd.nextInt(6));
            double limite = limites[t % limites.length];
            PDPInstance a = origen.clone();
            PDPInstance b = origen.clone();
            a.setLastChange(true);
            a.setCplexLastChange(true);
            b.setLastChange(true);
            b.setCplexLastChange(true);
            double ticksA = a.cplex_terminal_with_limit(limite);
            double ticksB = b.cplex_terminal_with_limit(limite);
            revisadas++;
            mayorExceso = Math.max(mayorExceso, ticksA - limite);
            String error = null;
            if (ticksA != ticksB) {
                error = "ticks distintos en dos llamadas iguales: " + ticksA + " y " + ticksB;
            } else if (a.getTotalCost() != b.getTotalCost() || !a.getRoutes().equals(b.getRoutes())) {
                error = "soluciones distintas en dos llamadas iguales";
            } else if (ticksA <= 0) {
                error = "la llamada no registró ticks";
            } else if (ticksA > limite + TOL_TICKS) {
                error = String.format(Locale.US, "usó %.3f ticks con límite %.3f", ticksA, limite);
            }
            if (error != null) {
                malas++;
                if (ejemplo == null) ejemplo = error;
            }
        }
        informar("tiempo determinista", archivo, malas, ejemplo);
    }

    // ------------------------------------------------------------ utilidades

    private static void aplicar(PDPInstance p, int h) {
        switch (h) {
            case 0: p.add_nearest_neighbor_last_node(); break;
            case 1: p.add_nearest_neighbor_first_node(); break;
            case 2: p.add_farthest_neighbor_last_node(); break;
            case 3: p.add_farthest_neighbor_first_node(); break;
            case 4: p.nearest_insertion(); break;
            case 5: p.farthest_insertion(); break;
            case 6: p.best_move(); break;
            default: p.worst_move(); break;
        }
    }

    private static void informar(String prueba, String archivo, int malas, String ejemplo) {
        String nombre = archivo.substring(archivo.lastIndexOf('/') + 1);
        if (malas == 0) {
            System.out.printf("OK     %-34s %s%n", prueba, nombre);
        } else {
            fallas += malas;
            System.out.printf("FALLA  %-34s %s: %d casos. Ejemplo: %s%n", prueba, nombre, malas, ejemplo);
        }
    }

    /** Verificador independiente. Devuelve null si la solución es válida. */
    private static String revisar(PDPInstance p) {
        int n = p.getCostMatrix().size();
        float q = p.getVehicleCapacity();
        boolean[] visto = new boolean[n];
        double costo = 0.0;

        for (ArrayList<Integer> ruta : p.getRoutes()) {
            if (ruta.size() < 2 || ruta.get(0) != 0 || ruta.get(ruta.size() - 1) != 0) {
                return "ruta mal formada " + ruta;
            }
            float carga = 0.0F;
            for (int i = 1; i < ruta.size() - 1; i++) {
                int v = ruta.get(i);
                if (v <= 0 || v >= n) return "nodo inválido en " + ruta;
                if (visto[v]) return "cliente " + v + " repetido";
                visto[v] = true;
                carga += p.getDeliveryQuantities().get(v - 1);
            }
            if (carga > q) return "carga " + carga + " > Q = " + q + " al salir del depósito en " + ruta;
            for (int i = 1; i < ruta.size() - 1; i++) {
                int v = ruta.get(i);
                carga += p.getPickupQuantities().get(v - 1) - p.getDeliveryQuantities().get(v - 1);
                if (carga > q + 1e-3) return "carga " + carga + " > Q = " + q + " tras el cliente " + v + " en " + ruta;
            }
            for (int i = 0; i < ruta.size() - 1; i++) {
                costo += p.getCostMatrix().get(ruta.get(i)).get(ruta.get(i + 1));
            }
        }

        for (int v = 1; v < n; v++) {
            boolean pendiente = p.getNotVisited().contains(v);
            if (visto[v] == pendiente) {
                return "cliente " + v + (visto[v] ? " en una ruta y también en no visitados" : " ausente de las rutas y de no visitados");
            }
        }
        if (Math.abs(costo - p.getTotalCost()) > TOL_COSTO) {
            return String.format(Locale.US, "costo guardado %.2f distinto del costo de las rutas %.2f", p.getTotalCost(), costo);
        }
        return null;
    }

    /** Menor (o mayor) costo alcanzable reubicando un cliente; el costo actual si ninguna reubicación sirve. */
    private static double extremoReubicacion(PDPInstance p, boolean mejor) {
        double extremo = costoDe(p, p.getRoutes());
        List<ArrayList<Integer>> rutas = p.getRoutes();
        for (int i = 0; i < rutas.size(); i++) {
            for (int j = 1; j < rutas.get(i).size() - 1; j++) {
                List<ArrayList<Integer>> sin = copiar(rutas);
                int v = sin.get(i).remove(j);
                if (sin.get(i).size() <= 2) sin.remove(i);
                for (int k = 0; k <= sin.size(); k++) {
                    List<ArrayList<Integer>> cand = copiar(sin);
                    if (k == sin.size()) {
                        ArrayList<Integer> nueva = new ArrayList<>();
                        nueva.add(0);
                        nueva.add(0);
                        cand.add(nueva);
                    }
                    ArrayList<Integer> destino = cand.get(k);
                    for (int l = 1; l < destino.size(); l++) {
                        destino.add(l, v);
                        if (factible(p, cand)) {
                            double c = costoDe(p, cand);
                            if (mejor ? c < extremo : c > extremo) extremo = c;
                        }
                        destino.remove(l);
                    }
                }
            }
        }
        return extremo;
    }

    private static List<ArrayList<Integer>> copiar(List<ArrayList<Integer>> rutas) {
        List<ArrayList<Integer>> copia = new ArrayList<>();
        for (ArrayList<Integer> r : rutas) copia.add(new ArrayList<>(r));
        return copia;
    }

    private static boolean factible(PDPInstance p, List<ArrayList<Integer>> rutas) {
        float q = p.getVehicleCapacity();
        for (ArrayList<Integer> ruta : rutas) {
            float carga = 0.0F;
            for (int i = 1; i < ruta.size() - 1; i++) carga += p.getDeliveryQuantities().get(ruta.get(i) - 1);
            if (carga > q) return false;
            for (int i = 1; i < ruta.size() - 1; i++) {
                int v = ruta.get(i);
                carga += p.getPickupQuantities().get(v - 1) - p.getDeliveryQuantities().get(v - 1);
                if (carga > q) return false;
            }
        }
        return true;
    }

    private static double costoDe(PDPInstance p, List<ArrayList<Integer>> rutas) {
        double costo = 0.0;
        for (ArrayList<Integer> ruta : rutas) {
            for (int i = 0; i < ruta.size() - 1; i++) {
                costo += p.getCostMatrix().get(ruta.get(i)).get(ruta.get(i + 1));
            }
        }
        return costo;
    }
}
