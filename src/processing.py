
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
