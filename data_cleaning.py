
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD ORIGINAL DATASET
# ==========================================

input_file = Path("dataset") / "Hospital_ER_Data.csv"
output_file = Path("dataset") / "Hospital_ER_Cleaned.csv"

print("Loading original healthcare dataset...")

df = pd.read_csv(input_file)

print("Original records:", len(df))

# ==========================================
# STEP 2: REMOVE DUPLICATE ADMISSION FLAG
# ==========================================

# Both admission flag columns were verified as identical
df = df.drop(columns=["Patient Admission Flag.1"])

print("\nDuplicate admission flag column removed.")

# ==========================================
# STEP 3: REMOVE DIRECT IDENTIFIERS
# ==========================================

# Remove patient identifiers and names from the
# analytical dataset to reduce exposure of personal data.

identifier_columns = [
    "Patient Id",
    "Patient First Inital",
    "Patient Last Name"
]

df = df.drop(columns=identifier_columns)

print("Direct patient identifiers removed.")

# ==========================================
# STEP 4: HANDLE MISSING DEPARTMENT REFERRALS
# ==========================================

df["Department Referral"] = (
    df["Department Referral"].fillna("Not Specified")
)

print("Missing department referrals handled.")

# ==========================================
# STEP 5: PRESERVE MISSING SATISFACTION SCORES
# ==========================================

# Missing satisfaction scores are left as NaN.
# No artificial ratings are created.

print("Missing satisfaction scores preserved.")

# ==========================================
# STEP 6: CONVERT ADMISSION DATE
# ==========================================

df["Patient Admission Date"] = pd.to_datetime(
    df["Patient Admission Date"],
    format="%d-%m-%Y %H:%M",
    errors="coerce"
)

invalid_dates = df["Patient Admission Date"].isna().sum()

print("Invalid admission dates:", invalid_dates)

# ==========================================
# STEP 7: RENAME COLUMNS
# ==========================================

df = df.rename(columns={
    "Patient Admission Date": "admission_datetime",
    "Patient Gender": "gender",
    "Patient Age": "age",
    "Patient Race": "race",
    "Department Referral": "department_referral",
    "Patient Admission Flag": "admission_flag",
    "Patient Satisfaction Score": "satisfaction_score",
    "Patient Waittime": "wait_time"
})

# ==========================================
# STEP 8: CHECK CLEANED DATASET
# ==========================================

print("\n========== CLEANED DATASET ==========")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nDuplicate records:", df.duplicated().sum())

# ==========================================
# STEP 9: SAVE CLEANED DATASET
# ==========================================

df.to_csv(output_file, index=False)

print("\nCleaned dataset saved successfully!")
print("Output file:", output_file)

print("\nFirst 5 cleaned records:")
print(df.head())

print("\nData cleaning completed successfully!")
