async function setupStudyStats($) {

    const panel = document.createElement("section");

    panel.style.cssText =
        "margin:0 20px 20px;padding:20px;" +
        "background:#192c3b;border:1px solid #34505d;" +
        "border-radius:8px;";

    document.querySelector(".stats")
        .insertAdjacentElement("afterend", panel);

    try {

        const response = await fetch("data/statistics.json");

        if (!response.ok) throw Error("Statistics unavailable");

        const data = await response.json();

        const fmt = v => Number(v).toFixed(4);
        const pct = v => Number(v).toFixed(2) + "%";

        function update() {

            const type = $("type").value;
            const time = $("time").value;

            if (!type.startsWith("delta")) {

                const ndvi = data.annual.find(
                    r => r.index === "NDVI" &&
                    Number(r.year) === Number(time)
                );

                const ndbi = data.annual.find(
                    r => r.index === "NDBI" &&
                    Number(r.year) === Number(time)
                );

                if (!ndvi || !ndbi) return;

                panel.innerHTML = `
                    <h3>City-wide statistics | ${time}</h3>
                    <div class="stats" style="padding:0">
                        <div class="stat">
                            <strong>${fmt(ndvi.mean)}</strong>
                            <span>Mean NDVI</span>
                        </div>
                        <div class="stat">
                            <strong>${fmt(ndbi.mean)}</strong>
                            <span>Mean NDBI</span>
                        </div>
                        <div class="stat">
                            <strong>303,210</strong>
                            <span>Common valid pixels</span>
                        </div>
                    </div>
                    <p>Statistics calculated on the common
                    three-date observation footprint.</p>
                `;

            } else {

                const index = type === "delta_ndvi"
                    ? "NDVI" : "NDBI";

                const period = time.replace("_", "-");

                const r = data.changes.find(
                    item => item.index === index &&
                    item.period === period
                );

                if (!r) return;

                panel.innerHTML = `
                    <h3>${index} change | ${period}</h3>

                    <p>Mean change:
                    <strong>${fmt(r.mean_change)}</strong>
                    | Threshold: ±0.10</p>

                    <div class="stats" style="padding:0">

                        <div class="stat">
                            <strong style="color:#e6a56b">
                                ${pct(r.decrease_pct)}
                            </strong>
                            <span>Decrease |
                            ${r.decrease_km2.toFixed(2)} km²</span>
                        </div>

                        <div class="stat">
                            <strong style="color:#d1d5db">
                                ${pct(r.stable_pct)}
                            </strong>
                            <span>Within threshold |
                            ${r.stable_km2.toFixed(2)} km²</span>
                        </div>

                        <div class="stat">
                            <strong>
                                ${pct(r.increase_pct)}
                            </strong>
                            <span>Increase |
                            ${r.increase_km2.toFixed(2)} km²</span>
                        </div>

                    </div>

                    <p>Exploratory spectral change categories.
                    These values do not independently establish
                    land-cover conversion.</p>
                `;
            }
        }

        $("type").addEventListener("change", update);
        $("time").addEventListener("change", update);

        update();

    } catch (error) {
        panel.textContent = error.message;
    }
}
