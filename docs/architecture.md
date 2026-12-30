
# System Architecture

## 1. Overview

The Industrial Production Data Analysis project is a Python-based application designed to process, validate, and analyze industrial production data.

The system follows a modular architecture, separating data processing, analytics, report generation, and application execution.

This separation improves maintainability, testability, and code reusability.

## 2. Architecture Components

The application is divided into four main modules.

### 2.1 Processing Module (`processing.py`)

Responsible for loading, preprocessing, and validating production records.

Main responsibilities:

- Load production data from CSV files.
- Validate the required dataset columns.
- Normalize data types and values.
- Detect missing and invalid records.
- Identify duplicate records.
- Generate validation flags for each record.

The validation process does not delete records. Instead, it identifies records containing errors through validation flags.

### 2.2 Analytics Module (`analytics.py`)

Responsible for calculating data quality and production metrics.

Main responsibilities:

- Calculate total, valid, and invalid records.
- Calculate data quality percentages.
- Calculate average production cycle time.
- Calculate total defects.
- Analyze production status distribution.
- Calculate completed products with and without defects.
- Calculate production and defects by machine.
- Summarize validation errors by category.

Production metrics are calculated using only records that pass all validation rules.

Data quality metrics use the complete validated dataset.

### 2.3 Reporting Module (`reporting.py`)

Responsible for exporting analysis results.

Main responsibilities:

- Receive analysis results as a Python dictionary.
- Create the output directory when necessary.
- Generate a structured JSON report.
- Save the report using UTF-8 encoding.

The generated report is stored in:

`output/analysis_report.json`

### 2.4 Main Module (`main.py`)

Acts as the application entry point and coordinates the complete workflow.

Main responsibilities:

- Define the input dataset path.
- Load and validate the dataset.
- Execute preprocessing and record validation.
- Separate valid and invalid records.
- Calculate data quality and production metrics.
- Build the final report structure.
- Generate the JSON report.

## 3. Data Processing Workflow

The application follows this sequence:

1. Load the CSV dataset.
2. Validate the required columns.
3. Clean and normalize the data.
4. Validate individual records.
5. Identify records containing errors.
6. Separate valid and invalid records for analysis.
7. Calculate data quality metrics using all records.
8. Calculate production metrics using valid records only.
9. Generate the JSON report.

## 4. Data Validation Rules

The current implementation applies the following validation rules:

| Field | Validation |
|---|---|
| Timestamp | Must contain a valid date and time. |
| Machine ID | Must not be missing. |
| Product ID | Must not be missing. |
| Cycle Time | Must not be missing or negative. Zero is valid only for Downtime records. |
| Defect Count | Must be a non-negative integer. |
| Temperature | Must be between 20 and 80 °C, inclusive. |
| Production Status | Must be Completed, Rejected, or Downtime. |
| Duplicate Record | Exact duplicate records are identified. |

The temperature range is a project-defined assumption and not an official industrial standard.

A record is considered invalid if at least one validation rule fails.

Duplicate records are flagged for traceability rather than removed from the original dataset.

## 5. Data Analysis Strategy

The system separates data quality analysis from production analysis.

### Data Quality Analysis

Uses the complete validated dataset to calculate:

- Total input records.
- Valid and invalid records.
- Valid and error percentages.
- Errors by category.
- Records involved in duplicates.
- Additional duplicate records.

### Production Analysis

Uses only records without validation errors to calculate:

- Average cycle time for completed production records.
- Total defects.
- Production status distribution.
- Completed products with and without defects.
- Production count by machine.
- Defects by machine.

This approach ensures that all production metrics use a consistent set of validated records.

## 6. Testing Strategy

The project uses Pytest for automated testing.

Tests are organized by module:

- `test_processing.py`: data loading, preprocessing, and validation.
- `test_analytics.py`: data quality and production calculations.
- `test_reporting.py`: JSON report generation and file creation.

Temporary directories are used when testing report generation to avoid modifying actual project outputs.

Run the complete test suite with:

```bash
python -m pytest -v
```

## 7. Future Architecture Extensions

The architecture is designed to support additional capabilities without changing the responsibilities of the existing modules.

Planned extensions include:

### AI Engineering

A dedicated module for Machine Learning-based anomaly detection.

Potential responsibilities:

- Prepare production data for model inference.
- Detect unusual production patterns.
- Evaluate anomaly detection results.
- Expose anomaly information to the reporting workflow.

### Software Development

A REST API using FastAPI to expose production analytics and anomaly detection results.

Potential capabilities:

- Retrieve production metrics.
- Query data quality information.
- Access anomaly detection results.
- Integrate the analysis system with external applications.

These extensions are planned and are not part of the current implementation.
