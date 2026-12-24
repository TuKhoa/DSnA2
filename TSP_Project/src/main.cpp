#include "algorithms.hpp"
#include "io_utils.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <exception>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <system_error>
#include <tuple>
#include <utility>
#include <vector>

namespace {

namespace fs = std::filesystem;
using std::map;
using std::runtime_error;
using std::string;
using std::tuple;
using std::vector;
using tsp::Graph;
using tsp::OpCounter;
using tsp::TSPResult;

struct Dataset {
    const char* name;
    vector<int> sizes;
    bool metric;
};

const Dataset datasets[] = {
    {"random_euclid", {5, 7, 9, 10, 11, 12, 14, 16, 18, 20, 30, 50, 100, 150, 200, 300, 400, 500}, true},
    {"wc_bnb", {5, 7, 9, 10, 11, 12, 13, 14}, true},
    {"wc_nn", {6, 8, 10, 12, 14, 16, 18, 20}, true},
    {"non_metric", {6, 8, 10}, false},
};
constexpr int runs_per_size = 5;
constexpr double timeout_seconds = 30.0;

using SolveFunction = TSPResult (*)(const Graph&, OpCounter&);
struct Algorithm {
    SolveFunction solve;
    int limit;
    bool exact;
};

const Algorithm algorithms[] = {
    {tsp::solve_held_karp, 20, true},
    {[](const Graph& g, OpCounter& ops) { return tsp::solve_brute_force(g, ops, timeout_seconds); }, 11, true},
    {[](const Graph& g, OpCounter& ops) { return tsp::solve_branch_and_bound(g, ops, timeout_seconds); }, 20, true},
    {tsp::solve_nearest_neighbor, 500, false},
    {tsp::solve_two_opt, 500, false},
    {tsp::solve_mst_approx, 500, false},
};

void print_usage() {
    std::cout << "Cach dung:\n"
              << "  TSP_Project.exe --test\n"
              << "  TSP_Project.exe --benchmark [--output-dir <thu_muc>]\n";
}

bool violates_triangle_inequality(const Graph& g) {
    for (int a = 0; a < g.n; ++a) {
        for (int b = a + 1; b < g.n; ++b) {
            const double ab = g.dist[a][b];
            for (int c = b + 1; c < g.n; ++c) {
                const double ac = g.dist[a][c];
                const double bc = g.dist[b][c];
                const double tolerance = 1e-12 * (1.0 + std::max({ab, ac, bc}));
                if (ab - ac - bc > tolerance || ac - ab - bc > tolerance ||
                    bc - ab - ac > tolerance) return true;
            }
        }
    }
    return false;
}

// Parser riêng của benchmark kiểm tra metadata theo lịch đo và kiểm tra đủ từng dòng.
Graph read_instance(const fs::path& path, const Dataset& dataset, int n, int run_id) {
    std::ifstream input(path);
    if (!input) throw runtime_error("Thieu file du lieu: " + path.string());
    const auto fail = [&path](const char* reason) {
        throw runtime_error(path.string() + ": " + reason);
    };

    string line;
    if (!std::getline(input, line)) fail("thieu metadata");
    if (!line.empty() && line.front() == '#' && !std::getline(input, line)) {
        fail("thieu metadata");
    }
    std::istringstream metadata(line);
    Graph g;
    int flag = -1;
    if (!(metadata >> g.dataset_type >> g.n >> g.run_id >> g.seed >> flag) ||
        !(metadata >> std::ws).eof() || g.dataset_type != dataset.name || g.n != n ||
        g.run_id != run_id || g.seed != 1000 * n + run_id || flag != static_cast<int>(dataset.metric)) {
        fail("metadata khong khop lich do");
    }
    g.is_metric = dataset.metric;

    if (!std::getline(input, line)) fail("thieu kich thuoc ma tran");
    std::istringstream size_line(line);
    int matrix_size = 0;
    if (!(size_line >> matrix_size) || !(size_line >> std::ws).eof() || matrix_size != n) {
        fail("kich thuoc ma tran khong khop metadata");
    }

    g.dist.assign(n, vector<double>(n));
    for (int u = 0; u < n; ++u) {
        if (!std::getline(input, line)) fail("thieu dong ma tran");
        std::istringstream row(line);
        for (int v = 0; v < n; ++v) {
            auto& weight = g.dist[u][v];
            if (!(row >> weight) || !std::isfinite(weight) || weight < 0.0 ||
                (u == v && weight != 0.0) || (v < u && weight != g.dist[v][u])) {
                fail("ma tran phai huu han, khong am, doi xung va co duong cheo bang 0");
            }
        }
        if (!(row >> std::ws).eof()) fail("thua phan tu tren dong ma tran");
    }
    if (!(input >> std::ws).eof() || input.bad()) fail("thua du lieu sau ma tran");
    if (violates_triangle_inequality(g) == g.is_metric) fail("co is_metric khong khop ma tran");
    return g;
}

vector<Graph> read_inputs(const fs::path& data_dir) {
    vector<Graph> inputs;
    for (const auto& dataset : datasets) {
        for (int n : dataset.sizes) {
            for (int run_id = 1; run_id <= runs_per_size; ++run_id) {
                std::ostringstream name;
                name << dataset.name << "_n" << std::setfill('0') << std::setw(3) << n
                     << "_r" << run_id << ".tsp";
                inputs.push_back(read_instance(data_dir / name.str(), dataset, n, run_id));
            }
        }
    }
    const auto entries = fs::directory_iterator(data_dir);
    const auto tsp_count = std::count_if(entries, fs::directory_iterator{}, [](const auto& entry) {
        return entry.is_regular_file() && entry.path().extension() == ".tsp";
    });
    if (static_cast<size_t>(tsp_count) != inputs.size()) {
        throw runtime_error("Thu muc data co file .tsp ngoai lich do.");
    }
    return inputs;
}

bool valid_tour(const Graph& g, const TSPResult& result) {
    const auto& tour = result.tour;
    // common.hpp trên main cần kiểm tra chỉ số đỉnh trước khi gọi verify_tour.
    return result.valid && std::isfinite(result.cost) && result.cost >= 0.0 &&
           tour.size() == g.dist.size() && !tour.empty() && tour.front() == 0 &&
           std::all_of(tour.begin(), tour.end(), [&g](int v) { return v >= 0 && v < g.n; }) &&
           tsp::verify_tour(g, tour, result.cost);
}

void check_solvers() {
    Graph sample;
    sample.n = 4;
    sample.dist = {{0, 10, 15, 20}, {10, 0, 35, 25}, {15, 35, 0, 30}, {20, 25, 30, 0}};
    for (const auto& algorithm : algorithms) {
        OpCounter ops;
        const auto result = algorithm.solve(sample, ops);
        if (!valid_tour(sample, result) || result.timed_out || (algorithm.exact && result.cost != 80.0)) {
            throw runtime_error("Kiem tra khoi dong that bai: " + result.algorithm +
                                ". Can ban tich hop du ca sau thuat toan, gom phan TV1.");
        }
    }
}

struct Measurement {
    TSPResult result;
    double milliseconds;
};

Measurement measure(const Algorithm& algorithm, const Graph& g) {
    using std::chrono::duration;
    using std::chrono::steady_clock;
    const int repetitions = !algorithm.exact && g.n <= 30 ? 200 : 1;
    double elapsed = 0.0;
    TSPResult first;
    for (int i = 0; i < repetitions; ++i) {
        OpCounter ops;
        const auto start = steady_clock::now();
        auto result = algorithm.solve(g, ops);
        const auto stop = steady_clock::now();
        elapsed += duration<double, std::milli>(stop - start).count();
        result.valid = valid_tour(g, result);
        if (!result.valid || result.timed_out) return {std::move(result), elapsed / (i + 1)};
        if (i == 0) first = std::move(result);  // Giữ bộ đếm của một lượt.
    }
    return {std::move(first), elapsed / repetitions};
}

struct Samples {
    int count = 0;
    double mean = 0.0;
    double square_sum = 0.0;

