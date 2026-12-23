import pandas as pd
from benchmark import benchmark_pce

dimensions = [2, 4, 6, 8, 10, 12, 14, 15]

orders = [1, 2, 3]

results = []

for d in dimensions:

    for p in orders:

        print(f"Running d={d}, p={p}")

        result = benchmark_pce(d, p)

        results.append(result)

        print(
            "Time:",
            result["total_time"]
        )

df = pd.DataFrame(results)

df.to_csv(
    "pce_benchmark_results.csv",
    index=False
)

print(df)   