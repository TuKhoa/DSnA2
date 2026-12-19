#include "algorithms.hpp"

#include <limits>

namespace tsp {

TSPResult solve_brute_force(const Graph& g, OpCounter& ops, double timeout_sec) {
    ops.reset();
    TSPResult result;
    result.algorithm = "BruteForce";
    result.cost = std::numeric_limits<double>::infinity();
    if (!valid_distance_matrix(g) || std::isnan(timeout_sec)) return result;

    const auto start = std::chrono::steady_clock::now();
    auto expired = [&]() {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count() >= timeout_sec;
    };

    std::vector<int> path{0};
    path.reserve(g.n);
    std::vector<bool> visited(g.n, false);
    visited[0] = true;
    ops.assignments = g.n + 3ULL;  // n cờ, đỉnh đầu, đánh dấu 0 và chi phí tốt nhất.

    // Duyệt mọi cách nối tiếp tiền tố path, kể cả khi chi phí đã vượt kỷ lục.
    auto search = [&](auto& self, double prefix_cost) -> void {
        ++ops.recursive_calls;
        if ((ops.recursive_calls - 1) % 1024 == 0 && expired()) {
            result.timed_out = true;
            return;
        }

        ++ops.comparisons;  // Kiểm tra đã đi đủ n đỉnh.
        if (path.size() == g.dist.size()) {
            const double cost = prefix_cost + g.dist[path.back()][0];
            ++ops.assignments;
            ++ops.comparisons;
            if (cost < result.cost) {
                result.cost = cost;
                result.tour = path;
                ops.assignments += 1 + path.size();
            }
            return;
        }

        for (int v = 1; v < g.n; ++v) {
            ++ops.comparisons;
            if (visited[v]) continue;

            const double next_cost = prefix_cost + g.dist[path.back()][v];
            path.push_back(v);
            visited[v] = true;
            ops.assignments += 3;
            self(self, next_cost);
            visited[v] = false;
            path.pop_back();
            ops.assignments += 2;  // Hoàn tác cả cờ và độ dài đường đi.
            if (result.timed_out) return;
        }
    };

    search(search, 0.0);
    result.timed_out = result.timed_out || expired();
    if (result.timed_out) {
        // Bỏ kỷ lục tạm để bên gọi không thể dùng nó làm OPT.
        result.tour.clear();
        result.cost = std::numeric_limits<double>::infinity();
    } else {
        result.valid = verify_tour(g, result.tour, result.cost);
    }
    result.ops = ops;
    return result;
}

}  // namespace tsp
