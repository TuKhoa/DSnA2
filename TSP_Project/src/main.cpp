#include "algorithms.hpp"
#include "io_utils.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>

namespace {

void print_usage() {
    std::cout << "Cach dung:\n"
              << "  TSP_Project.exe --test       : Chay bo kiem thu tinh dung\n"
              << "  TSP_Project.exe --benchmark  : Chay thuc nghiem va xuat CSV tho\n";
}

using Solver = tsp::TSPResult (*)(const tsp::Graph&, tsp::OpCounter&);

struct BenchmarkAlgorithm {
    Solver solve;
    int max_n;
    bool heuristic;
};

const BenchmarkAlgorithm algorithms[] = {
    {tsp::solve_held_karp, 20, false},  // Chạy trước để lấy OPT cho cùng đầu vào.
    {[](const tsp::Graph& g, tsp::OpCounter& ops) {
        return tsp::solve_brute_force(g, ops, 30.0);
    }, 11, false},
    {[](const tsp::Graph& g, tsp::OpCounter& ops) {
        return tsp::solve_branch_and_bound(g, ops, 30.0);
    }, 20, false},
    {tsp::solve_nearest_neighbor, 500, true},
    {tsp::solve_two_opt, 500, true},
    {tsp::solve_mst_approx, 500, true},
};

struct Measurement {
    tsp::TSPResult result;
    double time_ms;
};

bool has_valid_tour(const tsp::Graph& graph, const tsp::TSPResult& result) {
    return result.valid && std::isfinite(result.cost) && !result.tour.empty() &&
           result.tour.front() == 0 &&
           std::all_of(result.tour.begin(), result.tour.end(),
                       [&graph](int vertex) { return vertex >= 0 && vertex < graph.n; }) &&
           tsp::verify_tour(graph, result.tour, result.cost);
}

Measurement measure(const BenchmarkAlgorithm& algorithm, const tsp::Graph& graph) {
    // Các heuristic nhanh được đo 200 lần trên cùng input. Số phép toán vẫn
    // lấy từ lượt đầu; phép kiểm tra tour của runner nằm ngoài khoảng đo.
    const int repetitions = algorithm.heuristic && graph.n <= 30 ? 200 : 1;
    Measurement measurement{};
    double elapsed_ms = 0.0;
    int runs = 0;
    while (runs < repetitions) {
        tsp::OpCounter ops;
        const auto start = std::chrono::steady_clock::now();
        auto result = algorithm.solve(graph, ops);
        const auto stop = std::chrono::steady_clock::now();
        elapsed_ms += std::chrono::duration<double, std::milli>(stop - start).count();

        result.valid = has_valid_tour(graph, result);
        const bool stopped = !result.valid || result.timed_out;
        if (runs == 0 || stopped) measurement.result = std::move(result);
        ++runs;
        if (stopped) break;
    }
    measurement.time_ms = elapsed_ms / runs;
    return measurement;
}

// Thuật toán Welford tính mean và độ lệch chuẩn mẫu cho từng nhóm.
struct SampleStats {
    int count = 0;
    double mean = 0.0;
    double sum_squared_deviations = 0.0;

    void add(double value) {
        ++count;
        const double delta = value - mean;
        mean += delta / count;
        sum_squared_deviations += delta * (value - mean);
    }

    void write(std::ostream& output) const {
        output << ',';
        if (count > 0) output << mean;
        output << ',';
        if (count > 1) {
            output << std::sqrt(std::max(0.0, sum_squared_deviations) / (count - 1));
        }
    }
};

struct Summary {
    int total = 0;
    int timed_out = 0;
    int invalid = 0;
    SampleStats time;
    SampleStats ops;
    SampleStats cost;
    SampleStats gap;

