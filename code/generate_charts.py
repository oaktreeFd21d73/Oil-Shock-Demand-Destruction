"""
Chart generation (v5) - grayscale, Times New Roman, 300 dpi.

All model constants loaded from model_parameters.csv. Charts use only black,
grays, white fills, line-style and hatch differentiation (no color), to satisfy
journal exhibit requirements.

Requires: matplotlib, numpy
"""

import csv
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

# ----------------------------------------------------------------------
# Fonts: register real Times New Roman
# ----------------------------------------------------------------------
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')
for fn in ['Times_New_Roman.ttf', 'TNR_Bold.ttf', 'TNR_Italic.ttf']:
    p = os.path.join(FONT_DIR, fn)
    if os.path.exists(p):
        fm.fontManager.addfont(p)

plt.rcParams.update({
    'font.family': 'Times New Roman',
    'font.size': 11,
    'mathtext.fontset': 'stix',   # serif math that pairs with Times
    'axes.edgecolor': 'black',
    'axes.labelcolor': 'black',
    'text.color': 'black',
    'xtick.color': 'black',
    'ytick.color': 'black',
    'axes.titlecolor': 'black',
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'savefig.facecolor': 'white',
})

DPI = 300

# ----------------------------------------------------------------------
# Grayscale palette (light -> dark) and helpers
# ----------------------------------------------------------------------
GRAYS = ['#1a1a1a', '#4d4d4d', '#737373', '#969696', '#bdbdbd', '#d9d9d9', '#f0f0f0']
HATCHES = ['', '///', '...', 'xxx', '\\\\\\', '|||', '---']
LINE_STYLES = ['-', '--', '-.', ':']
MARKERS = ['o', 's', '^', 'D', 'v', 'p']

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DATA_DIR = os.path.join(REPO, 'data')
OUT_DIR = os.path.join(REPO, 'figures')
os.makedirs(OUT_DIR, exist_ok=True)


def load_params(path):
    P = {}
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            P.setdefault(row['equation_id'], {})[row['param_key']] = float(row['value'])
    return P


def load_csv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


P = load_params(os.path.join(DATA_DIR, 'model_parameters.csv'))


def safe_pow(base, exponent):
    return np.power(np.maximum(base, 0.0), exponent)


def cpi_threshold_model(price):
    p = P['EQ3']
    linear = p['alpha'] * (price - p['P_base'])
    convex = p['dCPI_160'] + p['beta'] * (price - p['threshold']) ** 2
    return np.where(price < p['threshold'], linear, convex)


def cpi_linear_model(price):
    p = P['EQ3']
    return p['alpha'] * (price - p['P_base'])


def gdp_destruction_model(price):
    p = P['EQ4']
    y_t = p['G0'] - p['delta'] * (p['threshold'] - p['P_base'])
    linear = p['G0'] - p['delta'] * (price - p['P_base'])
    collapse = y_t - p['kappa'] * (price - p['threshold']) ** 2
    return np.where(price < p['threshold'], linear, collapse)


def gdp_linear_model(price):
    p = P['EQ4']
    return p['G0'] - p['delta'] * (price - p['P_base'])


def integrated_cpi_model(price):
    p = P['EQ5']
    pi_t = (p['alpha'] * (p['threshold'] - p['P0'])
            + p['beta'] * (p['threshold'] - p['P0']) ** 2)
    convex = p['alpha'] * (price - p['P0']) + p['beta'] * (price - p['P0']) ** 2
    cooling = pi_t - p['gamma'] * safe_pow(price - p['threshold'], p['exponent'])
    return np.where(price < p['threshold'], convex, cooling)


def cost_push_only_model(price):
    p = P['EQ5']
    return p['alpha'] * (price - p['P0']) + p['beta'] * (price - p['P0']) ** 2


# ----------------------------------------------------------------------
# FIGURE 1 - Brent prices with regime bands (grayscale)
# ----------------------------------------------------------------------
z = P['ZONE']
brent = load_csv(os.path.join(DATA_DIR, 'brent_crude_annual.csv'))
years = [int(r['Year']) for r in brent]
prices = [float(r['Brent_Annual_Avg_USD_bbl']) for r in brent]

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(years, prices, color='black', linewidth=2, marker='o', markersize=5,
        markerfacecolor='black', label='Brent Crude (Annual Avg, $/bbl)')
