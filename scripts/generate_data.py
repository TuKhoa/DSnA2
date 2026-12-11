"""
[TV2] Script sinh dữ liệu test cho bài toán TSP theo docs/03_KE_HOACH_DATA_TEST.md.

Yêu cầu tối thiểu:
1. Bộ random_euclid:
   - Exact (10 mức): n in [5, 7, 9, 10, 11, 12, 14, 16, 18, 20], 5 lần/mức.
   - Approx lớn (8 mức): n in [30, 50, 100, 150, 200, 300, 400, 500], 5 lần/mức.
2. Bộ worst_case:
   - wc_bnb (8 mức): n in [5, 7, 9, 10, 11, 12, 13, 14], cạnh gần bằng nhau.
   - wc_nn (8 mức): n in [6, 8, 10, 12, 14, 16, 18, 20], bẫy tham lam Nearest Neighbor.
3. Bộ non_metric (3 mức): n in [6, 8, 10], vi phạm bất đẳng thức tam giác.
"""

from pathlib import Path


def main() -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    # TODO (TV2): Viết hàm sinh tọa độ / ma trận khoảng cách và xuất ra file .tsp
    print(f"[TODO] TV2 hoàn thiện script sinh dữ liệu vào: {data_dir}")


if __name__ == "__main__":
    main()