    // Welford cập nhật mean và tổng bình phương sai lệch khi nhận thêm một mẫu.
    void add(double value) {
        const double delta = value - mean;
        mean += delta / ++count;
        square_sum += delta * (value - mean);
    }

    void write(std::ostream& out) const {
        out << ',';
        if (count > 0) out << mean;
        out << ',';
        if (count > 1) out << std::sqrt(std::max(0.0, square_sum) / (count - 1));
    }
};

struct Summary {
    int total = 0;
    int timeouts = 0;
    int invalid = 0;
    Samples time;
    Samples operations;
    Samples cost;
    Samples gap;

    void add(const Measurement& measurement, double optimum) {
        ++total;
        const auto& result = measurement.result;
        if (result.timed_out) {
            ++timeouts;
        } else if (!result.valid) {
            ++invalid;
        } else {
            time.add(measurement.milliseconds);
            operations.add(static_cast<double>(result.ops.total_ops()));
            cost.add(result.cost);
            if (optimum > 0.0) gap.add(100.0 * ((result.cost - optimum) / optimum));
        }
    }
};

using SummaryKey = tuple<string, int, string>;

void write_summary(std::ostream& out, const map<SummaryKey, Summary>& groups) {
    out << "dataset_type,n,algorithm,total_runs,valid_runs,timed_out_runs,invalid_runs,"
           "time_ms_mean,time_ms_std,ops_mean,ops_std,"
           "cost_mean,cost_std,gap_mean_pct,gap_std_pct\n"
        << std::fixed << std::setprecision(6);
    for (const auto& [key, group] : groups) {
        const auto& [dataset, n, algorithm] = key;
        out << dataset << ',' << n << ',' << algorithm << ',' << group.total << ','
            << group.time.count << ',' << group.timeouts << ',' << group.invalid;
        group.time.write(out);
        group.operations.write(out);
        group.cost.write(out);
        group.gap.write(out);
        out << '\n';
    }
}

// Một thư mục đầu ra chỉ được dùng bởi một runner tại một thời điểm.
struct OutputLock {
    fs::path path;
    explicit OutputLock(const fs::path& directory) : path(directory / ".benchmark-running") {
        if (!fs::create_directory(path)) throw runtime_error("Thu muc ket qua dang duoc su dung.");
    }
    ~OutputLock() {
        std::error_code error;
        fs::remove(path, error);
    }
};

int run_benchmark(const fs::path& output_dir) {
    check_solvers();
    const auto raw_path = output_dir / "raw_results.csv";
    const auto summary_path = output_dir / "summary.csv";
    const auto ensure_empty = [&] {
        if (fs::exists(raw_path) || fs::exists(summary_path)) {
            throw runtime_error("Thu muc da co CSV. Hay dung --output-dir voi thu muc moi.");
        }
    };
    ensure_empty();
    const auto inputs = read_inputs("data");
    fs::create_directories(output_dir);
    const OutputLock lock(output_dir);
    ensure_empty();
    std::ofstream raw(raw_path);
    std::ofstream summary(summary_path);
    if (!raw || !summary) throw runtime_error("Khong the mo hai CSV de ghi.");
    tsp::write_raw_csv_header(raw);

    map<SummaryKey, Summary> groups;
    int errors = 0;
    for (const auto& g : inputs) {
        double optimum = -1.0;
        double nearest_cost = -1.0;
        for (const auto& algorithm : algorithms) {
            if (g.n > algorithm.limit) continue;
            auto measurement = measure(algorithm, g);
            auto& result = measurement.result;
            if (result.valid && !result.timed_out) {
                if (algorithm.solve == tsp::solve_held_karp) optimum = result.cost;
                if (algorithm.solve == tsp::solve_nearest_neighbor) nearest_cost = result.cost;
                if (optimum >= 0.0) {
                    const double tolerance = 1e-9 * (1.0 + optimum);
                    const double difference = result.cost - optimum;
                    if (difference < -tolerance || (algorithm.exact && difference > tolerance)) {
                        result.valid = false;
                    }
                    if (g.is_metric && algorithm.solve == tsp::solve_mst_approx &&
                        result.cost - optimum - optimum > tolerance) result.valid = false;
                }
                if (algorithm.solve == tsp::solve_two_opt && nearest_cost >= 0.0 &&
                    result.cost - nearest_cost > 1e-9 * (1.0 + nearest_cost)) result.valid = false;
            }
            if (!result.valid) {
                result.cost = -1.0;  // Không công bố chi phí khi không có tour hợp lệ.
                if (!result.timed_out) {
                    ++errors;
                    std::cerr << g.dataset_type << " n=" << g.n << " run=" << g.run_id
                              << ' ' << result.algorithm << ": ket qua khong hop le.\n";
                }
            }
            tsp::append_raw_csv_row(raw, g, result, optimum, measurement.milliseconds);
            groups[{g.dataset_type, g.n, result.algorithm}].add(measurement, optimum);
        }
    }

    write_summary(summary, groups);
    raw.close();
    summary.close();
    if (!raw || !summary) throw runtime_error("Loi khi ghi CSV.");
    std::cout << "Da ghi CSV cho " << inputs.size() << " input trong " << output_dir.string() << ".\n";
    return errors == 0 ? 0 : 1;
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc < 2) {
        print_usage();
        return 0;
    }

    const string mode = argv[1];
    if (mode == "--test") return tsp::run_correctness_tests();
    if (mode == "--benchmark") {
        try {
            if (argc == 2) return run_benchmark("results");
            if (argc == 4 && string(argv[2]) == "--output-dir" && argv[3][0] != '\0') {
                return run_benchmark(argv[3]);
            }
        } catch (const std::exception& error) {
            std::cerr << "Benchmark: " << error.what() << '\n';
            return 1;
        }
    }

    print_usage();
    return 1;
}
