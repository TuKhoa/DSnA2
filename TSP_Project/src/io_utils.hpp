#pragma once

#include "common.hpp"

#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <string>
#include <utility>

namespace tsp {

// Chỉ thay đồ thị đích sau khi đọc đủ ma trận và xác nhận hai giá trị n khớp nhau.
inline bool read_tsp(std::istream& input, Graph& g) {
    std::string line;
    if (!std::getline(input, line)) return false;
    if (!line.empty() && line.front() == '#' && !std::getline(input, line)) return false;

    Graph parsed;
    std::istringstream header(line);
    int metric_flag = 0;
    if (!(header >> parsed.dataset_type >> parsed.n >> parsed.run_id >> parsed.seed >> metric_flag) ||
        parsed.n <= 0 || (metric_flag != 0 && metric_flag != 1)) return false;
    parsed.is_metric = metric_flag == 1;

    int matrix_n = 0;
    if (!(input >> matrix_n) || matrix_n != parsed.n) return false;
    for (int i = 0; i < parsed.n; ++i) {
        std::vector<double> row;
        for (int j = 0; j < parsed.n; ++j) {
            double distance;
            if (!(input >> distance)) return false;
            row.push_back(distance);
        }
        parsed.dist.push_back(std::move(row));
    }
    if (!valid_distance_matrix(parsed)) return false;
    g = std::move(parsed);
    return true;
}

inline bool load_tsp_file(const std::filesystem::path& filepath, Graph& g) {
    std::ifstream input(filepath);
    return read_tsp(input, g);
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
    if (!std::isfinite(optimal_cost)) optimal_cost = -1.0;
    double gap = -1.0;
    if (optimal_cost > 0.0 && !res.timed_out && res.valid) {
        gap = (res.cost - optimal_cost) / optimal_cost * 100.0;
    }
    fout << g.dataset_type << ","
         << g.n << ","
         << g.run_id << ","
         << res.algorithm << ","
         << std::fixed << std::setprecision(4) << (std::isfinite(res.cost) ? res.cost : -1.0) << ","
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
