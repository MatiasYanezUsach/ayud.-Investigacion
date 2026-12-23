# Análisis del experimento `out/results_v3_30gen`

Corridas leídas: B0 = 5, B10 = 5, B25 = 5, B50 = 5, B75 = 5, B100 = 5. Generaciones por corrida: [30]. Tiempo base: `out/baseline_v2` (total 484,197 s de pared, 898342,718 ticks).

## 1. Valores por ejecución (generación final)

| Condición | Ejec. | BestERP | AvgERP | BestHits | AvgHits | Gen 1.er mínimo | Llamadas | Ticks CPLEX | s pared CPLEX | Nodos | CplexTerminal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 1 | 0,0191311 | 0,947644 | 1 | 0,3947 | 16 | 0 | 0,0 | 0,0 | 23 | 0 |
| B0 | 2 | 0,0210399 | 2,467762 | 0 | 0,0270 | 25 | 0 | 0,0 | 0,0 | 22 | 0 |
| B0 | 3 | 0,0277936 | 2,792685 | 1 | 0,1667 | 28 | 0 | 0,0 | 0,0 | 26 | 0 |
| B0 | 4 | 0,0055716 | 1,965530 | 3 | 1,0000 | 30 | 0 | 0,0 | 0,0 | 28 | 0 |
| B0 | 5 | 0,0082929 | 1,326698 | 3 | 1,5946 | 25 | 0 | 0,0 | 0,0 | 24 | 0 |
| B10 | 1 | 0,0028605 | 1,981138 | 4 | 2,6765 | 14 | 37584 | 37905780,3 | 27461,7 | 24 | 3 |
| B10 | 2 | 0,0032206 | 2,166632 | 4 | 2,0286 | 28 | 32409 | 34741678,6 | 25055,9 | 28 | 2 |
| B10 | 3 | 0,0028839 | 1,876169 | 5 | 2,7941 | 29 | 21062 | 13474230,9 | 9846,0 | 43 | 4 |
| B10 | 4 | 0,0028605 | 2,287398 | 4 | 2,8378 | 1 | 25895 | 28026715,9 | 20388,1 | 35 | 1 |
| B10 | 5 | 0,0037749 | 1,121212 | 5 | 2,8571 | 15 | 30277 | 26933259,0 | 20012,0 | 35 | 7 |
| B25 | 1 | 0,0011857 | 3,177274 | 6 | 3,3125 | 7 | 37597 | 105957118,5 | 76251,8 | 40 | 5 |
| B25 | 2 | 0,0007966 | 1,454651 | 7 | 4,5789 | 14 | 36904 | 100416495,5 | 72121,7 | 26 | 3 |
| B25 | 3 | 0,0018169 | 1,843663 | 6 | 3,8611 | 18 | 44226 | 108136108,9 | 78696,7 | 33 | 7 |
| B25 | 4 | 0,0007966 | 1,133182 | 7 | 3,8000 | 6 | 35451 | 75916076,4 | 52884,7 | 23 | 4 |
| B25 | 5 | 0,0014686 | 2,581501 | 5 | 2,2333 | 14 | 22269 | 51628731,2 | 36541,2 | 18 | 1 |
| B50 | 1 | 0,0000000 | 2,934077 | 8 | 4,4516 | 9 | 19963 | 128674272,4 | 90909,3 | 22 | 3 |
| B50 | 2 | 0,0010204 | 2,519989 | 7 | 3,2353 | 13 | 33352 | 119785570,9 | 82787,0 | 33 | 4 |
| B50 | 3 | 0,0023688 | 0,705426 | 4 | 2,9512 | 13 | 32032 | 71594744,2 | 50288,1 | 26 | 7 |
| B50 | 4 | 0,0000000 | 2,099197 | 8 | 4,3548 | 4 | 30793 | 178133411,2 | 127302,7 | 19 | 2 |
| B50 | 5 | 0,0000000 | 3,233132 | 8 | 2,1053 | 9 | 17344 | 89123897,1 | 59665,1 | 14 | 1 |
| B75 | 1 | 0,0000000 | 0,353652 | 8 | 4,7222 | 17 | 32782 | 195798131,4 | 137743,4 | 15 | 3 |
| B75 | 2 | 0,0000000 | 1,042737 | 8 | 4,4194 | 21 | 21699 | 176505928,6 | 123480,2 | 26 | 2 |
| B75 | 3 | 0,0000000 | 2,897815 | 8 | 4,0303 | 8 | 28161 | 219407726,1 | 153408,3 | 13 | 1 |
| B75 | 4 | 0,0000000 | 2,414314 | 8 | 4,3750 | 8 | 31968 | 218673814,8 | 153517,1 | 20 | 1 |
| B75 | 5 | 0,0000000 | 1,843174 | 8 | 5,0625 | 8 | 38067 | 275220041,9 | 192667,5 | 17 | 4 |
| B100 | 1 | 0,0000000 | 1,292617 | 8 | 5,0909 | 14 | 23466 | 254622803,3 | 181932,4 | 26 | 2 |
| B100 | 2 | 0,0000000 | 1,789722 | 8 | 5,2105 | 4 | 37380 | 352061626,4 | 244474,7 | 33 | 2 |
| B100 | 3 | 0,0000000 | 2,062811 | 8 | 5,6562 | 2 | 37280 | 343518321,0 | 244178,9 | 33 | 3 |
| B100 | 4 | 0,0000000 | 3,271646 | 8 | 4,1944 | 30 | 37014 | 193453292,9 | 132639,0 | 23 | 10 |
| B100 | 5 | 0,0010204 | 2,661558 | 7 | 3,5135 | 11 | 38158 | 138397609,5 | 94538,2 | 21 | 8 |

