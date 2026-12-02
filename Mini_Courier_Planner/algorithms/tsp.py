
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
    distances[start] = 0

    queue = [(0, start)]

    while queue:
        current_distance, current = heapq.heappop(queue)

        if current_distance > distances[current]:
            continue

        for neighbor, weight in graph[current]:
            distance = current_distance + weight

            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(queue, (distance, neighbor))

    return distances


def nearest_neighbor(graph, start, destinations):
    all_distances = {}

    for location in graph:
        all_distances[location] = dijkstra(graph, location)

    unvisited = set(destinations)
    unvisited.discard(start)

    route = [start]
    current = start
    total_distance = 0

    while unvisited:
        next_location = min(
            unvisited,
            key=lambda location: all_distances[current][location]
        )

        total_distance += all_distances[current][next_location]
        route.append(next_location)

        current = next_location
        unvisited.remove(current)

    total_distance += all_distances[current][start]
    route.append(start)

    return route, total_distance


def main():
    graph, locations = read_graph()

    start = "L1"
    destinations = set(graph.keys()) - {start}

    route, total_distance = nearest_neighbor(graph, start, destinations)

    route_names = [locations.get(node, node) for node in route]

    print("\nOPTIMIZED DELIVERY ROUTE")
    print("-" * 55)

    print("Route:", " -> ".join(route_names))
    print("Total Route Distance:", total_distance, "km")


if __name__ == "__main__":
    main()
