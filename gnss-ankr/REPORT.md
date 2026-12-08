# GNSS Time Series Analysis and Velocity Estimation at ANKR

*Academic portfolio case study | IGS20 | 1995–2022*

## Abstract
This case study examines how seasonal terms, potential coordinate discontinuities and residual screening influence long-term GNSS velocity estimates. Using 8,025 daily position solutions from ANKR, five least-squares models were compared. The extended discontinuity model reduced in-sample RMSE relative to linear regression by 61.7%, 47.1% and 37.8% for East, North and Up, respectively. Its velocity estimates were 1.645, 10.620 and −1.022 mm/year. Comparison with the NGL MIDAS solution and a sensitivity analysis of HAC standard errors illustrate the effects of model specification and temporal correlation.

## Data and quality control
NGL IGS20 daily position solutions span 25 June 1995 to 4 January 2022. The source table contains 23 fields, 8,025 unique daily epochs and no missing cells. Daily coverage is 82.81% (8,025 of 9,691 days); the longest interval between consecutive observations is 159 days, with 11 intervals exceeding 30 days. Integer and fractional ENU coordinates were added and referenced to the first epoch in millimeters. The analysis uses processed daily position solutions, not raw satellite observations.

![ENU time series](ANKR_ENU.png)

## Methods
Time is expressed as decimal years relative to the first epoch. M1 includes an intercept and linear trend. M2 adds annual and semiannual sine and cosine terms. M3 adds step indicators at 17 August and 12 November 1999. M4 refits M3 after component-wise exclusion of residuals exceeding 4.5 scaled MAD from their median. M5 adds the remaining potential event dates from the NGL steps list and uses all observations.

For each component, the general model is an intercept plus velocity times elapsed years, annual and semiannual harmonic terms, and the sum of offset coefficients times step indicators. Parameters are estimated by ordinary least squares. Nine distinct event dates give seven distinguishable step columns: 20 December 2007, 26 December 2007 and 6 May 2008 share an identical indicator because no observations separate them. Grouping them yields a 13-column full-rank design. Their separate physical contributions cannot be recovered.

Consecutive-day difference screening uses six scaled MAD as an exploratory threshold; flagged differences are not automatically removed. For M4, 11 East, 2 North and 6 Up observations are excluded separately. The original series is preserved. For M5, classical OLS and approximate Bartlett-kernel HAC standard errors are compared using 30, 90 and 365 calendar-day windows, with missing-day score contributions set to zero.

## Results
Velocities (mm/year):

| Model | East | North | Up |
|---|---:|---:|---:|
| M1 | 0.987 | 11.836 | −1.490 |
| M2 | 0.982 | 11.837 | −1.485 |
| M3 | 1.585 | 11.424 | −1.879 |
| M4 | 1.591 | 11.423 | −1.876 |
| M5 | 1.645 | 10.620 | −1.022 |
| MIDAS | 1.957 | 11.177 | −1.105 |

![Velocity comparison](ANKR_All_Models.png)

Common-sample RMSE (mm), evaluated on all 8,025 records:

| Model | East | North | Up |
|---|---:|---:|---:|
| M1 | 6.394 | 4.892 | 9.682 |
| M2 | 6.178 | 4.853 | 7.587 |
| M3 | 3.156 | 3.202 | 6.749 |
| M4 | 3.156 | 3.202 | 6.749 |
| M5 | 2.451 | 2.586 | 6.026 |

Seasonal terms alone have little effect on velocity, but M2 annual amplitudes are 2.307, 0.391 and 8.360 mm for East, North and Up. M3 changes East velocity markedly. M4 changes the M3 trend by at most 0.006 mm/year at the reported precision. M5 has the lowest in-sample RMSE, as expected for a more flexible nested model compared with M1–M3.

![Observations and extended model](ANKR_Final_Model.png)

### Uncertainty and reference comparison
| Standard error (mm/year) | East | North | Up |
|---|---:|---:|---:|
| OLS | 0.014 | 0.015 | 0.034 |
| HAC 30 | 0.062 | 0.057 | 0.119 |
| HAC 90 | 0.098 | 0.089 | 0.188 |
| HAC 365 | 0.162 | 0.146 | 0.336 |
| NGL MIDAS reported uncertainty | 0.158 | 0.187 | 0.488 |

M5 minus MIDAS differences are −0.312, −0.557 and +0.083 mm/year. Agreement in sign and sub-mm/year differences do not establish statistical equivalence. The benchmark shares the underlying data source, so it is not independent validation. HAC estimates vary with window length and are not a full stochastic GNSS noise analysis.

## Limitations and conclusion
Only one station and one reference frame are analyzed. Station velocity in IGS20 should not be interpreted directly as plate-relative motion or solely as tectonic deformation. Candidate event offsets may also absorb equipment effects, transient motion or unmodeled signals. No explicit postseismic decay model, observation-variance weighting or independent predictive validation was undertaken. Thresholds and HAC windows are exploratory choices. In-sample RMSE cannot establish out-of-sample superiority. The principal conclusion is that velocity estimates for this station are sensitive to discontinuity modeling, while residual filtering of M3 has little effect on trends. A multi-station, plate-relative study with a more comprehensive noise model would be a useful extension.

## Sources
- Nevada Geodetic Laboratory, [ANKR station page](https://geodesy.unr.edu/NGLStationPages/stations/ANKR.sta), IGS20 daily positions and potential discontinuities.
- Blewitt, G., Hammond, W. C., & Kreemer, C. (2018). Harnessing the GPS data explosion for interdisciplinary science. *Eos*, 99. https://doi.org/10.1029/2018EO104623
- Blewitt, G., Kreemer, C., Hammond, W. C., & Gazeaux, J. (2016). MIDAS robust trend estimator for accurate GPS station velocities without step detection. *Journal of Geophysical Research: Solid Earth*, 121. https://doi.org/10.1002/2015JB012552
- NGL, [MIDAS format documentation](https://geodesy.unr.edu/velocities/midas.readme.txt).

Original station operator attribution remains to be verified. This report documents an AI-guided learning project, not a peer-reviewed article.
