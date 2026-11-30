
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load clustered dataset
data = pd.read_csv("mall_customers_clustered.csv")

sns.set_style("whitegrid")

# Graph 1: Customer count in each cluster
plt.figure(figsize=(8, 5))

sns.countplot(data=data, x="Cluster")

plt.title("Customer Distribution by Cluster")
plt.xlabel("Customer Cluster")
plt.ylabel("Number of Customers")

plt.savefig("cluster_distribution.png")
plt.show()


# Graph 2: Income vs Spending Score
plt.figure(figsize=(9, 6))

sns.scatterplot(
    data=data,
    x="Annual Income (k$)",
    y="Spending Score (1-100)",
    hue="Cluster",
    palette="Set1",
    s=80
)

plt.title("Mall Customer Segmentation")
plt.xlabel("Annual Income (k$)")
plt.ylabel("Spending Score")
plt.legend(title="Customer Cluster")

plt.savefig("customer_segments.png")
plt.show()


# Graph 3: Average spending score
plt.figure(figsize=(8, 5))

sns.barplot(
    data=data,
    x="Cluster",
    y="Spending Score (1-100)",
    estimator="mean"
)

plt.title("Average Spending Score by Cluster")
plt.xlabel("Customer Cluster")
plt.ylabel("Average Spending Score")

plt.savefig("average_spending.png")
plt.show()

print("All visualizations created successfully!")
