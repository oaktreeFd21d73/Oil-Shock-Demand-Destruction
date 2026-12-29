"""
Monte Carlo band for the Piecewise CPI Threshold Model (Equation 3).

The deterministic curve uses fixed coefficients. Here the two estimated
coefficients, alpha (linear pass-through) and beta (convex acceleration), are
treated as uncertain and drawn from lognormal distributions centered on the
calibrated values. The shaded band is the 5th to 95th percentile of the model
output across draws at each oil price. P_base and the $160 threshold are held
fixed because they are structural, not estimated.

Edit the PARAMETERS block, rerun, and it rewrites the band CSV and the chart.
Requires: numpy, matplotlib.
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
import matplotlib.font_manager as fm
import csv

# ----------------------------------------------------------------------
# PARAMETERS
# ----------------------------------------------------------------------
alpha0    = 0.02     # calibrated linear coefficient (pp per $/bbl)
beta0     = 0.003    # calibrated convexity coefficient (pp per ($/bbl)^2)
P_base    = 50.0     # $/bbl, fixed
threshold = 160.0    # $/bbl, fixed
CV_alpha  = 0.15     # coefficient of variation on alpha (15%)
CV_beta   = 0.20     # coefficient of variation on beta (20%)
N_DRAWS   = 10000    # number of Monte Carlo draws
SEED      = 42       # fixed for reproducibility
LOW, HIGH = 5, 95    # band percentiles (90% interval)

# ----------------------------------------------------------------------
# MODEL
# ----------------------------------------------------------------------
def cpi_curve(P, alpha, beta):
    dthr = alpha * (threshold - P_base)
    return np.where(P < threshold,
                    alpha * (P - P_base),
                    dthr + beta * (P - threshold) ** 2)

def lognormal_draws(mean, cv, n, rng):
    """Lognormal draws with the given mean and coefficient of variation."""
    sigma = np.sqrt(np.log(1.0 + cv ** 2))
    mu = np.log(mean) - 0.5 * sigma ** 2
    return rng.lognormal(mu, sigma, n)

# ----------------------------------------------------------------------
# SIMULATION
# ----------------------------------------------------------------------
rng = np.random.default_rng(SEED)
alpha_draws = lognormal_draws(alpha0, CV_alpha, N_DRAWS, rng)
beta_draws  = lognormal_draws(beta0,  CV_beta,  N_DRAWS, rng)

P = np.linspace(50, 200, 301)
curves = np.empty((N_DRAWS, P.size))
for i in range(N_DRAWS):
    curves[i] = cpi_curve(P, alpha_draws[i], beta_draws[i])

band_low  = np.percentile(curves, LOW,  axis=0)
band_high = np.percentile(curves, HIGH, axis=0)
band_med  = np.percentile(curves, 50,   axis=0)
baseline  = cpi_curve(P, alpha0, beta0)

# ----------------------------------------------------------------------
# BAND CSV (every $5 for a readable table)
# ----------------------------------------------------------------------
sample = np.arange(50, 201, 5.0)
with open(os.path.join(_DATA,"figure_a1_montecarlo_band.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Oil_Price_USD_bbl", "Baseline_CPI_pp", "Median_CPI_pp",
                f"P{LOW}_CPI_pp", f"P{HIGH}_CPI_pp"])
    for p in sample:
        w.writerow([f"{p:.0f}",
                    f"{float(cpi_curve(p, alpha0, beta0)):.4f}",
                    f"{float(np.percentile(cpi_curve(p, alpha_draws, beta_draws), 50)):.4f}",
                    f"{float(np.percentile(cpi_curve(p, alpha_draws, beta_draws), LOW)):.4f}",
                    f"{float(np.percentile(cpi_curve(p, alpha_draws, beta_draws), HIGH)):.4f}"])

# ----------------------------------------------------------------------
# CHART (grayscale, Times New Roman, 300 dpi)
# ----------------------------------------------------------------------
for fn in [os.path.join(_REPO,"fonts","Times_New_Roman.ttf"),
           os.path.join(_REPO,"fonts","TNR_Bold.ttf"),
           os.path.join(_REPO,"fonts","TNR_Italic.ttf")]:
    try:
        fm.fontManager.addfont(fn)
    except Exception:
        pass
plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix",
                     "text.color": "black", "axes.edgecolor": "black",
                     "axes.labelcolor": "black", "xtick.color": "black",
                     "ytick.color": "black"})

fig, ax = plt.subplots(figsize=(8, 5))
ax.fill_between(P, band_low, band_high, facecolor="#c9c9c9", alpha=0.9,
                label=f"{HIGH - LOW}% Monte Carlo band (P{LOW} to P{HIGH})")
ax.plot(P, baseline, color="black", ls="-", lw=2.5, label="Baseline calibration")
ax.plot(P, band_med, color="black", ls="--", lw=1.3, label="Monte Carlo median")
ax.axvline(threshold, color="black", ls=":", lw=1.5)
ax.annotate(f"${threshold:.0f} Threshold", xy=(threshold, alpha0 * (threshold - P_base)),
            xytext=(threshold + 8, 1.3), fontsize=9,
            arrowprops=dict(arrowstyle="->", color="black", lw=1.2))
ax.set_xlabel("Oil Price ($/barrel)")
ax.set_ylabel("Additional CPI Impact (percentage points)")
ax.set_title("Monte Carlo Uncertainty Band, Piecewise CPI Threshold Model\n"
             f"{N_DRAWS:,} draws, alpha CV {int(CV_alpha*100)}%, beta CV {int(CV_beta*100)}%",
             fontweight="bold", fontsize=10.5)
ax.legend(fontsize=9, loc="upper left")
ax.set_ylim(0, 10)
ax.grid(True, color="#cccccc", alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join(_FIG,"figure_a1_montecarlo.png"), dpi=300)
plt.close()

# ----------------------------------------------------------------------
# Console summary
# ----------------------------------------------------------------------
print(f"Draws: {N_DRAWS:,}, seed {SEED}")
print("Price   baseline   median    P5      P95")
for p in [100, 130, 160, 180, 200]:
    c = cpi_curve(p, alpha_draws, beta_draws)
    print(f"  ${p:>3}   {float(cpi_curve(p,alpha0,beta0)):6.2f}   "
          f"{np.percentile(c,50):6.2f}  {np.percentile(c,LOW):6.2f}  {np.percentile(c,HIGH):6.2f}")
print("Wrote figure5_montecarlo_band.csv and figure5_montecarlo_band.png")
