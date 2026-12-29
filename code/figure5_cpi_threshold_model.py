"""
Figure 5 reproducibility script: Piecewise CPI Threshold Model (EQ3).

Self-contained. Edit the PARAMETERS block, rerun, and it rewrites both the
data table (CSV) and the chart (PNG). Built for a referee round where the
model behind Figure 5 may need adjustment and a redraw.

Model (Equation 3 in the paper):

    dCPI(P) = alpha * (P - P_base)                 if P <  threshold
    dCPI(P) = dCPI_thr + beta * (P - threshold)^2  if P >= threshold

where dCPI_thr = alpha * (threshold - P_base) is the cumulative impact at the
inflection point, so the two branches meet continuously there.

Requires: numpy, matplotlib (pandas optional, only for the CSV convenience).
"""

import numpy as np
import os
_HERE=os.path.dirname(os.path.abspath(__file__))
_REPO=os.path.dirname(_HERE)
_FIG=os.path.join(_REPO,'figures')
_DATA=os.path.join(_REPO,'data')

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv

# ----------------------------------------------------------------------
# PARAMETERS  (the only block a reviewer needs to touch)
# ----------------------------------------------------------------------
alpha     = 0.02    # pp per $/bbl : linear pass-through below threshold
beta      = 0.003   # pp per ($/bbl)^2 : convex acceleration above threshold
P_base    = 50.0    # $/bbl : price at which CPI impact is zero
threshold = 160.0   # $/bbl : regime-switch (inflection) price
P_MIN, P_MAX, STEP = 50.0, 200.0, 1.0   # price grid for the table and curve

# Derived: continuity constant at the inflection point
dCPI_thr = alpha * (threshold - P_base)   # = 2.2 pp at the paper's defaults

# ----------------------------------------------------------------------
# MODEL
# ----------------------------------------------------------------------
def cpi_threshold(P):
    """Piecewise CPI impact (pp). Accepts scalar or numpy array."""
    P = np.asarray(P, dtype=float)
    linear = alpha * (P - P_base)
    convex = dCPI_thr + beta * (P - threshold) ** 2
    return np.where(P < threshold, linear, convex)

def cpi_linear(P):
    """Linear counterfactual (no regime switch), for comparison."""
    P = np.asarray(P, dtype=float)
    return alpha * (P - P_base)

# ----------------------------------------------------------------------
# DATA TABLE
# ----------------------------------------------------------------------
grid = np.arange(P_MIN, P_MAX + STEP / 2, STEP)
rows = [("Oil_Price_USD_bbl", "Threshold_Model_CPI_pp", "Linear_Model_CPI_pp", "Regime")]
for P in grid:
    regime = "linear (below $%d)" % threshold if P < threshold else "convex (at/above $%d)" % threshold
    rows.append((f"{P:.0f}", f"{float(cpi_threshold(P)):.4f}", f"{float(cpi_linear(P)):.4f}", regime))

with open(os.path.join(_DATA,"figure5_cpi_threshold_data.csv"), "w", newline="") as f:
    csv.writer(f).writerows(rows)

# ----------------------------------------------------------------------
# CHART  (grayscale, Times New Roman if available, 300 dpi)
# ----------------------------------------------------------------------
try:
    import matplotlib.font_manager as fm
    for p in [os.path.join(_REPO,"fonts","Times_New_Roman.ttf"),
              "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"]:
        try:
            fm.fontManager.addfont(p)
        except Exception:
            pass
    plt.rcParams["font.family"] = "Times New Roman"
except Exception:
    plt.rcParams["font.family"] = "serif"
plt.rcParams.update({"mathtext.fontset": "stix", "text.color": "black",
                     "axes.edgecolor": "black", "axes.labelcolor": "black",
                     "xtick.color": "black", "ytick.color": "black"})

P = np.linspace(P_MIN, P_MAX, 500)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(P, cpi_linear(P), color="#8c8c8c", linestyle="--", linewidth=1.8, label="Linear Model")
ax.plot(P, cpi_threshold(P), color="black", linestyle="-", linewidth=2.5, label="Threshold CPI Model")
ax.axvline(x=threshold, color="black", linestyle=":", linewidth=1.5)
ax.annotate(f"${threshold:.0f} Threshold\n(Regime Switch)",
            xy=(threshold, dCPI_thr), xytext=(threshold + 10, 1.2),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="black", lw=1.2))
ax.fill_betweenx([0, 6], threshold, P_MAX, facecolor="#e8e8e8", alpha=0.7)
ax.text(175, 4.5, "Convex\nAcceleration\nRegime", fontsize=9, ha="center", fontstyle="italic")
ax.set_xlabel("Oil Price ($/barrel)")
ax.set_ylabel("Additional CPI Impact (percentage points)")
ax.set_title("Non-Linear CPI Pass-Through: Piecewise Threshold Model\n"
             rf"$\Delta CPI = \alpha(P-P_{{base}})$ if P<${threshold:.0f};  "
             rf"$\Delta CPI_{{{threshold:.0f}}} + \beta(P-{threshold:.0f})^2$ otherwise",
             fontweight="bold", fontsize=10.5)
ax.legend(fontsize=10)
ax.set_ylim(0, 6)
ax.grid(True, color="#cccccc", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(_FIG,"figure5_cpi_threshold_redraw.png"), dpi=300)
plt.close()

# ----------------------------------------------------------------------
# Console check at the anchor prices
# ----------------------------------------------------------------------
print("Anchor values from current parameters:")
for P in [50, 100, 130, 160, 180, 200]:
    print(f"  ${P:>3}:  threshold model = {float(cpi_threshold(P)):5.2f} pp   linear = {float(cpi_linear(P)):5.2f} pp")
print(f"\nContinuity at ${threshold:.0f}: dCPI_thr = {dCPI_thr:.2f} pp")
print("Wrote figure5_cpi_threshold_data.csv and figure5_cpi_threshold_redraw.png")
