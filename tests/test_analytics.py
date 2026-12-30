import pandas as pd
import pytest

from src.analytics import (
    calculate_production_status,
    calculate_completed_without_defects,
    calculate_completed_with_defects,
    calculate_extra_duplicate_records,
)

@pytest.fixture
def sample_production_data():
    return pd.DataFrame({
        "Production Status": [
            "Completed",
            "Completed",
            "Completed",
            "Completed",
            "Rejected",
            "Downtime",
        ],
        "Defect Count": [0, 2, 0, 3, 1, 0],
    })


def test_calculate_production_status(sample_production_data):
    result = calculate_production_status(sample_production_data)

    assert result == {
        "Completed": 4,
        "Rejected": 1,
        "Downtime": 1,
    }


def test_calculate_completed_without_defects(sample_production_data):
    result = calculate_completed_without_defects(sample_production_data)

    assert result == 2


def test_calculate_completed_with_defects(sample_production_data):
    result = calculate_completed_with_defects(sample_production_data)

    assert result == 2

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