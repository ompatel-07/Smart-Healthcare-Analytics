
import pandas as pd
from pathlib import Path

# Load cleaned dataset
file_path = Path("dataset") / "Hospital_ER_Cleaned.csv"
df = pd.read_csv(file_path)

print("========== CLEANED DATASET VALIDATION ==========")

# Check gender categories
print("\nGender values before standardization:")
print(df["gender"].value_counts(dropna=False))

# Check race categories
print("\nRace categories:")
print(df["race"].value_counts(dropna=False))

# Check department referral categories
print("\nDepartment referral categories:")
print(df["department_referral"].value_counts(dropna=False))

# Check admission status
print("\nAdmission status:")
print(df["admission_flag"].value_counts(dropna=False))

# Check satisfaction score range
print("\nSatisfaction score statistics:")
print(df["satisfaction_score"].describe())

# Check date range
df["admission_datetime"] = pd.to_datetime(
    df["admission_datetime"]
)

print("\nAdmission date range:")
print("Earliest:", df["admission_datetime"].min())
print("Latest:", df["admission_datetime"].max())

print("\nCleaned dataset validation completed!")
