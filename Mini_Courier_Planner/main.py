"""
Mini-Courier Planner
DAA Capstone Assignment | Python 3
Algorithms: Sorting, 0/1 Knapsack DP, Dijkstra, Nearest-Neighbor TSP,
and runtime benchmarking.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import csv
import heapq
import json
import random
import time


@dataclass
class Parcel:
    parcel_id: str
    destination: str
    priority: int       # larger number = higher priority
    deadline: int       # smaller number = earlier deadline (hours from now)
    weight: int         # integer capacity units
    value: int          # delivery importance/value score


# ------------------------- Sample data -------------------------

def load_data(path: str = "data/parcels.csv"):
    """Load parcel rows and graph edges from CSV files."""
    parcels = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(
                row["parcel_id"], row["destination"], int(row["priority"]),
                int(row["deadline"]), int(row["weight"]), int(row["value"])
            ))

    graph: Dict[str, Dict[str, int]] = {}
    with open("data/roads.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            a, b, d = row["from"], row["to"], int(row["distance"])
            graph.setdefault(a, {})[b] = d
            graph.setdefault(b, {})[a] = d
    return parcels, graph


# ------------------------- Phase 1: Problem design -------------------------

def explain_problem():
    print("\\nMINI-COURIER PLANNER")
    print("Plan parcels for one trip, pack the best set, and create a short delivery route.")
    print("Parcel fields: ID, destination, priority, deadline, weight, value.")
    print("Road network: undirected weighted graph; edge weights are distances.")
    print("Box capacity is configurable. Distances are illustrative sample units.")


# ------------------------- Phase 2: Sorting + 0/1 Knapsack -------------------------

def prioritize_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """
    Sort by: earlier deadline first, then higher priority, then parcel ID.
    Python's sorted uses Timsort: O(n log n) time, O(n) output space.
    """
    return sorted(parcels, key=lambda p: (p.deadline, -p.priority, p.parcel_id))


def knapsack_select(parcels: List[Parcel], capacity: int):
    """
    0/1 Knapsack DP. Each parcel is either selected completely or not selected.
    Returns selected parcels and maximum total value.
    Time O(n * capacity), space O(n * capacity).
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if p.weight <= cap:
                candidate = p.value + dp[i - 1][cap - p.weight]
                dp[i][cap] = max(dp[i][cap], candidate)

    selected = []
    cap = capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            p = parcels[i - 1]
            selected.append(p)
            cap -= p.weight
    selected.reverse()
    return selected, dp[n][capacity], dp


# ------------------------- Phase 3: Graph + Dijkstra + TSP approximation -------------------------

def dijkstra(graph: Dict[str, Dict[str, int]], source: str):
    """Single-source shortest paths using a min-heap. O((V+E) log V)."""
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    if source not in graph:
        return distances, previous

    distances[source] = 0
    heap = [(0, source)]
    while heap:
        dist, node = heapq.heappop(heap)
        if dist != distances[node]:
            continue
        for neighbor, weight in graph[node].items():
            new_dist = dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = node
                heapq.heappush(heap, (new_dist, neighbor))
    return distances, previous


def reconstruct_path(previous, target):
    if target not in previous:
        return []
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = previous[node]
    return list(reversed(path))


def shortest_distance(graph, start, end):
    distances, _ = dijkstra(graph, start)
    return distances.get(end, float("inf"))


def nearest_neighbor_route(graph, start, destinations):
    """
    Nearest-neighbor TSP heuristic using shortest-path distances between stops.
    It visits each distinct destination once, then returns to the depot.
    Approximation heuristic; not guaranteed to find the optimal TSP tour.
    """
    stops = list(dict.fromkeys([d for d in destinations if d != start]))
    if not stops:
        return [start], 0

    route = [start]
    current = start
    total = 0
    unvisited = set(stops)

    while unvisited:
        candidates = []
        for stop in unvisited:
            d = shortest_distance(graph, current, stop)
            if d < float("inf"):
                candidates.append((d, stop))
        if not candidates:
            raise ValueError("Some destinations are unreachable from the current location.")
        distance, next_stop = min(candidates, key=lambda x: (x[0], x[1]))
        total += distance
        route.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    back = shortest_distance(graph, current, start)
    if back < float("inf"):
        total += back
        route.append(start)
    return route, total


# ------------------------- Phase 4: Performance testing -------------------------

def benchmark():
    """Measure sorting, knapsack and Dijkstra on increasing synthetic input sizes."""
    print("\\nRUNTIME BENCHMARK (milliseconds; measured on this computer)")
    print(f"{'N':>7} {'Sorting':>12} {'Knapsack':>12} {'Dijkstra':>12}")
    rows = []
    for n in (20, 40, 80, 120):
        sample = [
            Parcel(f"P{i:04}", f"N{i%10}", random.randint(1, 5),
                   random.randint(1, 48), random.randint(1, 10), random.randint(1, 30))
            for i in range(n)
        ]
        t0 = time.perf_counter()
        prioritize_parcels(sample)
        sort_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        knapsack_select(sample, 60)
        knap_ms = (time.perf_counter() - t0) * 1000

        # A connected chain-like graph with extra edges.
        nodes = [f"N{i}" for i in range(max(10, n))]
        g = {node: {} for node in nodes}
        for i in range(len(nodes) - 1):
            w = random.randint(1, 20)
            g[nodes[i]][nodes[i+1]] = w
            g[nodes[i+1]][nodes[i]] = w
        t0 = time.perf_counter()
        dijkstra(g, nodes[0])
        dij_ms = (time.perf_counter() - t0) * 1000

        rows.append((n, sort_ms, knap_ms, dij_ms))
        print(f"{n:>7} {sort_ms:>12.4f} {knap_ms:>12.4f} {dij_ms:>12.4f}")

    with open("reports/runtime_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "sorting_ms", "knapsack_ms", "dijkstra_ms"])
        writer.writerows(rows)
    return rows


# ------------------------- Phase 5: Demonstration -------------------------

def run_planner(capacity=15, depot="Depot"):
    parcels, graph = load_data()
    explain_problem()

    print("\\n1) PRIORITIZED PARCELS")
    ordered = prioritize_parcels(parcels)
    for p in ordered:
        print(f"{p.parcel_id:>4} | {p.destination:<10} | deadline={p.deadline:>2}h "
              f"| priority={p.priority} | weight={p.weight} | value={p.value}")

    print(f"\\n2) OPTIMAL PACKING (capacity = {capacity})")
    selected, value, _ = knapsack_select(ordered, capacity)
    if selected:
        for p in selected:
            print(f"{p.parcel_id} -> {p.destination} (weight={p.weight}, value={p.value})")
    else:
        print("No parcel fits in the selected capacity.")
    print(f"Total packed weight: {sum(p.weight for p in selected)} / {capacity}")
    print(f"Maximum total value: {value}")

    print("\\n3) SHORTEST PATHS FROM DEPOT")
    distances, previous = dijkstra(graph, depot)
    for node in sorted(graph):
        print(f"{depot} to {node}: {distances[node]} | path: {' -> '.join(reconstruct_path(previous, node))}")

    print("\\n4) DELIVERY TOUR FOR SELECTED PARCELS")
    destinations = [p.destination for p in selected]
    try:
        route, distance = nearest_neighbor_route(graph, depot, destinations)
        print("Route:", " -> ".join(route))
        print("Total tour distance:", distance)
    except ValueError as exc:
        print("Route error:", exc)

    print("\\n5) PERFORMANCE TEST")
    benchmark()


if __name__ == "__main__":
    run_planner()
