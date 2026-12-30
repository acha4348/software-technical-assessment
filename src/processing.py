
from pathlib import Path
from typing import Sequence

import pandas as pd


# Columns required by the production dataset
REQUIRED_COLUMNS = [
    "Timestamp",
    "Machine ID",
    "Product ID",
    "Cycle Time",
    "Production Status",
    "Defect Count",
    "Temperature",
]


def load_data(file_path: str | Path) -> pd.DataFrame:
    """
    Load production records from a CSV file.

    Args:
        file_path: Path to the input CSV file.

    Returns:
        A pandas DataFrame containing the production records.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If the file is empty or cannot be parsed.
    """
    try:
        data = pd.read_csv(file_path)

    except pd.errors.EmptyDataError as error:
        raise ValueError("The CSV file is empty.") from error

    except pd.errors.ParserError as error:
        raise ValueError("The CSV file has an invalid format.") from error

    return data


def validate_columns(
    data: pd.DataFrame,
    required_columns: Sequence[str] = REQUIRED_COLUMNS,
) -> None:
    """
    Verify that the DataFrame contains all required columns.

    Args:
        data: DataFrame to validate.
        required_columns: Names of the mandatory columns.

    Raises:
        TypeError: If the input is not a pandas DataFrame.
        ValueError: If one or more required columns are missing.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input data must be a pandas DataFrame.")

    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )


def validate_records(data: pd.DataFrame) -> pd.DataFrame:
    """
    Identify invalid values and possible temperature anomalies
    in production records.

    Args:
        data: DataFrame containing production records.

    Returns:
        A copy of the DataFrame with two additional columns:
        - Has Errors: Indicates whether a record contains invalid data.
        - Temperature Anomaly: Indicates possible temperature anomalies.
    """
    validated_data = data.copy()

    # Identify missing values
    missing_values = validated_data[
        REQUIRED_COLUMNS
    ].isnull()

    # Identify empty text values
    empty_values = validated_data[
        ["Machine ID", "Product ID", "Production Status"]
    ].apply(
        lambda column: column.astype("string").str.strip().eq("")
    )

    # Validate timestamp values
    invalid_timestamps = pd.to_datetime(
        validated_data["Timestamp"],
        errors="coerce"
    ).isnull()

    # Convert numeric columns
    cycle_time = pd.to_numeric(
        validated_data["Cycle Time"],
        errors="coerce"
    )

    defect_count = pd.to_numeric(
        validated_data["Defect Count"],
        errors="coerce"
    )

    temperature = pd.to_numeric(
        validated_data["Temperature"],
        errors="coerce"
    )

    # Validate cycle time
    invalid_cycle_time = (
        cycle_time.isnull()
        | (cycle_time < 0)
    )

    # Validate defect count
    invalid_defect_count = (
        defect_count.isnull()
        | (defect_count < 0)
        | (defect_count % 1 != 0)
    )

    # Validate temperature values
# Validate temperature values
    invalid_temperature = (
        temperature.isnull()
        | (temperature == 0)
        | (temperature < 20)
        | (temperature > 80)
    )

    # Validate production status
    valid_statuses = ["Completed", "Rejected", "Downtime"]

    invalid_status = ~validated_data[
        "Production Status"
    ].isin(valid_statuses)

    # Identify exact duplicate records
    duplicate_records = validated_data.duplicated(
        subset=REQUIRED_COLUMNS,
        keep=False
    )

    # Combine all validation results
    validated_data["Has Errors"] = (
        missing_values.any(axis=1)
        | empty_values.any(axis=1)
        | invalid_timestamps
        | invalid_cycle_time
        | invalid_defect_count
        | invalid_temperature
        | invalid_status
        | duplicate_records
    )

    return validated_data