ax.axhspan(z['dd_low'], z['dd_high'], facecolor='#bdbdbd', alpha=0.55,
           label=f"Demand Destruction Zone (${z['dd_low']:.0f}+)")
ax.axhspan(z['stress_low'], z['stress_high'], facecolor='#e0e0e0', alpha=0.8,
           label=f"Stress Zone (${z['stress_low']:.0f}-${z['stress_high']:.0f})")
ax.axhline(y=z['tvar_threshold'], color='black', linestyle='--', linewidth=1.5,
           label=f"Growth Destruction Threshold (${z['tvar_threshold']:.0f})")
ax.axhline(y=z['collapse_threshold'], color='black', linestyle=':', linewidth=1.8,
           label=f"Systemic Collapse (${z['collapse_threshold']:.0f})")
ax.set_xlabel('Year')
ax.set_ylabel('Price ($/barrel)')
ax.set_title('Brent Crude Oil Prices and Demand Destruction Thresholds', fontweight='bold')
ax.legend(fontsize=7.5, loc='upper left', framealpha=0.9)
ax.set_ylim(20, 175)
ax.grid(True, color='#cccccc', alpha=0.6)
ax.set_xticks(years)
ax.set_xticklabels([str(y) for y in years], rotation=45, fontsize=9)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart1_oil_prices.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 2 - Cross-country GDP elasticities (grayscale bars + hatch)
# ----------------------------------------------------------------------
el = load_csv(os.path.join(DATA_DIR, 'table1_gdp_elasticities.csv'))
countries = [r['Country'] for r in el]
elast = [float(r['Elasticity']) for r in el]
lo = [float(r['CI_Low']) for r in el]
hi = [float(r['CI_High']) for r in el]
err = [[abs(e - l) for e, l in zip(elast, lo)], [abs(h - e) for e, h in zip(elast, hi)]]

fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(countries, [abs(e) for e in elast], xerr=err,
               color='#8c8c8c', edgecolor='black', linewidth=0.8,
               error_kw={'ecolor': 'black', 'capsize': 4})
# China (largest) emphasized with darker fill
for i, b in enumerate(bars):
    b.set_facecolor(GRAYS[1] if abs(elast[i]) == max(abs(x) for x in elast) else '#a6a6a6')
ax.set_xlabel('|Oil Price Elasticity of GDP| (absolute value)')
ax.set_title('Oil Price Elasticity of GDP by Country\n(% GDP Change per 1% Oil Price Increase, 4-Quarter Horizon)',
             fontweight='bold', fontsize=11)
