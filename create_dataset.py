import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing

# 1. Fetch the standard California Housing dataset
california = fetch_california_housing(as_frame=True)
df = california.frame

# 2. Inject missing values (NaN) into random spots in specific columns
np.random.seed(42)
mask_medinc = np.random.rand(len(df)) < 0.05  # 5% missing in MedInc
df.loc[mask_medinc, 'MedInc'] = np.nan

mask_house_age = np.random.rand(len(df)) < 0.03  # 3% missing in HouseAge
df.loc[mask_house_age, 'HouseAge'] = np.nan

# 3. Inject explicit duplicates (copy the first 10 rows and append them)
duplicates = df.head(10).copy()
df = pd.concat([df, duplicates], ignore_index=True)

# 4. Inject out-of-range records / anomalies
# For example, setting an impossible negative value for Median Income or House Age
df.loc[0, 'MedInc'] = -99.0
df.loc[1, 'HouseAge'] = 500.0  # Unrealistic house age

# 5. Save to your data directory
import os
os.makedirs("data", exist_ok=True)
output_path = "data/california_housing_projekt2.csv"
df.to_csv(output_path, index=False)

print(f"Wygenerowano lokalny zbiór testowy w: {output_path}")
print(f"Liczba wierszy: {len(df)}, Liczba kolumn: {len(df.columns)}")
