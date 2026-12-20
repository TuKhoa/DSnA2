"""
[TV2] Script sinh dữ liệu test cho bài toán TSP theo docs/03_KE_HOACH_DATA_TEST.md.

Yêu cầu tối thiểu:
1. Bộ random_euclid:
   - Exact (10 mức): n in [5, 7, 9, 10, 11, 12, 14, 16, 18, 20], 5 lần/mức.
   - Approx lớn (8 mức): n in [30, 50, 100, 150, 200, 300, 400, 500], 5 lần/mức.
2. Bộ worst_case:
   - wc_bnb (8 mức): n in [5, 7, 9, 10, 11, 12, 13, 14], các cụm đỉnh gần nhau.
   - wc_nn (8 mức): n in [6, 8, 10, 12, 14, 16, 18, 20], bẫy tham lam Nearest Neighbor.
3. Bộ non_metric (3 mức): n in [6, 8, 10], vi phạm bất đẳng thức tam giác.
"""

import argparse
import math
import random
from pathlib import Path


def euclidean_matrix(points):
    n = len(points)
    matrix = [[0.0] * n for _ in points]
    for u in range(n):
        for v in range(u + 1, n):
            matrix[u][v] = matrix[v][u] = math.dist(points[u], points[v])
    return matrix


def random_euclid(n, rng):
    points = [(rng.uniform(0, 1000), rng.uniform(0, 1000)) for _ in range(n)]
    return euclidean_matrix(points)


def clustered_euclid(n, rng):
    # Nhóm tối đa ba đỉnh quanh mỗi tâm, các tâm nằm trên vòng tròn lớn.
    points = []
    cluster_count = (n + 2) // 3
    rotation = rng.uniform(0, math.tau)
    for cluster in range(cluster_count):
        angle = rotation + math.tau * cluster / cluster_count
        center_x, center_y = 450 * math.cos(angle), 450 * math.sin(angle)
        for _ in range(min(3, n - len(points))):
            direction = rng.uniform(0, math.tau)
            radius = rng.uniform(0, 2)
            points.append((center_x + radius * math.cos(direction),
                           center_y + radius * math.sin(direction)))
    rng.shuffle(points)
    return euclidean_matrix(points)


def nearest_neighbor_trap(n, rng):
    # Giữ đỉnh 0 ở giữa. Hệ số nhỏ hơn 2 khiến NN đổi phía liên tiếp.
    growth = rng.uniform(1.8, 1.95)
    first_step = rng.uniform(0.5, 1.5)
    points = [(first_step * (-growth) ** k, 0.0) for k in range(n - 1)]
    rng.shuffle(points)
    return euclidean_matrix([(0.0, 0.0), *points])


def non_metric(n, rng):
    # Cạnh từ 0 rẻ nhất nên MST là hình sao. Duyệt lá theo thứ tự chỉ số
    # sẽ đi qua cạnh đắt, trong khi đi đỉnh chẵn rồi đỉnh lẻ tránh được chúng.
    matrix = [[0.0] * n for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if u == 0:
                cost = rng.randint(1, 2)
            elif v == u + 1:
                cost = 1000
            else:
                cost = rng.randint(3, 5)
            matrix[u][v] = matrix[v][u] = cost
    return matrix


def write_dataset(path, name, n, run_id, seed, is_metric, matrix):
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write("# dataset_type n run_id seed is_metric\n")
        output.write(f"{name} {n} {run_id} {seed} {int(is_metric)}\n{n}\n")
        for row in matrix:
            # 17 chữ số có nghĩa để đọc lại đúng double và giữ ma trận đối xứng.
            output.write(" ".join(format(distance, ".17g") for distance in row) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh các bộ dữ liệu TSP.")
    parser.add_argument(
        "--output-dir", type=Path, default=Path(__file__).resolve().parent.parent / "data"
    )
    data_dir = parser.parse_args().output_dir
    data_dir.mkdir(parents=True, exist_ok=True)

    datasets = (
        ("random_euclid", (5, 7, 9, 10, 11, 12, 14, 16, 18, 20,
                           30, 50, 100, 150, 200, 300, 400, 500), True, random_euclid),
        ("wc_bnb", (5, 7, 9, 10, 11, 12, 13, 14), True, clustered_euclid),
        ("wc_nn", (6, 8, 10, 12, 14, 16, 18, 20), True, nearest_neighbor_trap),
        ("non_metric", (6, 8, 10), False, non_metric),
    )
    file_count = 0
    for name, sizes, is_metric, make_matrix in datasets:
        for n in sizes:
            for run_id in range(1, 6):
                seed = 1000 * n + run_id
                matrix = make_matrix(n, random.Random(seed))
                path = data_dir / f"{name}_n{n:03d}_r{run_id}.tsp"
                write_dataset(path, name, n, run_id, seed, is_metric, matrix)
                file_count += 1
    print(f"Da sinh {file_count} file .tsp trong {data_dir}")


if __name__ == "__main__":
    main()
