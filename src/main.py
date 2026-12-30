from pathlib import Path

from reporting import generate_json_report

from processing import (
    load_data,
    validate_columns,
    clean_data,
    validate_records,
)

from analytics import (
    calculate_total_records,
    calculate_valid_records,
    calculate_invalid_records,
    calculate_valid_percentage,
    calculate_error_percentage,
    calculate_average_cycle_time,
    calculate_total_defects,
    calculate_production_by_machine,
    calculate_defects_by_machine,
    calculate_errors_by_category,
    calculate_production_status,
    calculate_completed_without_defects,
    calculate_completed_with_defects,
    calculate_extra_duplicate_records,
)


def main():
    # Define the input CSV file path
    project_root = Path(__file__).resolve().parent.parent
    file_path = project_root / "data" / "sample_data.csv"

    # Load the dataset
    data = load_data(file_path)

    # Validate required columns
    validate_columns(data)

    # Clean the dataset
    cleaned_data = clean_data(data)

    # Validate records
    validated_data = validate_records(cleaned_data)

    # Separate valid and invalid records
    valid_records_data = validated_data[
        ~validated_data["Has Errors"]
    ].copy()

    invalid_records_data = validated_data[
        validated_data["Has Errors"]
    ].copy()

    # Calculate data quality metrics
    total_records = calculate_total_records(validated_data)
    valid_records = calculate_valid_records(validated_data)
    invalid_records = calculate_invalid_records(validated_data)

    valid_percentage = calculate_valid_percentage(validated_data)
    error_percentage = calculate_error_percentage(validated_data)

    errors_by_category = calculate_errors_by_category(validated_data)
    extra_duplicate_records = calculate_extra_duplicate_records(validated_data)

    # Calculate production metrics using only valid records
    average_cycle_time = calculate_average_cycle_time(valid_records_data)
    total_defects = calculate_total_defects(valid_records_data)

    production_status = calculate_production_status(valid_records_data)

    completed_without_defects = calculate_completed_without_defects(
        valid_records_data
    )
    completed_with_defects = calculate_completed_with_defects(
        valid_records_data
    )

    production_by_machine = calculate_production_by_machine(valid_records_data)
    defects_by_machine = calculate_defects_by_machine(valid_records_data)

    # Build structured report data
    report_data = {
        "data_quality": {
            "total_records": total_records,
            "valid_records": valid_records,
            "invalid_records": invalid_records,
            "valid_percentage": valid_percentage,
            "error_percentage": error_percentage,
            "errors_by_category": errors_by_category,
            "rows_involved_in_duplicates": errors_by_category.get(
                "Duplicate Record", 0
            ),
            "additional_duplicate_records": extra_duplicate_records,
        },
        "production_metrics": {
            "average_cycle_time_seconds": average_cycle_time,
            "total_defects": total_defects,
        },
        "production_status": production_status,
        "completed_product_classification": {
            "without_defects": completed_without_defects,
            "with_defects": completed_with_defects,
        },
        "production_by_machine": production_by_machine,
        "defects_by_machine": defects_by_machine,
    }

    # Generate JSON report
    output_path = project_root / "output" / "analysis_report.json"
    generate_json_report(report_data, output_path)

    print(f"\nJSON report generated: {output_path}")
    
    # Display analysis report
    print("\n" + "=" * 50)
    print("        PRODUCTION DATA ANALYSIS REPORT")
    print("=" * 50)

    print("\nDATA QUALITY")
    print(f"Total records: {total_records}")
    print(f"Valid records: {valid_records}")
    print(f"Invalid records: {invalid_records}")
    print(f"Valid data: {valid_percentage:.2f}%")
    print(f"Error rate: {error_percentage:.2f}%")
    print("\nDATA ERRORS BY CATEGORY")
    for category, quantity in errors_by_category.items():
        print(f"{category}: {quantity}")


    print("\nPRODUCTION METRICS")
    print(f"Average cycle time: {average_cycle_time:.2f} seconds")
    print("Source: Valid records only.")
    print(f"Total defects: {total_defects}")
    print("Source: Valid records only.")

    print("\nPRODUCTION STATUS")
    for status, quantity in production_status.items():
        print(f"{status}: {quantity} records")

    print("\nCOMPLETED PRODUCT CLASSIFICATION")
    print(f"Completed without defects: {completed_without_defects}")
    print(f"Completed with defects: {completed_with_defects}")

    print("\nPRODUCTION BY MACHINE")
    for machine, quantity in production_by_machine.items():
        print(f"{machine}: {quantity} completed units")

    print("\nDEFECTS BY MACHINE")
    for machine, quantity in defects_by_machine.items():
        print(f"{machine}: {quantity} defects")

    print("\n" + "=" * 50)
    print("             ANALYSIS COMPLETED")
    print("=" * 50)


if __name__ == "__main__":
    main()