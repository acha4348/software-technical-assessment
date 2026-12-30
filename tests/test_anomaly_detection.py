
import numpy as np
import pandas as pd
import pytest

from src.ai.anomaly_detection import (
    prepare_features,
    detect_anomalies,
    classify_anomaly_severity,
    enrich_anomaly_results,
    calculate_anomaly_summary,
)


@pytest.fixture
def sample_production_data():
    """Provide production records for feature preparation tests."""

    return pd.DataFrame({
        "Timestamp": pd.date_range(
            "2026-01-01", periods=6, freq="h"
        ),
        "Machine ID": ["MC-001"] * 6,
        "Product ID": ["PRD-001"] * 6,
        "Production Status": [
            "Completed",
            "Rejected",
            "Downtime",
            "Completed",
            "Completed",
            "Completed",
        ],
        "Cycle Time": [60, 65, 0, -5, 55, 60],
        "Defect Count": [0, 1, 0, -1, 0, 0],
        "Temperature": [45, 50, 40, 145, None, 48],
    })


# --------------------------------------------------
# FEATURE PREPARATION
# --------------------------------------------------

def test_prepare_features_selects_required_columns(
    sample_production_data,
):
    features = prepare_features(sample_production_data)

    assert features.columns.tolist() == [
        "Cycle Time",
        "Defect Count",
        "Temperature",
    ]


def test_prepare_features_excludes_downtime(
    sample_production_data,
):
    features = prepare_features(sample_production_data)

    assert 2 not in features.index


def test_prepare_features_excludes_missing_values(
    sample_production_data,
):
    features = prepare_features(sample_production_data)

    assert not features.isna().any().any()
    assert 4 not in features.index


def test_prepare_features_preserves_extreme_values(
    sample_production_data,
):
    features = prepare_features(sample_production_data)

    assert features.loc[3, "Temperature"] == 145
    assert features.loc[3, "Defect Count"] == -1
    assert features.loc[3, "Cycle Time"] == -5


# --------------------------------------------------
# ANOMALY DETECTION
# --------------------------------------------------

def test_detect_anomalies_identifies_extreme_record():
    """Verify detection using a controlled synthetic dataset."""

    rng = np.random.default_rng(42)

    features = pd.DataFrame({
        "Cycle Time": rng.normal(60, 2, 100),
        "Defect Count": np.zeros(100),
        "Temperature": rng.normal(45, 2, 100),
    })

    # Introduce a clearly unusual observation.
    features.loc[100] = [-5, -1, 145]

    results = detect_anomalies(features)

    assert results.loc[100, "Anomaly"] == -1
    assert results.loc[100, "Anomaly Score"] > 1.5


def test_detect_anomalies_preserves_records():
    features = pd.DataFrame({
        "Cycle Time": [60, 61, 62, 63, 64],
        "Defect Count": [0, 0, 0, 0, 1],
        "Temperature": [45, 46, 47, 48, 49],
    })

    results = detect_anomalies(features)

    assert len(results) == len(features)
    assert results.index.equals(features.index)
    assert set(results["Anomaly"].unique()).issubset({-1, 1})

    assert "Anomaly Score" in results.columns


def test_detect_anomalies_rejects_insufficient_records():
    features = pd.DataFrame({
        "Cycle Time": [60],
        "Defect Count": [0],
        "Temperature": [45],
    })

    with pytest.raises(ValueError):
        detect_anomalies(features)


# --------------------------------------------------
# ANOMALY SEVERITY
# --------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (1.0, "Normal"),
        (1.5, "Normal"),
        (1.6, "Moderate"),
        (2.9, "Moderate"),
        (3.0, "High"),
        (4.9, "High"),
        (5.0, "Critical"),
        (29.16, "Critical"),
    ],
)
def test_classify_anomaly_severity(score, expected):
    assert classify_anomaly_severity(score) == expected


# --------------------------------------------------
# RESULT ENRICHMENT
# --------------------------------------------------

def test_enrich_anomaly_results(sample_production_data):
    results = pd.DataFrame({
        "Cycle Time": [-5],
        "Defect Count": [-1],
        "Temperature": [145],
        "Anomaly": [-1],
        "Anomaly Score": [10.0],
    }, index=[3])

    enriched = enrich_anomaly_results(
        results,
        sample_production_data
    )

    assert enriched.loc[3, "Machine ID"] == "MC-001"
    assert enriched.loc[3, "Product ID"] == "PRD-001"
    assert enriched.loc[3, "Severity"] == "Critical"
    assert enriched.loc[3, "Production Status"] == "Completed"


# --------------------------------------------------
# ANOMALY SUMMARY
# --------------------------------------------------

def test_calculate_anomaly_summary():
    results = pd.DataFrame({
        "Anomaly": [1, 1, -1, -1],
        "Severity": [
            "Normal",
            "Normal",
            "Moderate",
            "Critical",
        ],
        "Machine ID": [
            "MC-001",
            "MC-001",
            "MC-002",
            "MC-002",
        ],
        "Product ID": [
            "PRD-001",
            "PRD-001",
            "PRD-002",
            "PRD-003",
        ],
    })

    summary = calculate_anomaly_summary(results)

    assert summary["analyzed_records"] == 4
    assert summary["normal_records"] == 2
    assert summary["detected_anomalies"] == 2
    assert summary["anomaly_percentage"] == 50.0

    assert summary["anomalies_by_severity"] == {
        "Moderate": 1,
        "Critical": 1,
    }

    assert summary["anomalies_by_machine"] == {
        "MC-002": 2,
    }

    assert summary["anomalies_by_product"] == {
        "PRD-002": 1,
        "PRD-003": 1,
    }
