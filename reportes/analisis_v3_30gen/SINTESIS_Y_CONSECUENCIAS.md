# Síntesis del análisis y consecuencias para la tesis

Experimento: `out/results_v3_30gen` (30 generaciones, 5 ejecuciones por condición, población 50, semilla 20261215, reloj determinista de CPLEX, 6 hilos de evaluación y 2 de CPLEX). Terminó el 23-12-2026 a las 02:02, sin errores, con el presupuesto verificado en B10 a B100.

Todas las cifras salen de `INFORME_ANALISIS.md`, que genera `scripts/analisis/analisis_experimento.py` desde los registros crudos. Llamadas, ticks y mejor error se cruzaron contra `CplexUsage.statistics.txt` y `BestFitness.csv` en las 25 corridas híbridas: una sola diferencia, de 1,1 ticks sobre 275 millones, por redondeo.

## 1. Resultado principal

| Condición | BestERP final (media ± DE) | Corridas con BestERP = 0 | BestHits (media) | Ticks de CPLEX por corrida (media) | Duración del grupo |
|---|---|---|---|---|---|
| B0 | 0,016366 ± 0,009244 | 0 de 5 | 1,6 | 0 | menos de 1 min |
| B10 | 0,003120 ± 0,000397 | 0 de 5 | 4,4 | 28,2 millones | 7,1 h |
| B25 | 0,001213 ± 0,000441 | 0 de 5 | 6,2 | 88,4 millones | 21,4 h |
| B50 | 0,000678 ± 0,001043 | 3 de 5 | 7,0 | 117,5 millones | 29,2 h |
| B75 | 0,000000 ± 0,000000 | 5 de 5 | 8,0 | 217,1 millones | 52,8 h |
| B100 | 0,000204 ± 0,000456 | 4 de 5 | 7,8 | 256,4 millones | 62,3 h |

## 2. Primera parte de la hipótesis (B0 frente a B10): se sostiene

- Mann-Whitney U bilateral: U = 25, p = 0,0119 (aproximación normal, la que reporta la tesis); p exacto = 0,0079. Las cinco corridas de B10 quedan bajo las cinco de B0, sin traslape.
- El BestERP medio baja de 0,016366 a 0,003120, una reducción del 81 % (factor 5,2). En abril la reducción fue del 84 %.
- Costo: el mejor individuo de B10 usa 43 676 ticks sobre las 8 instancias, contra 898 343 de la resolución exacta: 4,9 %. En tiempo de pared son 25,487 s contra 484,197 s: 5,3 %. El mejor individuo de B0 tarda 0,062 s.
- Sobre las cinco corridas de B10, la ganancia frente a la resolución exacta es de 94,8 ± 1,7 % en ticks y 93,4 ± 2,4 % en pared.

**Cambio que hay que resolver en el texto.** La tesis justifica Mann-Whitney porque KS-Lilliefors rechaza normalidad en B0. Con los datos nuevos ya no la rechaza:

| Condición | KS-Lilliefors | Shapiro-Wilk |
|---|---|---|
| B0 | D = 0,218; p = 0,6273 | W = 0,932; p = 0,6091 |
| B10 | D = 0,324; p = 0,0875 | W = 0,767; p = 0,0421 |

Siguiendo el esquema tal como está escrito, correspondería una prueba paramétrica. El resultado no cambia: t de Welch = 3,201, gl = 4,01, p = 0,0327 (Levene rechaza igualdad de varianzas, p = 0,0324). Hay dos salidas defendibles: reportar la t de Welch, o mantener Mann-Whitney argumentando el tamaño de muestra (n = 5) y la desigualdad de varianzas, y no el rechazo de normalidad. En ambos casos la conclusión es la misma.

## 3. Segunda parte de la hipótesis (relación no monótona, presupuesto intermedio): hoy tiene más respaldo que en abril, con una salvedad

