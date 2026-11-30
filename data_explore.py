
import pandas as pd

# Load the customer dataset
data = pd.read_csv("Mall_Customers.csv")

# Display first five records
print("FIRST FIVE RECORDS:")
print(data.head())

# Display dataset dimensions
print("\nDATASET SHAPE:")
print(data.shape)

# Display column information
print("\nDATASET INFORMATION:")
print(data.info())

# Display statistical summary
print("\nSTATISTICAL SUMMARY:")
print(data.describe())


import pandas as pd

data = pd.read_csv("Mall_Customers.csv")

# Check missing values
print("Missing values:")
print(data.isnull().sum())

print("Duplicate records:")
print(data.duplicated().sum())

data = data.drop("CustomerID", axis=1)

print(data.head())

print("Final dataset shape:", data.shape)
print(data.info())