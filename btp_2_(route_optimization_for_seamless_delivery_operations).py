from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.cluster import KMeans


app = Flask(__name__)


@dataclass(frozen=True)
class OptimizerConfig:
    customers: int = 50
    vehicles: int = 4
    capacity: int = 25
    iterations: int = 70
    ants: int = 16
    seed: int = 42


WAREHOUSE = np.array([50, 50])
COLORS = ["#2563eb", "#16a34a", "#9333ea", "#ea580c", "#0891b2", "#db2777"]


def distance(p1: np.ndarray | list[float], p2: np.ndarray | list[float]) -> float:
    point_1 = np.asarray(p1)
    point_2 = np.asarray(p2)
    return float(np.sqrt(((point_1 - point_2) ** 2).sum()))


def generate_customers(count: int, rng: np.random.Generator) -> pd.DataFrame:
    locations = rng.integers(0, 100, size=(count, 2))
    demand = rng.integers(1, 10, count)
    time_start = rng.integers(0, 100, count)
    time_end = time_start + rng.integers(40, 100, count)

    return pd.DataFrame(
        {
            "Customer_ID": range(1, count + 1),
            "x": locations[:, 0],
            "y": locations[:, 1],
            "demand": demand,
            "time_start": time_start,
            "time_end": time_end,
        }
    )


def calculate_cvrptw_cost(
    route: list[int],
    cluster_df: pd.DataFrame,
    cluster_points: np.ndarray,
    capacity: int,
    penalty_weight: int = 10,
) -> float:
    demands = [0] + cluster_df["demand"].tolist()
    time_starts = [0] + cluster_df["time_start"].tolist()
    time_ends = [float("inf")] + cluster_df["time_end"].tolist()

    total_distance = 0.0
    current_time = 0.0
    current_load = 0
    penalty = 0.0

    for i in range(len(route) - 1):
        current_node = route[i]
        next_node = route[i + 1]
        travel = distance(cluster_points[current_node], cluster_points[next_node])
        total_distance += travel
        current_time += travel

        if next_node == 0:
            current_load = 0
            current_time = 0
            continue

        current_load += int(demands[next_node])
        if current_load > capacity:
            penalty += 100

        if current_time < time_starts[next_node]:
            current_time = float(time_starts[next_node])

        if current_time > time_ends[next_node]:
            penalty += current_time - time_ends[next_node]

    return total_distance + penalty_weight * penalty


def aco_cvrptw(
    points: np.ndarray,
    cluster_df: pd.DataFrame,
    capacity: int,
    rng: np.random.Generator,
    iterations: int = 70,
    ants: int = 16,
    alpha: float = 1,
    beta: float = 3,
    evaporation: float = 0.5,
) -> tuple[list[int], float, list[float]]:
    node_count = len(points)
    pheromone = np.ones((node_count, node_count))

    best_route: list[int] | None = None
    best_cost = float("inf")
    convergence: list[float] = []

    demands = [0] + cluster_df["demand"].tolist()
    time_starts = [0] + cluster_df["time_start"].tolist()
    time_ends = [float("inf")] + cluster_df["time_end"].tolist()

    for _ in range(iterations):
        all_routes: list[list[int]] = []
        all_costs: list[float] = []

        for _ in range(ants):
            visited: set[int] = set()
            route = [0]
            current_load = 0
            current_time = 0.0
            safety_counter = 0

            while len(visited) < node_count - 1:
                safety_counter += 1
                if safety_counter > node_count * 30:
                    break

                current = route[-1]
                probabilities = []
                candidates = []

                for candidate in range(1, node_count):
                    if candidate in visited:
                        continue
                    if current_load + demands[candidate] > capacity:
                        continue

                    travel_time = distance(points[current], points[candidate])
                    arrival_time = current_time + travel_time
                    if arrival_time > time_ends[candidate]:
                        continue

                    tau = pheromone[current][candidate] ** alpha
                    eta = (1 / max(travel_time, 0.001)) ** beta
                    probabilities.append(tau * eta)
                    candidates.append(candidate)

                if not candidates:
                    for candidate in range(1, node_count):
                        if candidate not in visited and current_load + demands[candidate] <= capacity:
                            candidates.append(candidate)
                            probabilities.append(1.0)

                if not candidates:
                    route.append(0)
                    current_load = 0
                    current_time = 0
                    continue

                probability_array = np.asarray(probabilities, dtype=float)
                probability_array = probability_array / probability_array.sum()
                next_node = int(rng.choice(candidates, p=probability_array))

                route.append(next_node)
                visited.add(next_node)

                travel_time = distance(points[current], points[next_node])
                current_time += travel_time

                if current_time < time_starts[next_node]:
                    current_time = float(time_starts[next_node])

                current_load += int(demands[next_node])

            if route[-1] != 0:
                route.append(0)

            cost = calculate_cvrptw_cost(route, cluster_df, points, capacity)
            all_routes.append(route)
            all_costs.append(cost)

            if cost < best_cost:
                best_cost = cost
                best_route = route

        pheromone *= 1 - evaporation
        for route, cost in zip(all_routes, all_costs):
            if cost <= 0:
                continue
            for i in range(len(route) - 1):
                pheromone[route[i]][route[i + 1]] += 1 / cost

        convergence.append(round(best_cost, 2))

    return best_route or [0], best_cost, convergence


