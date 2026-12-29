# Crude Oil Price Thresholds for Demand Destruction

Reproducibility assets for the working paper *Crude Oil Price Thresholds for
Demand Destruction: Transmission Mechanisms, Non-Linear Threshold Models, and
the Feedback Dynamics of Energy Transition*.

This repository holds the model code, calibration data, and figures behind the
paper. All models are deterministic piecewise functions calibrated to the values
documented below, plus one Monte Carlo band for parameter uncertainty. Every
figure is rendered in grayscale at 300 dpi.

## Repository layout

    code/      model and figure generation scripts
    data/      calibration parameters and the series behind each exhibit
    figures/   the grayscale figures used in the paper (300 dpi)

## Quick start

    python -m pip install -r requirements.txt
    cd code
    python generate_charts.py          # rebuilds all nine main figures
    python make_table5.py              # rebuilds the Table 5 summary from the model
    python figure5_cpi_threshold_model.py   # Figure 5 model, curve and data table
    python figure_a1_montecarlo.py     # Appendix Figure A1, Monte Carlo band

The scripts read their constants from `data/model_parameters.csv`, so a
recalibration is a one-line edit followed by a rerun. The figures use Times New
Roman when it is installed and fall back to the default serif otherwise.

## The models

All five equations are piecewise with a structural threshold.

- **Equation 1, TVAR growth model.** Regime switch at 160 dollars per barrel,
  with the high-regime GDP coefficient far larger in magnitude than the low one.
- **Equation 2, non-linear convex CPI pass-through.** Linear below 160 dollars,
  quadratic above.
- **Equation 3, calibrated piecewise CPI threshold.** alpha 0.02, beta 0.003,
  baseline price 50 dollars, inflection at 160 dollars, cumulative impact 2.2
  points at the inflection. This is Figure 5.
- **Equation 4, piecewise GDP growth destruction.** Linear drag below 130
  dollars, quadratic collapse above. G0 3.5 percent, delta 0.02, kappa 0.0008,
  neutral price 60 dollars. Growth crosses zero at 181.2 dollars per barrel.
- **Equation 5, integrated CPI model.** Convex cost-push below 130 dollars, then
  a contractionary drag above that makes the CPI contribution peak and decline.

The parameter file `data/model_parameters.csv` carries every constant with its
equation id, symbol, value, units, and a short description.

## Figure file to paper figure mapping

The figure files keep the names the generation script writes. The paper figure
numbers differ because the TVAR panel was placed earlier in revision.

| File | Paper figure |
|---|---|
| figures/chart1_oil_prices.png | Figure 1 |
| figures/chart2_gdp_elasticity.png | Figure 2 |
| figures/chart3_inflation_passthrough.png | Figure 3 |
| figures/chart7_tvar_regimes.png | Figure 4 |
| figures/chart4_cpi_threshold.png | Figure 5 |
| figures/chart5_gdp_destruction.png | Figure 6 |
| figures/chart6_integrated_cpi.png | Figure 7 |
| figures/chart8_ev_displacement.png | Figure 8 |
| figures/chart9_rig_count.png | Figure 9 |
| figures/figure_a1_montecarlo.png | Figure A1 (Appendix) |

## Data sources

- Crude oil prices, Brent and WTI: EODHD, Bloomberg, mirrored in CRSP via
  Wharton Research Data Services (WRDS).
- Oil supply, demand, and the Short-Term Energy Outlook: U.S. Energy Information
  Administration (EIA).
- Rig counts: Baker Hughes North America Rotary Rig Count.
- EV fleet and oil displacement: International Energy Agency (IEA).
- GDP elasticities and pass-through coefficients: as cited in the paper.

## Monte Carlo band

`figure_a1_montecarlo.py` treats the two estimated coefficients alpha and beta as
uncertain, drawing them from lognormal distributions centered on the calibrated
values with coefficient of variation 15 percent and 20 percent. The shaded band
is the 5th to 95th percentile of model output across 10,000 draws under a fixed
seed. The baseline price and the 160 dollar threshold are held fixed.

## License

License to be chosen by the author. Add a LICENSE file before making the
repository public.

## Citation

Cite the working paper. A CITATION file can be added once the paper has a DOI or
a stable working-paper number.
