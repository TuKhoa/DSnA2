"""
[TV3] Script đọc results/raw_results.csv và vẽ các đồ thị thực nghiệm vào charts/.

Các đồ thị cần vẽ:
1. Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết c * n!, c * n^2 * 2^n.
2. Số phép toán cơ bản nhóm chính xác (thang log) + đường lý thuyết.
3. Thời gian thực thi nhóm gần đúng + đường lý thuyết c * n^2.
4. Số phép toán nhóm gần đúng + đường lý thuyết.
5. Chất lượng lời giải: Tỉ lệ sai lệch (%) so với OPT trên n <= 20 và so sánh tour ở n lớn.
6. So sánh Average-case vs Worst-case (Branch & Bound, Nearest Neighbor).
"""

from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    raw_csv = root / "results" / "raw_results.csv"
    charts_dir = root / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    # TODO (TV3): Đọc raw_results.csv bằng pandas, tính mean/std và vẽ bằng matplotlib
    print(f"[TODO] TV3 hoàn thiện script vẽ đồ thị từ {raw_csv} vào {charts_dir}")


if __name__ == "__main__":
    main()
