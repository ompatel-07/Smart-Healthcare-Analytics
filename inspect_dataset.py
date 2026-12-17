
import pandas as pd
from pathlib import Path

# ==========================================
# STEP 1: LOAD THE HEALTHCARE DATASET
# ==========================================

file_path = Path("dataset") / "Hospital_ER_Data.csv"

if not file_path.exists():
    print("Dataset file not found!")
    raise SystemExit

print("Loading healthcare dataset...\n")

df = pd.read_csv(file_path)

# ==========================================
# STEP 2: DATASET OVERVIEW
# ==========================================

print("========== DATASET OVERVIEW ==========")
print("Total records:", df.shape[0])
print("Total columns:", df.shape[1])

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

print("\n========== FIRST 5 RECORDS ==========")
print(df.head())

print("\n========== DATA TYPES ==========")
print(df.dtypes)

# ==========================================
# STEP 3: DATA QUALITY CHECK
# ==========================================

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print("Total duplicates:", df.duplicated().sum())

# ==========================================
# STEP 4: INVESTIGATE ADMISSION FLAGS
# ==========================================

print("\n========== ADMISSION FLAG INVESTIGATION ==========")

flag1 = "Patient Admission Flag"
flag2 = "Patient Admission Flag.1"

print("\nFirst admission flag values:")
print(df[flag1].value_counts(dropna=False))

print("\nSecond admission flag values:")
print(df[flag2].value_counts(dropna=False))

print("\nAre both admission flag columns identical?")
print(df[flag1].equals(df[flag2]))

# ==========================================
# STEP 5: MISSING VALUE PERCENTAGES
# ==========================================

print("\n========== MISSING VALUE PERCENTAGES ==========")

missing_percentage = (df.isnull().mean() * 100).round(2)
print(missing_percentage)

# ==========================================
# STEP 6: PATIENT AGE STATISTICS
# ==========================================

print("\n========== PATIENT AGE STATISTICS ==========")
print(df["Patient Age"].describe())

# ==========================================
# STEP 7: PATIENT WAIT-TIME STATISTICS
# ==========================================

print("\n========== PATIENT WAIT-TIME STATISTICS ==========")
print(df["Patient Waittime"].describe())

# ==========================================
# STEP 8: INVESTIGATION COMPLETED
# ==========================================

print("\n==========================================")
print("Dataset investigation completed successfully!")
print("No data has been modified or deleted.")
print("==========================================")
