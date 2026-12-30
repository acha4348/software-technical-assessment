
# Industrial Production Data Analysis

### Software Technical Assessment — Angel Acha

A modular Python application for industrial production data processing,
quality validation, production analytics, and AI-based anomaly detection,
with an interactive web dashboard for result visualization.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Machine Learning](https://img.shields.io/badge/ML-Local%20Outlier%20Factor-orange)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Deployment](https://img.shields.io/badge/Deployment-GitHub%20Pages-blue)

## Project Links

- [GitHub Repository](https://github.com/acha4348/software-technical-assessment)
- [Public Interactive Dashboard](https://acha4348.github.io/software-technical-assessment/)

## 1. Problem Description

Industrial production systems generate large amounts of operational data
that can contain missing values, inconsistent measurements, duplicate
records, and unusual production behavior.

The objective of this project is to process a production dataset, identify
data quality issues, calculate meaningful production metrics, and present
the results in a structured and accessible format.

The five required metrics are:

1. Total number of input records.
2. Average cycle time.
3. Total defects.
4. Production count by machine.
5. Percentage of records containing at least one error.

The solution also includes additional production analytics, an unsupervised
machine learning model for anomaly detection, and an interactive web
dashboard.

## 2. Solution Architecture

The application follows a modular architecture based on separation of
responsibilities.

```mermaid
flowchart TD
    A[Input CSV Dataset] --> B[Data Loading and Normalization]
    B --> C[Record Validation]
    C --> D[Data Quality Analytics]
    C --> E[Valid Production Records]
    E --> F[Production Analytics]
    B --> G[AI Feature Preparation]
    G --> H[StandardScaler]
    H --> I[Local Outlier Factor]
    I --> J[Anomaly Classification and Summary]
    D --> K[Structured JSON Report]
    F --> K
    J --> K
    J --> L[Anomalies CSV]
    M[Pytest] --> N[Test Report JSON]
    K --> O[Interactive Web Dashboard]
    L --> O
    N --> O
    O --> P[GitHub Pages]
```

### Project Structure

```text
software-technical-assessment/
├── data/
│   └── sample_data.csv
├── docs/
│   └── architecture.md
├── output/
│   ├── analysis_report.json
│   ├── anomalies.csv
│   └── test_report.json
├── src/
│   ├── ai/
│   │   ├── __init__.py
│   │   └── anomaly_detection.py
│   ├── analytics.py
│   ├── main.py
│   ├── processing.py
│   └── reporting.py
├── tests/
│   ├── test_analytics.py
│   ├── test_anomaly_detection.py
│   ├── test_processing.py
│   └── test_reporting.py
├── dashboard.js
├── index.html
├── styles.css
├── .gitignore
├── README.md
└── requirements.txt
```

### Main Components

| Component | Responsibility |
|---|---|
| processing.py | Data loading, normalization, and validation |
| analytics.py | Production and data quality metrics |
| anomaly_detection.py | Feature preparation, LOF model, and anomaly summaries |
| reporting.py | Structured JSON report generation |
| main.py | Application workflow orchestration |
| tests/ | Automated software verification |
| index.html | Dashboard structure |
| styles.css | Responsive visual design |
| dashboard.js | Data loading, charts, tables, and interactive filters |

For additional technical details, see the
[Architecture Documentation](docs/architecture.md).

## 3. Technologies Used

### Backend and Data Analysis

- Python 3.11
- Pandas
- NumPy
- JSON and CSV

### Artificial Intelligence

- Scikit-learn
- Local Outlier Factor (LOF)
- StandardScaler

### Software Testing

- Pytest
- pytest-json-report

### Web Visualization

- HTML5
- CSS3
- JavaScript
- Chart.js
- PapaParse

### Version Control and Deployment

- Git
- GitHub
- GitHub Pages

## 4. Installation Instructions

### Prerequisites

- Python 3.11
- Git
- A modern web browser
- Internet access for dependency installation and CDN-hosted
  JavaScript libraries

Clone the repository:

```bash
git clone https://github.com/acha4348/software-technical-assessment.git
cd software-technical-assessment
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## 5. Run Instructions

### Run the Production Analysis

From the project root directory:

```bash
python src/main.py
```

The program:

1. Loads the input CSV dataset.
2. Normalizes and validates production records.
3. Calculates data quality and production metrics.
4. Performs AI-based anomaly detection.
5. Displays analysis results in the console.
6. Generates structured output files.

Generated files:

- output/analysis_report.json
- output/anomalies.csv

### Run Automated Tests

```bash
python -m pytest -v
```

Generate the structured test report:

```bash
python -m pytest -v --json-report --json-report-file=output/test_report.json
```

### Run the Web Dashboard Locally

Start a local HTTP server from the project root:

```bash
python -m http.server 8000
```

Open the following URL in a web browser:

http://localhost:8000

The dashboard reads the generated JSON and CSV reports.

### Public Deployment

The dashboard is designed for static deployment using GitHub Pages.

Public project page:

https://acha4348.github.io/software-technical-assessment/

The deployed dashboard does not require visitors to install Python
or sign in when GitHub Pages is publicly accessible.

## 6. Sample Results

The following results were obtained using the provided sample dataset.

### Required Metrics

| Metric | Result |
|---|---:|
| Total input records | 2,500 |
| Average cycle time | 60.74 seconds |
| Total defects | 382 |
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
| Total | 2,201 |

### Data Quality

| Metric | Result |
|---|---:|
| Total records | 2,500 |
| Valid records | 2,481 |
| Invalid records | 19 |
| Valid data percentage | 99.24% |
| Error percentage | 0.76% |

### Validation Errors

| Error Category | Records |
|---|---:|
| Invalid Timestamp | 2 |
| Missing Machine ID | 2 |
| Missing Product ID | 0 |
| Invalid Cycle Time | 6 |
| Invalid Defect Count | 2 |
| Invalid Temperature | 5 |
| Invalid Production Status | 0 |
| Duplicate Record | 2 |

Both rows involved in an exact duplicate are flagged during validation.
The additional duplicate count is one.

### Production Status

| Status | Records |
|---|---:|
| Completed | 2,201 |
| Rejected | 167 |
| Downtime | 113 |
| Total | 2,481 |

### Completed Product Classification

| Classification | Records |
|---|---:|
| Completed without defects | 2,135 |
| Completed with defects | 66 |
| Total | 2,201 |

Production metrics are calculated exclusively using records without
validation errors.

Average cycle time considers completed production records with positive
cycle times.

### AI Engineering Extension

An unsupervised anomaly detection model was implemented using
Local Outlier Factor (LOF).

The model analyzes the following features:

- Cycle Time
- Defect Count
- Temperature

Model configuration:

| Parameter | Value |
|---|---|
| Algorithm | Local Outlier Factor |
| Learning type | Unsupervised |
| Feature scaling | StandardScaler |
| Number of neighbors | 20 |
| Contamination | Automatic |

Unlike conventional production analytics, the anomaly detection model
uses normalized Completed and Rejected records before validation-error
filtering.

This preserves extreme numerical values while excluding records with
missing feature values and downtime events.

### Anomaly Detection Results

| Metric | Result |
|---|---:|
| Analyzed records | 2,380 |
| Normal records | 2,347 |
| Detected anomalies | 33 |
| Anomaly rate | 1.39% |
| Critical anomalies | 6 |
| High anomalies | 0 |
| Moderate anomalies | 27 |

The model identified all six previously known extreme numerical cases
included in its input:

- Two temperature measurements of 145 degrees Celsius.
- Two negative cycle times of -5 seconds.
- Two negative defect counts of -1.

These six observations also received the highest LOF scores in the
reported experiment.

The remaining detections represent statistically unusual observations
that require further investigation.

### Anomalies by Machine

| Machine | Anomalies |
|---|---:|
| MC-001 | 2 |
| MC-002 | 3 |
| MC-003 | 4 |
| MC-004 | 4 |
| MC-005 | 1 |
| MC-006 | 3 |
| MC-007 | 3 |
| MC-008 | 13 |
| Total | 33 |

### Model Selection

Isolation Forest and Local Outlier Factor were evaluated during
development.

Local Outlier Factor was selected because, in the reported exploratory
experiments, it identified the six known extreme numerical observations
while producing fewer additional anomaly detections.

This comparison was dataset-specific and does not establish that LOF
is universally superior to Isolation Forest.

### Interactive Dashboard

The web dashboard provides:

- Production and data quality indicators.
- Interactive production charts.
- Defect analysis by machine.
- AI anomaly detection results.
- Anomaly severity classification.
- Anomaly filtering by machine, product, and severity.
- Downloadable analysis reports.
- Automated test execution results.
- Individual test results and execution times.

## 7. Tests Performed

The project includes 58 automated tests using Pytest.

The test suite covers:

### Data Processing

- CSV loading.
- Empty file handling.
- Required column validation.
- Data type normalization.
- Missing value detection.
- Invalid timestamps and identifiers.
- Invalid cycle times and defect counts.
- Temperature boundaries.
- Production status validation.
- Duplicate record detection.

### Production Analytics

- Record counts.
- Data quality percentages.
- Average cycle time.
- Total defects.
- Production and defects by machine.
- Production status classification.
- Duplicate counts.
- Error counts by category.

### Report Generation

- JSON file creation.
- Report content verification.
- Automatic output directory creation.

### AI Anomaly Detection

- Feature selection.
- Downtime exclusion.
- Missing value exclusion.
- Preservation of extreme numerical values.
- Detection of a synthetic extreme observation.
- Insufficient input handling.
- Severity classification boundaries.
- Record identification and result enrichment.
- Anomaly summary calculations.

### Latest Verified Test Result

| Metric | Result |
|---|---:|
| Total tests | 58 |
| Passed | 58 |
| Failed | 0 |
| Pass rate | 100% |

The structured test report is available at:

[Automated Test Report](output/test_report.json)

The dashboard displays the results of the latest published test execution.

A 100% test pass rate does not imply complete code coverage or perfect
machine learning accuracy.

## 8. Known Limitations

- The application currently processes CSV files in batch mode rather
  than receiving real-time industrial data.
- The validation rules are based on project-defined assumptions.
- The temperature validation range of 20 to 80 degrees Celsius is
  not a verified industrial operating standard.
- Production metrics exclude entire records containing validation
  errors, which may discard otherwise usable measurements.
- Both rows involved in exact duplicates are excluded from conventional
  production analytics.
- The anomaly detection model excludes downtime records and observations
  with missing numerical features.
- LOF is fitted and evaluated on the same dataset in the current
  exploratory implementation.
- The dataset does not contain independently verified anomaly labels.
  Therefore, general predictive accuracy, precision, and recall
  have not been established.
- Statistical anomalies do not necessarily indicate equipment failures.
- Anomaly severity thresholds are experimental and do not represent
  physical risk or official industrial safety classifications.
- GitHub Pages serves static files and does not execute Python or Pytest.
- Dashboard results are updated when new reports are generated and
  published to the repository.
- The dashboard uses externally hosted JavaScript libraries.
- The automated test suite covers the Python components. Browser-level
  automated testing and formal code coverage measurement are not
  currently implemented.

## 9. AI Tools Used

AI assistance was used during the development of this assessment.

### OpenAI ChatGPT

ChatGPT was used for:

- Discussing and designing the modular solution architecture.
- Assisting with Python implementation and code generation.
- Reviewing data validation rules and analytics calculations.
- Generating and improving automated test cases.
- Troubleshooting Python, Pytest, and Git-related errors.
- Explaining Local Outlier Factor.
- Assisting with anomaly detection model implementation.
- Comparing experimental anomaly detection results.
- Generating HTML, CSS, and JavaScript dashboard code.
- Assisting with technical documentation and README preparation.

AI-generated suggestions were reviewed, adapted, and executed locally
during development.

Implementation decisions included selecting validation rules, defining
metric calculation criteria, comparing anomaly detection approaches,
and verifying generated reports.

The developer remains responsible for the submitted implementation,
its behavior, and the interpretation of its results.

## Author

**Angel Acha**

Computer Engineer

Software Technical Assessment

Industrial Production Data Analysis — Software Engineering & AI Engineering
