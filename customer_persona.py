
import pandas as pd

# Load clustered customer data
data = pd.read_csv("mall_customers_clustered.csv")

# Calculate average characteristics of each cluster
persona = data.groupby("Cluster").agg({
    "Age": "mean",
    "Annual Income (k$)": "mean",
    "Spending Score (1-100)": "mean"
}).round(2)

print("CUSTOMER PERSONA ANALYSIS")
print(persona)

# Count customers in each cluster
print("\nCUSTOMER COUNT IN EACH CLUSTER:")
print(data["Cluster"].value_counts().sort_index())
