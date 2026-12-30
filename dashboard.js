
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

const number = value =>
    Number(value).toLocaleString("en-US");

const percentage = value =>
    `${Number(value).toFixed(2)}%`;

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


// ==================================================
// GENERAL UTILITIES
// ==================================================

async function fetchReport(path, format = "json") {

    const response = await fetch(path, {
        cache: "no-store"
    });

    if (!response.ok) {
        throw new Error(`Unable to load ${path}`);
    }

    return format === "json"
        ? response.json()
        : response.text();
}


function renderMetrics(id, metrics) {

    document.getElementById(id).innerHTML = metrics.map(metric => `
        <article class="metric ${metric.color || ""}">
            <div class="metric-label">
                ${escapeHTML(metric.label)}
            </div>
            <div class="metric-value">
                ${escapeHTML(metric.value)}
            </div>
        </article>
    `).join("");

}


function renderChart(
    id,
    data,
    color,
    type = "bar",
    horizontal = false,
    label = "Records"
) {

    const entries = Array.isArray(data)
        ? data
        : Object.entries(data);

    new Chart(document.getElementById(id), {

        type: type,

        data: {
            labels: entries.map(entry => String(entry[0])),
            datasets: [{
                label: label,
                data: entries.map(entry => entry[1]),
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
                    grid: {
                        display: horizontal
                    }
                },

                y: {
                    beginAtZero: true,
                    grid: {
                        display: !horizontal,
                        color: "#edf2f7"
                    }
                }

            } : {}

        }

    });

}


function renderTable(id, headers, rows) {

    const container = document.getElementById(id);

    if (!rows.length) {

        container.innerHTML = `
            <div class="empty-state">
                No records available.
            </div>
        `;

        return;
    }

    const cellClasses = {
        Critical: "severity-critical",
        High: "severity-high",
        Moderate: "severity-moderate",
        passed: "test-passed",
        failed: "test-failed",
        error: "test-error",
        skipped: "test-skipped",
        xfailed: "test-xfailed",
        xpassed: "test-xpassed"
    };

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

                                const cellClass =
                                    cellClasses[value] || "";

                                return `
                                    <td class="${cellClass}">
                                        ${escapeHTML(value)}
                                    </td>
                                `;

                            }).join("")}

                        </tr>
                    `).join("")}

                </tbody>

            </table>

        </div>

    `;

}


// ==================================================
// ANOMALY INVESTIGATION
// ==================================================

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
            row["Machine ID"] ?? "Unknown",
            row["Product ID"] ?? "Unknown",
            row["Timestamp"] ?? "Unknown",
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

    )].filter(value =>
        value != null && value !== ""
    ).sort();

    select.replaceChildren(new Option("All", ""));

    values.forEach(value => {
        select.add(new Option(value, value));
    });

    select.addEventListener("change", applyFilters);

}


function applyFilters() {

    const severity =
        document.getElementById("severity-filter").value;

    const machine =
        document.getElementById("machine-filter").value;

    const product =
        document.getElementById("product-filter").value;

    filteredAnomalies = anomalyData.filter(row =>

        (!severity || row["Severity"] === severity) &&
        (!machine || row["Machine ID"] === machine) &&
        (!product || row["Product ID"] === product)

    );

    document.getElementById("filtered-count").textContent =
        `Showing ${filteredAnomalies.length} of ` +
        `${anomalyData.length} detected anomalies.`;

    renderAnomalyTable(
        "anomaly-table",
        filteredAnomalies
    );

    document.getElementById("download-filtered").disabled =
        filteredAnomalies.length === 0;

}


