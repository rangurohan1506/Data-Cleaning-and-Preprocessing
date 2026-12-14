"""
Data Cleaning and Preprocessing - Internship Task 1
Run: python clean_sales_data.py
Input : raw_sales_data.csv
Outputs: cleaned_sales_data.csv and cleaning_summary.txt
"""
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "raw_sales_data.csv"
OUTPUT_FILE = BASE_DIR / "cleaned_sales_data.csv"
SUMMARY_FILE = BASE_DIR / "cleaning_summary.txt"

def clean_data(df):
    original_rows = len(df)
    original_columns = len(df.columns)
    missing_before = int(df.isnull().sum().sum())
    duplicates_before = int(df.duplicated().sum())

    # 1. Clean column names: lowercase and replace spaces with underscores.
    df.columns = (
        df.columns.str.strip().str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    # 2. Remove extra spaces from text columns and convert blank strings to NaN.
    text_columns = df.select_dtypes(include="object").columns
    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()
        df[column] = df[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    # 3. Standardize gender values.
    gender_map = {
        "m": "Male", "male": "Male",
        "f": "Female", "female": "Female"
    }
    df["gender"] = df["gender"].str.lower().map(gender_map).fillna("Unknown")

    # 4. Standardize country names.
    country_map = {
        "india": "India", "ind": "India",
        "usa": "United States", "u.s.a.": "United States",
        "united states": "United States",
        "uk": "United Kingdom", "united kingdom": "United Kingdom",
        "canada": "Canada"
    }
    df["country"] = (
        df["country"].str.lower().map(country_map).fillna("Unknown")
    )

    # 5. Standardize payment method values.
    payment_map = {
        "upi": "UPI",
        "credit card": "Credit Card", "credit-card": "Credit Card",
        "debit card": "Debit Card",
        "cash": "Cash",
        "paypal": "PayPal"
    }
    df["payment_method"] = (
        df["payment_method"].str.lower().map(payment_map).fillna("Unknown")
    )

    # 6. Convert date values to datetime. Invalid dates become missing.
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce", dayfirst=True
    )

    # 7. Convert numeric columns. Invalid values become missing.
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(
        df["unit_price"].astype("string").str.replace(",", "", regex=False),
        errors="coerce"
    )

    # 8. Treat impossible negative values as missing.
    df.loc[df["quantity"] <= 0, "quantity"] = pd.NA
    df.loc[df["unit_price"] < 0, "unit_price"] = pd.NA

    # 9. Fill missing values using simple, documented rules.
    df["customer_name"] = df["customer_name"].fillna("Unknown")
    df["gender"] = df["gender"].fillna("Unknown")
    df["country"] = df["country"].fillna("Unknown")
    df["product"] = df["product"].fillna("Unknown")
    df["payment_method"] = df["payment_method"].fillna("Unknown")
    df["quantity"] = df["quantity"].fillna(df["quantity"].median()).round().astype("int64")
    df["unit_price"] = df["unit_price"].fillna(df["unit_price"].median()).round(2)
    # Keep missing email/date as missing rather than inventing information.

    # 10. Remove exact duplicate rows.
    df = df.drop_duplicates().copy()

    # 11. Add a calculated sales amount column.
    df["total_amount"] = (df["quantity"] * df["unit_price"]).round(2)

    # 12. Set final data types.
    df["quantity"] = df["quantity"].astype("int64")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    missing_after = int(df.isnull().sum().sum())
    return df, {
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": duplicates_before,
        "missing_cells_before": missing_before,
        "missing_cells_after": missing_after,
        "original_columns": original_columns,
        "final_columns": len(df.columns),
    }

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find {INPUT_FILE.name}. Keep it in the same folder as this script."
        )

    raw_df = pd.read_csv(INPUT_FILE)
    cleaned_df, stats = clean_data(raw_df)

    # Save dates in a consistent dd-mm-yyyy format for the CSV output.
    output_df = cleaned_df.copy()
    output_df["order_date"] = output_df["order_date"].dt.strftime("%d-%m-%Y")
    output_df.to_csv(OUTPUT_FILE, index=False)

    summary = f"""DATA CLEANING AND PREPROCESSING - SUMMARY

Input file: {INPUT_FILE.name}
Output file: {OUTPUT_FILE.name}

RECORD COUNTS
Rows before cleaning : {stats['original_rows']}
Rows after cleaning  : {stats['cleaned_rows']}
Exact duplicates removed: {stats['duplicates_removed']}

MISSING VALUES
Missing cells before cleaning: {stats['missing_cells_before']}
Missing cells after cleaning : {stats['missing_cells_after']}

CLEANING OPERATIONS
1. Standardized column names to lowercase_with_underscores.
2. Removed leading and trailing spaces from text values.
3. Standardized gender values to Male, Female, or Unknown.
4. Standardized country names (for example, USA -> United States).
5. Standardized payment method labels.
6. Converted order_date to a consistent date type and output format dd-mm-yyyy.
7. Converted quantity and unit_price to numeric values.
8. Treated invalid or impossible numeric values as missing.
9. Filled missing categorical values with Unknown.
10. Filled missing quantity and unit_price values with their respective medians.
11. Kept missing email and invalid/missing order dates blank instead of guessing.
12. Removed exact duplicate rows.
13. Created total_amount = quantity * unit_price.

FINAL DATA TYPES
{cleaned_df.dtypes.to_string()}

NOTE
This is a practice sales dataset created for demonstrating the internship task.
The cleaning rules are documented and should be adjusted for a real business dataset.
"""
    SUMMARY_FILE.write_text(summary, encoding="utf-8")
    print("Data cleaning completed successfully!")
    print(f"Cleaned dataset: {OUTPUT_FILE}")
    print(f"Summary report : {SUMMARY_FILE}")
    print(f"Rows: {stats['original_rows']} -> {stats['cleaned_rows']}")

if __name__ == "__main__":
    main()
