
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD CLEANED DATASET
# ==========================================

input_file = Path("dataset") / "Hospital_ER_Cleaned.csv"
output_file = Path("dataset") / "Hospital_ER_Transformed.csv"

print("Loading cleaned healthcare dataset...")

df = pd.read_csv(input_file)

print("Records before standardization:", len(df))

# ==========================================
# STEP 2: STANDARDIZE GENDER VALUES
# ==========================================

print("\nGender values before standardization:")
print(df["gender"].value_counts())

gender_mapping = {
    "M": "Male",
    "Male": "Male",
    "F": "Female",
    "Female": "Female"
}

df["gender"] = (
    df["gender"]
    .astype("string")
    .str.strip()
    .map(gender_mapping)
)

print("\nGender values after standardization:")
print(df["gender"].value_counts(dropna=False))

# ==========================================
# STEP 3: VALIDATE AGE AND WAIT TIME
# ==========================================

print("\nPatient age range:")
print("Minimum age:", df["age"].min())
print("Maximum age:", df["age"].max())

print("\nPatient wait-time range:")
print("Minimum wait time:", df["wait_time"].min())
print("Maximum wait time:", df["wait_time"].max())

# ==========================================
# STEP 4: CHECK ADMISSION STATUS
# ==========================================

print("\nAdmission status:")
print(df["admission_flag"].value_counts(dropna=False))

# ==========================================
# STEP 5: CHECK SATISFACTION SCORES
# ==========================================

print("\nMissing satisfaction scores:")
print(df["satisfaction_score"].isnull().sum())

print("Available satisfaction scores:")
print(df["satisfaction_score"].notnull().sum())

# ==========================================
# STEP 6: CHECK DATA QUALITY
# ==========================================

print("\n========== FINAL DATA VALIDATION ==========")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:", df.duplicated().sum())

# ==========================================
# STEP 7: SAVE TRANSFORMED DATASET
# ==========================================

df.to_csv(output_file, index=False)

print("\nTransformed dataset saved successfully!")
print("Output file:", output_file)

print("\nFirst 5 transformed records:")
print(df.head())

print("\nDataset standardization completed successfully!")

