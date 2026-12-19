#pragma once

#include <chrono>
#include <cmath>
#include <cstdint>
#include <string>
#include <vector>

namespace tsp {

// Bộ đếm các phép toán cơ bản phục vụ phân tích thực nghiệm
struct OpCounter {
    uint64_t comparisons = 0;      // Số phép so sánh (trọng số, cận, điều kiện)
    uint64_t assignments = 0;      // Số phép gán cập nhật đường đi / bảng DP
    uint64_t recursive_calls = 0;  // Số lời gọi đệ quy (Vét cạn, Nhánh cận, DFS)
    uint64_t extra_steps = 0;      // Nút mở rộng (BnB) hoặc số lần hoán đổi cải thiện (2-opt)

    void reset() {
        comparisons = 0;
        assignments = 0;
        recursive_calls = 0;
        extra_steps = 0;
    }

    uint64_t total_ops() const {
        return comparisons + assignments + recursive_calls + extra_steps;
    }
};

// Cấu trúc đồ thị đầy đủ cho bài toán TSP
struct Graph {
    int n = 0;
    std::string dataset_type;
    int run_id = 0;
    int seed = 0;
    bool is_metric = true;
    std::vector<std::vector<double>> dist;
};

// Kết quả trả về thống nhất của mọi giải thuật TSP
struct TSPResult {
    std::string algorithm;
    std::vector<int> tour;   // Danh sách n đỉnh [0, v1, ..., v_{n-1}] (tự hiểu quay về 0)
    double cost = 0.0;
    OpCounter ops;
    bool valid = false;
    bool timed_out = false;
};

inline bool valid_distance_matrix(const Graph& g) {
    if (g.n <= 0 || g.dist.size() != static_cast<size_t>(g.n)) return false;
    for (int u = 0; u < g.n; ++u) {
        if (g.dist[u].size() != g.dist.size() || g.dist[u][u] != 0.0) return false;
        for (double distance : g.dist[u]) {
            if (!std::isfinite(distance) || distance < 0.0) return false;
        }
    }
    return true;
}

// Kiểm tra hai đầu mút trước khi tra ma trận, kể cả cạnh khép chu trình.
inline bool verify_tour(const Graph& g, const std::vector<int>& tour, double reported_cost, double eps = 1e-6) {
    if (g.n <= 0 || tour.size() != static_cast<size_t>(g.n) || tour.front() != 0 ||
        g.dist.size() != tour.size() || !std::isfinite(reported_cost) || reported_cost < 0.0) {
        return false;
    }
    std::vector<bool> seen(g.n, false);
    double actual = 0.0;
    for (int i = 0; i < g.n; ++i) {
        int u = tour[i];
        int v = tour[(i + 1) % g.n];
        if (u < 0 || u >= g.n || v < 0 || v >= g.n || seen[u] ||
            g.dist[u].size() != tour.size()) return false;
        seen[u] = true;
        actual += g.dist[u][v];
    }
    return std::isfinite(actual) && std::abs(actual - reported_cost) <= eps * (1.0 + std::abs(actual));
}

}  // namespace tsp
