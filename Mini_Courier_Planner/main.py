
from algorithms.sorting import merge_sort
from algorithms.knapsack import knapsack
from algorithms.dijkstra import dijkstra, get_path
from algorithms.tsp import nearest_neighbor


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value.")


def read_integer(prompt, minimum):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")
            continue

        if value < minimum:
            print("Please enter a value of at least", minimum)
            continue
        return value


def collect_inputs():
    print("Enter the vehicle and warehouse details.")
    capacity = read_integer("Vehicle capacity (kg): ", 1)
    warehouse = read_text("Warehouse location ID: ")
    warehouse_name = read_text("Warehouse name: ")

    locations = {warehouse: warehouse_name}
    graph = {warehouse: []}

    location_count = read_integer("Number of other locations: ", 0)
    for index in range(location_count):
        print("\nLocation", index + 1)
        location_id = read_text("Location ID: ")
        if location_id in locations:
            raise ValueError("Location IDs must be unique.")
        locations[location_id] = read_text("Location name: ")
        graph[location_id] = []

    road_count = read_integer("\nNumber of roads/connections: ", 0)
    for index in range(road_count):
        print("\nConnection", index + 1)
        start = read_text("From location ID: ")
        end = read_text("To location ID: ")
        if start not in graph or end not in graph:
            raise ValueError("Road endpoints must be entered location IDs.")
        if start == end:
            raise ValueError("A road must connect two different locations.")
        distance = read_integer("Distance (km): ", 1)
        graph[start].append((end, distance))
        graph[end].append((start, distance))

    parcels = []
    parcel_count = read_integer("\nNumber of parcels: ", 0)
    for index in range(parcel_count):
        print("\nParcel", index + 1)
        destination = read_text("Destination location ID: ")
        if destination not in locations:
            raise ValueError("Parcel destination must be an entered location ID.")

        parcels.append({
            "parcel_id": read_text("Parcel ID: "),
            "customer_name": read_text("Customer name: "),
            "weight": str(read_integer("Weight (kg): ", 1)),
            "value": str(read_integer("Value: ", 0)),
            "priority": str(read_integer("Priority (smaller number = higher): ", 1)),
            "deadline": read_text("Deadline (for example, YYYY-MM-DD): "),
            "destination": destination,
        })

    return capacity, warehouse, parcels, graph, locations


def main():
    capacity, warehouse, parcels, graph, locations = collect_inputs()
    sorted_parcels = merge_sort(parcels)

    print("\n========== MINI COURIER PLANNER ==========")

    print("\n========== 1. PARCEL PRIORITIZATION ==========")

    for parcel in sorted_parcels:
        print("\nParcel ID:", parcel["parcel_id"])
        print("Customer:", parcel["customer_name"])
        print("Weight:", parcel["weight"], "kg")
        print("Value:", parcel["value"])
        print("Priority:", parcel["priority"])
        print("Deadline:", parcel["deadline"])
        print("Destination:", locations.get(parcel["destination"], parcel["destination"]))

    print("\n========== 2. OPTIMIZED PACKAGE SELECTION ==========")

    selected, maximum_value = knapsack(sorted_parcels, capacity)

    total_weight = 0

    for parcel in selected:
        print("\nParcel ID:", parcel["parcel_id"])
        print("Customer:", parcel["customer_name"])
        print("Weight:", parcel["weight"], "kg")
        print("Value:", parcel["value"])
        print("Destination:", locations.get(parcel["destination"], parcel["destination"]))

        total_weight += int(parcel["weight"])

    print("\nTotal Weight:", total_weight, "kg")
    print("Vehicle Capacity:", capacity, "kg")
    print("Maximum Total Value:", maximum_value)

    print("\n========== 3. SHORTEST DELIVERY PATHS ==========")

    destinations = set(parcel["destination"] for parcel in selected)

    distances, previous = dijkstra(graph, warehouse)
    unreachable = sorted(destination for destination in destinations
                         if distances[destination] == float("inf"))
    if unreachable:
        raise ValueError(
            "No route from the warehouse to: " + ", ".join(unreachable)
        )

    for destination in sorted(destinations):
        path = get_path(previous, destination)

        path_names = [locations.get(node, node) for node in path]

        print("\nDestination:", locations.get(destination, destination))
        print("Shortest Path:", " -> ".join(path_names))
        print("Distance:", distances[destination], "km")

    print("\n========== 4. FINAL DELIVERY ROUTE ==========")

    route, total_distance = nearest_neighbor(
        graph, warehouse, destinations
    )

    route_names = [locations.get(node, node) for node in route]

    print("Delivery Route:", " -> ".join(route_names))
    print("Total Route Distance:", total_distance, "km")


    print("\n========== 5. FINAL SUMMARY ==========")

    print("Total Parcels Received:", len(parcels))
    print("Total Parcels Selected:", len(selected))
    print("Total Parcels Not Selected:", len(parcels) - len(selected))

    print("Total Vehicle Capacity:", capacity, "kg")
    print("Total Weight Loaded:", total_weight, "kg")
    print("Remaining Capacity:", capacity - total_weight, "kg")

    print("Total Package Value:", maximum_value)
    print("Total Delivery Destinations:", len(destinations))
    print("Total Route Distance:", total_distance, "km")

    print("\nSelected Parcel IDs:")
    for parcel in selected:
        print(parcel["parcel_id"], "-", parcel["customer_name"])

    print("\n========== COURIER PLANNING COMPLETED ==========")


    print("\n========== PLANNING COMPLETED ==========")
     

if __name__ == "__main__":
    main()
