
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


def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize production data types and text values.

    Args:
        data: DataFrame containing production records.

    Returns:
        A cleaned copy of the DataFrame.
    """
    cleaned_data = data.copy()

    # Normalize text columns
    text_columns = [
        "Machine ID",
        "Product ID",
        "Production Status",
    ]

    for column in text_columns:
        cleaned_data[column] = (
            cleaned_data[column]
            .astype("string")
            .str.strip()
        )

    # Convert timestamp
    cleaned_data["Timestamp"] = pd.to_datetime(
        cleaned_data["Timestamp"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "Cycle Time",
        "Defect Count",
        "Temperature",
    ]

    for column in numeric_columns:
        cleaned_data[column] = pd.to_numeric(
            cleaned_data[column],
            errors="coerce"
        )

    return cleaned_data



def validate_records(data: pd.DataFrame) -> pd.DataFrame:
    """
    Identify invalid values and duplicate production records.

    Returns:
        A copy of the DataFrame with individual validation flags
        and a general Has Errors indicator.
    """
    validated_data = data.copy()

    # Validate timestamp
    validated_data["Invalid Timestamp"] = (
        validated_data["Timestamp"].isnull()
    )

    # Validate machine and product identifiers
    validated_data["Missing Machine ID"] = (
        validated_data["Machine ID"].isna()
        | validated_data["Machine ID"].str.strip().eq("").fillna(False)
    )

    validated_data["Missing Product ID"] = (
        validated_data["Product ID"].isna()
        | validated_data["Product ID"].str.strip().eq("").fillna(False)
    )

    # Convert numeric columns
    cycle_time = pd.to_numeric(
        validated_data["Cycle Time"], errors="coerce"
    )
    defect_count = pd.to_numeric(
        validated_data["Defect Count"], errors="coerce"
    )
    temperature = pd.to_numeric(
        validated_data["Temperature"], errors="coerce"
    )

    # Validate cycle time
    is_downtime = validated_data["Production Status"].eq("Downtime")

    validated_data["Invalid Cycle Time"] = (
        cycle_time.isnull()
        | (cycle_time < 0)
        | ((cycle_time == 0) & ~is_downtime)
    )

    # Validate defect count
    validated_data["Invalid Defect Count"] = (
        defect_count.isnull()
        | (defect_count < 0)
        | (defect_count % 1 != 0)
    )

    # Validate temperature (accepted range: 20 to 80 °C)
    validated_data["Invalid Temperature"] = (
        temperature.isnull()
        | (temperature < 20)
        | (temperature > 80)
    )

    # Validate production status
    valid_statuses = ["Completed", "Rejected", "Downtime"]

    validated_data["Invalid Production Status"] = (
        ~validated_data["Production Status"].isin(valid_statuses)
    )

    # Identify exact duplicate records
    validated_data["Duplicate Record"] = (
        validated_data.duplicated(
            subset=REQUIRED_COLUMNS,
            keep=False
        )
    )

    # Combine all validation flags
    error_columns = [
        "Invalid Timestamp",
        "Missing Machine ID",
        "Missing Product ID",
        "Invalid Cycle Time",
        "Invalid Defect Count",
        "Invalid Temperature",
        "Invalid Production Status",
        "Duplicate Record",
    ]

    validated_data["Has Errors"] = (
        validated_data[error_columns].any(axis=1)
    )

    return validated_data