Evidencia a favor:
- La mejora se concentra en los presupuestos bajos. B10 frente a B25 también se separa por completo (U = 25, p exacto = 0,0079). Desde ahí las diferencias dejan de ser significativas: B25 frente a B50, p = 0,28; B50 frente a B75, p = 0,44; B50 frente a B100, p = 0,72; B75 frente a B100, p = 1,00.
- Aparece una inversión: B75 (0 en las cinco corridas) queda mejor que B100 (0,000204). En abril el promedio descendía "sin una sola inversión".
- El costo sí sigue creciendo: de B50 a B100 los ticks por corrida se multiplican por 2,2 y la duración del grupo pasa de 29,2 h a 62,3 h, sin ganancia de calidad demostrable.
- Mejora por punto de presupuesto: 0,001325 de B0 a B10; 0,000127 de B10 a B25; 0,000021 de B25 a B50; 0,000027 de B50 a B75; negativa de B75 a B100.

Salvedad que conviene declarar: hay **efecto techo**. Con estas 8 instancias de 20 clientes, la medida se satura en 0 desde B50, así que el experimento no puede distinguir B75 de B100. La evidencia apoya que un presupuesto intermedio basta para estas instancias; no demuestra que B100 sea peor.

## 4. Frases y cifras del Capítulo 4 y 5 que dejan de ser ciertas

| Lo que dice la tesis | Con los datos nuevos |
|---|---|
| B0: BestERP 0,062614 ± 0,054005; B10: 0,010228 ± 0,003716 | B0: 0,016366 ± 0,009244; B10: 0,003120 ± 0,000397 |
| KS-Lilliefors rechaza normalidad en B0 (D = 0,349; p = 0,0443) | No la rechaza (D = 0,218; p = 0,6273) |
| "B0 no alcanza nunca" el umbral 0,05; cruza 0,10 en la generación 22 | Cruza 0,10 en la generación 4 y 0,05 en la 9. No alcanza 0,01 |
| Ninguna corrida de B0 logra un hit | BestHits de B0: 1,6 ± 1,34; cuatro de cinco corridas logran al menos uno |
| Un único individuo con BestERP = 0 (B100, ejecución 2, generación 49) | 12 corridas llegan a 0: 3 en B50, 5 en B75 y 4 en B100 |
| El promedio desciende sin inversiones de B0 a B100 | Inversión entre B75 y B100 |
| El menor CV es el de B25 (0,2037) | El menor es B10 (0,1271). En B50 y B100 el CV se dispara por los ceros (1,54 y 2,24) y en B75 no está definido |
| BestHits cae en B50 frente a B25 | Crece de forma monótona hasta B75 (8,0) y baja apenas en B100 (7,8) |
| B75 hace más llamadas que B100; las llamadas crecen con el presupuesto | Sin tendencia: entre 26 700 y 35 300 llamadas por corrida en todas las condiciones |
| Contra 0,01: B100 cruza en la 6, B75 en la 8, B50 en la 17, B25 en la 19; B10 nunca | B75 en la 2; B25, B50 y B100 en la 4; B10 en la 5 |
| AvgERP con umbrales 0,20 y 0,30 | Ya no sirve así: ver punto 5 |
| Tabla 4.9: mejores individuos que no llaman a CPLEX en dos instancias; tiempo parcial que supera el tiempo base | Todos los mejores individuos llaman a CPLEX en las 8 instancias y ninguno supera el tiempo base en ticks |
| Tabla 4.10: B10 tarda 14,215 s, el 2,4 % de los 581,675 s exactos; B0 tarda 0,121 s | 25,487 s, el 5,3 % de 484,197 s; B0 tarda 0,062 s |
| Costo en segundos de CPU, que podía superar el tiempo de pared | Costo en ticks deterministas; ya no ocurre |

Lo que se mantiene: la duración media por llamada crece de forma monótona con el presupuesto (938, 2 489, 4 639, 7 194 y 7 667 ticks), y el costo total de B100 es unas 9 veces el de B10 (en abril, más de 8).

