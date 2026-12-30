
import pandas as pd

from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler


FEATURE_COLUMNS = [
    "Cycle Time",
    "Defect Count",
    "Temperature",
]


def prepare_features(data: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare operational records for anomaly detection.

    Preserve unusual numerical values and exclude missing
    feature values and downtime records.
    """

    operational_data = data[
        data["Production Status"].isin(["Completed", "Rejected"])
    ].copy()

    features = operational_data[FEATURE_COLUMNS].copy()

    return features.dropna()


def detect_anomalies(
    features: pd.DataFrame,
    contamination: str | float = "auto",
    n_neighbors: int = 20,
) -> pd.DataFrame:
    """
    Detect statistical anomalies using Local Outlier Factor.
    """

    if len(features) < 2:
        raise ValueError("At least two records are required.")

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = LocalOutlierFactor(
        n_neighbors=min(n_neighbors, len(features) - 1),
        contamination=contamination,
    )

    predictions = model.fit_predict(scaled_features)

    results = features.copy()
    results["Anomaly"] = predictions
    results["Anomaly Score"] = -model.negative_outlier_factor_

    return results


def classify_anomaly_severity(score: float) -> str:
    """Classify statistical anomalies according to their LOF score."""

    if score >= 5:
        return "Critical"
    elif score >= 3:
        return "High"
    elif score > 1.5:
        return "Moderate"

    return "Normal"


def enrich_anomaly_results(
    results: pd.DataFrame,
    data: pd.DataFrame
) -> pd.DataFrame:
    """Add production identifiers and anomaly severity."""

    enriched_results = results.join(
        data[
            [
                "Timestamp",
                "Machine ID",
                "Product ID",
                "Production Status",
            ]
        ]
    )

    enriched_results["Severity"] = (
        enriched_results["Anomaly Score"]
        .apply(classify_anomaly_severity)
    )

    return enriched_results


def calculate_anomaly_summary(results: pd.DataFrame) -> dict:
    """Calculate anomaly detection summary metrics."""

    total_records = len(results)

    anomalies = results[
        results["Anomaly"] == -1
    ]

    anomaly_count = len(anomalies)

    anomaly_percentage = (
        anomaly_count / total_records * 100
        if total_records > 0
        else 0.0
    )

    return {
        "model": "Local Outlier Factor",
        "analyzed_records": total_records,
        "normal_records": total_records - anomaly_count,
        "detected_anomalies": anomaly_count,
        "anomaly_percentage": round(anomaly_percentage, 2),
        "anomalies_by_severity": (
            anomalies["Severity"].value_counts().to_dict()
        ),
        "anomalies_by_machine": (
            anomalies["Machine ID"]
            .fillna("Unknown")
            .value_counts()
            .sort_index()
            .to_dict()
        ),
        "anomalies_by_product": (
            anomalies["Product ID"]
            .fillna("Unknown")
            .value_counts()
            .sort_index()
            .to_dict()
        ),
    }
