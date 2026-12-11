#pragma once

#include "common.hpp"

#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <string>

namespace tsp {

// Đọc 1 file test .tsp theo định dạng chuẩn (dùng filesystem::path để hỗ trợ đường dẫn tiếng Việt Unicode)
inline bool load_tsp_file(const std::filesystem::path& filepath, Graph& g) {
    std::ifstream fin(filepath);
    if (!fin.is_open()) return false;

    std::string line;
    // Bỏ qua dòng comment đầu (# ...)
    if (!std::getline(fin, line)) return false;
    if (!line.empty() && line[0] == '#') {
        if (!std::getline(fin, line)) return false;
    }

    {
        std::istringstream iss(line);
        int metric_flag = 1;
        iss >> g.dataset_type >> g.n >> g.run_id >> g.seed >> metric_flag;
        g.is_metric = (metric_flag != 0);
    }

    int matrix_n = 0;
    if (!(fin >> matrix_n)) return false;
    g.n = matrix_n;
    g.dist.assign(g.n, std::vector<double>(g.n, 0.0));

    for (int i = 0; i < g.n; ++i) {
        for (int j = 0; j < g.n; ++j) {
            if (!(fin >> g.dist[i][j])) return false;
        }
    }
    return true;
}

// Ghi tiêu đề cho file raw_results.csv
inline void write_raw_csv_header(std::ofstream& fout) {
    fout << "dataset_type,n,run_id,algorithm,cost,optimal_cost,gap_percent,"
         << "time_ms,comparisons,assignments,recursive_calls,extra_steps,valid,timed_out\n";
}

// Ghi một dòng kết quả thô ra CSV
inline void append_raw_csv_row(
    std::ofstream& fout,
    const Graph& g,
    const TSPResult& res,
    double optimal_cost,
    double time_ms
) {
    double gap = -1.0;
    if (optimal_cost > 0.0 && !res.timed_out && res.valid) {
        gap = (res.cost - optimal_cost) / optimal_cost * 100.0;
    }
    fout << g.dataset_type << ","
         << g.n << ","
         << g.run_id << ","
         << res.algorithm << ","
         << std::fixed << std::setprecision(4) << res.cost << ","
         << std::fixed << std::setprecision(4) << optimal_cost << ","
         << std::fixed << std::setprecision(4) << gap << ","
         << std::fixed << std::setprecision(6) << time_ms << ","
         << res.ops.comparisons << ","
         << res.ops.assignments << ","
         << res.ops.recursive_calls << ","
         << res.ops.extra_steps << ","
         << (res.valid ? 1 : 0) << ","
         << (res.timed_out ? 1 : 0) << "\n";
}

}  // namespace tsp