## 5. AvgERP: la medida cambió de escala

Desde la corrección que penaliza los clientes sin visitar, el AvgERP final queda entre 1,7 y 2,3 en todas las condiciones, sin relación con el presupuesto. Lo dominan las soluciones incompletas: entre el 69 y el 87 % de las evaluaciones en la generación 1 y del 22 a 32 % en la generación 30.

Si se calcula solo sobre los individuos con solución completa, el AvgERP final vuelve a ordenarse: 0,0346 en B0, 0,0183 en B10, 0,0174 en B25, 0,0228 en B50, 0,0153 en B75 y 0,0115 en B100. El criterio de "completa" es aproximado (error relativo menor que 0,5). Las Figuras 4.6 y 4.11 y su texto hay que rehacerlos con una de las dos lecturas.

## 6. Observaciones que conviene conocer antes de redactar

1. **Los presupuestos altos resuelven casi sin evolución.** En la generación 1 el BestERP medio de las condiciones híbridas ya está entre 0,011 y 0,035, contra 0,191 de B0. Varias corridas alcanzan su mejor valor de inmediato: B100 ejecución 3 en la generación 2, B50 ejecución 4 en la 4, y el mejor individuo de B10 ejecución 4 viene de la población inicial (generación 1). Un evaluador puede preguntar cuánto del resultado se debe a la evolución y cuánto al terminal.
2. **Empates en el mejor individuo.** En B75 las cinco corridas empatan en 0, en B100 cuatro y en B50 tres. La Tabla 4.6 necesita una regla de desempate explícita; la usada aquí es generación más temprana y luego menor número de ejecución.
3. **Individuos equivalentes entre corridas.** Las ejecuciones 1 y 4 de B10 tienen el mismo BestERP, las mismas 37 llamadas y los mismos 43 676,5 ticks; lo mismo pasa con las ejecuciones 1 y 5 de B75. Con el reloj determinista, dos árboles que hacen lo mismo dan cifras idénticas.
4. **Sobrepaso del presupuesto.** Ocurre en el 0,14 % de las evaluaciones de B10, 0,02 % en B25 y 0,03 % en B50, con un máximo de 105,3 % del presupuesto. En B75 y B100 no ocurre.
5. **Uso real del presupuesto.** Las evaluaciones que llaman a CPLEX usan en promedio entre el 33 y el 48 % de su presupuesto; casi ninguna lo agota.

## 7. Limitaciones a declarar

- 30 generaciones en lugar de 100. La última mejora ocurre en promedio entre las generaciones 10 y 17 en las condiciones híbridas, pero B0 sigue mejorando hasta el final (media 24,8).
- La comparación con abril no permite atribuir el cambio a una corrección en particular: cambiaron a la vez el cálculo del error, el reloj y el número de generaciones.
- Con n = 5 el menor p exacto posible es 0,0079. Ninguna comparación sobrevive a una corrección por comparaciones múltiples (Holm sobre los 15 pares da 0,119 como mínimo). El único contraste planificado es B0 frente a B10; el resto es descriptivo.
- El tiempo de pared del mejor individuo se midió durante la evolución, con seis evaluaciones concurrentes, mientras que el tiempo base se midió sin concurrencia. Los ticks no tienen ese problema.

## 8. Pendiente

- Re-evaluar los mejores individuos sin concurrencia (`run_reeval_mejores.bat`, unos 10 minutos) si se quiere un tiempo de pared limpio para la Tabla 4.10.
- Decidir cómo se justifica la prueba de B0 frente a B10 (punto 2).
- Decidir cómo se presenta el AvgERP (punto 5).
- Los dos reportes antiguos de tiempos (`generate_best_algorithm_time_report.py` y `generate_reeval_mejores_report.py`) siguen sin adaptarse a ticks. Las Tablas 4.9 y 4.10 ya salen del script nuevo, así que solo haría falta adaptar el segundo si se hace la re-evaluación.
