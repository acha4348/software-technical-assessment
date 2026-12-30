import pandas as pd
import pytest

from src.analytics import (
    calculate_production_status,
    calculate_completed_without_defects,
    calculate_completed_with_defects,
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