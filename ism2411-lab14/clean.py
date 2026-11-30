"""
=============================================================================
ISM2411 Lab 14 — Clean a Messy Sales CSV
Author: Khushi Desai
Date: 2026-03-30

SELF-ASSESSMENT ANSWERS:
1. Which of the three cleaning decisions — drop, fill, or flag — feels most 
   ambiguous to you? What additional information would you want before 
   making that call on real data?
   Answer: Dropping missing essential identifiers (like order_id and order_date) 
   feels most ambiguous because losing rows discards potentially valuable 
   customer context. Before dropping, I would want to know if these records 
   can be recovered from a backup database or transaction logs using customer_id 
   or timestamps.

2. Look at your comments. If someone who didn't know the dataset read your 
   script, would they understand why you made each decision? Revise any 
   comment that only says what you did without saying why.
   Answer: Yes. Every transformation includes a 'why' comment explaining the 
   business rationale—such as why negative revenues are retained as customer 
   returns rather than treated as errors, and why extreme quantities like 9,999 
   are treated as system placeholders.

3. After running describe(), what is the most important thing you noticed 
   about this dataset that you did not expect when you first loaded it?
   Answer: The presence of negative values in unit_price or revenue highlights 
   that returns represent a significant volume of transactions, which would 
   skew average order value and total sales if unaddressed.
=============================================================================
"""

import pandas as pd

# ==========================================
# EXERCISE 1: Inspect
# ==========================================
print("--- EXERCISE 1: Inspect ---")
df = pd.read_csv("data/messy_sales.csv")

print("--- DataFrame Info ---")
df.info()

print("\n--- Missing Values Summary ---")
print(df.isnull().sum())

# Data Quality Issues observed:
# 1. column 'order_date' has missing values and is stored as an object dtype instead of datetime.
# 2. column 'unit_price' is stored as an object dtype due to currency symbols ($) and commas (,).
# 3. column 'quantity_sold' contains missing values and placeholder anomalies.


# ==========================================
# EXERCISE 2: Standardize column names
# ==========================================
print("\n--- EXERCISE 2: Standardize Column Names ---")
df.columns = df.columns.str.lower().str.replace(" ", "_", regex=False)
print("Updated column list:", list(df.columns))


# ==========================================
# EXERCISE 3: Handle missing values
# ==========================================
print("\n--- EXERCISE 3: Handle Missing Values ---")
print(f"Shape before handling missing values: {df.shape}")

# Drop rows missing essential identifiers (order_id or order_date) 
# because an order cannot be audited or tracked without its primary key and timestamp.
df = df.dropna(subset=["order_id", "order_date"])

# Fill numeric columns with low missing counts using the column mean 
# to preserve dataset size while maintaining general distribution trends.
numeric_cols = df.select_dtypes(include=["number"]).columns
for col in numeric_cols:
    if df[col].isnull().sum() > 0:
        mean_val = df[col].mean()
        df[col] = df[col].fillna(mean_val)

print(f"Shape after dropping essential-column rows: {df.shape}")
print("Missing values after filling/dropping:\n", df.isnull().sum())


# ==========================================
# EXERCISE 4: Fix types
# ==========================================
print("\n--- EXERCISE 4: Fix Types ---")

# Convert order_date to datetime, coercing unparseable formats/junk into NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
nat_count = df["order_date"].isnull().sum()
print(f"Number of dates that became NaT: {nat_count}")

# Clean unit_price by removing '$' and ',' then casting to float
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

# Convert quantity_sold to integer
df["quantity_sold"] = df["quantity_sold"].astype(int)

# Add revenue column for Lab 15 charts
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print("\nUpdated Data Types:")
print(df.dtypes)


# ==========================================
# EXERCISE 5: Check duplicates
# ==========================================
print("\n--- EXERCISE 5: Check Duplicates ---")
dup_count = df.duplicated().sum()
print(f"Number of duplicate rows: {dup_count}")

if dup_count > 0:
    df = df.drop_duplicates()

print(f"Shape after dropping duplicates: {df.shape}")


# ==========================================
# EXERCISE 6: Describe
# ==========================================
print("\n--- EXERCISE 6: Describe & Clean Anomalies ---")
print(df.describe())

# Suspicious statistics noticed:
# 1. Negative revenue/unit_price: Represents customer returns/refunds. We keep these as real financial data.
# 2. Absurdly high max quantity_sold (9,999): A test entry or system placeholder, not a real customer order.

# Action: Drop rows where quantity_sold is 9,999 because it distorts inventory and sales analysis.
df = df[df["quantity_sold"] != 9999]

print(f"Shape after removing placeholder quantities: {df.shape}")


# ==========================================
# EXERCISE 7: Save
# ==========================================
print("\n--- EXERCISE 7: Save Cleaned Data ---")
output_path = "data/clean_sales.csv"
df.to_csv(output_path, index=False)

# Reload and check types (normal read vs parse_dates)
print("\nReloading without parse_dates:")
df_test1 = pd.read_csv(output_path)
print(df_test1["order_date"].dtype)  # Comes back as object/text

print("\nReloading with parse_dates:")
df_test2 = pd.read_csv(output_path, parse_dates=["order_date"])
df_test2.info()
