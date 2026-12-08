# ANKR GNSS time series analysis

A guided academic portfolio project investigating the sensitivity of station velocity estimates to seasonal signals, potential discontinuities and residual screening. See [research report](REPORT.md) for methods, results and limitations.

![Observed and fitted positions](ANKR_Final_Model.png)

## Reproduce the analysis

The source data are not redistributed in this package. Obtain the ANKR daily IGS20 position series, MIDAS row and event rows from the Nevada Geodetic Laboratory (NGL). The analyzed snapshot contains 8,025 records (1995-06-25 to 2022-01-04). Live source files may change.

From this directory, in macOS/Linux:
```bash
mkdir -p data
curl -fL https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/IGS20/ANKR.tenv3 -o data/ANKR.tenv3
curl -fL https://geodesy.unr.edu/gps_timeseries/IGS20/midas/midas.IGS.txt -o data/midas.IGS.txt
curl -fL https://geodesy.unr.edu/NGLStationPages/steps.txt -o data/steps.txt
grep '^ANKR ' data/midas.IGS.txt > ANKR_MIDAS.txt
grep '^ANKR ' data/steps.txt > ANKR_Events.txt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
MPLBACKEND=Agg python analysis.py
```
The pinned requirements record the original Python 3.15.2 environment. The revised script was also tested in a separate environment with preinstalled packages; installation of the pinned requirements was not tested there.

## Outputs

- `ANKR_ENU.png`: daily east, north and up displacements.
- `ANKR_Final_Model.png`: observations and extended model.
- `ANKR_All_Models.png`: five models and the MIDAS benchmark.
- `velocity_comparison_all.csv`: velocity estimates and benchmark.
- `final_rmse_comparison.csv`: common-sample fit errors.

## Attribution and contribution

Source: [NGL ANKR station](https://geodesy.unr.edu/NGLStationPages/stations/ANKR.sta).
Cite Blewitt et al. (2018), https://doi.org/10.1029/2018EO104623, and Blewitt et al. (2016), https://doi.org/10.1002/2015JB012552 for MIDAS. Original station attribution should also be checked via the station page before publication.

This is a guided learning project. The learner executed the workflow locally, obtained data, debugged commands and generated results with AI-assisted coding and documentation guidance. It is not a peer-reviewed publication.