function resetFilters() {

    document.getElementById("severity-filter").value = "";
    document.getElementById("machine-filter").value = "";
    document.getElementById("product-filter").value = "";

    applyFilters();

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


// ==================================================
// SOFTWARE QUALITY AND TESTING
// ==================================================

async function loadTestingReport() {

    const statusElement =
        document.getElementById("testing-status");

    try {

        const report = await fetchReport(
            "output/test_report.json"
        );

        const summary = report.summary;

        if (!summary) {
            throw new Error("Invalid test report format.");
        }

        const total = Number(summary.total || 0);
        const passed = Number(summary.passed || 0);
        const failed = Number(summary.failed || 0);
        const errors = Number(summary.error || 0);
        const skipped = Number(summary.skipped || 0);

        const other = Math.max(
            0,
            total - passed - failed - errors - skipped
        );

        const passRate = total > 0
            ? passed / total * 100
            : 0;

        const successful =
            report.exitcode === 0 &&
            total > 0 &&
            passed === total &&
            failed === 0 &&
            errors === 0;

        statusElement.className =
            successful ? "success" : "warning";

        statusElement.textContent = successful
            ? "All automated tests passed successfully."
            : "Test execution requires review. Exit code: " +
              String(report.exitcode ?? "Unknown");


        // Testing metrics

        renderMetrics("testing-metrics", [

            {
                label: "Total Tests",
                value: number(total)
            },

            {
                label: "Passed",
                value: number(passed),
                color: "green"
            },

            {
                label: "Failed",
                value: number(failed),
                color: failed > 0 ? "red" : ""
            },

            {
                label: "Errors",
                value: number(errors),
                color: errors > 0 ? "red" : ""
            },

            {
                label: "Skipped",
                value: number(skipped)
            },

            {
                label: "Other Outcomes",
                value: number(other)
            },

            {
                label: "Pass Rate",
                value: percentage(passRate),
                color: successful ? "green" : "orange"
            },

            {
                label: "Execution Time",
                value: `${Number(report.duration || 0).toFixed(2)} s`
            }

        ]);


        // Progress bar

        const progress =
            document.getElementById("testing-progress");

        progress.style.width =
            `${Math.min(100, Math.max(0, passRate))}%`;

        progress.style.backgroundColor = successful
            ? COLORS.green
            : COLORS.orange;

        document.getElementById(
            "testing-description"
        ).textContent =
            `${passed} of ${total} tests passed successfully.`;


        // Test results distribution

        renderChart(

            "testing-chart",

            {
                Passed: passed,
                Failed: failed,
                Errors: errors,
                Skipped: skipped,
                Other: other
            },

            [
                COLORS.green,
                COLORS.red,
                COLORS.orange,
                COLORS.gray,
                COLORS.purple
            ],

            "doughnut",

            false,

            "Tests"

        );


        // Group tests by module

        const modules = {};

        const moduleNames = {

            "test_processing.py":
                "Data Processing & Validation",

            "test_analytics.py":
                "Production Analytics",

            "test_reporting.py":
                "JSON Report Generation",

            "test_anomaly_detection.py":
                "AI Anomaly Detection"

        };

        const tests = report.tests || [];

        for (const test of tests) {

            const path = test.nodeid.split("::")[0];

            const filename = path.split(/[\\/]/).pop();

            const moduleName =
                moduleNames[filename] || filename;

            if (!modules[moduleName]) {

                modules[moduleName] = {
                    total: 0,
                    passed: 0,
                    failed: 0,
                    errors: 0,
                    other: 0
                };

            }

            const result = modules[moduleName];

            result.total++;

            if (test.outcome === "passed") {

                result.passed++;

            } else if (test.outcome === "failed") {

                result.failed++;

            } else if (test.outcome === "error") {

                result.errors++;

            } else {

                result.other++;

            }

        }


        // Tests by module chart

        new Chart(
            document.getElementById("testing-module-chart"),
            {

                type: "bar",

                data: {

                    labels: Object.keys(modules),

                    datasets: [

                        {
                            label: "Passed",
                            data: Object.values(modules)
                                .map(result => result.passed),
                            backgroundColor: COLORS.green,
                            borderRadius: 4
                        },

                        {
                            label: "Failed",
                            data: Object.values(modules)
                                .map(result => result.failed),
                            backgroundColor: COLORS.red,
                            borderRadius: 4
                        },

                        {
                            label: "Errors",
                            data: Object.values(modules)
                                .map(result => result.errors),
                            backgroundColor: COLORS.orange,
                            borderRadius: 4
                        },

                        {
                            label: "Other",
                            data: Object.values(modules)
                                .map(result => result.other),
                            backgroundColor: COLORS.gray,
                            borderRadius: 4
                        }

                    ]

                },

                options: {

                    responsive: true,
                    maintainAspectRatio: false,
                    indexAxis: "y",

                    plugins: {
                        legend: {
                            position: "bottom"
                        }
                    },

                    scales: {

                        x: {
                            stacked: true,
                            beginAtZero: true
                        },

                        y: {
                            stacked: true,
                            grid: {
                                display: false
                            }
                        }

                    }

                }

            }
        );


        // Module summary table

        renderTable(

            "testing-table",

            [
                "Module",
                "Total Tests",
                "Passed",
                "Failed",
                "Errors",
                "Other",
                "Pass Rate"
            ],

            Object.entries(modules).map(([name, result]) => [

                name,
                result.total,
                result.passed,
                result.failed,
                result.errors,
                result.other,

                percentage(
                    result.total > 0
                        ? result.passed / result.total * 100
                        : 0
                )

            ])

        );


        // Individual automated test results

        renderTable(

            "individual-tests-table",

            [
                "Test",
                "Result",
                "Duration"
            ],

            tests.map(test => {

                const duration =

                    Number(test.setup?.duration || 0) +
                    Number(test.call?.duration || 0) +
                    Number(test.teardown?.duration || 0);

                return [

                    test.nodeid,

                    test.outcome,

                    `${duration.toFixed(4)} s`

                ];

            })

        );


        // Last test execution

        const executionDate = new Date(
            Number(report.created) * 1000
        );

        document.getElementById(
            "testing-timestamp"
        ).textContent =

            Number.isNaN(executionDate.getTime())

                ? "Test execution date unavailable."

                : `Last test execution: ${
                    executionDate.toLocaleString()
                }`;

    } catch (error) {

        statusElement.className = "error";

        statusElement.textContent =
            "Test report unavailable. Generate " +
            "output/test_report.json using Pytest.";

        document.getElementById(
            "testing-description"
        ).textContent = error.message;

        console.error(error);

    }

}


// ==================================================
// MAIN DASHBOARD
// ==================================================

async function loadDashboard() {

    try {

        const [report, csv] = await Promise.all([

            fetchReport("output/analysis_report.json"),

            fetchReport("output/anomalies.csv", "text")

        ]);

        const parsed = Papa.parse(csv, {

            header: true,

            dynamicTyping: true,

            skipEmptyLines: "greedy"

        });

        if (parsed.errors.length) {

            throw new Error("Unable to parse anomalies CSV.");

        }

        anomalyData = parsed.data.sort(

            (a, b) =>
                b["Anomaly Score"] - a["Anomaly Score"]

        );

        const quality = report.data_quality;
        const production = report.production_metrics;
        const status = report.production_status;

        const classification =
            report.completed_product_classification;

        const ai = report.ai_anomaly_detection;

        document.getElementById("loading").hidden = true;

        document.getElementById("dashboard").hidden = false;


        // ==========================================
        // OVERVIEW
        // ==========================================

        renderMetrics("overview-metrics", [

            {
                label: "Total Records",
                value: number(quality.total_records)
            },

            {
                label: "Data Quality",
                value: percentage(quality.valid_percentage),
                color: "green"
            },

            {
                label: "Average Cycle Time",
                value:
                    `${Number(production.average_cycle_time_seconds).toFixed(2)} s`
            },

            {
                label: "Total Defects",
                value: number(production.total_defects),
                color: "red"
            },

            {
                label: "AI Anomalies",
                value: number(ai.detected_anomalies),
                color: "orange"
            }

        ]);


        // ==========================================
        // DATA QUALITY
        // ==========================================

        renderMetrics("quality-metrics", [

            {
                label: "Valid Records",
                value: number(quality.valid_records),
                color: "green"
            },

            {
                label: "Invalid Records",
                value: number(quality.invalid_records),
                color: "red"
            },

            {
                label: "Valid Percentage",
                value: percentage(quality.valid_percentage),
                color: "green"
            },

            {
                label: "Error Rate",
                value: percentage(quality.error_percentage),
                color: "red"
            }

        ]);

        document.getElementById(
            "quality-progress"
        ).style.width =
            `${quality.valid_percentage}%`;

        document.getElementById(
            "quality-description"
        ).textContent =

            `${number(quality.valid_records)} of ` +
            `${number(quality.total_records)} records ` +
            "passed all validation rules.";

        renderChart(

            "errors-chart",

            quality.errors_by_category,

            COLORS.red,

            "bar",

            true,

            "Errors"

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


        // ==========================================
        // PRODUCTION ANALYTICS
        // ==========================================

        renderMetrics("production-metrics", [

            {
                label: "Average Cycle Time — Completed",
                value:
                    `${Number(production.average_cycle_time_seconds).toFixed(2)} s`
            },

            {
                label: "Total Defects",
                value: number(production.total_defects),
                color: "red"
            }

        ]);

        renderMetrics("status-metrics", [

            {
                label: "Completed",
                value: number(status.Completed || 0),
                color: "green"
            },

            {
                label: "Rejected",
                value: number(status.Rejected || 0),
                color: "red"
            },

            {
                label: "Downtime",
                value: number(status.Downtime || 0),
                color: "orange"
            }

        ]);

        renderChart(

            "status-chart",

            {
                Completed: status.Completed || 0,
                Rejected: status.Rejected || 0,
                Downtime: status.Downtime || 0
            },

            [
                COLORS.green,
                COLORS.red,
                COLORS.orange
            ],

            "doughnut"

        );

        renderMetrics("classification-metrics", [

            {
                label: "Completed Without Defects",
                value: number(classification.without_defects),
                color: "green"
            },

            {
                label: "Completed With Defects",
                value: number(classification.with_defects),
                color: "orange"
            }

        ]);

        renderChart(

            "classification-chart",

            {
                "Without Defects": classification.without_defects,
                "With Defects": classification.with_defects
            },

            [
                COLORS.green,
                COLORS.orange
            ],

            "doughnut"

        );

        renderChart(

            "production-chart",

            report.production_by_machine,

            COLORS.blue,

            "bar",

            false,

            "Completed Units"

        );

        renderChart(

            "defects-chart",

            report.defects_by_machine,

            COLORS.red,

            "bar",

            false,

            "Defects"

        );

        const machines = [...new Set([

            ...Object.keys(report.production_by_machine),

            ...Object.keys(report.defects_by_machine)

        ])].sort();

        const machineRows = machines.map(machine => [

            machine,

            report.production_by_machine[machine] || 0,

            report.defects_by_machine[machine] || 0

        ]);

        machineRows.push([

            "TOTAL",

            Object.values(report.production_by_machine)
                .reduce((sum, value) => sum + Number(value), 0),

            Object.values(report.defects_by_machine)
                .reduce((sum, value) => sum + Number(value), 0)

        ]);

        renderTable(

            "machine-table",

            [
                "Machine ID",
                "Completed Units",
                "Total Defects"
            ],

            machineRows

        );


        // ==========================================
        // AI ANOMALY DETECTION
        // ==========================================

        renderMetrics("ai-metrics", [

            {
                label: "Analyzed Records",
                value: number(ai.analyzed_records)
            },

            {
                label: "Normal Records",
                value: number(ai.normal_records),
                color: "green"
            },

            {
                label: "Detected Anomalies",
                value: number(ai.detected_anomalies),
                color: "orange"
            },

            {
                label: "Anomaly Rate",
                value: percentage(ai.anomaly_percentage)
            }

        ]);

        const severity = ai.anomalies_by_severity;

        renderMetrics("severity-metrics", [

            {
                label: "Critical",
                value: severity.Critical || 0,
                color: "red"
            },

            {
                label: "High",
                value: severity.High || 0,
                color: "orange"
            },

            {
                label: "Moderate",
                value: severity.Moderate || 0,
                color: "orange"
            }

        ]);

        const anomalyMachines = [...new Set([

            ...machines,

            ...Object.keys(ai.anomalies_by_machine)

        ])].sort();

        const anomalyMachineCounts = Object.fromEntries(

            anomalyMachines.map(machine => [

                machine,

                ai.anomalies_by_machine[machine] || 0

            ])

        );

        renderChart(

            "anomaly-machine-chart",

            anomalyMachineCounts,

            COLORS.orange,

            "bar",

            false,

            "Anomalies"

        );

        renderChart(

            "anomaly-product-chart",

            ai.anomalies_by_product,

            COLORS.purple,

            "bar",

            false,

            "Anomalies"

        );

        renderChart(

            "score-chart",

            anomalyData.map(row => [

                row["Record Index"],

                row["Anomaly Score"]

            ]),

            anomalyData.map(row =>

                row["Severity"] === "Critical"

                    ? COLORS.red

                    : COLORS.orange

            ),

            "bar",

            false,

            "LOF Score"

        );

        renderAnomalyTable(

            "critical-table",

            anomalyData.filter(
                row => row.Severity === "Critical"
            )

        );


        // ==========================================
        // INTERACTIVE FILTERS
        // ==========================================

        populateFilter("severity-filter", "Severity");

        populateFilter("machine-filter", "Machine ID");

        populateFilter("product-filter", "Product ID");

        applyFilters();

        document.getElementById("download-filtered")
            .addEventListener("click", downloadFiltered);

        document.getElementById("reset-filters")
            .addEventListener("click", resetFilters);

    } catch (error) {

        document.getElementById("dashboard").hidden = true;

        document.getElementById("loading").hidden = false;

        document.getElementById("loading").textContent =

            `Error: ${error.message}. ` +
            "Make sure the reports exist in output/.";

        console.error(error);

    }

}


// ==================================================
// APPLICATION INITIALIZATION
// ==================================================

async function initializeDashboard() {

    await loadDashboard();

    if (!document.getElementById("dashboard").hidden) {

        await loadTestingReport();

    }

}

initializeDashboard();
