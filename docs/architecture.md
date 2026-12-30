
# System Architecture

## 1. Overview

The Industrial Production Data Analysis application processes industrial
production records, validates data quality, calculates production metrics,
detects statistical anomalies, and presents results through an interactive
web dashboard.

The architecture separates data processing, analytics, machine learning,
report generation, automated testing, and presentation.

This modular design improves maintainability, testability, and reusability.

## 2. Architecture Layers

```mermaid
flowchart TD
    A[CSV Input] --> B[Processing Layer]
    B --> C[Validation Layer]
    C --> D[Data Quality Analytics]
    C --> E[Production Analytics]
    B --> F[Machine Learning Layer]
    D --> G[Reporting Layer]
    E --> G
    F --> G
    H[Automated Testing] --> I[Test Report]
    G --> J[JSON and CSV Reports]
    I --> K[Presentation Layer]
    J --> K
    K --> L[GitHub Pages]
```

## 3. Processing Layer

### Module: src/processing.py

Responsible for:

- Loading CSV datasets.
- Validating required columns.
- Normalizing text fields.
- Converting timestamps.
- Converting numerical values.
- Identifying invalid and missing values.
- Detecting duplicate records.
- Assigning validation flags.

Data normalization does not remove extreme numerical observations.

Record validation identifies errors without deleting rows from the
original dataset.

### Validation Rules

| Field | Validation |
|---|---|
| Timestamp | Must contain a valid date and time |
| Machine ID | Must not be missing or empty |
| Product ID | Must not be missing or empty |
| Cycle Time | Must be non-negative; zero is accepted for Downtime |
| Defect Count | Must be a non-negative integer |
| Temperature | Must be within 20 to 80 degrees Celsius |
| Production Status | Completed, Rejected, or Downtime |
| Duplicate Record | Exact duplicate rows are flagged |

The temperature range is a project-defined validation assumption.

A record is classified as invalid when at least one validation rule fails.

Both rows involved in an exact duplicate are flagged for traceability.

## 4. Analytics Layer

### Module: src/analytics.py

Responsible for calculating:

- Total input records.
- Valid and invalid record counts.
- Data quality percentages.
- Average cycle time.
- Total defects.
- Production status distribution.
- Completed product classification.
- Production and defects by machine.
- Validation errors by category.
- Additional duplicate records.

### Data Selection Strategy

Data quality metrics use the complete validated dataset.

Production metrics use only records that pass all validation rules.

Average cycle time additionally considers only Completed records
with positive cycle times.

The error percentage is calculated as:

```text
Error Percentage = Invalid Records / Total Input Records * 100
```

This approach provides a consistent data population for production
analytics while retaining invalid records for quality analysis.

## 5. Machine Learning Layer

### Module: src/ai/anomaly_detection.py

Responsible for:

- Selecting numerical features.
- Preparing records for anomaly detection.
- Standardizing numerical measurements.
- Executing the Local Outlier Factor model.
- Calculating anomaly scores.
- Classifying statistical severity.
- Recovering production identifiers.
- Generating anomaly summary metrics.

### Feature Preparation

The following numerical features are used:

- Cycle Time
- Defect Count
- Temperature

Completed and Rejected records are selected before validation-error
filtering.

Downtime records and observations containing missing feature values
are excluded.

Extreme numerical values are preserved intentionally so the model
can evaluate their statistical unusualness.

Original DataFrame indexes are retained to associate predictions with
their corresponding production records.

### Feature Scaling

StandardScaler transforms each numerical feature using its mean and
standard deviation.

```text
z = (x - mean) / standard deviation
```

Feature scaling is important because LOF uses distances between
observations.

Without scaling, variables with larger numerical ranges could
disproportionately influence distance calculations.

### Local Outlier Factor

Local Outlier Factor is an unsupervised anomaly detection algorithm
that compares the local density of an observation with the densities
of its nearest neighbors.

Observations with substantially lower local density than their
neighbors receive higher outlier scores.

The implementation uses Scikit-learn with the following configuration:

- Number of neighbors: 20.
- Contamination: auto.
- Feature scaling: StandardScaler.

The model returns:

- 1: normal observation.
- -1: anomalous observation.

The negative outlier factor is converted into a positive LOF score
for easier interpretation.

Higher scores indicate greater statistical unusualness.

### Model Selection

Isolation Forest was evaluated as an initial anomaly detection approach.

Local Outlier Factor was selected based on exploratory comparisons
using the provided dataset.

With automatic contamination, LOF identified the six known extreme
numerical observations and produced fewer total detections than
Isolation Forest in the reported experiments.

This is an empirical observation for the current dataset rather than
a general benchmark of model performance.

### Severity Classification

| LOF Score | Classification |
|---|---|
| Score <= 1.5 | Normal |
| 1.5 < Score < 3 | Moderate |
| 3 <= Score < 5 | High |
| Score >= 5 | Critical |

These thresholds are project-defined statistical categories.

They are not official industrial safety limits and do not establish
the physical severity of equipment failures.

