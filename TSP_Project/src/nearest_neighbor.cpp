#include "algorithms.hpp"

#include <limits>

namespace tsp {

TSPResult solve_nearest_neighbor(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult result;
    result.algorithm = "NearestNeighbor";
    if (!valid_distance_matrix(g)) return result;

    std::vector<bool> visited(g.n, false);
    visited[0] = true;
    result.tour.reserve(g.n);
    result.tour.push_back(0);
    ops.assignments = g.n + 3ULL;  // n cờ, đánh dấu 0, đỉnh đầu và chi phí ban đầu.

    while (result.tour.size() < g.dist.size()) {
        const int current = result.tour.back();
        int nearest = -1;
        double shortest = std::numeric_limits<double>::infinity();
        ops.assignments += 3;

        // Duyệt tăng dần và chỉ thay khi ngắn hơn để giữ đỉnh nhỏ nhất nếu hòa.
        for (int v = 1; v < g.n; ++v) {
            ++ops.comparisons;
            if (visited[v]) continue;
            ++ops.comparisons;  // Chỉ so trọng số của đỉnh chưa thăm.
            if (g.dist[current][v] < shortest) {
                nearest = v;
                shortest = g.dist[current][v];
                ops.assignments += 2;
            }
        }
        result.tour.push_back(nearest);
        visited[nearest] = true;
        result.cost += shortest;
        ops.assignments += 3;
    }

    // Tour chỉ lưu n đỉnh, chi phí tính cả cạnh quay về 0.
    result.cost += g.dist[result.tour.back()][0];
    ++ops.assignments;
    result.valid = verify_tour(g, result.tour, result.cost);
    result.ops = ops;
    return result;
}

}  // namespace tsp
