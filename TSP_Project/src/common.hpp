#pragma once

#include <chrono>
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

// Tính tổng độ dài chu trình và kiểm tra tính hợp lệ của tour
inline bool verify_tour(const Graph& g, const std::vector<int>& tour, double reported_cost, double eps = 1e-6) {
    if (static_cast<int>(tour.size()) != g.n || g.n <= 0) return false;
    std::vector<bool> seen(g.n, false);
    double actual = 0.0;
    for (int i = 0; i < g.n; ++i) {
        int u = tour[i];
        int v = tour[(i + 1) % g.n];
        if (u < 0 || u >= g.n || seen[u]) return false;
        seen[u] = true;
        actual += g.dist[u][v];
    }
    double diff = actual - reported_cost;
    if (diff < 0) diff = -diff;
    return diff <= eps * (1.0 + (actual > 1.0 ? actual : 1.0));
}

}  // namespace tsp
