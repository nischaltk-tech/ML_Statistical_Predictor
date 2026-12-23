import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "pce_benchmark_results.csv"
)

for p in sorted(df["p"].unique()):

    data = df[df["p"] == p].sort_values("d")

    plt.plot(
        data["d"],
        data["total_time"],
        marker="o",
        label=f"Order {p}"
    )

plt.xlabel("Number of random variables")
plt.ylabel("Computational time (s)")
plt.title("PCE Computational Scaling")
plt.yscale("log")
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()