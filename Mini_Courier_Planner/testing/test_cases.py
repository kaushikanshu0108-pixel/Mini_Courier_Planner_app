
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from algorithms.sorting import read_parcels, merge_sort
from algorithms.knapsack import knapsack
from algorithms.dijkstra import read_graph, dijkstra
from algorithms.tsp import nearest_neighbor


def test_sorting():
    parcels = read_parcels()
    sorted_parcels = merge_sort(parcels)

    priorities = [
        (int(p["priority"]), p["deadline"])
        for p in sorted_parcels
    ]

    assert priorities == sorted(priorities)
    print("Sorting Test Passed")


def test_knapsack():
    parcels = read_parcels()
    selected, total_value = knapsack(parcels, 15)

    total_weight = sum(int(p["weight"]) for p in selected)

    assert total_weight <= 15
    assert total_value == 245
    print("Knapsack Test Passed")


def test_dijkstra():
    graph, locations = read_graph()
    distances, previous = dijkstra(graph, "L1")
    assert distances["L2"] == 5
    assert distances["L3"] == 7
    assert distances["L4"] == 10
    assert distances["L5"] == 14

    print("Dijkstra Test Passed")


def test_tsp():
    graph, locations = read_graph()
    destinations = {"L3", "L4", "L5"}

    route, total_distance = nearest_neighbor(
        graph, "L1", destinations
    )

    assert route[0] == "L1"
    assert route[-1] == "L1"
    assert set(route[1:-1]) == destinations

    print("TSP Test Passed")


def main():
    test_sorting()
    test_knapsack()
    test_dijkstra()
    test_tsp()

    print("\nAll Test Cases Passed Successfully!")


if __name__ == "__main__":
    main()