    void add(const Measurement& value, double optimal_cost) {
        ++total;
        if (value.result.timed_out) {
            ++timed_out;
            return;
        }
        if (!value.result.valid) {
            ++invalid;
            return;
        }
        time.add(value.time_ms);
        ops.add(static_cast<double>(value.result.ops.total_ops()));
        cost.add(value.result.cost);
        if (optimal_cost > 0.0) {
            gap.add((value.result.cost - optimal_cost) / optimal_cost * 100.0);
        }
    }
};

using SummaryKey = std::tuple<std::string, int, std::string>;

void write_summary(std::ostream& output, const std::map<SummaryKey, Summary>& summaries) {
    output << "dataset_type,n,algorithm,total_runs,valid_runs,timed_out_runs,invalid_runs,"
              "time_ms_mean,time_ms_std,total_ops_mean,total_ops_std,"
              "cost_mean,cost_std,gap_percent_mean,gap_percent_std\n";
    output << std::fixed << std::setprecision(6);
    for (const auto& [key, stats] : summaries) {
        const auto& [dataset, n, algorithm] = key;
        output << dataset << ',' << n << ',' << algorithm << ',' << stats.total << ','
               << stats.time.count << ',' << stats.timed_out << ',' << stats.invalid;
        stats.time.write(output);
        stats.ops.write(output);
        stats.cost.write(output);
        stats.gap.write(output);
        output << '\n';
    }
}

int run_benchmark() {
    namespace fs = std::filesystem;
    const fs::path data_dir = "data";
    std::vector<fs::path> files;
    if (fs::is_directory(data_dir)) {
        for (const auto& entry : fs::directory_iterator(data_dir)) {
            if (entry.is_regular_file() && entry.path().extension() == ".tsp") {
                files.push_back(entry.path());
            }
        }
    }
    if (files.empty()) {
        throw std::runtime_error("Khong tim thay data/*.tsp. Chay scripts/generate_data.py truoc.");
    }
    std::sort(files.begin(), files.end());

    // Đọc trước toàn bộ dữ liệu để phát hiện file lỗi/trùng trước khi ghi CSV.
    std::vector<tsp::Graph> graphs;
    graphs.reserve(files.size());
    std::set<std::tuple<std::string, int, int>> input_keys;
    for (const auto& file : files) {
        tsp::Graph graph;
        if (!tsp::load_tsp_file(file, graph) || graph.n < 1 || graph.n > 500 ||
            graph.run_id < 1 || graph.dataset_type.empty() ||
            graph.dataset_type.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") != std::string::npos) {
            throw std::runtime_error("File TSP khong hop le: " + file.string());
        }
        if (!input_keys.emplace(graph.dataset_type, graph.n, graph.run_id).second) {
            throw std::runtime_error("Trung dataset_type, n va run_id: " + file.string());
        }
        graphs.push_back(std::move(graph));
    }

    fs::create_directories("results");
    std::ofstream raw("results/raw_results.csv");
    std::ofstream summary("results/summary.csv");
    if (!raw || !summary) throw std::runtime_error("Khong the mo file CSV trong results/.");
    tsp::write_raw_csv_header(raw);

    std::map<SummaryKey, Summary> summaries;
    int invalid_runs = 0;
    for (const auto& graph : graphs) {
        double optimal_cost = -1.0;
        for (const auto& algorithm : algorithms) {
            if (graph.n > algorithm.max_n) continue;
            const auto value = measure(algorithm, graph);
            if (algorithm.solve == tsp::solve_held_karp && value.result.valid &&
                !value.result.timed_out) {
                optimal_cost = value.result.cost;
            }
            tsp::append_raw_csv_row(raw, graph, value.result, optimal_cost, value.time_ms);
            summaries[{graph.dataset_type, graph.n, value.result.algorithm}].add(value, optimal_cost);
            if (!value.result.valid && !value.result.timed_out) ++invalid_runs;
        }
    }

    write_summary(summary, summaries);
    raw.close();
    summary.close();
    if (!raw || !summary) throw std::runtime_error("Loi khi ghi file CSV.");
    std::cout << "Da ghi results/raw_results.csv va results/summary.csv ("
              << graphs.size() << " input).\n";
    if (invalid_runs > 0) {
        std::cerr << "So luot khong tra ve tour hop le: " << invalid_runs << '\n';
        return 1;
    }
    return 0;
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc < 2) {
        print_usage();
        return 0;
    }

    std::string mode = argv[1];
    if (mode == "--test") {
        return tsp::run_correctness_tests();
    }
    if (mode == "--benchmark") {
        try {
            return run_benchmark();
        } catch (const std::exception& error) {
            std::cerr << "Benchmark: " << error.what() << '\n';
            return 1;
        }
    }

    print_usage();
    return 1;
}