ax.invert_yaxis()
ax.grid(True, axis='x', color='#cccccc', alpha=0.6)
for i, v in enumerate(elast):
    ax.text(abs(v) + 0.003, i, f'{v:.3f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart2_gdp_elasticity.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 3 - CPI pass-through dynamics (grayscale, line styles + markers)
# ----------------------------------------------------------------------
quarters = np.arange(0, 9)
series = [
    ('Energy CPI (%)',   [1.5, 2.0, 2.3, 2.2, 2.1, 2.0, 1.9, 1.8, 1.7]),
    ('Headline CPI (pp)', [0.50, 0.70, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55]),
    ('Food CPI (%)',     [0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.28, 0.30]),
    ('Core CPI (%)',     [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.09, 0.10]),
]
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, (label, vals) in enumerate(series):
    ax.plot(quarters, vals, color='black', linestyle=LINE_STYLES[i % 4],
            marker=MARKERS[i % len(MARKERS)], markerfacecolor=GRAYS[i],
            markeredgecolor='black', linewidth=1.8, markersize=5, label=label)
ax.set_xlabel('Quarters After 10% Oil Price Shock')
ax.set_ylabel('Impact (% or percentage points)')
ax.set_title('Pass-Through of a 10% Oil Price Increase to CPI Components', fontweight='bold')
ax.legend(fontsize=9, framealpha=0.9)
ax.grid(True, color='#cccccc', alpha=0.6)
ax.set_xticks(quarters)
ax.set_xticklabels([f'Q{q}' for q in quarters])
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart3_inflation_passthrough.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 4 (chart7) - TVAR regime comparison (grayscale)
# ----------------------------------------------------------------------
e1, e2 = P['EQ1'], P['EQ2']
dP = np.linspace(0, 40, 100)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

y_r1 = e1['beta1'] * dP
y_r2 = e1['beta2'] * dP
ax1.plot(dP, y_r1, color='black', linestyle='--', linewidth=2.5,
         label=rf"Regime 1 ($\beta_1$ = {e1['beta1']}, P < \${e1['threshold']:.0f})")
ax1.plot(dP, y_r2, color='black', linestyle='-', linewidth=2.5,
         label=rf"Regime 2 ($\beta_2$ = {e1['beta2']}, P $\geq$ \${e1['threshold']:.0f})")
ax1.fill_between(dP, y_r1, y_r2, facecolor='#d9d9d9', alpha=0.6)
ax1.text(25, -1.8, r'$|\beta_2| \gg |\beta_1|$' + '\nGrowth collapse\namplification',
         fontsize=9, ha='center', fontstyle='italic')
ax1.set_xlabel(r'$\Delta P_{oil}$ (%)')
ax1.set_ylabel('GDP Growth Impact (pp)')
ax1.set_title('TVAR: Regime-Dependent\nGDP Response', fontweight='bold', fontsize=11)
ax1.legend(fontsize=8, framealpha=0.9)
ax1.grid(True, color='#cccccc', alpha=0.6)
ax1.axhline(y=0, color='black', linewidth=0.6)

cpi_r1 = e2['phi1'] * dP
cpi_r2 = e2['phi2'] * dP ** 2 + e2['gamma_t']
ax2.plot(dP, cpi_r1, color='black', linestyle='--', linewidth=2.5, label=r'Regime 1: $\phi_1 \Delta P$ (linear)')
ax2.plot(dP, cpi_r2, color='black', linestyle='-', linewidth=2.5, label=r'Regime 2: $\phi_2 (\Delta P)^2 + \gamma$ (quadratic)')
ax2.fill_between(dP, cpi_r1, cpi_r2, where=cpi_r2 > cpi_r1, facecolor='#d9d9d9', alpha=0.6)
ax2.set_xlabel(r'$\Delta P_{oil}$ (%)')
ax2.set_ylabel('CPI Impact (pp)')
ax2.set_title('TVAR: Regime-Dependent\nCPI Response', fontweight='bold', fontsize=11)
ax2.legend(fontsize=8, framealpha=0.9)
ax2.grid(True, color='#cccccc', alpha=0.6)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart7_tvar_regimes.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 5 (chart4) - Piecewise CPI threshold model (grayscale)
# ----------------------------------------------------------------------
e3 = P['EQ3']
price = np.linspace(50, 200, 500)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(price, cpi_linear_model(price), color='#8c8c8c', linestyle='--', linewidth=1.8, label='Linear Model')
ax.plot(price, cpi_threshold_model(price), color='black', linestyle='-', linewidth=2.5, label='Threshold CPI Model')
ax.axvline(x=e3['threshold'], color='black', linestyle=':', linewidth=1.5)
ax.annotate(f"\\${e3['threshold']:.0f} Threshold\n(Regime Switch)",
            xy=(e3['threshold'], e3['dCPI_160']), xytext=(e3['threshold'] + 10, 1.2),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='black', lw=1.2))
