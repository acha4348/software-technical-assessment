
const COLORS = {
    blue: "#2563eb",
    green: "#16a34a",
    red: "#dc2626",
    orange: "#d97706",
    purple: "#7c3aed",
    gray: "#94a3b8"
};

let anomalyData = [];
let filteredAnomalies = [];

const number = value => Number(value).toLocaleString("en-US");

const percentage = value => `${Number(value).toFixed(2)}%`;

const escapeHTML = value => String(value ?? "").replace(
    /[&<>"']/g,
    character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]
);

function renderMetrics(id, metrics) {
    document.getElementById(id).innerHTML = metrics.map(metric => `
        <article class="metric ${metric.color || ""}">
            <div class="metric-label">${escapeHTML(metric.label)}</div>
            <div class="metric-value">${escapeHTML(metric.value)}</div>
        </article>
    `).join("");
}

function renderChart(id, data, color, type = "bar", horizontal = false) {
    new Chart(document.getElementById(id), {
        type: type,
        data: {
            labels: Object.keys(data),
            datasets: [{
                label: "Records",
                data: Object.values(data),
                backgroundColor: color,
                borderRadius: type === "bar" ? 4 : 0,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: horizontal ? "y" : "x",
            plugins: {
                legend: {
                    display: type === "doughnut",
                    position: "bottom"
                }
            },
            scales: type === "bar" ? {
                x: {
                    beginAtZero: true,
                    grid: { display: false }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: "#edf2f7" }
                }
            } : {}
        }
    });
}

function renderTable(id, headers, rows) {
    const container = document.getElementById(id);

    container.innerHTML = `
        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        ${headers.map(header =>
                            `<th>${escapeHTML(header)}</th>`
                        ).join("")}
                    </tr>
                </thead>
                <tbody>
                    ${rows.map(row => `
                        <tr>
                            ${row.map(value => {
                                const severityClass = [
                                    "Critical", "High", "Moderate"
                                ].includes(value)
                                    ? `severity-${value.toLowerCase()}`
                                    : "";

                                return `<td class="${severityClass}">
                                    ${escapeHTML(value)}
                                </td>`;
                            }).join("")}
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

function renderAnomalyTable(id, records) {
    renderTable(
        id,
        [
            "Record",
            "Machine",
            "Product",
            "Timestamp",
            "Status",
            "Cycle Time",
            "Defects",
            "Temperature",
            "LOF Score",
            "Severity"
        ],
        records.map(row => [
            row["Record Index"],
            row["Machine ID"],
            row["Product ID"],
            row["Timestamp"],
            row["Production Status"],
            Number(row["Cycle Time"]).toFixed(2),
            row["Defect Count"],
            Number(row["Temperature"]).toFixed(2),
            Number(row["Anomaly Score"]).toFixed(3),
            row["Severity"]
        ])
    );
}

function populateFilter(id, column) {
    const select = document.getElementById(id);

    const values = [...new Set(
        anomalyData.map(row => row[column])
    )].filter(value => value != null && value !== "").sort();

    select.add(new Option("All", ""));

    values.forEach(value => {
        select.add(new Option(value, value));
    });

    select.addEventListener("change", applyFilters);
}

function applyFilters() {
    const severity = document.getElementById("severity-filter").value;
    const machine = document.getElementById("machine-filter").value;
    const product = document.getElementById("product-filter").value;

    filteredAnomalies = anomalyData.filter(row =>
        (!severity || row["Severity"] === severity) &&
        (!machine || row["Machine ID"] === machine) &&
        (!product || row["Product ID"] === product)
    );

    document.getElementById("filtered-count").textContent =
        `Showing ${filteredAnomalies.length} of ${anomalyData.length} anomalies.`;

    renderAnomalyTable("anomaly-table", filteredAnomalies);
}

function downloadFiltered() {
    const csv = Papa.unparse(filteredAnomalies, {
        escapeFormulae: true
    });

    const blob = new Blob([csv], {
        type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "filtered_anomalies.csv";
    link.click();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function loadDashboard() {
    try {
        const [reportResponse, anomalyResponse] = await Promise.all([
            fetch("output/analysis_report.json"),
            fetch("output/anomalies.csv")
        ]);

        if (!reportResponse.ok || !anomalyResponse.ok) {
            throw new Error("Unable to load analysis files.");
        }

        const report = await reportResponse.json();
        const csv = await anomalyResponse.text();

        const parsed = Papa.parse(csv, {
            header: true,
            dynamicTyping: true,
            skipEmptyLines: true
        });

        if (parsed.errors.length) {
            throw new Error("Unable to parse anomalies CSV.");
        }

        anomalyData = parsed.data.sort(
            (a, b) => b["Anomaly Score"] - a["Anomaly Score"]
        );

        const quality = report.data_quality;
        const production = report.production_metrics;
        const status = report.production_status;
        const classification = report.completed_product_classification;
        const ai = report.ai_anomaly_detection;

        document.getElementById("loading").hidden = true;
        document.getElementById("dashboard").hidden = false;

        // Overview
        renderMetrics("overview-metrics", [
            { label: "Total Records", value: number(quality.total_records) },
            { label: "Data Quality", value: percentage(quality.valid_percentage), color: "green" },
            { label: "Average Cycle Time", value: `${production.average_cycle_time_seconds.toFixed(2)} s` },
            { label: "Total Defects", value: number(production.total_defects), color: "red" },
            { label: "AI Anomalies", value: number(ai.detected_anomalies), color: "orange" }
        ]);

        // Data quality
        renderMetrics("quality-metrics", [
            { label: "Valid Records", value: number(quality.valid_records), color: "green" },
            { label: "Invalid Records", value: number(quality.invalid_records), color: "red" },
            { label: "Valid Percentage", value: percentage(quality.valid_percentage), color: "green" },
            { label: "Error Rate", value: percentage(quality.error_percentage), color: "red" }
        ]);

        document.getElementById("quality-progress").style.width =
            `${quality.valid_percentage}%`;

        document.getElementById("quality-description").textContent =
            `${number(quality.valid_records)} of ${number(quality.total_records)} records passed all validation rules.`;

        renderChart(
            "errors-chart",
            quality.errors_by_category,
            COLORS.red,
            "bar",
            true
        );

        renderTable(
            "errors-table",
            ["Validation Error", "Records"],
            Object.entries(quality.errors_by_category)
        );

        renderMetrics("duplicate-metrics", [
            {
                label: "Rows Involved in Duplicates",
                value: quality.rows_involved_in_duplicates
            },
            {
                label: "Additional Duplicate Records",
                value: quality.additional_duplicate_records
            }
        ]);

        // Production analytics
        renderMetrics("production-metrics", [
            {
                label: "Average Cycle Time — Completed",
                value: `${production.average_cycle_time_seconds.toFixed(2)} s`
            },
            {
                label: "Total Defects",
                value: production.total_defects,
                color: "red"
            }
        ]);

        renderMetrics("status-metrics", [
            { label: "Completed", value: number(status.Completed || 0), color: "green" },
            { label: "Rejected", value: number(status.Rejected || 0), color: "red" },
            { label: "Downtime", value: number(status.Downtime || 0), color: "orange" }
        ]);

        renderChart(
            "status-chart",
            {
                Completed: status.Completed || 0,
                Rejected: status.Rejected || 0,
                Downtime: status.Downtime || 0
            },
            [COLORS.green, COLORS.red, COLORS.orange],
            "doughnut"
        );

        renderChart(
            "classification-chart",
            {
                "Without Defects": classification.without_defects,
                "With Defects": classification.with_defects
            },
            [COLORS.green, COLORS.orange],
            "doughnut"
        );

        renderChart(
            "production-chart",
            report.production_by_machine,
            COLORS.blue
        );

        renderChart(
            "defects-chart",
            report.defects_by_machine,
            COLORS.red
        );

        const machines = [...new Set([
            ...Object.keys(report.production_by_machine),
            ...Object.keys(report.defects_by_machine)
        ])].sort();

        renderTable(
            "machine-table",
            ["Machine ID", "Completed Units", "Total Defects"],
            machines.map(machine => [
                machine,
                report.production_by_machine[machine] || 0,
                report.defects_by_machine[machine] || 0
            ])
        );

        // Artificial intelligence
        renderMetrics("ai-metrics", [
            { label: "Analyzed Records", value: number(ai.analyzed_records) },
            { label: "Normal Records", value: number(ai.normal_records), color: "green" },
            { label: "Detected Anomalies", value: ai.detected_anomalies, color: "orange" },
            { label: "Anomaly Rate", value: percentage(ai.anomaly_percentage) }
        ]);

        const severity = ai.anomalies_by_severity;

        renderMetrics("severity-metrics", [
            { label: "Critical", value: severity.Critical || 0, color: "red" },
            { label: "High", value: severity.High || 0, color: "orange" },
            { label: "Moderate", value: severity.Moderate || 0, color: "orange" }
        ]);

        renderChart(
            "anomaly-machine-chart",
            ai.anomalies_by_machine,
            COLORS.orange
        );

        renderChart(
            "anomaly-product-chart",
            ai.anomalies_by_product,
            COLORS.purple
        );

        renderChart(
            "score-chart",
            Object.fromEntries(
                anomalyData.map(row => [
                    row["Record Index"],
                    row["Anomaly Score"]
                ])
            ),
            COLORS.red
        );

        renderAnomalyTable(
            "critical-table",
            anomalyData.filter(row => row.Severity === "Critical")
        );

        // Interactive investigation
        populateFilter("severity-filter", "Severity");
        populateFilter("machine-filter", "Machine ID");
        populateFilter("product-filter", "Product ID");

        applyFilters();

        document.getElementById("download-filtered")
            .addEventListener("click", downloadFiltered);

    } catch (error) {
        document.getElementById("dashboard").hidden = true;
        document.getElementById("loading").hidden = false;
        document.getElementById("loading").textContent =
            `Error: ${error.message}. Make sure the reports exist in output/.`;

        console.error(error);
    }
}

loadDashboard();
