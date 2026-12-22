"""
[TV3] Script đọc results/summary.csv và vẽ toàn bộ 6 đồ thị thực nghiệm vào charts/:
  1. 01_exact_time_log.png       : Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết
  2. 02_exact_ops_log.png        : Số phép toán nhóm chính xác (thang log) + đường lý thuyết
  3. 03_approx_time.png          : Thời gian thực thi nhóm gần đúng (thang log) + đường lý thuyết
  4. 04_approx_ops.png           : Số phép toán nhóm gần đúng (thang log) + đường lý thuyết
  5. 05_solution_quality_gap.png : Tỉ lệ sai lệch (%) so với OPT (n<=20) & độ dài tour (n=30..500)
  6. 06_worst_case_comparison.png: So sánh Average-case vs Worst-case (BnB và Nearest Neighbor)

Cách chạy mặc định:
  python scripts/plot_charts.py
Hoặc chỉ định đường dẫn tùy chỉnh:
  python scripts/plot_charts.py --summary path/to/summary.csv --charts-dir path/to/charts
"""

import argparse
import math
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.size": 10,
})


COLORS = {
    "BruteForce": "#d62728",
    "HeldKarp": "#1f77b4",
    "BranchAndBound": "#2ca02c",
    "NearestNeighbor": "#ff7f0e",
    "TwoOpt": "#9467bd",
    "MST2Approx": "#17becf",
}

LABELS = {
    "BruteForce": "Vét cạn O((n-1)!)",
    "HeldKarp": "Held–Karp O(n²·2ⁿ)",
    "BranchAndBound": "Nhánh cận (BnB)",
    "NearestNeighbor": "Nearest Neighbor O(n²)",
    "TwoOpt": "2-opt Local Search",
    "MST2Approx": "MST 2-Approx O(n²)",
}