ax.fill_betweenx([0, 6], e3['threshold'], 200, facecolor='#e8e8e8', alpha=0.7)
ax.text(175, 4.5, 'Convex\nAcceleration\nRegime', fontsize=9, ha='center', fontstyle='italic')
ax.set_xlabel('Oil Price ($/barrel)')
ax.set_ylabel('Additional CPI Impact (percentage points)')
ax.set_title('Non-Linear CPI Pass-Through: Piecewise Threshold Model\n'
             rf"$\Delta CPI = \alpha(P-P_{{base}})$ if P<\${e3['threshold']:.0f};  "
             rf"$\Delta CPI_{{{e3['threshold']:.0f}}} + \beta(P-{e3['threshold']:.0f})^2$ otherwise",
             fontweight='bold', fontsize=10.5)
ax.legend(fontsize=10, framealpha=0.9)
ax.set_ylim(0, 6)
ax.grid(True, color='#cccccc', alpha=0.6)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart4_cpi_threshold.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 6 (chart5) - Piecewise GDP growth destruction (grayscale)
# ----------------------------------------------------------------------
e4 = P['EQ4']
price = np.linspace(60, 200, 500)
y_thresh = e4['G0'] - e4['delta'] * (e4['threshold'] - e4['P_base'])
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(price, gdp_linear_model(price), color='#8c8c8c', linestyle='--', linewidth=1.8, label='Linear Drag Model')
ax.plot(price, gdp_destruction_model(price), color='black', linestyle='-', linewidth=2.5, label='Piecewise Growth Destruction Model')
ax.axvline(x=e4['threshold'], color='black', linestyle='--', linewidth=1.5)
ax.axhline(y=0, color='black', linewidth=0.8)
ax.fill_betweenx([-3, 4], e4['threshold'], 200, facecolor='#e8e8e8', alpha=0.7)
ax.annotate(f"\\${e4['threshold']:.0f} Threshold\n(Quadratic Collapse)",
            xy=(e4['threshold'], y_thresh), xytext=(100, 0.5),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='black', lw=1.2))
ax.text(170, -1.5, 'Growth\nDestruction\nZone', fontsize=10, ha='center', fontstyle='italic')
ax.set_xlabel('Oil Price ($/barrel)')
ax.set_ylabel('GDP Growth Rate (%)')
ax.set_title('Non-Linear GDP Response: Piecewise Growth Destruction Model\n'
             rf"$y = G_0 - \delta(P - P_{{base}})$ if P<\${e4['threshold']:.0f};  "
             rf"$y({e4['threshold']:.0f}) - \kappa(P-{e4['threshold']:.0f})^2$ otherwise",
             fontweight='bold', fontsize=10.5)
ax.legend(fontsize=10, framealpha=0.9)
ax.set_ylim(-3, 4)
ax.grid(True, color='#cccccc', alpha=0.6)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart5_gdp_destruction.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 7 (chart6) - Integrated CPI model (grayscale)
# ----------------------------------------------------------------------
e5 = P['EQ5']
price = np.linspace(60, 200, 500)
pi_int = integrated_cpi_model(price)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(price, cost_push_only_model(price), color='#8c8c8c', linestyle='--', linewidth=1.8,
        label='Pure Cost-Push (no cooling)')
ax.plot(price, pi_int, color='black', linestyle='-', linewidth=2.5,
        label='Integrated Model (with demand destruction cooling)')
ax.axvline(x=e5['threshold'], color='black', linestyle='--', linewidth=1.5)
ax.fill_betweenx([-1, 7], e5['threshold'], 200, facecolor='#e8e8e8', alpha=0.7)
peak_i = int(np.argmax(pi_int))
ax.plot(price[peak_i], pi_int[peak_i], 'o', color='black', markersize=8)
ax.annotate(f'Peak CPI Impact\n({price[peak_i]:.0f} $/bbl, {pi_int[peak_i]:.1f} pp)',
            xy=(price[peak_i], pi_int[peak_i]),
            xytext=(price[peak_i] + 15, pi_int[peak_i] + 0.5),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='black', lw=1.2))
ax.text(170, 0.5, 'Demand Destruction\nCooling Zone', fontsize=9, ha='center', fontstyle='italic')
ax.set_xlabel('Oil Price ($/barrel)')
ax.set_ylabel('CPI Inflationary Impact (percentage points)')
ax.set_title('Integrated CPI Model: Cost-Push Escalation vs. Demand Destruction Cooling\n'
             rf"Convex regime (<\${e5['threshold']:.0f}) then contractionary drag ($\geq$\${e5['threshold']:.0f})",
             fontweight='bold', fontsize=10.5)
