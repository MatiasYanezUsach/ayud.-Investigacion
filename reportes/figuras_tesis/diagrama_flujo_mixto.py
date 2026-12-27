"""Figure 3.1 of the thesis: evaluation flow of a generated mixed algorithm.

The exact-terminal branch mirrors Algorithm 1 (budget control of the CPLEX
terminal) step by step, with the same names. Source of truth for the steps:
Tesis-Borrador/Capitulos/03_Capitulo3.tex (alg:budget-control) and
src/terminals/CplexTerminal.java.

Usage: python diagrama_flujo_mixto.py <output.png>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon

OUT = sys.argv[1]
W, H = 1236, 1390
WIDTH_MM = 166.0

plt.rcParams.update({
    "font.family": "Nimbus Sans",
    "mathtext.fontset": "custom",
    "mathtext.rm": "Nimbus Sans",
    "mathtext.it": "Nimbus Sans:italic",
    "mathtext.bf": "Nimbus Sans:bold",
    "mathtext.fallback": "cm",
})

FS = 8.4          # main text, pt
FS_SUB = 7.6      # secondary text, pt
LINE_H = 27       # line height in data units
TXT = "#1a1a1a"
EDGE = "#3d3d3d"
STY = {  # fill, stroke
    "ctl": ("#e3e3e3", "#5c5c5c"),
    "dec": ("#fde9b8", "#b98a13"),
    "exa": ("#dbe7f8", "#4a6fa5"),
    "heu": ("#d9ead3", "#5f9950"),
    "omi": ("#f6d3d0", "#b34a44"),
    "wht": ("#ffffff", "#5c5c5c"),
}

fig = plt.figure(figsize=(WIDTH_MM / 25.4, WIDTH_MM / 25.4 * H / W))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(-6, W + 6)
ax.set_ylim(H, 0)
ax.axis("off")


def node(kind, cx, cy, w, h, lines, shape="rect"):
    """lines: list of (text, style) with style 'b' bold, 'n' normal, 's' small."""
    fill, stroke = STY[kind]
    if shape == "rect":
        p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                           boxstyle="round,pad=0,rounding_size=9",
                           fc=fill, ec=stroke, lw=1.0, zorder=3)
    elif shape == "ellipse":
        p = Ellipse((cx, cy), w, h, fc=fill, ec=stroke, lw=1.0, zorder=3)
    else:
        p = Polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
                    closed=True, fc=fill, ec=stroke, lw=1.0, zorder=3)
    ax.add_patch(p)
    y = cy - LINE_H * (len(lines) - 1) / 2
    for text, style in lines:
        ax.text(cx, y, text, ha="center", va="center", color=TXT, zorder=4,
                fontsize=FS_SUB if style == "s" else FS,
                fontweight="bold" if style == "b" else "normal")
        y += LINE_H
    return dict(cx=cx, cy=cy, l=cx - w / 2, r=cx + w / 2, t=cy - h / 2, b=cy + h / 2)


def path(pts, arrow=True):
    xs, ys = zip(*pts)
    if arrow:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=EDGE, lw=1.0, zorder=2, solid_joinstyle="miter")
        ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.0,
                                    mutation_scale=9, shrinkA=0, shrinkB=0))
    else:
        ax.plot(xs, ys, color=EDGE, lw=1.0, zorder=2, solid_joinstyle="miter")


def label(x, y, text, ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=FS_SUB, style="italic", color="#444444", zorder=5)


SPINE, CTL_X, RX, RET_X, LANE_X, BUS_X = 345, 110, 792, 1097, 1206, 1228

# ---- spine -----------------------------------------------------------------
ini = node("ctl", SPINE, 49, 476, 90,
           [("Inicio", "b"), (r"instancia $i$, porcentaje $p$ y árbol del individuo", "s")], "ellipse")
init = node("exa", SPINE, 167, 440, 124,
            [(r"InicializarPresupuesto($i$, $p$)", "b"),
             (r"$T_{\mathrm{budget},i} \leftarrow \frac{p}{100} \cdot T_{\mathrm{baseline},i}$", "n"),
             (r"$\mathit{usedBudget} \leftarrow 0$", "n"),
             (r"$\mathit{callCount} \leftarrow 0$", "n")])
vac = node("wht", SPINE, 272, 400, 46, [(r"Partir de una solución vacía $\mathit{sol}$", "n")])
tom = node("ctl", SPINE, 352, 400, 66,
           [("Tomar el siguiente nodo del árbol", "b"), ("(en orden de ejecución)", "s")])
tip = node("dec", SPINE, 507, 230, 110, [("¿Tipo de", "b"), ("nodo?", "b")], "diamond")
fun = node("ctl", CTL_X, 665, 210, 112,
           [("Función de control", "b"), ("(condicional, ciclo", "s"), ("o lógica):", "s"), ("dirige el flujo", "s")])
heu = node("heu", SPINE, 665, 230, 112,
           [("Terminal heurístico:", "b"), ("aplica su operador", "s"), (r"y actualiza $\mathit{sol}$", "s")])

# ---- exact terminal: Algorithm 1, EjecutarTerminalCPLEX ---------------------
GX0, GX1, GY0, GY1 = 598, 1216, 6, 1222
ax.add_patch(FancyBboxPatch((GX0, GY0), GX1 - GX0, GY1 - GY0,
                            boxstyle="round,pad=0,rounding_size=12", fc="#f7f9fc",
                            ec=STY["exa"][1], lw=0.9, ls=(0, (4, 3)), zorder=1))
ax.text((GX0 + GX1) / 2, GY0 + 21, r"Terminal exacto: EjecutarTerminalCPLEX($i$, $\mathit{sol}$)",
        ha="center", va="center", fontsize=FS, fontweight="bold", color="#2f4a75", zorder=4)

BW = 372
r2 = node("exa", RX, 80, BW, 48,
          [(r"$\mathit{remaining} \leftarrow T_{\mathrm{budget},i} - \mathit{usedBudget}$", "n")])
r3 = node("exa", RX, 174, 290, 92, [(r"¿$\mathit{remaining} \leq 0$?", "n")], "diamond")
r4 = node("exa", RX, 268, BW, 48,
          [(r"$\mathit{timeLimit} \leftarrow 0{,}4 \times \mathit{remaining}$", "n")])
r1 = node("exa", RX, 402, BW, 170,
          [(r"¿Instancia ya óptima,", "s"), (r"$\mathit{sol}$ aún sin modificar, o llamada", "s"),
           ("anterior sin reemplazo ni", "s"), ("heurística posterior?", "s")], "diamond")
r5 = node("exa", RX, 547, BW, 66,
          [(r"Si $\mathit{sol}$ es completa: warm start $\mathit{sol}$", "n"), ("(MIPStart, esfuerzo SolveMIP)", "s")])
r6 = node("exa", RX, 639, BW, 66,
          [(r"$t_{\mathrm{used}} \leftarrow \mathrm{CPLEX}(i,\ \mathit{timeLimit},$", "n"),
           (r"máx. soluciones $= 2)$", "n")])
rn = node("exa", RX, 777, BW, 176,
          [("¿Solución de CPLEX", "n"), (r"de menor costo que $\mathit{sol}$, o $\mathit{sol}$", "n"),
           ("deja clientes sin visitar?", "n")], "diamond")
JOIN_Y = 886
r7 = node("exa", RX, 938, BW, 66,
          [(r"$\mathit{usedBudget} \leftarrow \mathit{usedBudget} + t_{\mathrm{used}}$", "n"),
           (r"$\mathit{callCount} \leftarrow \mathit{callCount} + 1$", "n")])
r8 = node("exa", RX, 1046, 260, 88, [(r"¿$t_{\mathrm{used}} > 0$?", "n")], "diamond")
top = node("exa", RX, 1160, 300, 56, [(r"Retornar $\top$", "b"), ("CPLEX se ejecutó", "s")])
RW = 196
b3 = node("omi", RET_X, 174, RW, 62, [(r"Retornar $\bot$", "b"), ("presupuesto agotado", "s")])
z1 = node("exa", RET_X, 402, RW, 62, [(r"$t_{\mathrm{used}} \leftarrow 0$", "n"), ("CPLEX no se ejecuta", "s")])
sn = node("exa", RET_X, 777, RW, 62, [(r"$\mathit{sol} \leftarrow$ solución", "n"), ("hallada por CPLEX", "n")])
b8 = node("omi", RET_X, 1046, RW, 46, [(r"Retornar $\bot$", "b")])

# ---- closing ----------------------------------------------------------------
MERGE_Y = 1250
ter = node("dec", SPINE, 1325, 270, 104, [("¿Terminó el", "b"), ("recorrido?", "b")], "diamond")
reg = node("wht", 745, 1325, 390, 76,
           [("Registrar métricas de la instancia:", "b"),
            (r"error relativo $e_i$, $\mathit{usedBudget}$ y $\mathit{callCount}$", "s")])
fin = node("ctl", 1100, 1325, 200, 72, [("Fin", "b"), ("de la instancia", "s")], "ellipse")

# ---- arrows -----------------------------------------------------------------
path([(SPINE, ini["b"]), (SPINE, init["t"])])
path([(SPINE, init["b"]), (SPINE, vac["t"])])
path([(SPINE, vac["b"]), (SPINE, tom["t"])])
path([(SPINE, tom["b"]), (SPINE, tip["t"])])
path([(tip["l"], tip["cy"]), (CTL_X, tip["cy"]), (CTL_X, fun["t"])]); label(170, tip["cy"] - 14, "control")
path([(SPINE, tip["b"]), (SPINE, heu["t"])]); label(SPINE + 12, tip["b"] + 24, "heurístico", "left")
path([(tip["r"], tip["cy"]), (584, tip["cy"]), (584, r2["cy"]), (r2["l"], r2["cy"])]); label(520, tip["cy"] - 14, "exacto")

path([(RX, r2["b"]), (RX, r3["t"])])
path([(r3["r"], r3["cy"]), (b3["l"], b3["cy"])]); label(968, r3["cy"] - 14, "sí")
path([(RX, r3["b"]), (RX, r4["t"])]); label(RX + 12, r3["b"] + 12, "no", "left")
path([(RX, r4["b"]), (RX, r1["t"])])
path([(r1["r"], r1["cy"]), (z1["l"], z1["cy"])]); label(975, r1["cy"] - 22, "sí")
path([(RX, r1["b"]), (RX, r5["t"])]); label(RX + 12, r1["b"] + 13, "no", "left")
path([(RX, r5["b"]), (RX, r6["t"])])
path([(RX, r6["b"]), (RX, rn["t"])])
path([(rn["r"], rn["cy"]), (sn["l"], sn["cy"])]); label(975, rn["cy"] - 22, "sí")
path([(RX, rn["b"]), (RX, r7["t"])]); label(RX + 12, rn["b"] + 13, "no", "left")
path([(z1["r"], z1["cy"]), (LANE_X, z1["cy"]), (LANE_X, JOIN_Y), (RX, JOIN_Y)], arrow=False)
path([(RET_X, sn["b"]), (RET_X, JOIN_Y)], arrow=False)
path([(RX, r7["b"]), (RX, r8["t"])])
path([(r8["r"], r8["cy"]), (b8["l"], b8["cy"])]); label(960, r8["cy"] - 14, "no")
path([(RX, r8["b"]), (RX, top["t"])]); label(RX + 12, r8["b"] + 13, "sí", "left")

path([(b3["r"], b3["cy"]), (BUS_X, b3["cy"]), (BUS_X, MERGE_Y), (SPINE, MERGE_Y)], arrow=False)
path([(RET_X, b8["b"]), (RET_X, MERGE_Y)], arrow=False)
path([(RX, top["b"]), (RX, MERGE_Y)], arrow=False)
path([(CTL_X, fun["b"]), (CTL_X, 775), (SPINE, 775)], arrow=False)
path([(SPINE, heu["b"]), (SPINE, ter["t"])])
for x, y in ((RX, MERGE_Y), (RET_X, MERGE_Y), (SPINE, MERGE_Y), (SPINE, 775), (RX, JOIN_Y), (RET_X, JOIN_Y)):
    ax.plot([x], [y], marker="o", ms=3.2, color=EDGE, zorder=5)

path([(ter["r"], ter["cy"]), (reg["l"], reg["cy"])]); label((ter["r"] + reg["l"]) / 2, ter["cy"] - 14, "sí")
path([(reg["r"], reg["cy"]), (fin["l"], fin["cy"])])
path([(ter["l"], ter["cy"]), (2, ter["cy"]), (2, tom["cy"]), (tom["l"], tom["cy"])]); label(150, ter["cy"] - 14, "no")

# ---- legend -----------------------------------------------------------------
LX, LY = 22, 880
entries = [("ctl", "Inicio, fin y control"), ("dec", "Decisión del recorrido"),
           ("heu", "Componente heurístico"), ("exa", "Componente exacto"),
           ("omi", r"Retorno $\bot$ sin ejecutar CPLEX")]
ax.add_patch(FancyBboxPatch((LX, LY), 336, 40 + 30 * len(entries),
                            boxstyle="round,pad=0,rounding_size=8", fc="white", ec="#bdbdbd", lw=0.7, zorder=3))
ax.text(LX + 14, LY + 21, "Leyenda", fontsize=FS_SUB, fontweight="bold", color=TXT, va="center", zorder=4)
for k, (kind, text) in enumerate(entries):
    y = LY + 50 + 30 * k
    ax.add_patch(FancyBboxPatch((LX + 14, y - 9), 26, 18, boxstyle="round,pad=0,rounding_size=4",
                                fc=STY[kind][0], ec=STY[kind][1], lw=0.8, zorder=4))
    ax.text(LX + 50, y, text, fontsize=7.2, color=TXT, va="center", zorder=4)

fig.savefig(OUT, dpi=600, facecolor="white")
