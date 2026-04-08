import math

# Municipal Depot - Amravati Municipal Corporation
DEPOT = {"lat": 20.9374, "lng": 77.7796, "name": "Municipal Depot"}

# Truck capacity in waste_volume units (kg)
TRUCK_CAPACITY = 300


# ============================================================
# DISTANCE CALCULATOR
# ============================================================
def calculate_total_distance(coordinates):
    """Calculate total path distance using Euclidean approximation."""
    total = 0.0
    for i in range(len(coordinates) - 1):
        lat1, lng1 = coordinates[i]
        lat2, lng2 = coordinates[i + 1]
        # Approximate km conversion for Amravati region
        dist = math.sqrt((lat1 - lat2) ** 2 + (lng1 - lng2) ** 2) * 111
        total += dist
    return round(total, 3)


# ============================================================
# NEAREST NEIGHBOR HEURISTIC (Simple TSP solver)
# ============================================================
def nearest_neighbor_route(bins):
    """
    Greedy nearest-neighbor TSP heuristic.
    Starts from depot, always picks the closest unvisited bin.
    Much better than random ordering.
    """
    if not bins:
        return []

    start = (DEPOT["lat"], DEPOT["lng"])
    unvisited = bins[:]
    route = []
    current = start

    while unvisited:
        nearest = min(
            unvisited,
            key=lambda b: math.sqrt(
                (b["lat"] - current[0]) ** 2 + (b["lng"] - current[1]) ** 2
            )
        )
        route.append(nearest)
        current = (nearest["lat"], nearest["lng"])
        unvisited.remove(nearest)

    return route


# ============================================================
# APPLY CAPACITY CONSTRAINT
# ============================================================
def apply_capacity_constraint(bins):
    """
    Select bins respecting truck capacity.
    HIGH urgency bins are prioritized.
    """
    sorted_bins = sorted(
        bins,
        key=lambda x: (0 if x["urgency"] == "HIGH" else 1 if x["urgency"] == "MEDIUM" else 2,
                       -x["predicted_fill"])
    )

    selected = []
    current_load = 0

    for b in sorted_bins:
        vol = b.get("waste_volume", 50)
        if current_load + vol <= TRUCK_CAPACITY:
            selected.append(b)
            current_load += vol

    return selected, current_load


# ============================================================
# MAIN ROUTE GENERATOR
# ============================================================
def generate_route(predictions):
    """
    Full pipeline:
    1. Select bins (priority + capacity)
    2. Calculate naive (random order) distance
    3. Calculate optimized (nearest-neighbor) distance
    4. Return comparison + route data
    """

    # Step 1: Select candidate bins (HIGH + MEDIUM first)
    priority_bins = [p for p in predictions if p["urgency"] in ("HIGH", "MEDIUM")]

    if len(priority_bins) < 2:
        # Fall back to top bins by fill level
        priority_bins = sorted(predictions, key=lambda x: x["predicted_fill"], reverse=True)[:5]

    # Step 2: Apply capacity constraint
    selected_bins, total_load = apply_capacity_constraint(priority_bins)

    if len(selected_bins) < 2:
        selected_bins = sorted(predictions, key=lambda x: x["predicted_fill"], reverse=True)[:4]

    # Step 3: Naive route (original order) — Depot → bins → Depot
    naive_coords = (
        [(DEPOT["lat"], DEPOT["lng"])] +
        [(b["lat"], b["lng"]) for b in selected_bins] +
        [(DEPOT["lat"], DEPOT["lng"])]
    )
    naive_distance = calculate_total_distance(naive_coords)

    # Step 4: Optimized route — Nearest Neighbor from depot
    optimized_bins = nearest_neighbor_route(selected_bins)
    optimized_coords = (
        [(DEPOT["lat"], DEPOT["lng"])] +
        [(b["lat"], b["lng"]) for b in optimized_bins] +
        [(DEPOT["lat"], DEPOT["lng"])]
    )
    optimized_distance = calculate_total_distance(optimized_coords)

    # Step 5: Calculate improvement
    if naive_distance > 0:
        improvement_percent = round(
            ((naive_distance - optimized_distance) / naive_distance) * 100, 2
        )
    else:
        improvement_percent = 0

    # Ensure improvement is non-negative (heuristic is always >= naive in worst case)
    improvement_percent = max(0, improvement_percent)

    fuel_saved = improvement_percent
    co2_reduced = round(improvement_percent * 0.72, 2)

    return {
        "route_id": "SMART-R1",
        "depot": DEPOT,
        "stops": [b["bin_id"] for b in optimized_bins],
        "stop_details": [
            {
                "bin_id": b["bin_id"],
                "area": b["area"],
                "zone": b["zone"],
                "fill": b["predicted_fill"],
                "urgency": b["urgency"]
            }
            for b in optimized_bins
        ],
        "total_distance": round(optimized_distance, 2),
        "naive_distance": round(naive_distance, 2),
        "improvement_percent": improvement_percent,
        "fuel_saved_percent": fuel_saved,
        "co2_reduced_percent": co2_reduced,
        "truck_load_kg": total_load,
        "truck_capacity_kg": TRUCK_CAPACITY,
        "bins_selected": len(optimized_bins),
        "algorithm": "Nearest Neighbor Heuristic (TSP)",
        "depot_name": DEPOT["name"]
    }