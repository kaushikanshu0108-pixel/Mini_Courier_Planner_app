
import csv
from pathlib import Path


def read_parcels():
    file_path = Path(__file__).parent.parent / "data" / "parcel.csv"

    with file_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        parcels = list(reader)

    return parcels


def merge(left, right):
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if (int(left[i]["priority"]), left[i]["deadline"]) <= (int(right[j]["priority"]), right[j]["deadline"]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


def merge_sort(parcels):
    if len(parcels) <= 1:
        return parcels

    mid = len(parcels) // 2

    left = merge_sort(parcels[:mid])
    right = merge_sort(parcels[mid:])

    return merge(left, right)


def main():
    parcels = read_parcels()
    sorted_parcels = merge_sort(parcels)

    print("\nSORTED PARCELS")
    print("-" * 65)

    for parcel in sorted_parcels:
        print(
            parcel["parcel_id"],
            parcel["customer_name"],
            "Priority:", parcel["priority"],
            "Deadline:", parcel["deadline"]
        )


if __name__ == "__main__":
    main()
