import sys
import time
import csv
import statistics
from pathlib import Path
import matplotlib.pyplot as plt

sys.path.append(str(Path(__file__).parent.parent))

from algorithms.sorting import merge_sort
from algorithms.knapsack import knapsack
from algorithms.dijkstra import dijkstra
from algorithms.tsp import nearest_neighbor


def create_parcels(size):
    parcels = []

    for i in range(size):
        parcels.append({
            "parcel_id": f"P{i}",
            "customer_name": f"Customer{i}",
            "weight": (i % 5) + 1,
            "value": (i * 10) + 20,
            "priority": (i % 3) + 1,
            "deadline": f"2026-12-{(i % 28) + 1:02d}",
            "destination": f"L{i}"
        })

    return parcels


def create_graph(size):
    graph = {}

    for i in range(size):
        node = f"L{i}"
        graph[node] = []

    for i in range(size - 1):
        graph[f"L{i}"].append((f"L{i+1}", 5))
        graph[f"L{i+1}"].append((f"L{i}", 5))

    for i in range(size - 2):
        graph[f"L{i}"].append((f"L{i+2}", 8))
        graph[f"L{i+2}"].append((f"L{i}", 8))

    return graph


def measure_time(function, repetitions=30):

    function()

    execution_times = []

    for _ in range(repetitions):
        start = time.perf_counter()
        function()
        end = time.perf_counter()

        execution_times.append(end - start)

    return statistics.median(execution_times)


def main():

    sizes = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

    sorting_times = []
    knapsack_times = []
    dijkstra_times = []
    tsp_times = []

    print("========== PERFORMANCE TESTING ==========")

    for size in sizes:

        parcels = create_parcels(size)
        graph = create_graph(size)

        sorting_time = measure_time(
            lambda: merge_sort([p.copy() for p in parcels])
        )

        knapsack_time = measure_time(
            lambda: knapsack([p.copy() for p in parcels], 50)
        )

        dijkstra_time = measure_time(
            lambda: dijkstra(graph, "L0")
        )

        destinations = sorted(
            node for node in graph if node != "L0"
        )

        tsp_time = measure_time(
            lambda: nearest_neighbor(
                graph, "L0", destinations
            )
        )

        sorting_times.append(sorting_time)
        knapsack_times.append(knapsack_time)
        dijkstra_times.append(dijkstra_time)
        tsp_times.append(tsp_time)

        print("\nInput Size:", size)
        print("Merge Sort Time:", sorting_time)
        print("Knapsack Time:", knapsack_time)
        print("Dijkstra Time:", dijkstra_time)
        print("TSP Time:", tsp_time)

    results_folder = Path(__file__).parent.parent / "Results"
    results_folder.mkdir(exist_ok=True)

    with open(
        results_folder / "runtime_results.csv",
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Input Size",
            "Merge Sort Time",
            "Knapsack Time",
            "Dijkstra Time",
            "TSP Time"
        ])

        for i in range(len(sizes)):
            writer.writerow([
                sizes[i],
                sorting_times[i],
                knapsack_times[i],
                dijkstra_times[i],
                tsp_times[i]
            ])

    # Generate combined runtime graph
    plt.figure(figsize=(10, 6))

    plt.plot(
        sizes, sorting_times,
        marker="o", label="Merge Sort"
    )

    plt.plot(
        sizes, knapsack_times,
        marker="o", label="Knapsack"
    )

    plt.plot(
        sizes, dijkstra_times,
        marker="o", label="Dijkstra"
    )

    plt.plot(
        sizes, tsp_times,
        marker="o", label="TSP"
    )

    plt.xlabel("Input Size")
    plt.ylabel("Execution Time (seconds)")
    plt.title("Algorithm Runtime Comparison")

    plt.legend()
    plt.grid(True)

    plt.savefig(
        results_folder / "runtime_chart.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    print("\nRuntime results saved successfully.")
    print("Runtime chart saved in Results folder.")


if __name__ == "__main__":
    main()