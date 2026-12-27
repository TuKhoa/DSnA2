"""
[TV3] Script đọc results/summary.csv và vẽ toàn bộ 15 đồ thị thực nghiệm vào charts/:
  1. 01_exact_time_log.png             : Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết
  2. 02_exact_ops_log.png              : Số phép toán nhóm chính xác (thang log) + đường lý thuyết
  3. 03_approx_time.png                : Thời gian thực thi nhóm gần đúng (thang log) + đường lý thuyết
  4. 04_approx_ops.png                 : Số phép toán nhóm gần đúng (thang log) + đường lý thuyết
  5. 05_solution_quality_gap.png       : Tỉ lệ sai lệch (%) so với OPT (n<=20) & độ dài tour (n=30..500)
  6. 06_worst_case_comparison.png      : So sánh Average-case vs Worst-case (BnB và Nearest Neighbor)
  7. 07_all_algorithms_compare_log.png : So sánh tổng hợp cả 6 thuật toán (n=5..500, thang log-log)
  8..13. 08_indiv_<algo>.png           : 6 đồ thị riêng cho từng thuật toán (thời gian & số phép toán + đường lý thuyết)
  14. 14_non_metric_and_wc_nn.png      : Ngoại lệ Non-Metric (phá bảo chứng 2×OPT) & đối chiếu 3 heuristic trên wc_nn
  15. 15_tradeoff_speed_vs_quality.png : Đánh đổi Thời gian vs Chất lượng tại n=20 và n=500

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
import matplotlib.ticker as ticker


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


def apply_log_x_ticks(ax, ticks=(5, 10, 20, 50, 100, 200, 500)) -> None:
    """Đặt thang log cho trục n với các nhãn số nguyên dễ đọc."""
    ax.set_xscale("log")
    ax.set_xticks(list(ticks))
    ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
    ax.xaxis.set_minor_formatter(ticker.NullFormatter())


def plot_all_algorithms_compare(df: pd.DataFrame, charts_dir: Path) -> None:
    """Vẽ biểu đồ so sánh tổng hợp cả 6 thuật toán trên random_euclid (n=5..500)."""
    sub = df[(df["dataset_type"] == "random_euclid") & (df["valid_runs"] > 0)]
    algos = [
        ("BruteForce", "o"),
        ("HeldKarp", "s"),
        ("BranchAndBound", "^"),
        ("NearestNeighbor", "D"),
        ("TwoOpt", "v"),
        ("MST2Approx", "P"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.5))
    for algo, marker in algos:
        d = sub[sub["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax1.errorbar(
            d["n"], d["time_ms_mean"],
            yerr=log_safe_yerr(d["time_ms_mean"].values, d["time_ms_std"].values),
            marker=marker, markersize=5, capsize=2.5, linewidth=1.8,
            color=COLORS[algo], label=LABELS[algo]
        )
        ax2.errorbar(
            d["n"], d["ops_mean"],
            yerr=log_safe_yerr(d["ops_mean"].values, d["ops_std"].values),
            marker=marker, markersize=5, capsize=2.5, linewidth=1.8,
            color=COLORS[algo], label=LABELS[algo]
        )

    for ax in (ax1, ax2):
        ax.set_yscale("log")
        apply_log_x_ticks(ax)
        ax.axvline(20, color="#666666", linestyle=":", linewidth=1.2, alpha=0.8)
        ax.set_xlabel("Số thành phố (n) [log scale]")
        ax.legend(fontsize=8.2, loc="best")

    ax1.set_title("So sánh 6 giải thuật: Thời gian thực thi (n = 5..500)")
    ax1.set_ylabel("Thời gian trung bình (ms) [log scale]")
    ax2.set_title("So sánh 6 giải thuật: Số phép toán cơ bản (n = 5..500)")
    ax2.set_ylabel("Số phép toán cơ bản [log scale]")

    fig.tight_layout()
    fig.savefig(charts_dir / "07_all_algorithms_compare_log.png")
    plt.close(fig)


def plot_single_algorithm_pair(
    df: pd.DataFrame,
    charts_dir: Path,
    algo: str,
    filename: str,
    title_prefix: str,
    theory_fn,
    theory_label: str,
    log_x: bool = False,
    wc_dataset: str | None = None,
    wc_label: str | None = None,
) -> None:
    """Vẽ biểu đồ riêng 2 khung (Thời gian + Số phép toán) kèm đường lý thuyết cho 1 thuật toán."""
    d = df[(df["dataset_type"] == "random_euclid") & (df["algorithm"] == algo) & (df["valid_runs"] > 0)].sort_values("n")
    if d.empty:
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.0))
    n_vals = d["n"].values

    for ax, mean_col, std_col, ylabel, subtitle in (
        (ax1, "time_ms_mean", "time_ms_std", "Thời gian trung bình (ms) [log scale]", "Thời gian thực thi"),
        (ax2, "ops_mean", "ops_std", "Số phép toán cơ bản [log scale]", "Số phép toán cơ bản"),
    ):
        ax.errorbar(
            n_vals, d[mean_col],
            yerr=log_safe_yerr(d[mean_col].values, d[std_col].values),
            marker="o", capsize=3, linewidth=2,
            color=COLORS[algo], label=f"{LABELS[algo]} (Random Euclid)"
        )

        if wc_dataset:
            d_wc = df[(df["dataset_type"] == wc_dataset) & (df["algorithm"] == algo) & (df["valid_runs"] > 0)].sort_values("n")
            if not d_wc.empty:
                ax.errorbar(
                    d_wc["n"], d_wc[mean_col],
                    yerr=log_safe_yerr(d_wc[mean_col].values, d_wc[std_col].values),
                    marker="^", capsize=3, linewidth=1.8,
                    color="#d62728", label=wc_label or wc_dataset
                )

        if theory_fn is not None:
            # Nếu giải thuật chạy tới n=500, lấy nửa sau n>=20 để fit hằng số tránh nhiễu đồng hồ ở n nhỏ
            fit_mask = n_vals >= 20 if int(n_vals.max()) >= 50 else np.ones(len(n_vals), dtype=bool)
            t_sub = np.array([theory_fn(int(n)) for n in n_vals[fit_mask]], dtype=float)
            y_sub = d[mean_col].values[fit_mask]
            valid = (t_sub > 0) & (y_sub > 0)
            if np.any(valid):
                ratios = y_sub[valid] / t_sub[valid]
                c = float(np.median(ratios[max(0, len(ratios) // 2):]))
                y_th = np.array([c * theory_fn(int(n)) for n in n_vals], dtype=float)
                ax.plot(n_vals, y_th, "--", color="#222222", alpha=0.85, linewidth=1.6, label=theory_label)

        ax.set_yscale("log")
        if log_x:
            apply_log_x_ticks(ax)
            ax.set_xlabel("Số thành phố (n) [log scale]")
        else:
            ax.set_xlabel("Số thành phố (n)")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{title_prefix}: {subtitle}")
        ax.legend(fontsize=8.5)

    fig.tight_layout()
    fig.savefig(charts_dir / filename)
    plt.close(fig)


def plot_individual_algorithms(df: pd.DataFrame, charts_dir: Path) -> None:
    """Xuất 6 biểu đồ riêng (08..13) tương ứng từng thuật toán."""
    plot_single_algorithm_pair(
        df, charts_dir, "BruteForce", "08_indiv_brute_force.png",
        "Vét cạn", lambda n: math.factorial(n - 1), "Lý thuyết c·(n-1)!"
    )
    plot_single_algorithm_pair(
        df, charts_dir, "HeldKarp", "09_indiv_held_karp.png",
        "Held–Karp", lambda n: (n ** 2) * (2 ** n), "Lý thuyết c·n²·2ⁿ"
    )
    plot_single_algorithm_pair(
        df, charts_dir, "BranchAndBound", "10_indiv_branch_and_bound.png",
        "Nhánh cận (BnB)", lambda n: (n ** 2) * (2 ** min(n, 20)), "Tham chiếu hàm mũ c·n²·2ⁿ",
        wc_dataset="wc_bnb", wc_label="BnB trên Worst-Case (cụm rời rạc)"
    )
    plot_single_algorithm_pair(
        df, charts_dir, "NearestNeighbor", "11_indiv_nearest_neighbor.png",
        "Nearest Neighbor", lambda n: n ** 2, "Lý thuyết c·n²", log_x=True
    )
    plot_single_algorithm_pair(
        df, charts_dir, "TwoOpt", "12_indiv_two_opt.png",
        "2-opt Local Search", lambda n: n ** 2, "Tham chiếu c·n² (1 lượt quét)", log_x=True
    )
    plot_single_algorithm_pair(
        df, charts_dir, "MST2Approx", "13_indiv_mst_approx.png",
        "MST 2-Approx", lambda n: n ** 2, "Lý thuyết c·n²", log_x=True
    )


def plot_non_metric_and_wc_nn(df: pd.DataFrame, charts_dir: Path) -> None:
    """Biểu đồ 14: So sánh sai lệch (%) trên bộ Non-Metric và đối chiếu 3 heuristic trên wc_nn."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2))

    # Khung trái: non_metric (n=6, 8, 10)
    nm = df[(df["dataset_type"] == "non_metric") & (df["gap_mean_pct"] >= 0)]
    sizes = sorted(nm["n"].unique())
    algos = ["MST2Approx", "NearestNeighbor", "TwoOpt"]
    short_names = {"MST2Approx": "MST 2-Approx", "NearestNeighbor": "Nearest Neighbor", "TwoOpt": "2-opt"}
    x = np.arange(len(sizes))
    width = 0.26

    for idx, algo in enumerate(algos):
        vals = []
        for n in sizes:
            row = nm[(nm["n"] == n) & (nm["algorithm"] == algo)]
            vals.append(float(row["gap_mean_pct"].iloc[0]) if not row.empty else 0.0)
        plot_heights = [max(v, 0.7) for v in vals]
        bars = ax1.bar(
            x + (idx - 1) * width, plot_heights, width=width,
            color=COLORS[algo], alpha=0.9, label=short_names[algo]
        )
        for bar, real_val in zip(bars, vals):
            lbl = f"{real_val:,.0f}%" if real_val >= 100 else f"{real_val:.2f}%"
            ax1.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() * 1.18,
                lbl,
                ha="center", va="bottom", fontsize=7.8, rotation=0
            )

    ax1.axhline(100.0, color="#444444", linestyle="--", linewidth=1.2, label="Ngưỡng 2×OPT (+100%)")
    ax1.set_yscale("log")
    ax1.set_ylim(0.5, 900000)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"n = {n}" for n in sizes])
    ax1.set_title("Ngoại lệ Non-Metric: Phá vỡ bảo chứng 2×OPT")
    ax1.set_ylabel("Sai lệch so với OPT (%) [log scale]")
    ax1.legend(fontsize=8.0, loc="upper center", ncol=2)

    # Khung phải: wc_nn (n=6..20) cho cả 3 thuật toán gần đúng
    wc = df[(df["dataset_type"] == "wc_nn") & (df["gap_mean_pct"] >= 0)]
    for algo, marker, ls in (("NearestNeighbor", "o", "-"), ("TwoOpt", "s", "-"), ("MST2Approx", "^", "--")):
        d = wc[wc["algorithm"] == algo].sort_values("n")
        if d.empty:
            continue
        ax2.errorbar(
            d["n"], d["gap_mean_pct"], yerr=d["gap_std_pct"],
            marker=marker, linestyle=ls, capsize=3, linewidth=2,
            color=COLORS[algo], label=short_names[algo]
        )
    ax2.set_ylim(-1.8, 30.5)
    ax2.set_title("Bộ bẫy tham lam wc_nn (n = 6..20): So sánh 3 heuristic")
    ax2.set_xlabel("Số thành phố (n)")
    ax2.set_ylabel("Tỉ lệ sai lệch so với OPT (%)")
    ax2.legend(fontsize=8.2, loc="upper center", ncol=3)

    fig.tight_layout()
    fig.savefig(charts_dir / "14_non_metric_and_wc_nn.png")
    plt.close(fig)


