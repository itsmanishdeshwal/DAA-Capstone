# Mini-Courier Planner — DAA Capstone

## Overview
A Python prototype that prioritizes parcels, chooses an optimal set for one trip,
computes shortest paths, and builds an approximate delivery tour.

## Requirements
- Python 3.9 or newer
- No third-party packages required

## Run
Open a terminal in this project folder and run:

```bash
python main.py
```

On Windows, use `py main.py` if `python` is not recognized.

## Input files
- `data/parcels.csv`: parcel ID, destination, priority, deadline, weight, value.
- `data/roads.csv`: undirected roads and distances.

Distances and parcel data are illustrative sample values. Change the CSV files to
test other scenarios. Every destination used in `parcels.csv` must be present in
the road graph in `roads.csv`.

## Algorithms
1. **Sorting:** Python `sorted()` (Timsort), ordered by earliest deadline, then
   higher priority, then parcel ID. Time: O(n log n).
2. **0/1 Knapsack:** Dynamic programming selects parcels under the capacity.
   Time: O(nW), space: O(nW), where W is the integer capacity.
3. **Dijkstra:** Min-heap shortest paths for a non-negative weighted graph.
   Time: O((V+E) log V).
4. **Nearest-neighbor TSP heuristic:** repeatedly chooses the unvisited delivery
   stop with the smallest shortest-path distance, then returns to the depot.
   This is a heuristic and is not guaranteed to be the optimal tour.
5. **Benchmark:** measures sorting, knapsack and Dijkstra with synthetic data;
   writes `reports/runtime_results.csv`.

## Assumptions
- The road graph is undirected.
- All edge weights are non-negative distances.
- Parcel weights and box capacity are integers.
- Larger priority/value numbers mean more important parcels.
- Deadline is represented as hours from the current time; smaller means sooner.
- Each selected destination is visited once, even if multiple parcels share it.
- The nearest-neighbor route is an approximation, not an exact TSP solution.

## Project structure
```
Mini_Courier_Planner/
├── main.py
├── data/
│   ├── parcels.csv
│   └── roads.csv
├── reports/
│   ├── project_report.docx
│   ├── project_report.pdf
│   └── runtime_results.csv
└── screenshots/
    └── sample_output.txt
```

## Limitations and future improvements
- Use live maps/GPS and real traffic data.
- Support decimal parcel weights and multiple vehicles.
- Add vehicle capacity, fuel cost, delivery time windows and driver shifts.
- Compare nearest-neighbor with 2-opt or exact TSP for small graphs.
- Add a graphical interface and input validation for user-entered CSV files.
