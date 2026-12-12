function setupPixelQuery(map, $) {

    const panel = document.createElement("div");

    panel.style.cssText =
        "font-size:12px;padding:14px;" +
        "background:#101e2b;border:1px solid #34505d;" +
        "border-radius:8px;margin-top:12px;";

    panel.innerHTML =
        "<strong>Spectral Pixel Inspector</strong>" +
        "<p>Select a location on the map.</p>";

    $("coordinates").after(panel);

    const cache = new Map();
    let gridPromise = null;
    let selectedPoint = null;
    let marker = null;
    let requestId = 0;

    async function getGrid() {

        if (!gridPromise) {
            gridPromise = fetch("data/query/grid.json")
                .then(r => {
                    if (!r.ok) throw Error("Grid unavailable");
                    return r.json();
                })
                .catch(e => {
                    gridPromise = null;
                    throw e;
                });
        }

        return gridPromise;
    }

    function getRaster(path, grid) {

        if (!cache.has(path)) {

            const promise = fetch(path)
                .then(r => {
                    if (!r.ok) throw Error("Raster unavailable");
                    return r.arrayBuffer();
                })
                .then(buffer => {
                    if (buffer.byteLength !==
                        grid.width * grid.height * 4) {
                        throw Error("Invalid raster size");
                    }
                    return new DataView(buffer);
                })
                .catch(e => {
                    cache.delete(path);
                    throw e;
                });

            cache.set(path, promise);
        }

        return cache.get(path);
    }

    const fmt = v =>
        Number.isFinite(v) ? v.toFixed(4) : "NoData";

    function chart(values) {

        const xs = [35, 158.33, 220];
        const y = v => 15 + (1 - v) * 45;

        let svg = `<svg viewBox="0 0 250 135"
            width="100%" role="img"
            aria-label="Temporal spectral index profile">`;

        for (const tick of [-1, -0.5, 0, 0.5, 1]) {
            svg += `<line x1="30" x2="235"
                y1="${y(tick)}" y2="${y(tick)}"
                stroke="#34505d" stroke-dasharray="3 3"/>
                <text x="24" y="${y(tick)+3}"
                text-anchor="end" fill="#adc2cb"
                font-size="9">${tick}</text>`;
        }

        for (const [key, color] of [
            ["ndvi", "#8cddd0"],
            ["ndbi", "#93c5fd"]
        ]) {

            values.forEach((v, i) => {

                if (!Number.isFinite(v[key])) return;

                if (i > 0 &&
                    Number.isFinite(values[i-1][key])) {

                    svg += `<line
                        x1="${xs[i-1]}"
                        y1="${y(values[i-1][key])}"
                        x2="${xs[i]}"
                        y2="${y(v[key])}"
                        stroke="${color}"
                        stroke-width="2"/>`;
                }

                svg += `<circle cx="${xs[i]}"
                    cy="${y(v[key])}" r="4"
                    fill="${color}"/>`;
            });
        }

        values.forEach((v, i) => {
            svg += `<text x="${xs[i]}" y="125"
                text-anchor="middle" fill="#adc2cb"
                font-size="10">${v.year}</text>`;
        });

        return svg + "</svg>";
    }

    async function query(point) {

        const id = ++requestId;
        panel.textContent = "Reading source pixels...";

        try {

            const grid = await getGrid();

            const [x, y] = proj4(
                "EPSG:4326",
                "+proj=utm +zone=32 +datum=WGS84 +units=m +no_defs",
                [point.lng, point.lat]
            );

            const col = Math.floor(
                (x-grid.left)/grid.pixel_width
            );

            const row = Math.floor(
                (grid.top-y)/grid.pixel_height
            );

            if (id !== requestId) return;

            if (
                row < 0 || row >= grid.height ||
                col < 0 || col >= grid.width
            ) {
                panel.textContent =
                    "Outside the source raster.";
                return;
            }

            const offset =
                (row * grid.width + col) * 4;

            async function read(name) {

                const view = await getRaster(
                    grid.layers[name], grid
                );

                return view.getFloat32(offset, true);
            }

            const values = await Promise.all(
                [2019, 2023, 2025].map(async year => {

                    const [ndvi, ndbi] = await Promise.all([
                        read("ndvi_" + year),
                        read("ndbi_" + year)
                    ]);

                    return {year, ndvi, ndbi};
                })
            );

            const time = $("time").value;

            const period = time.includes("_")
                ? time : "2019_2025";

            const [dn, db] = await Promise.all([
                read("delta_ndvi_" + period),
                read("delta_ndbi_" + period)
            ]);

            if (id !== requestId) return;

            if (values.every(v =>
                !Number.isFinite(v.ndvi) &&
                !Number.isFinite(v.ndbi))) {

                panel.textContent =
                    "NoData: outside valid observation area.";
                return;
            }

            panel.innerHTML = `
                <strong style="color:#8cddd0">
                    SPECTRAL PIXEL INSPECTOR
                </strong>

                <p>Source pixel: 20 m<br>
                E: ${x.toFixed(2)} m<br>
                N: ${y.toFixed(2)} m<br>
                Row: ${row} | Column: ${col}</p>

                <table style="width:100%;text-align:center;
                    line-height:2;border-collapse:collapse">

                    <tr style="color:#adc2cb">
                        <th>Year</th>
                        <th>NDVI</th>
                        <th>NDBI</th>
                    </tr>

                    ${values.map(v => `
                        <tr style="border-bottom:1px solid #34505d">
                            <td>${v.year}</td>
                            <td style="color:#8cddd0">
                                ${fmt(v.ndvi)}
                            </td>
                            <td style="color:#93c5fd">
                                ${fmt(v.ndbi)}
                            </td>
                        </tr>
                    `).join("")}

                </table>

                <h4>Temporal profile</h4>

                ${chart(values)}

                <div style="display:flex;
                    justify-content:center;gap:15px">
                    <span style="color:#8cddd0">● NDVI</span>
                    <span style="color:#93c5fd">● NDBI</span>
                </div>

                <hr style="border:0;
                    border-top:1px solid #34505d">

                <strong>Change ${period.replace("_","–")}</strong>

                <p>ΔNDVI: ${fmt(dn)}<br>
                ΔNDBI: ${fmt(db)}</p>

                <p style="font-size:10px">
                    Original Float32 raster values.
                    Changes use the common observation mask.
                    NoData indicates unavailable observations.
                </p>
            `;


            const download = document.createElement("button");

            download.textContent = "Download pixel data (CSV)";

            download.addEventListener("click", () => {

                const csvValue = v =>
                    Number.isFinite(v) ? v.toString() : "";

                const rows = [
                    [
                        "record_type", "time",
                        "latitude", "longitude",
                        "easting", "northing",
                        "row", "column",
                        "NDVI", "NDBI",
                        "delta_NDVI", "delta_NDBI"
                    ],

                    ...values.map(v => [
                        "observation", v.year,
                        point.lat, point.lng,
                        x, y, row, col,
                        csvValue(v.ndvi),
                        csvValue(v.ndbi), "", ""
                    ]),

                    [
                        "change", period,
                        point.lat, point.lng,
                        x, y, row, col, "", "",
                        csvValue(dn), csvValue(db)
                    ]
                ];

                const csv = rows.map(
                    r => r.join(",")
                ).join("\n");

                const blob = new Blob(
                    [csv], {type: "text/csv;charset=utf-8;"}
                );

                const url = URL.createObjectURL(blob);

                const link = document.createElement("a");

                link.href = url;
                link.download =
                    `darmstadt_pixel_${row}_${col}.csv`;

                document.body.appendChild(link);
                link.click();
                link.remove();

                setTimeout(() => URL.revokeObjectURL(url), 1000);
            });

            panel.appendChild(download);

        } catch (error) {

            if (id === requestId) {
                panel.textContent =
                    "Query error: " + error.message;
            }
        }
    }

    map.on("click", event => {

        selectedPoint = event.latlng;

        if (marker) map.removeLayer(marker);

        marker = L.circleMarker(selectedPoint, {
            pane: "markerPane",
            radius: 7,
            color: "#ffffff",
            weight: 3,
            fillColor: "#101e2b",
            fillOpacity: 1,
            interactive: false
        }).addTo(map);

        query(selectedPoint);
    });

    ["type", "time"].forEach(name => {
        $(name).addEventListener("change", () => {
            if (selectedPoint) query(selectedPoint);
        });
    });
}