## 2. Estadísticos descriptivos (Tablas 4.1, 4.2, 4.4, 4.5 y 4.7)

DE muestral (n − 1). Cuartiles por interpolación lineal, igual que en la tesis.

### BestERP final

| Condición | Media ± DE | Mediana | Q1-Q3 | Mín-Máx | IQR | CV |
|---|---|---|---|---|---|---|
| B0 | 0,016366 ± 0,009244 | 0,019131 | 0,008293-0,021040 | 0,005572-0,027794 | 0,012747 | 0,5648 |
| B10 | 0,003120 ± 0,000397 | 0,002884 | 0,002861-0,003221 | 0,002861-0,003775 | 0,000360 | 0,1271 |
| B25 | 0,001213 ± 0,000441 | 0,001186 | 0,000797-0,001469 | 0,000797-0,001817 | 0,000672 | 0,3635 |
| B50 | 0,000678 ± 0,001043 | 0,000000 | 0,000000-0,001020 | 0,000000-0,002369 | 0,001020 | 1,5394 |
| B75 | 0,000000 ± 0,000000 | 0,000000 | 0,000000-0,000000 | 0,000000-0,000000 | 0,000000 | n/d |
| B100 | 0,000204 ± 0,000456 | 0,000000 | 0,000000-0,000000 | 0,000000-0,001020 | 0,000000 | 2,2361 |

### AvgERP final

| Condición | Media ± DE | Mediana | Q1-Q3 | Mín-Máx | IQR | CV |
|---|---|---|---|---|---|---|
| B0 | 1,900064 ± 0,767983 | 1,965530 | 1,326698-2,467762 | 0,947644-2,792685 | 1,141064 | 0,4042 |
| B10 | 1,886510 ± 0,456596 | 1,981138 | 1,876169-2,166632 | 1,121212-2,287398 | 0,290462 | 0,2420 |
| B25 | 2,038054 ± 0,835179 | 1,843663 | 1,454651-2,581501 | 1,133182-3,177274 | 1,126849 | 0,4098 |
| B50 | 2,298364 ± 0,987947 | 2,519989 | 2,099197-2,934077 | 0,705426-3,233132 | 0,834880 | 0,4298 |
| B75 | 1,710338 ± 1,025868 | 1,843174 | 1,042737-2,414314 | 0,353652-2,897815 | 1,371577 | 0,5998 |
| B100 | 2,215671 ± 0,769858 | 2,062811 | 1,789722-2,661558 | 1,292617-3,271646 | 0,871835 | 0,3475 |

### BestHits final

| Condición | Media ± DE | Mediana | Q1-Q3 | Mín-Máx | IQR | CV |
|---|---|---|---|---|---|---|
| B0 | 1,6000 ± 1,3416 | 1,0000 | 1,0000-3,0000 | 0,0000-3,0000 | 2,0000 | 0,8385 |
| B10 | 4,4000 ± 0,5477 | 4,0000 | 4,0000-5,0000 | 4,0000-5,0000 | 1,0000 | 0,1245 |
| B25 | 6,2000 ± 0,8367 | 6,0000 | 6,0000-7,0000 | 5,0000-7,0000 | 1,0000 | 0,1349 |
| B50 | 7,0000 ± 1,7321 | 8,0000 | 7,0000-8,0000 | 4,0000-8,0000 | 1,0000 | 0,2474 |
| B75 | 8,0000 ± 0,0000 | 8,0000 | 8,0000-8,0000 | 8,0000-8,0000 | 0,0000 | 0,0000 |
| B100 | 7,8000 ± 0,4472 | 8,0000 | 8,0000-8,0000 | 7,0000-8,0000 | 0,0000 | 0,0573 |

### AvgHits final

