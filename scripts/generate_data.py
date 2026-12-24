"""Tạo ma trận TSP theo kế hoạch thực nghiệm của TV2."""

import argparse
import math
from pathlib import Path
from random import Random

EUCLID_SMALL = (5, 7, 9, 10, 11, 12, 14, 16, 18, 20)
EUCLID_LARGE = (30, 50, 100, 150, 200, 300, 400, 500)
RUNS = range(1, 6)


def uniform_points(n, rng):
    return [(rng.uniform(0, 1000), rng.uniform(0, 1000)) for _ in range(n)]


def clustered_points(n, rng):
    """Đặt tối đa ba đỉnh gần mỗi tâm trên đường tròn."""
    points = []
    clusters = (n + 2) // 3
    rotation = rng.uniform(0, math.tau)
    for group in range(clusters):
        angle = rotation + math.tau * group / clusters
        cx, cy = 450 * math.cos(angle), 450 * math.sin(angle)
        for _ in range(min(3, n - len(points))):
            direction = rng.uniform(0, math.tau)
            radius = rng.uniform(0, 2)
            points.append((cx + radius * math.cos(direction), cy + radius * math.sin(direction)))
    rng.shuffle(points)
    return points


def alternating_points(n, rng):
    """Đặt 0 ở gốc và các đỉnh còn lại luân phiên hai phía trên trục."""
    growth = rng.uniform(1.8, 1.95)
    scale = rng.uniform(0.5, 1.5)
    points = [(scale * (-growth) ** step, 0.0) for step in range(n - 1)]
    rng.shuffle(points)
    return [(0.0, 0.0), *points]


def non_metric_weight(u, v, rng):
    # MST là hình sao qua 0, còn cặp lá kề thứ tự có cạnh đắt.
    if u == 0:
        return rng.randint(1, 2)
    if v == u + 1:
        return 1000
    return rng.randint(3, 5)


def make_matrix(n, rng, point_generator):
    matrix = [[0.0] * n for _ in range(n)]
    if point_generator is None:
        for u in range(n):
            for v in range(u + 1, n):
                matrix[u][v] = matrix[v][u] = non_metric_weight(u, v, rng)
    else:
        points = point_generator(n, rng)
        for u in range(n):
            for v in range(u + 1, n):
                matrix[u][v] = matrix[v][u] = math.dist(points[u], points[v])
    return matrix


DATASETS = (
    ("random_euclid", EUCLID_SMALL + EUCLID_LARGE, uniform_points),
    ("wc_bnb", (5, 7, 9, 10, 11, 12, 13, 14), clustered_points),
    ("wc_nn", (6, 8, 10, 12, 14, 16, 18, 20), alternating_points),
    ("non_metric", (6, 8, 10), None),
)


def write_instance(directory, dataset, n, run_id, point_generator):
    seed = 1000 * n + run_id
    matrix = make_matrix(n, Random(seed), point_generator)
    path = directory / f"{dataset}_n{n:03d}_r{run_id}.tsp"
    with path.open("w", encoding="ascii", newline="\n") as output:
        output.write("# dataset_type n run_id seed is_metric\n")
        output.write(f"{dataset} {n} {run_id} {seed} {int(point_generator is not None)}\n")
        output.write(f"{n}\n")
        for row in matrix:
            # 17 chữ số có nghĩa đủ để đọc lại cùng giá trị double.
            output.write(" ".join(f"{value:.17g}" for value in row) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Sinh dữ liệu TSP cho benchmark.")
    parser.add_argument(
        "--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data"
    )
    directory = parser.parse_args().output_dir
    directory.mkdir(parents=True, exist_ok=True)
    count = 0
    for dataset, sizes, point_generator in DATASETS:
        for n in sizes:
            for run_id in RUNS:
                write_instance(directory, dataset, n, run_id, point_generator)
                count += 1
    print(f"Da sinh {count} file .tsp trong {directory}")


if __name__ == "__main__":
    main()
