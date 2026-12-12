# Darmstadt Earth Observation Explorer

Open `app/index.html` through a web server, not file://. From `app/`, run `python3 -m http.server 8000 --bind 127.0.0.1`, then visit http://127.0.0.1:8000/. GitHub Pages serves the same relative paths. Leaflet, Proj4js and OpenStreetMap tiles require internet access.

`app/assets/` contains 15 PNG display layers; `app/data/query/` contains 12 Float32 query arrays, and `app/data/` contains the manifests, boundary and statistics. `app/scripts/` contains the original preprocessing and source-raster comparison scripts. These expect input GeoTIFFs at `~/Desktop/Darmstadt_Change_Detection/data`; change the source path as needed. Install numpy, rasterio, matplotlib and pillow to regenerate layers. Create the `app/reports/` directory before running script 03. Original GeoTIFFs are not included.

The source-raster verification was run by the author (12 exact comparisons and six change checks). The packaged-data verification is recorded in `reports/package_validation.json`; it is not a substitute for independent field or source-scene accuracy assessment.