| Condición | Media ± DE | Mediana | Q1-Q3 | Mín-Máx | IQR | CV |
|---|---|---|---|---|---|---|
| B0 | 0,636605 ± 0,652060 | 0,394737 | 0,166667-1,000000 | 0,027027-1,594595 | 0,833333 | 1,0243 |
| B10 | 2,638828 ± 0,348286 | 2,794118 | 2,676471-2,837838 | 2,028571-2,857143 | 0,161367 | 0,1320 |
| B25 | 3,557178 ± 0,867148 | 3,800000 | 3,312500-3,861111 | 2,233333-4,578947 | 0,548611 | 0,2438 |
| B50 | 3,419646 ± 0,990019 | 3,235294 | 2,951220-4,354839 | 2,105263-4,451613 | 1,403619 | 0,2895 |
| B75 | 4,521876 ± 0,389275 | 4,419355 | 4,375000-4,722222 | 4,030303-5,062500 | 0,347222 | 0,0861 |
| B100 | 4,733129 ± 0,863960 | 5,090909 | 4,194445-5,210527 | 3,513514-5,656250 | 1,016082 | 0,1825 |

### Corridas que igualan la referencia en las 8 instancias

| Condición | Corridas con BestERP = 0 | Corridas | Corridas con 8 hits |
|---|---|---|---|
| B0 | 0 | 5 | 0 |
| B10 | 0 | 5 | 0 |
| B25 | 0 | 5 | 0 |
| B50 | 3 | 5 | 3 |
| B75 | 5 | 5 | 5 |
| B100 | 4 | 5 | 4 |

## 3. Contrastes estadísticos

### 3.1 Normalidad (KS-Lilliefors, statsmodels, p por tabla)

| Condición | D | p | Conclusión (α = 0,05) |
|---|---|---|---|
| B0 | 0,218 | 0,6273 | No se rechaza normalidad |
| B10 | 0,324 | 0,0875 | No se rechaza normalidad |
| B25 | 0,227 | 0,5478 | No se rechaza normalidad |
| B50 | 0,342 | 0,0519 | No se rechaza normalidad |
| B75 | n/d | n/d | sin variación o sin statsmodels |
| B100 | 0,473 | 0,0010 | Se rechaza normalidad |

### 3.1b Shapiro-Wilk y contraste paramétrico de B0 frente a B10

| Condición | W | p |
|---|---|---|
| B0 | 0,932 | 0,6091 |
| B10 | 0,767 | 0,0421 |
| B25 | 0,908 | 0,4567 |
| B50 | 0,761 | 0,0376 |
| B75 | n/d | n/d |
| B100 | 0,552 | 0,0001 |

| Contraste B0 vs B10 | Estadístico | p |
|---|---|---|
| t de Welch (varianzas distintas) | t = 3,201; gl = 4,01 | 0,0327 |
| t de Student (varianzas iguales) | t = 3,201; gl = 8 | 0,0126 |
| Levene (igualdad de varianzas, mediana) | W = 6,677 | 0,0324 |

### 3.2 Mann-Whitney U bilateral, todos los pares (BestERP final)

`p asint.` es la aproximación normal con corrección de continuidad y de empates (la que reporta la tesis). `p exacto` es el valor exacto por permutación, válido con empates. Con n = 5 por condición el menor p exacto bilateral posible es 2/252 = 0,0079. A12 es la probabilidad de que una corrida de la primera condición tenga mayor error que una de la segunda.

| Par | U | p asint. | p exacto | p exacto (Holm, 15 pares) | A12 | Significativo sin corregir |
|---|---|---|---|---|---|---|
| B0 vs B10 | 25,0 | 0,0119 | 0,0079 | 0,1190 | 1,00 | Sí |
| B0 vs B25 | 25,0 | 0,0119 | 0,0079 | 0,1190 | 1,00 | Sí |
| B0 vs B50 | 25,0 | 0,0112 | 0,0079 | 0,1190 | 1,00 | Sí |
| B0 vs B75 | 25,0 | 0,0075 | 0,0079 | 0,1190 | 1,00 | Sí |
| B0 vs B100 | 25,0 | 0,0097 | 0,0079 | 0,1190 | 1,00 | Sí |
| B10 vs B25 | 25,0 | 0,0117 | 0,0079 | 0,1190 | 1,00 | Sí |
| B10 vs B50 | 25,0 | 0,0109 | 0,0079 | 0,1190 | 1,00 | Sí |
| B10 vs B75 | 25,0 | 0,0073 | 0,0079 | 0,1190 | 1,00 | Sí |
| B10 vs B100 | 25,0 | 0,0095 | 0,0079 | 0,1190 | 1,00 | Sí |
| B25 vs B50 | 18,0 | 0,2888 | 0,2778 | 1,0000 | 0,72 | No |
| B25 vs B75 | 25,0 | 0,0073 | 0,0079 | 0,1190 | 1,00 | Sí |
| B25 vs B100 | 23,0 | 0,0306 | 0,0238 | 0,1190 | 0,92 | Sí |
| B50 vs B75 | 17,5 | 0,1797 | 0,4444 | 1,0000 | 0,70 | No |
| B50 vs B100 | 15,5 | 0,5186 | 0,7222 | 1,0000 | 0,62 | No |
| B75 vs B100 | 15,0 | 0,4237 | 1,0000 | 1,0000 | 0,40 | No |

