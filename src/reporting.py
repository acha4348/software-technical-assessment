
import json
from pathlib import Path


def generate_json_report(report_data: dict, output_path: str | Path) -> None:
    """
    Generate a JSON report from the analysis results.

    Args:
        report_data: Dictionary containing the analysis results.
        output_path: Destination path for the JSON report.
    """
    output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            report_data,
            file,
            indent=4,
            ensure_ascii=False
        )
