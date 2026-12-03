import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(9, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")

# free troposphere
ax.add_patch(Rectangle((0.3, 5.3), 9.4, 0.9, fc="#eef2f7", ec="none"))
ax.text(5, 5.75, r"Free troposphere   $C_{\mathrm{ft}}$", ha="center", va="center", color="#445")

# box (decoupled layer)
ax.add_patch(FancyBboxPatch((2.2, 2.0), 5.6, 2.2, boxstyle="round,pad=0.02",
             fc="#fdecea", ec="#b03a2e", lw=2, zorder=2))
ax.text(5, 3.55, "Strait box", ha="center", fontsize=13, fontweight="bold", color="#b03a2e")
ax.text(5, 3.0, r"$C(t)$  (GEM, Eulerian at the ship)", ha="center")
ax.text(5, 2.45, r"depth $H$ = 20 m when stagnant / fog", ha="center", fontsize=10, color="#555")

# H bracket
ax.annotate("", xy=(0.55, 2.0), xytext=(0.55, 4.2), arrowprops=dict(arrowstyle="<->", color="#555"))
ax.text(0.45, 3.1, r"$H$", ha="right", va="center", color="#555")

# surface
ax.add_patch(Rectangle((0.3, 1.2), 9.4, 0.8, fc="#d6eaf8", ec="none", zorder=0))
ax.text(9.6, 1.24, "sea ice / open water", ha="right", va="bottom", color="#1b4f72", fontsize=8.5, style="italic")

def arr(p0, p1, c, **kw):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=18, color=c, lw=2.2, **kw))

# advection along axis (weak)
arr((0.9, 3.1), (2.1, 3.1), "#1f77b4")
arr((7.9, 3.1), (9.6, 3.1), "#1f77b4")
ax.text(1.5, 3.4, r"$C_{\mathrm{in}}$", ha="center", color="#1f77b4")
ax.text(1.5, 2.85, "along-axis\nadvection", ha="center", va="top", fontsize=9, color="#1f77b4")
ax.text(8.75, 3.55, "$L$ = 500 km", ha="center", fontsize=9, color="#1f77b4")

# entrainment
arr((4.2, 5.3), (4.2, 4.25), "#7d3c98")
ax.text(3.95, 4.8, "entrainment\n" + r"$w_e$", ha="right", va="center", fontsize=9, color="#7d3c98")

# air-sea exchange (bidirectional)
ax.add_patch(FancyArrowPatch((7.2, 1.3), (7.2, 2.0), arrowstyle="<|-|>", mutation_scale=16, color="#e67e22", lw=2.2))
ax.text(7.4, 1.75, "air-sea\nexchange " + r"$F_{\mathrm{oc}}$", ha="left", va="center", fontsize=9, color="#e67e22")

# dry deposition (over sea ice)
arr((3.0, 2.0), (3.0, 1.3), "#1e8449")
ax.text(2.8, 1.65, "dry deposition\n" + r"$v_{d,\mathrm{ice}}\,\mathrm{SIC}$", ha="right", va="center",
        fontsize=9, color="#1e8449")

# enhanced removal (GEM loss, active in the stagnant-moist regime only)
ax.add_patch(FancyArrowPatch((4.9, 2.0), (4.9, 1.3), arrowstyle="-|>", mutation_scale=18,
                             color="#922b21", lw=2.2, ls="--"))
ax.text(5.1, 1.65, "enhanced removal\n" + r"$v_{\mathrm{rem}}\,\mathcal{S}(t)$", ha="left", va="center",
        fontsize=9, color="#922b21")

# equation
ax.text(5, 0.45,
 r"$\dfrac{dC}{dt}=\dfrac{U_{\mathrm{adv}}}{L}(C_{\mathrm{in}}-C)"
 r"+\dfrac{F_{\mathrm{oc}}}{H}-\dfrac{v_{d,\mathrm{ice}}\,\mathrm{SIC}+v_{\mathrm{rem}}\,\mathcal{S}(t)}{H}\,C"
 r"+\dfrac{w_e}{H}(C_{\mathrm{ft}}-C)$",
 ha="center", va="center", fontsize=12.5)
plt.tight_layout()
plt.savefig("../figures/fig_boxmodel_schematic.png", dpi=300, bbox_inches="tight")
plt.savefig("../figures/fig_boxmodel_schematic.pdf", bbox_inches="tight")