### 3.3 Contrastes globales y de tendencia

| Contraste | Estadístico | p |
|---|---|---|
| Kruskal-Wallis, 6 condiciones | H = 25,241 | 0,000125 |
| Kruskal-Wallis, 5 condiciones híbridas | H = 18,546 | 0,000965 |
| Spearman presupuesto vs BestERP, 30 corridas | ρ = -0,893 | 0,000000 |
| Spearman presupuesto vs BestERP, 25 corridas híbridas | ρ = -0,813 | 0,000001 |
| Spearman ticks de CPLEX vs BestERP, 25 corridas híbridas | ρ = -0,866 | 0,000000 |

## 4. Mejor individuo por condición (Tabla 4.6)

Regla: menor BestERP; si hay empate, la corrida que lo alcanza en la generación más temprana y, si persiste, la de menor número de ejecución.

| Condición | Ejec. | Gen | BestERP mín | BestHits | Llamadas | Ticks CPLEX (corrida) | s pared CPLEX (corrida) | Ejecuciones empatadas en el mínimo |
|---|---|---|---|---|---|---|---|---|
| B0 | 4 | 30 | 0,0055716 | 3 | 0 | 0,000 | 0,0 | 4 |
| B10 | 4 | 1 | 0,0028605 | 4 | 25895 | 28026715,943 | 20388,1 | 1, 4 |
| B25 | 4 | 6 | 0,0007966 | 7 | 35451 | 75916076,378 | 52884,7 | 2, 4 |
| B50 | 4 | 4 | 0,0000000 | 8 | 30793 | 178133411,231 | 127302,7 | 1, 4, 5 |
| B75 | 3 | 8 | 0,0000000 | 8 | 28161 | 219407726,125 | 153408,3 | 1, 2, 3, 4, 5 |
| B100 | 3 | 2 | 0,0000000 | 8 | 37280 | 343518320,996 | 244178,9 | 1, 2, 3, 4 |

## 5. Costo computacional de CPLEX (Tabla 4.8 y Sección 4.5)

El reloj del presupuesto es el tiempo determinista de CPLEX (ticks). Los segundos de pared son la suma de la columna `WallSeconds` de cada llamada, medidos con seis evaluaciones concurrentes.

| Condición | Llamadas | Ticks totales | s pared en CPLEX | Ticks por llamada | s pared por llamada |
|---|---|---|---|---|---|
| B0 | 0,0 ± 0,0 | 0 ± 0 | 0 ± 0 | 0,0 ± 0,0 | 0,000 ± 0,000 |
| B10 | 29445,4 ± 6296,8 | 28216333 ± 9427053 | 20553 ± 6763 | 938,4 ± 183,8 | 0,684 ± 0,131 |
| B25 | 35289,4 ± 8021,1 | 88410906 ± 24239103 | 63299 ± 18077 | 2488,8 ± 280,2 | 1,779 ± 0,220 |
| B50 | 26696,8 ± 7455,8 | 117462379 ± 40984715 | 82190 ± 30152 | 4639,2 ± 1710,4 | 3,236 ± 1,217 |
| B75 | 30535,4 ± 6073,4 | 217121129 ± 37038452 | 152163 ± 25858 | 7193,7 ± 845,4 | 5,041 ± 0,581 |
| B100 | 34659,6 ± 6271,9 | 256410731 ± 93046707 | 179553 ± 66756 | 7667,4 ± 3077,2 | 5,381 ± 2,236 |

### Uso del presupuesto por evaluación (individuo × instancia)

| Condición | Evaluaciones | % que llaman a CPLEX | Uso medio del presupuesto (%) | Uso mediano (%) | % que usa ≥ 99 % | % que sobrepasa el presupuesto | Uso máximo (%) | % de llamadas con 0 ticks |
|---|---|---|---|---|---|---|---|---|
| B10 | 41544 | 79,7 | 43,9 | 45,8 | 0,6 | 0,14 | 105,3 | 17,7 |
| B25 | 42456 | 78,8 | 47,9 | 53,6 | 0,1 | 0,02 | 100,7 | 12,3 |
| B50 | 42680 | 75,5 | 32,9 | 42,3 | 0,1 | 0,03 | 101,8 | 13,6 |
| B75 | 43256 | 77,4 | 37,9 | 43,7 | 0,0 | 0,00 | 95,9 | 12,2 |
| B100 | 41912 | 80,8 | 35,0 | 42,4 | 0,0 | 0,00 | 95,3 | 11,2 |

Los porcentajes de uso se calculan sobre las evaluaciones que hicieron al menos una llamada.

## 6. Convergencia (Figuras 4.5, 4.6, 4.10 y 4.11)

