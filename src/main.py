from pathlib import Path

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
    
    # Calculate dataset metrics
    total_records = calculate_total_records(validated_data)
    valid_records = calculate_valid_records(validated_data)
    invalid_records = calculate_invalid_records(validated_data)

    valid_percentage = calculate_valid_percentage(validated_data)
    error_percentage = calculate_error_percentage(validated_data)

    average_cycle_time = calculate_average_cycle_time(validated_data)
    total_defects = calculate_total_defects(validated_data)

    production_by_machine = calculate_production_by_machine(validated_data)
    defects_by_machine = calculate_defects_by_machine(validated_data)
    errors_by_category = calculate_errors_by_category(validated_data)

    print("Data processing completed successfully.")
    print(f"Total records: {len(validated_data)}")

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

    print("\nPRODUCTION METRICS")
    print(f"Average cycle time: {average_cycle_time:.2f}")
    print(f"Total defects: {total_defects}")

    print("\nPRODUCTION BY MACHINE")
    for machine, quantity in production_by_machine.items():
        print(f"{machine}: {quantity} completed units")

    print("\nDEFECTS BY MACHINE")
    for machine, quantity in defects_by_machine.items():
        print(f"{machine}: {quantity} defects")

    print("\nDATA ERRORS BY CATEGORY")
    for category, quantity in errors_by_category.items():
        print(f"{category}: {quantity}")

    print("\n" + "=" * 50)
    print("             ANALYSIS COMPLETED")
    print("=" * 50)

if __name__ == "__main__":
    main()