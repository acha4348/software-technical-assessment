
# Industrial Production Data Analysis

**Software Technical Assessment — Angel Acha**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![AI](https://img.shields.io/badge/ML-Local%20Outlier%20Factor-orange)
![Tests](https://img.shields.io/badge/Tests-58%20passed-green)
![Deployment](https://img.shields.io/badge/Deployment-GitHub%20Pages-blue)

A Python-based solution for industrial data validation, production
analytics, and AI-based anomaly detection, with an interactive web
dashboard.

**[View Interactive Dashboard](https://acha4348.github.io/software-technical-assessment/)**

## 1. Problem Description

The objective is to process industrial production records, identify
data quality issues, calculate production metrics, and present the
results through structured reports.

The solution includes the five required metrics, additional production
analytics, an unsupervised anomaly detection model, and a public
interactive dashboard.

## 2. Solution Architecture

The project follows a modular architecture based on separation
of responsibilities.

```mermaid
flowchart TD
    A[CSV Dataset] --> B[Data Processing]
    B --> C[Data Validation]
    C --> D[Data Quality and Production Analytics]
    B --> E[AI Anomaly Detection - LOF]
    D --> F[JSON Report]
    E --> F
    E --> G[Anomalies CSV]
    H[Pytest] --> I[Test Report JSON]
    F --> J[Web Dashboard]
    G --> J
    I --> J
    J --> K[GitHub Pages]
```

### Project Structure

```text
software-technical-assessment/
├── data/                  # Input dataset
├── docs/                  # Architecture documentation
├── output/                # Generated reports
├── src/
│   ├── ai/
│   │   └── anomaly_detection.py
│   ├── processing.py
│   ├── analytics.py
│   ├── reporting.py
│   └── main.py
├── tests/                 # Automated tests
├── index.html
├── styles.css
├── dashboard.js
├── requirements.txt
└── README.md
```

Data quality metrics use the complete dataset, while production
metrics use only valid records. Average cycle time considers
completed records with positive cycle times.

For more details, see the [Architecture Documentation](docs/architecture.md).

## 3. Technologies Used

| Area | Technologies |
|---|---|
| Data Processing | Python, Pandas, NumPy |
| Machine Learning | Scikit-learn, LOF, StandardScaler |
| Testing | Pytest, pytest-json-report |
| Reporting | JSON, CSV |
| Frontend | HTML, CSS, JavaScript, Chart.js, PapaParse |
| Version Control | Git, GitHub |
| Deployment | GitHub Pages |

## 4. Installation Instructions

Requirements: Python 3.11, Git, and a modern web browser.

```bash
git clone https://github.com/acha4348/software-technical-assessment.git
cd software-technical-assessment
python -m venv .venv
```

Activate the virtual environment:

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 5. Run Instructions

### Execute Production Analysis

```bash
python src/main.py
```

### Execute Automated Tests and Generate Report

```bash
python -m pytest -v --json-report --json-report-file=output/test_report.json
```

### Run Dashboard Locally

```bash
python -m http.server 8000
```

Open http://localhost:8000 in a web browser.

Generated reports:

- `output/analysis_report.json`
- `output/anomalies.csv`
- `output/test_report.json`

The public dashboard is hosted on GitHub Pages and does not
require a Python installation.

[Open Public Dashboard](https://acha4348.github.io/software-technical-assessment/)

## 6. Sample Results

### Required Production Metrics

| Metric | Result |
|---|---:|
| Total input records | 2,500 |
| Average cycle time | 60.74 seconds |
| Total defects | 382 |
| Total completed production | 2,201 |
| Records with errors | 0.76% |

### Production Count by Machine

| Machine | Completed Units |
|---|---:|
| MC-001 | 266 |
| MC-002 | 277 |
| MC-003 | 271 |
| MC-004 | 270 |
| MC-005 | 277 |
| MC-006 | 269 |
| MC-007 | 289 |
| MC-008 | 282 |

### Data Quality

| Metric | Result |
|---|---:|
| Valid records | 2,481 |
| Invalid records | 19 |
| Valid data percentage | 99.24% |

### AI Engineering Extension

Local Outlier Factor (LOF) was selected after exploratory comparison
with Isolation Forest.

The model uses Cycle Time, Defect Count, and Temperature as features,
with StandardScaler, 20 neighbors, and automatic contamination.

Completed and Rejected records are analyzed before validation-error
filtering, preserving extreme numerical values while excluding
missing feature values and downtime events.

| Metric | Result |
|---|---:|
| Analyzed records | 2,380 |
| Normal records | 2,347 |
| Detected anomalies | 33 |
| Anomaly rate | 1.39% |
| Critical anomalies | 6 |
| Moderate anomalies | 27 |

The model identified all six known extreme numerical observations:
two temperatures of 145°C, two negative cycle times, and two
negative defect counts.

The remaining 27 detections require further investigation.

Detailed results, interactive charts, and anomaly filters are
available in the [Web Dashboard](https://acha4348.github.io/software-technical-assessment/).

## 7. Tests Performed

The project includes 58 automated tests using Pytest.

| Test Module | Scope |
|---|---|
| test_processing.py | Loading, cleaning, and validation |
| test_analytics.py | Production and data quality metrics |
| test_reporting.py | JSON report generation |
| test_anomaly_detection.py | Feature preparation, anomaly detection, and summaries |

**Latest verified execution: 58 passed, 0 failed — 100% pass rate.**

Detailed test results are available in the dashboard and the
[Automated Test Report](output/test_report.json).

## 8. Known Limitations

- The application processes CSV files in batch mode, not real-time data.
- Validation rules and severity thresholds are project-defined assumptions.
- Both rows involved in exact duplicates are excluded from production metrics.
- Excluding invalid records may discard otherwise usable measurements.
- The AI model excludes downtime and missing numerical features.
- LOF is evaluated on the same dataset used for fitting.
- Predictive accuracy has not been established using independently
  labeled anomalies.
- Statistical anomalies do not necessarily represent equipment failures.
- GitHub Pages displays the latest published reports and does not
  execute Python or Pytest.
- Browser-level automated testing and formal code coverage measurement
  are not implemented.

## 9. AI Tools Used

### OpenAI ChatGPT

ChatGPT was used as a development assistant for:

- Architecture design and technical guidance.
- Code generation, review, and troubleshooting.
- Automated test development.
- Exploration and comparison of anomaly detection algorithms.
- Web dashboard implementation.
- Technical documentation.

AI-generated suggestions were reviewed, adapted, and tested locally.
The author remains responsible for the final implementation,
technical decisions, and validation of results.

## Author

**Angel Acha** — Computer Engineer

Software Technical Assessment | Software Engineering & AI Engineering