| Condición | BestERP medio Gen 1 | BestERP medio Gen 30 | Cruza 0,10 | Cruza 0,05 | Cruza 0,01 | Cruza 0,005 | Cruza 0,001 | AvgERP medio Gen 30 | Alzas locales de AvgERP |
|---|---|---|---|---|---|---|---|---|---|
| B0 | 0,191225 | 0,016366 | 4 | 9 | no | no | no | 1,900064 | 11 |
| B10 | 0,015474 | 0,003120 | 1 | 1 | 5 | 10 | no | 1,886510 | 13 |
| B25 | 0,014466 | 0,001213 | 1 | 1 | 4 | 4 | no | 2,038054 | 11 |
| B50 | 0,021978 | 0,000678 | 1 | 1 | 4 | 5 | 11 | 2,298364 | 12 |
| B75 | 0,010722 | 0,000000 | 1 | 1 | 2 | 5 | 7 | 1,710338 | 13 |
| B100 | 0,034763 | 0,000204 | 1 | 1 | 4 | 5 | 9 | 2,215671 | 13 |

Generación (1 a N) en que el promedio de las cinco corridas queda en el umbral o bajo él.

### Generación de la última mejora del mejor individuo, por corrida

| Condición | Generación por ejecución (1 a 5) | Media | Máxima |
|---|---|---|---|
| B0 | 16, 25, 28, 30, 25 | 24,8 | 30 |
| B10 | 14, 28, 29, 1, 15 | 17,4 | 29 |
| B25 | 7, 14, 18, 6, 14 | 11,8 | 18 |
| B50 | 9, 13, 13, 4, 9 | 9,6 | 13 |
| B75 | 17, 21, 8, 8, 8 | 12,4 | 21 |
| B100 | 14, 4, 2, 30, 11 | 12,2 | 30 |

### Soluciones incompletas y AvgERP sin penalización

Desde la corrección del error relativo, cada cliente sin visitar suma el costo máximo de la instancia, lo que eleva el AvgERP a valores mayores que 1. Se toma como incompleta toda evaluación con error relativo de 0,5 o más (criterio aproximado: un cliente sin visitar agrega cerca de 0,5).

| Condición | % de evaluaciones incompletas, Gen 1 | % de evaluaciones incompletas, Gen 30 | AvgERP de individuos completos, Gen 30 |
|---|---|---|---|
| B0 | 86,8 ± 3,4 | 31,5 ± 9,0 | 0,034566 ± 0,011599 |
| B10 | 68,8 ± 4,4 | 23,6 ± 9,4 | 0,018260 ± 0,010188 |
| B25 | 75,1 ± 5,2 | 23,3 ± 10,3 | 0,017363 ± 0,009951 |
| B50 | 74,2 ± 7,0 | 28,4 ± 13,6 | 0,022819 ± 0,019628 |
| B75 | 75,0 ± 4,2 | 21,9 ± 13,8 | 0,015258 ± 0,010439 |
| B100 | 73,2 ± 2,8 | 24,3 ± 7,3 | 0,011514 ± 0,008864 |

### Duración de cada corrida (primer y último registro de CPLEX)

| Condición | Horas por ejecución (1 a 5) | Total (h) | Media (h) | DE (h) |
|---|---|---|---|---|
| B10 | 1,91, 1,78, 0,72, 1,38, 1,31 | 7,1 | 1,42 | 0,47 |
| B25 | 4,96, 4,79, 5,02, 3,89, 2,71 | 21,4 | 4,27 | 0,99 |
| B50 | 6,36, 5,96, 3,45, 8,45, 4,97 | 29,2 | 5,84 | 1,84 |
| B75 | 9,75, 8,73, 10,80, 10,42, 13,15 | 52,8 | 10,57 | 1,64 |
| B100 | 12,38, 16,83, 16,33, 9,52, 7,20 | 62,3 | 12,45 | 4,20 |

## 7. Tiempo del mejor individuo por instancia (Tablas 4.9 y 4.10)

Evaluación registrada durante la evolución, en la generación en que apareció el mejor individuo. `Ticks` es el tiempo determinista de CPLEX; `s pared árbol` es el tiempo de pared de toda la evaluación del árbol en esa instancia (`MISPResults.out`), medido con seis evaluaciones concurrentes.

### Ticks de CPLEX del mejor individuo frente al tiempo base en ticks

