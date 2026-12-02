
import csv
from pathlib import Path


def read_parcels():
    file_path = Path(__file__).parent.parent / "data" / "parcel.csv"

    with open(file_path, "r") as file:
        reader = csv.DictReader(file)
        parcels = list(reader)

    return parcels


def knapsack(parcels, capacity):
    n = len(parcels)

    dp = [[0 for j in range(capacity + 1)] for i in range(n + 1)]

    for i in range(1, n + 1):
        weight = int(parcels[i - 1]["weight"])
        value = int(parcels[i - 1]["value"])

        for w in range(capacity + 1):
            if weight <= w:
                dp[i][w] = max(
                    value + dp[i - 1][w - weight],
                    dp[i - 1][w]
                )
            else:
                dp[i][w] = dp[i - 1][w]

    selected = []
    w = capacity

    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= int(parcels[i - 1]["weight"])

    selected.reverse()

    return selected, dp[n][capacity]


def main():
    parcels = read_parcels()
    capacity = 15

    selected, total_value = knapsack(parcels, capacity)

    total_weight = sum(int(p["weight"]) for p in selected)

    print("\nSELECTED PARCELS")
    print("-" * 55)

    for parcel in selected:
        print(
            parcel["parcel_id"],
            parcel["customer_name"],
            "Weight:", parcel["weight"],
            "Value:", parcel["value"]
        )

    print("-" * 55)
    print("Total Weight:", total_weight, "kg")
    print("Vehicle Capacity:", capacity, "kg")
    print("Maximum Total Value:", total_value)


if __name__ == "__main__":
    main()
