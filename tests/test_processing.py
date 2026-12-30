
import pandas as pd
import pytest

from src.processing import (
    load_data,
    validate_columns,
    clean_data,
    validate_records,
)


def test_load_data_reads_csv(tmp_path):
    """Verify that CSV files are loaded correctly."""
    file_path = tmp_path / "sample.csv"
    file_path.write_text("Machine ID,Product ID\nMC-001,PRD-001")

    data = load_data(file_path)

    assert len(data) == 1
    assert data.loc[0, "Machine ID"] == "MC-001"


def test_load_data_raises_error_for_empty_file(tmp_path):
    """Verify that empty CSV files raise a ValueError."""
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises(ValueError, match="CSV file is empty"):
        load_data(file_path)


def test_validate_columns_detects_missing_columns():
    """Verify that missing required columns raise a ValueError."""
    data = pd.DataFrame({"Machine ID": ["MC-001"]})

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_columns(data)


def test_clean_data_converts_data_types():
    """Verify that data types are normalized correctly."""
    data = pd.DataFrame({
        "Timestamp": ["2026-01-01"],
        "Machine ID": [" MC-001 "],
        "Product ID": [" PRD-001 "],
        "Cycle Time": ["60"],
        "Production Status": [" Completed "],
        "Defect Count": ["2"],
        "Temperature": ["45"],
    })

    cleaned = clean_data(data)

    assert cleaned.loc[0, "Machine ID"] == "MC-001"
    assert cleaned.loc[0, "Production Status"] == "Completed"
    assert pd.api.types.is_numeric_dtype(cleaned["Cycle Time"])
    assert pd.api.types.is_numeric_dtype(cleaned["Temperature"])
    assert pd.api.types.is_datetime64_any_dtype(cleaned["Timestamp"])


def test_validate_records_accepts_zero_cycle_time_during_downtime():
    """Verify that zero cycle time is valid for downtime records."""
    data = pd.DataFrame({
        "Timestamp": pd.to_datetime(["2026-01-01"]),
        "Machine ID": ["MC-001"],
        "Product ID": ["PRD-001"],
        "Cycle Time": [0],
        "Production Status": ["Downtime"],
        "Defect Count": [0],
        "Temperature": [45],
    })

    validated = validate_records(data)

    assert not validated.loc[0, "Invalid Cycle Time"]
    assert not validated.loc[0, "Has Errors"]


def test_validate_records_detects_missing_machine_id():
    """Verify that missing machine IDs are flagged."""
    data = pd.DataFrame({
        "Timestamp": pd.to_datetime(["2026-01-01"]),
        "Machine ID": [pd.NA],
        "Product ID": ["PRD-001"],
        "Cycle Time": [60],
        "Production Status": ["Completed"],
        "Defect Count": [0],
        "Temperature": [45],
    })

    validated = validate_records(data)

    assert validated.loc[0, "Missing Machine ID"]
    assert validated.loc[0, "Has Errors"]