def plot_tradeoff_speed_vs_quality(df: pd.DataFrame, charts_dir: Path) -> None:
    """Biểu đồ 15: Đánh đổi giữa Thời gian chạy và Chất lượng lời giải tại n=20 và n=500."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2))

    # Khung trái: n=20 trên random_euclid (Thời gian [log] vs Sai lệch %)
    d20 = df[(df["dataset_type"] == "random_euclid") & (df["n"] == 20) & (df["valid_runs"] > 0)]
    offsets_20 = {
        "HeldKarp": (-95, 22),
        "BranchAndBound": (-45, 52),
        "TwoOpt": (10, 8),
        "NearestNeighbor": (10, -4),
        "MST2Approx": (10, -8),
    }
    names_20 = {
        "HeldKarp": "Held–Karp",
        "BranchAndBound": "Nhánh cận",
        "TwoOpt": "2-opt",
        "NearestNeighbor": "Nearest Neighbor",
        "MST2Approx": "MST 2-Approx",
    }
    for algo in ("HeldKarp", "BranchAndBound", "TwoOpt", "NearestNeighbor", "MST2Approx"):
        row = d20[d20["algorithm"] == algo]
        if row.empty:
            continue
        t_val = float(row["time_ms_mean"].iloc[0])
        g_val = float(row["gap_mean_pct"].iloc[0])
        ax1.scatter([t_val], [g_val], s=110, color=COLORS[algo], edgecolors="black", linewidths=0.8, zorder=4)
        dx, dy = offsets_20[algo]
        arrow_kw = {"arrowstyle": "-", "color": "#777777", "lw": 0.8} if algo in ("HeldKarp", "BranchAndBound") else None
        ax1.annotate(
            f"{names_20[algo]}\n({t_val:.3g} ms | +{g_val:.2f}%)",
            (t_val, g_val), xytext=(dx, dy), textcoords="offset points",
            fontsize=8.2, fontweight="medium", arrowprops=arrow_kw
        )
    ax1.set_xscale("log")
    ax1.set_xlim(0.001, 45000)
    ax1.set_ylim(-2.5, 31)
    ax1.axhline(0.0, color="#666666", linestyle=":", linewidth=1.0)
    ax1.set_title("Đánh đổi Tốc độ vs Sai lệch tại n = 20 (Random Euclid)")
    ax1.set_xlabel("Thời gian trung bình (ms) [log scale]")
    ax1.set_ylabel("Sai lệch so với OPT (%)")

    # Khung phải: n=500 trên random_euclid (Thời gian [ms] vs Độ dài tour TB)
    d500 = df[(df["dataset_type"] == "random_euclid") & (df["n"] == 500) & (df["valid_runs"] > 0)]
    offsets_500 = {
        "MST2Approx": (10, -6),
        "NearestNeighbor": (10, -10),
        "TwoOpt": (-95, 14),
    }
    for algo in ("MST2Approx", "NearestNeighbor", "TwoOpt"):
        row = d500[d500["algorithm"] == algo]
        if row.empty:
            continue
        t_val = float(row["time_ms_mean"].iloc[0])
        c_val = float(row["cost_mean"].iloc[0])
        ax2.scatter([t_val], [c_val], s=120, color=COLORS[algo], edgecolors="black", linewidths=0.8, zorder=4)
        dx, dy = offsets_500[algo]
        ax2.annotate(
            f"{names_20[algo]}\n({t_val:.2f} ms | Tour: {c_val:,.0f})",
            (t_val, c_val), xytext=(dx, dy), textcoords="offset points",
            fontsize=8.3, fontweight="medium"
        )
    ax2.set_xlim(-3, 55)
    ax2.set_ylim(16000, 24200)
    ax2.set_title("Đánh đổi Tốc độ vs Độ dài Tour tại n = 500 (Random Euclid)")
    ax2.set_xlabel("Thời gian trung bình (ms)")
    ax2.set_ylabel("Tổng độ dài hành trình trung bình")

    fig.tight_layout()
    fig.savefig(charts_dir / "15_tradeoff_speed_vs_quality.png")
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Vẽ 15 đồ thị thực nghiệm TSP từ file summary.csv")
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
    plot_all_algorithms_compare(df, args.charts_dir)
    plot_individual_algorithms(df, args.charts_dir)
    plot_non_metric_and_wc_nn(df, args.charts_dir)
    plot_tradeoff_speed_vs_quality(df, args.charts_dir)
    print(f"[DONE] Da ve xong 15 bieu do PNG vao: {args.charts_dir}")


if __name__ == "__main__":
    main()
