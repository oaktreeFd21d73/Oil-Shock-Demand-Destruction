"""
Derives Table 5 directly from model_parameters.csv (EQ4 for GDP, EQ5 for CPI).
Rerun after any parameter change to keep the paper's summary table consistent
with the equations.
"""
import csv, os
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(D)
DATA = os.path.join(REPO, 'data')

def load_params(path):
    P = {}
    with open(path, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            P.setdefault(row['equation_id'], {})[row['param_key']] = float(row['value'])
    return P

P = load_params(os.path.join(DATA, 'model_parameters.csv'))
e4, e5 = P['EQ4'], P['EQ5']

def gdp_level(price):
    y_t = e4['G0'] - e4['delta'] * (e4['threshold'] - e4['P_base'])
    if price < e4['threshold']:
        return e4['G0'] - e4['delta'] * (price - e4['P_base'])
    return y_t - e4['kappa'] * (price - e4['threshold']) ** 2

def cpi_impact(price):
    pi_t = (e5['alpha'] * (e5['threshold'] - e5['P0'])
            + e5['beta'] * (e5['threshold'] - e5['P0']) ** 2)
    if price < e5['threshold']:
        return e5['alpha'] * (price - e5['P0']) + e5['beta'] * (price - e5['P0']) ** 2
    return pi_t - e5['gamma'] * max(price - e5['threshold'], 0) ** e5['exponent']

# Demand destruction / supply response ranges are calibrated from the elasticity
# channel (Section 4.2), NOT from EQ4/EQ5. Held as inputs.
CHANNELS = {
    80:  (0.1, 0.2, 0.1, 0.1, 'Linear drag'),
    100: (0.4, 0.7, 0.2, 0.3, 'Stress zone'),
    130: (0.7, 1.2, 0.3, 0.5, 'Threshold'),
    160: (1.8, 2.8, 0.5, 0.8, 'TVAR switch'),
    200: (3.5, 5.0, 0.8, 1.2, 'Collapse'),
}

# Price at which GDP growth crosses zero (recession onset)
y_t = e4['G0'] - e4['delta'] * (e4['threshold'] - e4['P_base'])
p_zero = e4['threshold'] + np.sqrt(y_t / e4['kappa'])

rows = []
peak_price = max(CHANNELS, key=lambda p: cpi_impact(p))
for price in sorted(CHANNELS):
    dd_lo, dd_hi, sr_lo, sr_hi, regime = CHANNELS[price]
    y = gdp_level(price)
    rows.append({
        'Brent_USD_bbl': price,
        'GDP_Growth_Level_pct': round(y, 2),
        'GDP_Impact_pp': round(y - e4['G0'], 2),
        'Demand_Destruction_Low_mbd': dd_lo,
        'Demand_Destruction_High_mbd': dd_hi,
        'Supply_Response_Low_mbd': sr_lo,
        'Supply_Response_High_mbd': sr_hi,
        'CPI_Impact_pp': round(cpi_impact(price), 2),
        'CPI_Note': 'peak' if price == peak_price else '',
        'Regime': regime,
        'Source': 'EQ4 (GDP) / EQ5 (CPI) / Sec 4.2 (channels)',
    })

with open(os.path.join(DATA, 'table5_demand_destruction_thresholds.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"Recession onset (y=0) at ${p_zero:.1f}/bbl\n")
print(f"{'Brent':>6} {'y(P)':>8} {'Impact':>8} {'CPI':>7}  Regime")
for r in rows:
    print(f"{r['Brent_USD_bbl']:>6} {r['GDP_Growth_Level_pct']:>7.2f}% "
          f"{r['GDP_Impact_pp']:>7.2f} {r['CPI_Impact_pp']:>6.2f}  {r['Regime']}")