def route_distance(route: list[int], points: np.ndarray) -> float:
    return sum(distance(points[route[i]], points[route[i + 1]]) for i in range(len(route) - 1))


def route_segments(route: list[int], points: np.ndarray) -> list[list[dict[str, float]]]:
    segments = []
    current_segment = []

    for node in route:
        point = {"x": float(points[node][0]), "y": float(points[node][1])}
        current_segment.append(point)
        if node == 0 and len(current_segment) > 1:
            segments.append(current_segment)
            current_segment = [point]

    return segments


def time_window_summary(route: list[int], cluster_df: pd.DataFrame, points: np.ndarray) -> dict[str, int]:
    starts = [0] + cluster_df["time_start"].tolist()
    ends = [float("inf")] + cluster_df["time_end"].tolist()
    on_time = 0
    late = 0
    current_time = 0.0

    for i in range(len(route) - 1):
        next_node = route[i + 1]
        current_time += distance(points[route[i]], points[next_node])

        if next_node == 0:
            current_time = 0
            continue

        if current_time < starts[next_node]:
            current_time = float(starts[next_node])

        if current_time > ends[next_node]:
            late += 1
        else:
            on_time += 1

    return {"on_time": on_time, "late": late}


def serialize_customer(row: pd.Series) -> dict[str, Any]:
    return {
        "id": int(row["Customer_ID"]),
        "x": float(row["x"]),
        "y": float(row["y"]),
        "demand": int(row["demand"]),
        "timeStart": int(row["time_start"]),
        "timeEnd": int(row["time_end"]),
        "cluster": int(row["cluster"]),
    }


def optimize(config: OptimizerConfig, new_order: dict[str, Any] | None = None) -> dict[str, Any]:
    rng = np.random.default_rng(config.seed)
    df = generate_customers(config.customers, rng)

    kmeans = KMeans(n_clusters=config.vehicles, init="k-means++", random_state=config.seed, n_init=10)
    df["cluster"] = kmeans.fit_predict(df[["x", "y"]])

    dynamic_result = None
    if new_order:
        centroids = kmeans.cluster_centers_
        order_point = [new_order["x"], new_order["y"]]
        assigned_cluster = int(np.argmin([distance(order_point, centroid) for centroid in centroids]))
        df.loc[len(df)] = [
            len(df) + 1,
            int(new_order["x"]),
            int(new_order["y"]),
            int(new_order["demand"]),
            int(new_order["time_start"]),
            int(new_order["time_end"]),
            assigned_cluster,
        ]
        dynamic_result = {"assignedCluster": assigned_cluster}

    clusters = []
    total_distance = 0.0
    total_cost = 0.0
    total_vehicles_used = 0
    total_late = 0
    total_on_time = 0

    for cluster_id in range(config.vehicles):
        cluster_df = df[df["cluster"] == cluster_id].reset_index(drop=True)
        cluster_points = np.vstack([WAREHOUSE, cluster_df[["x", "y"]].values])
        route, cost, convergence = aco_cvrptw(
            cluster_points,
            cluster_df,
            config.capacity,
            rng,
            config.iterations,
            config.ants,
        )

        pure_distance = route_distance(route, cluster_points)
        vehicles_used = max(route.count(0) - 1, 1 if len(cluster_df) else 0)
        time_summary = time_window_summary(route, cluster_df, cluster_points)

        total_distance += pure_distance
        total_cost += cost
        total_vehicles_used += vehicles_used
        total_on_time += time_summary["on_time"]
        total_late += time_summary["late"]

        clusters.append(
            {
                "id": cluster_id,
                "color": COLORS[cluster_id % len(COLORS)],
                "customerCount": int(len(cluster_df)),
                "vehiclesUsed": int(vehicles_used),
                "distance": round(pure_distance, 2),
                "cost": round(cost, 2),
                "route": route,
                "segments": route_segments(route, cluster_points),
                "convergence": convergence,
                "timeSummary": time_summary,
            }
        )

    customers = [serialize_customer(row) for _, row in df.iterrows()]

    return {
        "warehouse": {"x": int(WAREHOUSE[0]), "y": int(WAREHOUSE[1])},
        "customers": customers,
        "clusters": clusters,
        "summary": {
            "totalCustomers": int(len(df)),
            "totalVehiclesUsed": int(total_vehicles_used),
            "totalDistance": round(total_distance, 2),
            "totalCost": round(total_cost, 2),
            "onTimeDeliveries": int(total_on_time),
            "lateDeliveries": int(total_late),
        },
        "dynamic": dynamic_result,
    }


def read_config(payload: dict[str, Any]) -> OptimizerConfig:
    return OptimizerConfig(
        customers=min(max(int(payload.get("customers", 50)), 12), 120),
        vehicles=min(max(int(payload.get("vehicles", 4)), 2), 6),
        capacity=min(max(int(payload.get("capacity", 25)), 8), 80),
        iterations=min(max(int(payload.get("iterations", 70)), 20), 160),
        ants=min(max(int(payload.get("ants", 16)), 8), 50),
        seed=min(max(int(payload.get("seed", 42)), 1), 9999),
    )


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.post("/api/optimize")
def optimize_route():
    payload = request.get_json(silent=True) or {}
    config = read_config(payload)
    new_order = payload.get("newOrder")
    return jsonify(optimize(config, new_order))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