def fit_constant(n_vals: np.ndarray, y_vals: np.ndarray, theory_fn) -> np.ndarray:
    """Tính hằng số c phù hợp từ nửa sau dải kích thước để chồng đường lý thuyết."""
    t_vals = np.array([theory_fn(int(n)) for n in n_vals], dtype=float)
    mask = (t_vals > 0) & (y_vals > 0)
    if not np.any(mask):
        return t_vals
    ratios = y_vals[mask] / t_vals[mask]
    mid = max(0, len(ratios) // 2)
    c = float(np.median(ratios[mid:]))
    return c * t_vals


def log_safe_yerr(mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    """Giới hạn cận dưới thanh sai số trên thang log để tránh tụt xuống -inf."""
    lower = np.minimum(std, mean * 0.55)
    return np.vstack([lower, std])


def plot_exact_charts(df: pd.DataFrame, charts_dir: Path) -> None:
    sub = df[(df["dataset_type"] == "random_euclid") & (df["n"] <= 20) & (df["valid_runs"] > 0)]
    exact_algos = ["BruteForce", "HeldKarp", "BranchAndBound"]

    # 1. Thời gian thực thi (thang log) + đường lý thuyết
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in exact_algos:
        d = sub[sub["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax.errorbar(
            d["n"], d["time_ms_mean"],
            yerr=log_safe_yerr(d["time_ms_mean"].values, d["time_ms_std"].values),
            marker="o", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )

    d_bf = sub[sub["algorithm"] == "BruteForce"].sort_values("n")
    if not d_bf.empty:
        y_th_bf = fit_constant(d_bf["n"].values, d_bf["time_ms_mean"].values, lambda n: math.factorial(n - 1))
        ax.plot(d_bf["n"], y_th_bf, "--", color="#8c1515", alpha=0.85, label="Lý thuyết c·(n-1)!")

    d_hk = sub[sub["algorithm"] == "HeldKarp"].sort_values("n")
    if not d_hk.empty:
        y_th_hk = fit_constant(d_hk["n"].values, d_hk["time_ms_mean"].values, lambda n: (n ** 2) * (2 ** n))
        ax.plot(d_hk["n"], y_th_hk, "--", color="#0e4a75", alpha=0.85, label="Lý thuyết c·n²·2ⁿ")

    ax.set_yscale("log")
    ax.set_title("Nhóm Chính Xác: Thời gian thực thi theo kích thước n (Thang Log)")
    ax.set_xlabel("Số thành phố (n)")
    ax.set_ylabel("Thời gian trung bình (ms) [log scale]")
    ax.legend()
    fig.tight_layout()
    fig.savefig(charts_dir / "01_exact_time_log.png")
    plt.close(fig)

    # 2. Số phép toán cơ bản (thang log) + đường lý thuyết
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in exact_algos:
        d = sub[sub["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax.errorbar(
            d["n"], d["ops_mean"],
            yerr=log_safe_yerr(d["ops_mean"].values, d["ops_std"].values),
            marker="s", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )

    if not d_bf.empty:
        y_th_bf = fit_constant(d_bf["n"].values, d_bf["ops_mean"].values, lambda n: math.factorial(n - 1))
        ax.plot(d_bf["n"], y_th_bf, "--", color="#8c1515", alpha=0.85, label="Lý thuyết c·(n-1)!")

    if not d_hk.empty:
        y_th_hk = fit_constant(d_hk["n"].values, d_hk["ops_mean"].values, lambda n: (n ** 2) * (2 ** n))
        ax.plot(d_hk["n"], y_th_hk, "--", color="#0e4a75", alpha=0.85, label="Lý thuyết c·n²·2ⁿ")

    ax.set_yscale("log")
    ax.set_title("Nhóm Chính Xác: Số phép toán cơ bản theo kích thước n (Thang Log)")
    ax.set_xlabel("Số thành phố (n)")
    ax.set_ylabel("Số phép toán cơ bản [log scale]")
    ax.legend()
    fig.tight_layout()
    fig.savefig(charts_dir / "02_exact_ops_log.png")
    plt.close(fig)


def plot_approx_charts(df: pd.DataFrame, charts_dir: Path) -> None:
    sub = df[(df["dataset_type"] == "random_euclid") & (df["n"] >= 20) & (df["valid_runs"] > 0)]
    approx_algos = ["NearestNeighbor", "TwoOpt", "MST2Approx"]

    # 3. Thời gian thực thi nhóm gần đúng + đường lý thuyết c * n^2
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in approx_algos:
        d = sub[sub["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax.errorbar(
            d["n"], d["time_ms_mean"],
            yerr=log_safe_yerr(d["time_ms_mean"].values, d["time_ms_std"].values),
            marker="o", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )

    d_nn = sub[sub["algorithm"] == "NearestNeighbor"].sort_values("n")
    if not d_nn.empty:
        y_th_nn = fit_constant(d_nn["n"].values, d_nn["time_ms_mean"].values, lambda n: n ** 2)
        ax.plot(d_nn["n"], y_th_nn, "--", color="#a64b00", alpha=0.85, label="Lý thuyết c·n² (tham chiếu NN)")

    d_2opt = sub[sub["algorithm"] == "TwoOpt"].sort_values("n")
    if not d_2opt.empty:
        y_th_2opt = fit_constant(d_2opt["n"].values, d_2opt["time_ms_mean"].values, lambda n: n ** 2)
        ax.plot(d_2opt["n"], y_th_2opt, ":", color="#4b2c6b", alpha=0.9, label="Lý thuyết c·n² (tham chiếu 2-opt)")

    ax.set_yscale("log")
    ax.set_title("Nhóm Gần Đúng: Thời gian thực thi với n = 20..500 (Thang Log)")
    ax.set_xlabel("Số thành phố (n)")
    ax.set_ylabel("Thời gian trung bình (ms) [log scale]")
    ax.legend()
    fig.tight_layout()
    fig.savefig(charts_dir / "03_approx_time.png")
    plt.close(fig)

    # 4. Số phép toán cơ bản nhóm gần đúng + đường lý thuyết c * n^2
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in approx_algos:
        d = sub[sub["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax.errorbar(
            d["n"], d["ops_mean"],
            yerr=log_safe_yerr(d["ops_mean"].values, d["ops_std"].values),
            marker="s", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )

    if not d_nn.empty:
        y_th_ops = fit_constant(d_nn["n"].values, d_nn["ops_mean"].values, lambda n: n ** 2)
        ax.plot(d_nn["n"], y_th_ops, "--", color="#a64b00", alpha=0.85, label="Lý thuyết c·n²")

    ax.set_yscale("log")
    ax.set_title("Nhóm Gần Đúng: Số phép toán cơ bản với n = 20..500 (Thang Log)")
    ax.set_xlabel("Số thành phố (n)")
    ax.set_ylabel("Số phép toán cơ bản [log scale]")
    ax.legend()
    fig.tight_layout()
    fig.savefig(charts_dir / "04_approx_ops.png")
    plt.close(fig)


def plot_quality_gap(df: pd.DataFrame, charts_dir: Path) -> None:
    approx_algos = ["NearestNeighbor", "TwoOpt", "MST2Approx"]
    sub_small = df[(df["dataset_type"] == "random_euclid") & (df["n"] <= 20) & (df["gap_mean_pct"] >= 0)]
    sub_large = df[(df["dataset_type"] == "random_euclid") & (df["n"] >= 30) & (df["valid_runs"] > 0)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

    for algo in approx_algos:
        d = sub_small[sub_small["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax1.errorbar(
            d["n"], d["gap_mean_pct"], yerr=d["gap_std_pct"],
            marker="o", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )
    ax1.axhline(100.0, color="#555555", linestyle="--", linewidth=1.2, label="Ngưỡng cận trên lý thuyết 2×OPT (+100%)")
    ax1.set_title("Chất lượng lời giải: Sai lệch (%) so với tối ưu (n = 5..20)")
    ax1.set_xlabel("Số thành phố (n)")
    ax1.set_ylabel("Tỉ lệ sai lệch so với OPT (%)")
    ax1.legend(fontsize=8.5)

    for algo in approx_algos:
        d = sub_large[sub_large["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax2.errorbar(
            d["n"], d["cost_mean"], yerr=d["cost_std"],
            marker="s", capsize=3, linewidth=2,
            color=COLORS[algo], label=LABELS[algo]
        )
    ax2.set_title("So sánh tổng độ dài hành trình ở n lớn (30..500)")
    ax2.set_xlabel("Số thành phố (n)")
    ax2.set_ylabel("Độ dài hành trình trung bình")
    ax2.legend(fontsize=8.5)

    fig.tight_layout()
    fig.savefig(charts_dir / "05_solution_quality_gap.png")
    plt.close(fig)


def plot_worst_case(df: pd.DataFrame, charts_dir: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

    d_rand_bnb = df[(df["dataset_type"] == "random_euclid") & (df["algorithm"] == "BranchAndBound") & (df["n"] <= 14)].sort_values("n")
    d_wc_bnb = df[(df["dataset_type"] == "wc_bnb") & (df["algorithm"] == "BranchAndBound") & (df["valid_runs"] > 0)].sort_values("n")
    if not d_rand_bnb.empty:
        ax1.errorbar(
            d_rand_bnb["n"], d_rand_bnb["ops_mean"],
            yerr=log_safe_yerr(d_rand_bnb["ops_mean"].values, d_rand_bnb["ops_std"].values),
            marker="o", capsize=3, linewidth=2, color="#2ca02c", label="BnB trên Random Euclid"
        )
    if not d_wc_bnb.empty:
        ax1.errorbar(
            d_wc_bnb["n"], d_wc_bnb["ops_mean"],
            yerr=log_safe_yerr(d_wc_bnb["ops_mean"].values, d_wc_bnb["ops_std"].values),
            marker="^", capsize=3, linewidth=2, color="#d62728", label="BnB trên Worst-Case (cụm rời rạc)"
        )
    ax1.set_yscale("log")
    ax1.set_title("Nhánh cận: Số phép toán Ngẫu nhiên vs Trường hợp xấu nhất")
    ax1.set_xlabel("Số thành phố (n)")
    ax1.set_ylabel("Số phép toán cơ bản [log scale]")
    ax1.legend()

    d_rand_nn = df[(df["dataset_type"] == "random_euclid") & (df["algorithm"] == "NearestNeighbor") & (df["n"] <= 20) & (df["gap_mean_pct"] >= 0)].sort_values("n")
    d_wc_nn = df[(df["dataset_type"] == "wc_nn") & (df["algorithm"] == "NearestNeighbor") & (df["gap_mean_pct"] >= 0)].sort_values("n")
    if not d_rand_nn.empty:
        ax2.errorbar(
            d_rand_nn["n"], d_rand_nn["gap_mean_pct"], yerr=d_rand_nn["gap_std_pct"],
            marker="o", capsize=3, linewidth=2, color="#ff7f0e", label="NN trên Random Euclid"
        )
    if not d_wc_nn.empty:
        ax2.errorbar(
            d_wc_nn["n"], d_wc_nn["gap_mean_pct"], yerr=d_wc_nn["gap_std_pct"],
            marker="^", capsize=3, linewidth=2, color="#d62728", label="NN trên Worst-Case (bẫy tham lam)"
        )
    ax2.set_title("Nearest Neighbor: Sai lệch (%) Ngẫu nhiên vs Trường hợp xấu nhất")
    ax2.set_xlabel("Số thành phố (n)")
    ax2.set_ylabel("Tỉ lệ sai lệch so với OPT (%)")
    ax2.legend()

    fig.tight_layout()
    fig.savefig(charts_dir / "06_worst_case_comparison.png")
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Vẽ 6 đồ thị thực nghiệm TSP từ file summary.csv")
    parser.add_argument("--summary", type=Path, default=root / "results" / "summary.csv", help="Đường dẫn tới summary.csv")
    parser.add_argument("--charts-dir", type=Path, default=root / "charts", help="Thư mục lưu các file PNG")
    args = parser.parse_args()

    if not args.summary.exists():
        raise FileNotFoundError(f"Chưa có file {args.summary}. Hãy chạy TSP_Project.exe --benchmark trước.")

    args.charts_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.summary)

    plot_exact_charts(df, args.charts_dir)
    plot_approx_charts(df, args.charts_dir)
    plot_quality_gap(df, args.charts_dir)
    plot_worst_case(df, args.charts_dir)
    print(f"[DONE] Da ve xong 6 bieu do PNG vao: {args.charts_dir}")


if __name__ == "__main__":
    main()
