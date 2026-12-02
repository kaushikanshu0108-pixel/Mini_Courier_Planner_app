import csv
from pathlib import Path
from flask import Flask, jsonify, render_template, request

from algorithms.sorting import merge_sort
from algorithms.knapsack import knapsack
from algorithms.dijkstra import dijkstra, get_path, read_graph
from algorithms.tsp import nearest_neighbor
from algorithms.sorting import read_parcels

BASE = Path(__file__).parent
app = Flask(__name__)


def build_plan(data):
    capacity = int(data["capacity"])
    warehouse = str(data["warehouse"]).strip()
    locations = {str(l["id"]).strip(): str(l["name"]).strip() for l in data["locations"] if str(l["id"]).strip()}
    if capacity < 1:
        raise ValueError("Vehicle capacity must be at least 1 kg.")
    if warehouse not in locations:
        raise ValueError("Warehouse ID must be one of the locations.")

    graph = {loc: [] for loc in locations}
    roads = []
    for r in data["roads"]:
        a, b, d = str(r["from"]).strip(), str(r["to"]).strip(), int(r["distance"])
        if not a and not b:
            continue
        if a not in graph or b not in graph:
            raise ValueError(f"Road {a}-{b}: both ends must be existing locations.")
        if a == b or d < 1:
            raise ValueError(f"Road {a}-{b}: needs two different locations and distance >= 1.")
        graph[a].append((b, d))
        graph[b].append((a, d))
        roads.append({"from": a, "to": b, "distance": d})

    parcels = []
    for p in data["parcels"]:
        if not str(p["parcel_id"]).strip():
            continue
        if str(p["destination"]).strip() not in locations:
            raise ValueError(f"Parcel {p['parcel_id']}: unknown destination.")
        parcels.append({
            "parcel_id": str(p["parcel_id"]).strip(),
            "customer_name": str(p["customer_name"]).strip(),
            "weight": str(int(p["weight"])),
            "value": str(int(p["value"])),
            "priority": str(int(p["priority"])),
            "deadline": str(p["deadline"]).strip(),
            "destination": str(p["destination"]).strip(),
        })
    if not parcels:
        raise ValueError("Add at least one parcel.")

    sorted_parcels = merge_sort(parcels)
    selected, max_value = knapsack(sorted_parcels, capacity)
    selected_ids = {p["parcel_id"] for p in selected}
    total_weight = sum(int(p["weight"]) for p in selected)
    destinations = {p["destination"] for p in selected}

    distances, previous = dijkstra(graph, warehouse)
    bad = sorted(d for d in destinations if distances[d] == float("inf"))
    if bad:
        raise ValueError("No route from the warehouse to: " + ", ".join(locations[b] for b in bad))

    paths = []
    for d in sorted(destinations):
        path = get_path(previous, d)
        paths.append({"destination": locations[d], "path": [locations[n] for n in path],
                      "distance": distances[d]})

    route, total_distance = nearest_neighbor(graph, warehouse, destinations)
    return {
        "sorted": [dict(p, selected=p["parcel_id"] in selected_ids, destination_name=locations[p["destination"]]) for p in sorted_parcels],
        "selected": [dict(p, destination_name=locations[p["destination"]]) for p in selected],
        "total_weight": total_weight, "capacity": capacity, "max_value": max_value,
        "paths": paths,
        "route": route, "route_names": [locations[n] for n in route], "total_distance": total_distance,
        "summary": {"received": len(parcels), "selected": len(selected), "not_selected": len(parcels) - len(selected),
                    "remaining": capacity - total_weight, "destinations": len(destinations)},
        "map": {"nodes": [{"id": k, "name": v} for k, v in locations.items()], "roads": roads,
                "warehouse": warehouse},
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/plan", methods=["POST"])
def plan():
    try:
        return jsonify(build_plan(request.get_json(force=True)))
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e) or "Invalid input."}), 400


@app.route("/api/sample")
def sample():
    graph, names = read_graph()
    seen, roads = set(), []
    with (BASE / "data" / "location.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = frozenset((r["location_id"], r["connected_location"]))
            if key not in seen:
                seen.add(key)
                roads.append({"from": r["location_id"], "to": r["connected_location"], "distance": int(r["distance"])})
    return jsonify({
        "capacity": 15, "warehouse": "L1",
        "locations": [{"id": k, "name": names.get(k, k)} for k in graph],
        "roads": roads, "parcels": read_parcels(),
    })


@app.route("/api/benchmarks")
def benchmarks():
    with (BASE / "Results" / "runtime_results.csv").open(newline="") as f:
        return jsonify(list(csv.DictReader(f)))


if __name__ == "__main__":
    app.run(debug=True)
