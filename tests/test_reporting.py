
import json

from src.reporting import generate_json_report

def test_generate_json_report_creates_file(tmp_path):
    report_data = {"total_records": 100}
    output_path = tmp_path / "report.json"

    generate_json_report(report_data, output_path)

    assert output_path.exists()


def test_generate_json_report_preserves_content(tmp_path):
    report_data = {
        "data_quality": {
            "total_records": 100,
            "valid_records": 95,
            "invalid_records": 5
        },
        "production_metrics": {
            "total_defects": 12
        }
    }
    output_path = tmp_path / "report.json"

    generate_json_report(report_data, output_path)

    with output_path.open("r", encoding="utf-8") as file:
        result = json.load(file)

    assert result == report_data


def test_generate_json_report_creates_parent_directory(tmp_path):
    report_data = {"total_records": 100}
    output_path = tmp_path / "reports" / "daily" / "report.json"

    generate_json_report(report_data, output_path)

    assert output_path.exists()
    assert output_path.parent.is_dir()