| Instancia | Tiempo base (ticks) | B10 | B25 | B50 | B75 | B100 |
|---|---|---|---|---|---|---|
| 3C_20_50-02 | 79522,203 | 5249,694 | 14769,886 | 19800,903 | 30282,743 | 36670,087 |
| 3C_20_50-03 | 43188,301 | 1975,907 | 8554,311 | 9125,644 | 13781,583 | 17763,022 |
| 3C_20_66-01 | 8514,322 | 513,990 | 1379,413 | 111,141 | 2721,536 | 3765,597 |
| 3C_20_66-02 | 172527,774 | 9832,620 | 33223,689 | 38800,742 | 59948,490 | 73100,975 |
| 3C_20_66-03 | 184508,411 | 8125,251 | 32470,658 | 47770,934 | 66221,934 | 111730,330 |
| 3C_20_80-01 | 14289,996 | 821,521 | 1769,800 | 2858,293 | 4437,414 | 6050,154 |
| 3C_20_80-02 | 61232,382 | 3099,265 | 7080,959 | 15577,920 | 19116,690 | 32675,457 |
| 3C_20_80-03 | 334559,329 | 14058,251 | 53838,852 | 87884,481 | 132571,305 | 154544,399 |
| Total | 898342,718 | 43676,499 | 153087,568 | 221930,058 | 329081,695 | 436300,021 |
| Ganancia (%) |  | 95,1 | 83,0 | 75,3 | 63,4 | 51,4 |

### Tiempo de pared de la evaluación del árbol frente al tiempo base en segundos

| Instancia | Tiempo base (s) | B0 | B10 | B25 | B50 | B75 | B100 |
|---|---|---|---|---|---|---|---|
| 3C_20_50-02 | 43,209 | 0,008 | 3,287 | 8,535 | 15,410 | 21,895 | 21,653 |
| 3C_20_50-03 | 23,215 | 0,008 | 1,281 | 5,000 | 6,981 | 10,139 | 10,241 |
| 3C_20_66-01 | 5,217 | 0,007 | 0,410 | 0,979 | 0,092 | 2,175 | 2,403 |
| 3C_20_66-02 | 95,460 | 0,008 | 5,882 | 19,071 | 30,839 | 45,546 | 42,972 |
| 3C_20_66-03 | 96,741 | 0,008 | 4,518 | 17,821 | 36,526 | 47,165 | 61,592 |
| 3C_20_80-01 | 8,177 | 0,007 | 0,565 | 1,152 | 2,363 | 3,456 | 3,768 |
| 3C_20_80-02 | 34,229 | 0,008 | 1,897 | 4,040 | 12,132 | 14,358 | 19,160 |
| 3C_20_80-03 | 177,949 | 0,008 | 7,647 | 28,308 | 66,705 | 94,161 | 84,655 |
| Total | 484,197 | 0,062 | 25,487 | 84,906 | 171,048 | 238,895 | 246,444 |
| Ganancia (%) |  | 100,0 | 94,7 | 82,5 | 64,7 | 50,7 | 49,1 |

### Llamadas a CPLEX del mejor individuo por instancia

| Instancia | B10 | B25 | B50 | B75 | B100 |
|---|---|---|---|---|---|
| 3C_20_50-02 | 4 | 10 | 3 | 5 | 6 |
| 3C_20_50-03 | 3 | 6 | 3 | 3 | 3 |
| 3C_20_66-01 | 4 | 8 | 1 | 3 | 6 |
| 3C_20_66-02 | 6 | 10 | 7 | 8 | 9 |
| 3C_20_66-03 | 5 | 8 | 5 | 5 | 9 |
| 3C_20_80-01 | 5 | 6 | 1 | 3 | 6 |
| 3C_20_80-02 | 5 | 6 | 5 | 4 | 10 |
| 3C_20_80-03 | 5 | 8 | 6 | 8 | 8 |

### Error relativo del mejor individuo por instancia (%)

| Instancia | B0 | B10 | B25 | B50 | B75 | B100 |
|---|---|---|---|---|---|---|
| 3C_20_50-02 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_50-03 | 0,7273 | 0,7273 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_66-01 | 0,8163 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_66-02 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_66-03 | 0,9926 | 0,9926 | 0,6373 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_80-01 | 1,7888 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_80-02 | 0,0000 | 0,4362 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| 3C_20_80-03 | 0,1323 | 0,1323 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |

### Identificación de la evaluación usada

| Condición | Ejec. | Gen | Individuo | Individuos con ese BestERP en la generación | Registros de uso por instancia (máx.) |
|---|---|---|---|---|---|
| B0 | 4 | 30 | ec.gp.GPIndividual@793971906{1594739138} | 2 | 0 |
| B10 | 4 | 1 | ec.gp.GPIndividual@1755798613{1037791286} | 1 | 1 |
| B25 | 4 | 6 | ec.gp.GPIndividual@1374338491{262789211} | 1 | 1 |
| B50 | 4 | 4 | ec.gp.GPIndividual@695832466{1552555848} | 1 | 1 |
| B75 | 3 | 8 | ec.gp.GPIndividual@552120386{1358484643} | 1 | 1 |
| B100 | 3 | 2 | ec.gp.GPIndividual@1148285779{1102181741} | 1 | 1 |

### Mejor individuo de cada una de las 30 corridas: totales sobre las 8 instancias

Misma medición, aplicada al mejor individuo de cada corrida en la generación de su última mejora.

