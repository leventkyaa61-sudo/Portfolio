# GNSS PPP accuracy study — planned

This is an independent project proposal, not completed research or TU Darmstadt work. AI-assisted documentation and analysis template. No measurements or results are supplied.

Obtain publicly licensed RINEX observations, a reference station solution and PPP solutions. Reconcile frame, epoch and antenna reference point before computing local ENU differences. Each CSV row should be one comparable independent session. The script analyzes those differences; it does not perform PPP or compute ENU from ECEF.

Install numpy, pandas and matplotlib, then run `python analysis.py actual_observations.csv`. The included CSV is deliberately empty. Do not use fabricated observations as real results.
