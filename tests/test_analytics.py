
import pandas as pd
import pytest

from src.analytics import (
    calculate_total_records,
    calculate_valid_records,
    calculate_invalid_records,
    calculate_valid_percentage,
    calculate_error_percentage,
    calculate_average_cycle_time,
    calculate_total_defects,
    calculate_defects_without_machine,
    calculate_defects_by_machine,
    calculate_production_by_machine,
    calculate_errors_by_category,
    calculate_production_status,
    calculate_completed_without_defects,
    calculate_completed_with_defects,
    calculate_extra_duplicate_records,
)


@pytest.fixture
def sample_analytics_data():
    """Provide sample production data for analytics tests."""
    return pd.DataFrame({
        "Timestamp": pd.to_datetime([
            "2026-01-01 08:00:00",
            "2026-01-01 09:00:00",
            "2026-01-01 10:00:00",
            "2026-01-01 11:00:00",
            "2026-01-01 12:00:00",
        ]),
        "Machine ID": [
            "MC-001",
            "MC-001",
            "MC-002",
            "MC-002",
            "MC-003",
        ],
        "Product ID": [
            "PRD-001",
            "PRD-002",
            "PRD-001",
            "PRD-003",
            "PRD-002",
        ],
        "Cycle Time": [60, 80, 100, 50, 0],
        "Production Status": [
            "Completed",
            "Completed",
            "Completed",
            "Rejected",
            "Downtime",
        ],
        "Defect Count": [0, 2, 3, 1, 0],
        "Temperature": [45, 50, 55, 60, 40],
        "Has Errors": [False, False, False, False, False],
    })


@pytest.fixture
def sample_validated_data(sample_analytics_data):
    """Provide records containing both valid and invalid data."""
    data = sample_analytics_data.copy()

    data.loc[1, "Has Errors"] = True

    data["Invalid Timestamp"] = [False, False, False, False, False]
    data["Missing Machine ID"] = [False, False, False, False, False]
    data["Missing Product ID"] = [False, False, False, False, False]
    data["Invalid Cycle Time"] = [False, False, False, False, False]
    data["Invalid Defect Count"] = [False, True, False, False, False]
    data["Invalid Temperature"] = [False, False, False, False, False]
    data["Invalid Production Status"] = [False, False, False, False, False]
    data["Duplicate Record"] = [False, False, False, False, False]

    return data


# --------------------------------------------------
# GENERAL RECORD METRICS
# --------------------------------------------------

def test_calculate_total_records(sample_analytics_data):
    result = calculate_total_records(sample_analytics_data)

    assert result == 5


def test_calculate_valid_records(sample_validated_data):
    result = calculate_valid_records(sample_validated_data)

    assert result == 4


def test_calculate_invalid_records(sample_validated_data):
    result = calculate_invalid_records(sample_validated_data)

    assert result == 1


def test_calculate_valid_percentage(sample_validated_data):
    result = calculate_valid_percentage(sample_validated_data)

    assert result == 80.0


def test_calculate_error_percentage(sample_validated_data):
    result = calculate_error_percentage(sample_validated_data)

    assert result == 20.0


# --------------------------------------------------
# PRODUCTION METRICS
# --------------------------------------------------

def test_calculate_average_cycle_time(sample_analytics_data):
    result = calculate_average_cycle_time(sample_analytics_data)

    assert result == 80.0


def test_calculate_total_defects(sample_analytics_data):
    result = calculate_total_defects(sample_analytics_data)

    assert result == 6


def test_calculate_defects_without_machine(sample_analytics_data):
    sample_analytics_data.loc[1, "Machine ID"] = pd.NA

    result = calculate_defects_without_machine(sample_analytics_data)

    assert result == 2


def test_calculate_defects_by_machine(sample_analytics_data):
    result = calculate_defects_by_machine(sample_analytics_data)

    assert result == {
        "MC-001": 2,
        "MC-002": 4,
        "MC-003": 0,
    }


def test_calculate_production_by_machine(sample_analytics_data):
    result = calculate_production_by_machine(sample_analytics_data)

    assert result == {
        "MC-001": 2,
        "MC-002": 1,
    }


# --------------------------------------------------
# PRODUCTION STATUS AND CLASSIFICATION
# --------------------------------------------------

def test_calculate_production_status(sample_analytics_data):
    result = calculate_production_status(sample_analytics_data)

    assert result == {
        "Completed": 3,
        "Rejected": 1,
        "Downtime": 1,
    }


def test_calculate_completed_without_defects(sample_analytics_data):
    result = calculate_completed_without_defects(sample_analytics_data)

    assert result == 1


def test_calculate_completed_with_defects(sample_analytics_data):
    result = calculate_completed_with_defects(sample_analytics_data)

    assert result == 2


# --------------------------------------------------
# DATA QUALITY METRICS
# --------------------------------------------------

def test_calculate_errors_by_category(sample_validated_data):
    result = calculate_errors_by_category(sample_validated_data)

    assert result == {
        "Invalid Timestamp": 0,
        "Missing Machine ID": 0,
        "Missing Product ID": 0,
        "Invalid Cycle Time": 0,
        "Invalid Defect Count": 1,
        "Invalid Temperature": 0,
        "Invalid Production Status": 0,
        "Duplicate Record": 0,
    }


def test_calculate_extra_duplicate_records():
    data = pd.DataFrame({
        "Timestamp": [
            "2026-11-07 05:57:00",
            "2026-11-07 05:57:00",
            "2026-11-07 06:00:00",
        ],
        "Machine ID": ["MC-008", "MC-008", "MC-001"],
        "Product ID": ["PRD-003", "PRD-003", "PRD-001"],
        "Cycle Time": [60, 60, 55],
        "Production Status": ["Completed", "Completed", "Completed"],
        "Defect Count": [0, 0, 0],
        "Temperature": [45, 45, 50],
    })

    result = calculate_extra_duplicate_records(data)

    assert result == 1
