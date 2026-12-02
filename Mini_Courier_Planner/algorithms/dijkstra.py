
import csv
import heapq
from pathlib import Path


def read_graph():
    file_path = Path(__file__).parent.parent / "data" / "location.csv"

    graph = {}
    locations = {}

    with file_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            start = row["location_id"]
            end = row["connected_location"]
            distance = int(row["distance"])

            graph.setdefault(start, [])
            graph.setdefault(end, [])

            graph[start].append((end, distance))
            graph[end].append((start, distance))

            locations[start] = row["location_name"]

    return graph, locations


def dijkstra(graph, start):
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}

    distances[start] = 0
    priority_queue = [(0, start)]

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_distance > distances[current_node]:
            continue

        for neighbor, weight in graph[current_node]:
            distance = current_distance + weight

            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous[neighbor] = current_node

                heapq.heappush(priority_queue, (distance, neighbor))

    return distances, previous


def get_path(previous, destination):
    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = previous[current]

    path.reverse()
    return path


def main():
    graph, locations = read_graph()

    start = "L1"

    distances, previous = dijkstra(graph, start)

    print("\nSHORTEST DELIVERY PATHS")
    print("-" * 55)

    for location in graph:
        path = get_path(previous, location)
        path_names = [locations.get(node, node) for node in path]
        name = locations.get(location, location)

        print("\nDestination:", name)
        print("Path:", " -> ".join(path_names))

        if distances[location] == float("inf"):
            print("Distance: Not reachable")
        else:
            print("Distance:", distances[location], "km")


if __name__ == "__main__":
    main()
