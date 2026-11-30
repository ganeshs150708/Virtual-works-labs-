
# DATA CLEANING & STRUCTURAL VALIDATION

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load Dataset
df = pd.read_csv("raw_dataset.csv")

print("Original Dataset:")
print(df.head())

# 2. Dataset Information
print("\nDataset Information:")
print(df.info())

print("\nDataset Shape:")
print(df.shape)

# 3. Check Duplicate Records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Remove duplicates
df = df.drop_duplicates()

# 4. Check Missing Values
print("\nMissing Values:")
print(df.isnull().sum())

# Visualize missing values
plt.figure(figsize=(10, 5))
sns.heatmap(df.isnull(), cbar=False, cmap="viridis")
plt.title("Missing Values in Dataset")
plt.show()

# 5. Handle Missing Values
for col in df.columns:

    if df[col].isnull().sum() > 0:

        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())

        else:
            mode = df[col].mode()

            if not mode.empty:
                df[col] = df[col].fillna(mode.iloc[0])

# 6. Standardize Column Names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# 7. Remove Unnecessary Spaces
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 8. Standardize Text Values
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.lower()

# 9. Check Data Types
print("\nData Types:")
print(df.dtypes)

# 10. Validate Data
print("\nFinal Missing Values:")
print(df.isnull().sum())

print("\nFinal Duplicate Records:")
print(df.duplicated().sum())

# 11. Save Cleaned Dataset
df.to_csv("cleaned_dataset.csv", index=False)

print("\nData Cleaning Completed Successfully!")
print("Cleaned Dataset Shape:", df.shape)