| Condición | Ejec. | Gen | BestERP | Llamadas | Ticks CPLEX | Ganancia en ticks (%) | s pared árbol | Ganancia en pared (%) | s pared dentro de CPLEX |
|---|---|---|---|---|---|---|---|---|---|
| B0 | 1 | 16 | 0,0191311 | 0 | 0,0 | 100,0 | 0,040 | 100,0 | 0,000 |
| B0 | 2 | 25 | 0,0210399 | 0 | 0,0 | 100,0 | 0,026 | 100,0 | 0,000 |
| B0 | 3 | 28 | 0,0277936 | 0 | 0,0 | 100,0 | 0,028 | 100,0 | 0,000 |
| B0 | 4 | 30 | 0,0055716 | 0 | 0,0 | 100,0 | 0,062 | 100,0 | 0,000 |
| B0 | 5 | 25 | 0,0082929 | 0 | 0,0 | 100,0 | 0,062 | 100,0 | 0,000 |
| B10 | 1 | 14 | 0,0028605 | 37 | 43676,5 | 95,1 | 34,575 | 92,9 | 34,471 |
| B10 | 2 | 28 | 0,0032206 | 43 | 65825,9 | 92,7 | 38,069 | 92,1 | 37,964 |
| B10 | 3 | 29 | 0,0028839 | 53 | 24464,8 | 97,3 | 15,546 | 96,8 | 15,380 |
| B10 | 4 | 1 | 0,0028605 | 37 | 43676,5 | 95,1 | 25,487 | 94,7 | 25,392 |
| B10 | 5 | 15 | 0,0037749 | 54 | 56862,3 | 93,7 | 45,467 | 90,6 | 45,338 |
| B25 | 1 | 7 | 0,0011857 | 61 | 192273,8 | 78,6 | 149,297 | 69,2 | 149,133 |
| B25 | 2 | 14 | 0,0007966 | 63 | 173747,4 | 80,7 | 134,969 | 72,1 | 134,736 |
| B25 | 3 | 18 | 0,0018169 | 52 | 173239,3 | 80,7 | 136,473 | 71,8 | 136,310 |
| B25 | 4 | 6 | 0,0007966 | 62 | 153087,6 | 83,0 | 84,906 | 82,5 | 84,771 |
| B25 | 5 | 14 | 0,0014686 | 42 | 109257,7 | 87,8 | 86,379 | 82,2 | 86,252 |
| B50 | 1 | 9 | 0,0000000 | 27 | 230887,4 | 74,3 | 181,081 | 62,6 | 180,946 |
| B50 | 2 | 13 | 0,0010204 | 60 | 243659,6 | 72,9 | 189,326 | 60,9 | 189,125 |
| B50 | 3 | 13 | 0,0023688 | 56 | 203011,2 | 77,4 | 139,225 | 71,2 | 139,054 |
| B50 | 4 | 4 | 0,0000000 | 31 | 221930,1 | 75,3 | 171,048 | 64,7 | 170,918 |
| B50 | 5 | 9 | 0,0000000 | 33 | 222291,9 | 75,3 | 150,307 | 69,0 | 150,190 |
| B75 | 1 | 17 | 0,0000000 | 55 | 475418,1 | 47,1 | 374,063 | 22,7 | 373,839 |
| B75 | 2 | 21 | 0,0000000 | 31 | 367400,4 | 59,1 | 284,252 | 41,3 | 284,089 |
| B75 | 3 | 8 | 0,0000000 | 39 | 329081,7 | 63,4 | 238,895 | 50,7 | 238,752 |
| B75 | 4 | 8 | 0,0000000 | 32 | 316858,2 | 64,7 | 246,264 | 49,1 | 246,141 |
| B75 | 5 | 8 | 0,0000000 | 55 | 475418,1 | 47,1 | 336,531 | 30,5 | 336,278 |
| B100 | 1 | 14 | 0,0000000 | 39 | 572181,7 | 36,3 | 446,143 | 7,9 | 445,896 |
| B100 | 2 | 4 | 0,0000000 | 57 | 457067,5 | 49,1 | 328,547 | 32,1 | 328,363 |
| B100 | 3 | 2 | 0,0000000 | 57 | 436300,0 | 51,4 | 246,444 | 49,1 | 246,240 |
| B100 | 4 | 30 | 0,0000000 | 67 | 476955,8 | 46,9 | 341,214 | 29,5 | 341,005 |
| B100 | 5 | 11 | 0,0010204 | 56 | 394358,1 | 56,1 | 241,781 | 50,1 | 241,543 |

### Ganancia frente a la resolución exacta, resumen por condición (5 corridas)

