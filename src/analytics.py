
import pandas as pd


ERROR_COLUMNS = [
    "Invalid Timestamp",
    "Missing Machine ID",
    "Missing Product ID",
    "Invalid Cycle Time",
    "Invalid Defect Count",
    "Invalid Temperature",
    "Invalid Production Status",
    "Duplicate Record",
]


def calculate_total_records(data: pd.DataFrame) -> int:
    """Calculate the total number of input records."""
    return len(data)


def calculate_valid_records(data: pd.DataFrame) -> int:
    """Calculate the number of records without validation errors."""
    return int((~data["Has Errors"]).sum())


def calculate_invalid_records(data: pd.DataFrame) -> int:
    """Calculate the number of records containing validation errors."""
    return int(data["Has Errors"].sum())


def calculate_valid_percentage(data: pd.DataFrame) -> float:
    """Calculate the percentage of records without validation errors."""
    if data.empty:
        return 0.0

    return float(calculate_valid_records(data) / len(data) * 100)


def calculate_average_cycle_time(data: pd.DataFrame) -> float:
    """Calculate average cycle time for completed production records."""
    completed_records = data[
        (data["Production Status"] == "Completed")
        & (data["Cycle Time"] > 0)
    ]

    if completed_records.empty:
        return 0.0

    return float(completed_records["Cycle Time"].mean())


def calculate_total_defects(data: pd.DataFrame) -> int:
    """Calculate the total number of valid recorded defects."""
    valid_defects = data.loc[
        (data["Defect Count"] >= 0)
        & (data["Defect Count"] % 1 == 0),
        "Defect Count"
    ]

    return int(valid_defects.sum())


def calculate_defects_without_machine(data: pd.DataFrame) -> int:
    """Calculate valid defects from records without a machine ID."""
    missing_machine = (
        data["Machine ID"].isna()
        | data["Machine ID"].astype("string").str.strip().eq("").fillna(False)
    )

    valid_defects = (
        data["Defect Count"].notna()
        & (data["Defect Count"] >= 0)
        & (data["Defect Count"] % 1 == 0)
    )

    return int(data.loc[missing_machine & valid_defects, "Defect Count"].sum())


def calculate_defects_by_machine(data: pd.DataFrame) -> dict:
    """Calculate valid recorded defects grouped by identified machine."""
    valid_machine = (
        data["Machine ID"].notna()
        & data["Machine ID"].astype("string").str.strip().ne("").fillna(False)
    )

    valid_defects = (
        data["Defect Count"].notna()
        & (data["Defect Count"] >= 0)
        & (data["Defect Count"] % 1 == 0)
    )

    filtered_data = data.loc[valid_machine & valid_defects]

    return (
        filtered_data.groupby("Machine ID")["Defect Count"]
        .sum()
        .astype(int)
        .to_dict()
    )


def calculate_production_by_machine(data: pd.DataFrame) -> dict:
    """Calculate completed production count grouped by identified machine."""
    valid_machine = (
        data["Machine ID"].notna()
        & data["Machine ID"].astype("string").str.strip().ne("").fillna(False)
    )

    completed_records = data[
        (data["Production Status"] == "Completed")
        & valid_machine
    ]

    return completed_records.groupby("Machine ID").size().to_dict()


def calculate_error_percentage(data: pd.DataFrame) -> float:
    """Calculate the percentage of records containing errors."""
    if data.empty:
        return 0.0

    return float(calculate_invalid_records(data) / len(data) * 100)


def calculate_errors_by_category(data: pd.DataFrame) -> dict:
    """Calculate the number of records flagged in each error category."""
    return data[ERROR_COLUMNS].sum().astype(int).to_dict()


def calculate_production_status(data: pd.DataFrame) -> dict:
    """Calculate the number of records for each production status."""
    return data["Production Status"].value_counts().to_dict()


def calculate_completed_without_defects(data: pd.DataFrame) -> int:
    """Count completed products with zero recorded defects."""
    valid_defects = (
        data["Defect Count"].notna()
        & (data["Defect Count"] >= 0)
        & (data["Defect Count"] % 1 == 0)
    )

    completed_without_defects = (
        (data["Production Status"] == "Completed")
        & valid_defects
        & (data["Defect Count"] == 0)
    )

    return int(completed_without_defects.sum())


def calculate_completed_with_defects(data: pd.DataFrame) -> int:
    """Count completed products with one or more recorded defects."""
    valid_defects = (
        data["Defect Count"].notna()
        & (data["Defect Count"] >= 0)
        & (data["Defect Count"] % 1 == 0)
    )

    completed_with_defects = (
        (data["Production Status"] == "Completed")
        & valid_defects
        & (data["Defect Count"] > 0)
    )

    return int(completed_with_defects.sum())

def calculate_completed_with_invalid_defect_count(data: pd.DataFrame) -> int:
    """Count completed records with invalid defect counts."""

    invalid_defects = (
        data["Defect Count"].isna()
        | (data["Defect Count"] < 0)
        | (data["Defect Count"] % 1 != 0)
    )

    completed_with_invalid_defects = (
        (data["Production Status"] == "Completed")
        & invalid_defects
    )

    return int(completed_with_invalid_defects.sum())

def calculate_extra_duplicate_records(data: pd.DataFrame) -> int:
    """Count additional copies of exact duplicate records."""

    columns_to_compare = [
        "Timestamp",
        "Machine ID",
        "Product ID",
        "Cycle Time",
        "Production Status",
        "Defect Count",
        "Temperature",
    ]

    return int(
        data.duplicated(
            subset=columns_to_compare,
            keep="first"
        ).sum()
    )