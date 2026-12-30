
import pandas as pd
import pytest

from src.processing import (
    load_data,
    validate_columns,
    clean_data,
    validate_records,
)


@pytest.fixture
def valid_record():
    """Return a valid production record."""
    return {
        "Timestamp": pd.Timestamp("2026-01-01 08:00:00"),
        "Machine ID": "MC-001",
        "Product ID": "PRD-001",
        "Cycle Time": 60,
        "Production Status": "Completed",
        "Defect Count": 0,
        "Temperature": 45,
    }


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def test_load_data_reads_csv(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text(
        "Machine ID,Product ID\nMC-001,PRD-001",
        encoding="utf-8",
    )

    data = load_data(file_path)

    assert len(data) == 1
    assert data.loc[0, "Machine ID"] == "MC-001"


def test_load_data_raises_error_for_empty_file(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="CSV file is empty"):
        load_data(file_path)


# --------------------------------------------------
# COLUMN VALIDATION
# --------------------------------------------------

def test_validate_columns_detects_missing_columns():
    data = pd.DataFrame({"Machine ID": ["MC-001"]})

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_columns(data)


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

def test_clean_data_converts_data_types():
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
    assert cleaned.loc[0, "Product ID"] == "PRD-001"
    assert cleaned.loc[0, "Production Status"] == "Completed"
    assert pd.api.types.is_numeric_dtype(cleaned["Cycle Time"])
    assert pd.api.types.is_numeric_dtype(cleaned["Defect Count"])
    assert pd.api.types.is_numeric_dtype(cleaned["Temperature"])
    assert pd.api.types.is_datetime64_any_dtype(cleaned["Timestamp"])


# --------------------------------------------------
# RECORD VALIDATION
# --------------------------------------------------

def test_validate_records_accepts_valid_record(valid_record):
    data = pd.DataFrame([valid_record])

    validated = validate_records(data)

    assert not validated.loc[0, "Has Errors"]


def test_validate_records_accepts_zero_cycle_time_during_downtime(
    valid_record,
):
    valid_record["Production Status"] = "Downtime"
    valid_record["Cycle Time"] = 0

    validated = validate_records(pd.DataFrame([valid_record]))

    assert not validated.loc[0, "Invalid Cycle Time"]
    assert not validated.loc[0, "Has Errors"]


def test_validate_records_detects_missing_machine_id(valid_record):
    valid_record["Machine ID"] = pd.NA

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Missing Machine ID"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_missing_product_id(valid_record):
    valid_record["Product ID"] = pd.NA

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Missing Product ID"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_invalid_timestamp(valid_record):
    valid_record["Timestamp"] = pd.NaT

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Timestamp"]
    assert validated.loc[0, "Has Errors"]


@pytest.mark.parametrize("cycle_time", [-1, 0, None])
def test_validate_records_detects_invalid_cycle_time(
    valid_record,
    cycle_time,
):
    valid_record["Cycle Time"] = cycle_time

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Cycle Time"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_negative_defect_count(valid_record):
    valid_record["Defect Count"] = -1

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Defect Count"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_decimal_defect_count(valid_record):
    valid_record["Defect Count"] = 1.5

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Defect Count"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_missing_defect_count(valid_record):
    valid_record["Defect Count"] = None

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Defect Count"]
    assert validated.loc[0, "Has Errors"]


@pytest.mark.parametrize("temperature", [19.9, 80.1])
def test_validate_records_detects_temperature_out_of_range(
    valid_record,
    temperature,
):
    valid_record["Temperature"] = temperature

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Temperature"]
    assert validated.loc[0, "Has Errors"]


@pytest.mark.parametrize("temperature", [20, 80])
def test_validate_records_accepts_temperature_boundaries(
    valid_record,
    temperature,
):
    valid_record["Temperature"] = temperature

    validated = validate_records(pd.DataFrame([valid_record]))

    assert not validated.loc[0, "Invalid Temperature"]
    assert not validated.loc[0, "Has Errors"]


def test_validate_records_detects_missing_temperature(valid_record):
    valid_record["Temperature"] = None

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Temperature"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_detects_invalid_production_status(valid_record):
    valid_record["Production Status"] = "Unknown"

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Production Status"]
    assert validated.loc[0, "Has Errors"]


def test_validate_records_marks_both_duplicate_rows(valid_record):
    data = pd.DataFrame([valid_record, valid_record.copy()])

    validated = validate_records(data)

    assert validated["Duplicate Record"].all()
    assert validated["Has Errors"].all()


def test_validate_records_has_errors_when_any_rule_fails(valid_record):
    valid_record["Temperature"] = 100

    validated = validate_records(pd.DataFrame([valid_record]))

    assert validated.loc[0, "Invalid Temperature"]
    assert validated.loc[0, "Has Errors"]