| Condición | Ganancia en ticks (%) media ± DE | Mín-Máx | Ganancia en pared (%) media ± DE | Mín-Máx |
|---|---|---|---|---|
| B0 | 100,0 ± 0,0 | 100,0-100,0 | 100,0 ± 0,0 | 100,0-100,0 |
| B10 | 94,8 ± 1,7 | 92,7-97,3 | 93,4 ± 2,4 | 90,6-96,8 |
| B25 | 82,2 ± 3,5 | 78,6-87,8 | 75,5 ± 6,3 | 69,2-82,5 |
| B50 | 75,0 ± 1,7 | 72,9-77,4 | 65,7 ± 4,3 | 60,9-71,2 |
| B75 | 56,3 ± 8,6 | 47,1-64,7 | 38,9 ± 12,0 | 22,7-50,7 |
| B100 | 48,0 ± 7,4 | 36,3-56,1 | 33,7 ± 17,3 | 7,9-50,1 |

## 8. Estructura de los árboles finales (Sección 4.7)

| Condición | Nodos (media ± DE) | Nodos mín-máx | CplexTerminal (media ± DE) | CplexTerminal mín-máx | Profundidad (media ± DE) |
|---|---|---|---|---|---|
| B0 | 24,6 ± 2,4 | 22-28 | 0,0 ± 0,0 | 0-0 | 5,0 ± 0,0 |
| B10 | 33,0 ± 7,3 | 24-43 | 3,4 ± 2,3 | 1-7 | 5,0 ± 0,0 |
| B25 | 28,0 ± 8,6 | 18-40 | 4,0 ± 2,2 | 1-7 | 5,0 ± 0,0 |
| B50 | 22,8 ± 7,2 | 14-33 | 3,4 ± 2,3 | 1-7 | 5,0 ± 0,0 |
| B75 | 18,2 ± 5,1 | 13-26 | 2,2 ± 1,3 | 1-4 | 5,0 ± 0,0 |
| B100 | 27,2 ± 5,6 | 21-33 | 5,0 ± 3,7 | 2-10 | 5,0 ± 0,0 |

### Árbol del mejor individuo de cada condición

**B0**, ejecución 4 (BestERP = 0,0055716, 28 nodos, 0 CplexTerminal):

```
(Equal (If_Then_Else (If_Then_Else NearestNeighbor NearestNeighbor BestMove) (If_Then_Else NearestNeighbor NearestNeighbor BestMove) BestMove) (While (If_Then_Else NearestNeighbor NearestNeighbor BestMove) (If_Then_Else (If_Then_Else NearestNeighbor NearestNeighbor BestMove) (While FarthestInsertion WorstMove) (If_Then_Else NearestNeighbor NearestNeighbor BestMove))))
```

**B10**, ejecución 4 (BestERP = 0,0028605, 35 nodos, 1 CplexTerminal):

```
(Or (While (If_Then_Else (And CplexTerminal BestMove) (Equal FarthestInsertion BestMove) (If_Then FarthestNeighbor WorstMove)) (And (And FarthestNeighbor FarthestNeighbor) (Equal NearestFirstNode NearestNeighbor))) (Equal (And (If_Then_Else FarthestNeighbor NearestNeighbor NearestInsertion) (Or WorstMove FarthestInsertion)) (If_Then (And FarthestFirstNode NearestNeighbor) (Equal FarthestNeighbor NearestInsertion))))
```

**B25**, ejecución 4 (BestERP = 0,0007966, 23 nodos, 4 CplexTerminal):

```
(Or (While (Equal (If_Then FarthestFirstNode FarthestNeighbor) (While NearestFirstNode NearestNeighbor)) (Or (And CplexTerminal CplexTerminal) (Equal FarthestInsertion BestMove))) (Or (And CplexTerminal CplexTerminal) (Equal FarthestInsertion BestMove)))
```

**B50**, ejecución 4 (BestERP = 0,0000000, 19 nodos, 2 CplexTerminal):

```
(If_Then_Else (If_Then NearestNeighbor (While (If_Then FarthestNeighbor BestMove) (Equal NearestInsertion NearestInsertion))) (While CplexTerminal (Or BestMove FarthestInsertion)) (If_Then_Else WorstMove FarthestFirstNode CplexTerminal))
```

**B75**, ejecución 3 (BestERP = 0,0000000, 13 nodos, 1 CplexTerminal):

```
(Or (Equal (While (Equal NearestNeighbor NearestInsertion) (And FarthestFirstNode WorstMove)) (While CplexTerminal BestMove)) FarthestFirstNode)
```

**B100**, ejecución 3 (BestERP = 0,0000000, 33 nodos, 3 CplexTerminal):

```
(Or (Equal (While (If_Then FarthestFirstNode FarthestNeighbor) (Or FarthestNeighbor NearestFirstNode)) (While (Equal CplexTerminal FarthestInsertion) (If_Then_Else FarthestFirstNode FarthestNeighbor FarthestFirstNode))) (And (If_Then (Or FarthestInsertion BestMove) (If_Then_Else FarthestInsertion BestMove FarthestNeighbor)) (If_Then (While CplexTerminal CplexTerminal) (While NearestNeighbor NearestInsertion))))
```

