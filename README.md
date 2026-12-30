
# Industrial Production Data Analysis

A Python-based data analysis project designed to process, validate, and analyze industrial production records.

The project focuses on data quality, production performance, and defect analysis using Python and Pandas.

## Features

- CSV data loading and preprocessing.
- Data validation and quality checks.
- Detection of missing, invalid, and duplicated records.
- Production metrics calculation.
- Production status analysis.
- Defect analysis by machine.
- Automated JSON report generation.
- Automated tests using Pytest.

## Project Structure

```text
software-technical-assessment/
├── data/
│   └── sample_data.csv
├── docs/
│   └── architecture.md
├── output/
│   └── analysis_report.json
├── src/
│   ├── analytics.py
│   ├── main.py
│   ├── processing.py
│   └── reporting.py
├── tests/
│   ├── test_analytics.py
│   ├── test_processing.py
│   └── test_reporting.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Technologies

- Python 3.11
- Pandas
- Pytest
- JSON

## Installation

Clone the repository:

```bash
git clone https://github.com/acha4348/software-technical-assessment.git
cd software-technical-assessment
```

Create and activate a virtual environment:

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the analysis from the project root directory:

```bash
python src/main.py
```

The program processes the input dataset, validates records, calculates production metrics, and generates a JSON report.

Output:

```text
output/analysis_report.json
```

## Data Quality

The validation process identifies:

- Invalid timestamps.
- Missing machine and product identifiers.
- Invalid cycle times.
- Invalid defect counts.
- Invalid temperatures.
- Invalid production statuses.
- Duplicate records.

Records containing at least one validation error are excluded from production metrics but retained for data quality analysis.

The configured valid temperature range is 20–80 °C, inclusive.

## Production Metrics

The project calculates:

- Total number of input records.
- Average cycle time.
- Total defects.
- Production count by machine.
- Percentage of records with errors.

Additional metrics include production status distribution and completed product classification.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The test suite covers data processing, analytics, and JSON report generation.

## Architecture

For a detailed explanation of the system architecture and data flow, see [Architecture Documentation](docs/architecture.md).

## Future Development

Planned extensions:

- Machine Learning-based anomaly detection for industrial production data.
- Integration of anomaly detection results into the existing analysis workflow.
- REST API to expose production analytics and AI results.

These extensions are planned and are not part of the current implementation.

## Author

Computer Engineering Project