### Result Enrichment

Detected observations are associated with:

- Original record index.
- Machine ID.
- Product ID.
- Timestamp.
- Production Status.
- Original numerical feature values.
- Anomaly score.
- Severity classification.

This preserves traceability between machine learning results and
individual production records.

## 6. Reporting Layer

### Module: src/reporting.py

Responsible for exporting structured analysis results to JSON.

The main application coordinates the generation of:

```text
output/
├── analysis_report.json
├── anomalies.csv
└── test_report.json
```

### Analysis Report

Contains:

- Data quality metrics.
- Production metrics.
- Production status distribution.
- Completed product classification.
- Production and defects by machine.
- AI anomaly detection summaries.

### Anomalies CSV

Contains individual detected anomalies, sorted by descending LOF score.

This file supports investigation, filtering, and traceability.

### Test Report

Generated by Pytest using pytest-json-report.

Contains structured test execution results, including individual
test outcomes and execution times.

## 7. Application Orchestration

### Module: src/main.py

Coordinates the complete analysis workflow.

```mermaid
flowchart TD
    A[Load CSV] --> B[Validate Columns]
    B --> C[Normalize Data]
    C --> D[Validate Records]
    D --> E[Calculate Data Quality Metrics]
    D --> F[Select Valid Records]
    F --> G[Calculate Production Metrics]
    C --> H[Prepare AI Features]
    H --> I[Scale Features]
    I --> J[Execute LOF]
    J --> K[Enrich Anomaly Results]
    E --> L[Build Analysis Report]
    G --> L
    K --> L
    K --> M[Export Anomalies CSV]
    L --> N[Export JSON Report]
    N --> O[Console Report]
```

The machine learning workflow intentionally receives normalized
data before validation-error filtering.

Conventional production analytics receives only valid records.

## 8. Presentation Layer

The dashboard is implemented using HTML, CSS, and JavaScript.

### index.html

Defines the structure of the dashboard, including:

- Overview.
- Data Quality.
- Production Analytics.
- AI Anomaly Detection.
- Anomaly Investigation.
- Software Quality and Testing.

### styles.css

Provides:

- Light visual theme.
- Responsive layout.
- Metric cards.
- Navigation.
- Tables.
- Severity indicators.

### dashboard.js

Responsible for:

- Loading JSON and CSV reports using Fetch.
- Rendering metric cards.
- Generating charts with Chart.js.
- Parsing CSV data with PapaParse.
- Filtering anomaly records.
- Exporting filtered anomaly results.
- Displaying automated test summaries.

The frontend does not duplicate the Python analytics or machine
learning calculations.

It consumes the structured reports generated by the backend workflow.

## 9. Testing Architecture

The project uses Pytest to verify individual software components.

| Test Module | Responsibility |
|---|---|
| test_processing.py | Data processing and validation |
| test_analytics.py | Analytics calculations |
| test_reporting.py | JSON report generation |
| test_anomaly_detection.py | Machine learning workflow |

The latest verified execution completed 58 tests successfully.

Testing techniques include:

- Unit testing.
- Fixtures.
- Parameterized testing.
- Boundary value testing.
- Synthetic datasets.
- Temporary file and directory testing.
- Expected result assertions.

The tests verify software behavior and selected anomaly detection
scenarios.

They do not establish general machine learning accuracy or complete
code coverage.

## 10. Deployment Architecture

The web dashboard is designed for deployment using GitHub Pages.

```mermaid
flowchart LR
    A[Python Analysis] --> C[Generated Reports]
    B[Pytest] --> C
    C --> D[Git Commit and Push]
    D --> E[GitHub Repository]
    E --> F[GitHub Pages]
    F --> G[Web Browser]
```

GitHub Pages serves static HTML, CSS, JavaScript, JSON, and CSV files.

Python execution and automated testing are performed locally.

Updated reports must be committed and pushed to the repository
before they become available on the deployed dashboard.

The current architecture does not require a REST API, database,
or persistent application server.

## 11. Engineering Decisions

### Separation of Responsibilities

Independent modules are used for processing, analytics, machine
learning, reporting, and visualization.

### Data Traceability

Original records are preserved and validation errors are explicitly
identified.

Machine learning predictions retain their original record indexes.

### Consistent Production Metrics

Production analytics excludes records containing validation errors.

### Independent Anomaly Detection

The machine learning workflow preserves extreme numerical values
that would otherwise be excluded from conventional production metrics.

### Static Web Deployment

A static frontend was selected to provide a lightweight public
visualization without requiring a backend hosting service.

## 12. Future Improvements

Potential improvements include:

- REST API using FastAPI.
- Automated report generation using GitHub Actions.
- Real-time production data ingestion.
- Database integration.
- Historical trend analysis.
- Machine-specific anomaly detection models.
- Model evaluation using independently labeled anomalies.
- Browser-level automated testing.
- Formal code coverage measurement.

These improvements are outside the current implementation scope.

## Author

Angel Acha

Software Technical Assessment
