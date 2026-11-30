
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

# 1. Load dataset
data = pd.read_csv("Mall_Customers.csv")

# 2. Select features
X = data[["Annual Income (k$)", "Spending Score (1-100)"]]

# 3. Create K-Means model
kmeans = KMeans(
    n_clusters=5,
    random_state=42,
    n_init=10
)

# 4. Train model and assign clusters
data["Cluster"] = kmeans.fit_predict(X)

# 5. Display customer groups
print("Customer Segmentation Results:")
print(data.head(10))

# 6. Display cluster centers
print("\nCluster Centers:")
print(kmeans.cluster_centers_)

# 7. Visualize customer clusters
plt.figure(figsize=(10, 6))

for cluster in range(5):
    cluster_data = data[data["Cluster"] == cluster]

    plt.scatter(
        cluster_data["Annual Income (k$)"],
        cluster_data["Spending Score (1-100)"],
        label=f"Cluster {cluster}"
    )

# Plot centroids
centers = kmeans.cluster_centers_

plt.scatter(
    centers[:, 0],
    centers[:, 1],
    marker="X",
    s=200,
    label="Centroids"
)

plt.title("Mall Customer Segmentation")
plt.xlabel("Annual Income (k$)")
plt.ylabel("Spending Score (1-100)")
plt.legend()
plt.grid(True)

plt.show()

# 8. Save results
data.to_csv("mall_customers_clustered.csv", index=False)

print("\nClustered dataset saved successfully!")