ax.legend(fontsize=9, framealpha=0.9)
ax.grid(True, color='#cccccc', alpha=0.6)
ax.set_ylim(-1, 7)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart6_integrated_cpi.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 8 (chart8) - EV oil displacement (grayscale bars + hatch)
# ----------------------------------------------------------------------
ev = load_csv(os.path.join(DATA_DIR, 'ev_displacement_timeseries.csv'))
ev_years = [int(r['Year']) for r in ev]
ev_disp = [float(r['Oil_Displaced_mbd']) for r in ev]
ev_type = [r['Type'] for r in ev]
last_actual = max(y for y, t in zip(ev_years, ev_type) if t == 'Actual')

fig, ax = plt.subplots(figsize=(8, 4.5))
for yr, d, t in zip(ev_years, ev_disp, ev_type):
    ax.bar(yr, d, width=0.7, edgecolor='black', linewidth=0.8,
           color=('#7a7a7a' if t == 'Actual' else 'white'),
           hatch=('' if t == 'Actual' else '///'))
ax.plot(ev_years, ev_disp, color='black', linestyle='--', marker='o', linewidth=1.3, markersize=4)
ax.axvline(x=last_actual + 0.5, color='black', linestyle=':', linewidth=1.3)
ax.text(last_actual + 0.7, max(ev_disp) * 0.88, 'Forecast', fontsize=9)
ax.text(last_actual + 0.3, max(ev_disp) * 0.88, 'Actual', fontsize=9, ha='right')
# legend proxies
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor='#7a7a7a', edgecolor='black', label='Actual'),
                   Patch(facecolor='white', edgecolor='black', hatch='///', label='IEA STEPS Forecast')],
          fontsize=8, loc='upper left', framealpha=0.9)
ax.set_xlabel('Year')
ax.set_ylabel('Oil Displaced (million barrels/day)')
ax.set_title('EV-Driven Oil Demand Displacement\n(Actual through 2024, IEA STEPS Forecast thereafter)',
             fontweight='bold')
ax.grid(True, axis='y', color='#cccccc', alpha=0.6)
ax.set_xticks(ev_years)
ax.set_xticklabels([str(y) for y in ev_years], rotation=45, fontsize=9)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart8_ev_displacement.png', dpi=DPI)
plt.close()


# ----------------------------------------------------------------------
# FIGURE 9 (chart9) - Rig count vs WTI (grayscale, dual axis)
# ----------------------------------------------------------------------
rigs = load_csv(os.path.join(DATA_DIR, 'table4_rig_count.csv'))
periods = [r['Period'] for r in rigs]
rig_counts = [int(r['Oil_Rigs']) for r in rigs]
wti = [float(r['WTI_USD_bbl']) for r in rigs]
x = np.arange(len(periods))

fig, ax1 = plt.subplots(figsize=(8, 4.5))
ax1.bar(x, rig_counts, color='#b0b0b0', edgecolor='black', linewidth=0.8, label='Oil Rig Count')
ax1.set_xlabel('Period')
ax1.set_ylabel('Active Oil Rigs')
ax1.set_xticks(x)
ax1.set_xticklabels([p.replace(' (pre-war)', '\n(pre-war)') for p in periods], fontsize=8)
ax2 = ax1.twinx()
ax2.plot(x, wti, color='black', linestyle='-', marker='o', linewidth=2, markersize=6, label='WTI ($/bbl)')
ax2.set_ylabel('WTI Price ($/barrel)')
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc='upper right', fontsize=9, framealpha=0.9)
ax1.set_title('US Oil Rig Count vs. WTI Crude Price', fontweight='bold')
ax1.grid(True, color='#cccccc', alpha=0.5)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart9_rig_count.png', dpi=DPI)
plt.close()

print(f"9 grayscale charts (Times New Roman, {DPI} dpi) written to {OUT_DIR}")
