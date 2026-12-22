#include "algorithms.hpp"

#include <algorithm>
#include <cmath>
#include <cstddef>

namespace tsp {

TSPResult solve_two_opt(const Graph& g, OpCounter& ops) {
    using std::all_of;
    using std::isfinite;
    using std::reverse;
    using std::size_t;

    ops.reset();
    TSPResult result;
    result.algorithm = "TwoOpt";
    if (g.n < 1 || g.dist.size() != static_cast<size_t>(g.n)) return result;
    for (const auto& row : g.dist) {
        if (row.size() != g.dist.size()) return result;
    }
    for (int u = 0; u < g.n; ++u) {
        if (g.dist[u][u] != 0.0) return result;
        for (int v = u + 1; v < g.n; ++v) {
            const double weight = g.dist[u][v];
            if (!isfinite(weight) || weight < 0.0 || weight != g.dist[v][u]) return result;
        }
    }

    // Dùng cùng OpCounter để giữ chi phí tạo tour bằng Nearest Neighbor của TV1.
    result = solve_nearest_neighbor(g, ops);
    result.algorithm = "TwoOpt";
    auto& tour = result.tour;
    if (!result.valid || result.timed_out || tour.size() != g.dist.size() ||
        tour.front() != 0 || !isfinite(result.cost) ||
        !all_of(tour.begin(), tour.end(), [&g](int v) { return v >= 0 && v < g.n; }) ||
        !verify_tour(g, tour, result.cost)) {
        result.valid = false;
        result.ops = ops;
        return result;
    }

    constexpr double epsilon = 1e-9;
    const int n = g.n;
    while (true) {
        int best_first = -1;
        int best_last = -1;
        double best_delta = -epsilon;
        ops.assignments += 3;

        // Best Improvement: xét đủ các cặp trước khi đổi đúng một đoạn.
        // Đỉnh 0 giữ nguyên. Ma trận đối xứng nên chỉ hai cạnh biên đổi chi phí.
        for (int first = 1; first < n - 1; ++first) {
            const int a = tour[first - 1];
            const int b = tour[first];
            for (int last = first + 1; last < n; ++last) {
                const int c = tour[last];
                const int d = tour[(last + 1) % n];
                const double delta = (g.dist[a][c] + g.dist[b][d]) -
                                     (g.dist[a][b] + g.dist[c][d]);
                ++ops.comparisons;  // So ứng viên với mức cải thiện tốt nhất của vòng.
                if (delta < best_delta) {
                    best_first = first;
                    best_last = last;
                    best_delta = delta;
                    ops.assignments += 3;
                }
            }
        }
        ++ops.comparisons;
        if (best_first == -1) break;  // Không còn cặp cải thiện vượt ngưỡng.

        reverse(tour.begin() + best_first, tour.begin() + best_last + 1);
        ops.assignments += 2ULL * ((best_last - best_first + 1) / 2);
        ++ops.extra_steps;  // Đếm một lần đảo đoạn, hai lần ghi cho mỗi cặp đỉnh đổi chỗ.
    }

    // Cộng lại các cạnh của tour cuối để tránh tích lũy sai số từ các delta.
    result.cost = 0.0;
    ++ops.assignments;
    for (int i = 0; i < n; ++i) {
        result.cost += g.dist[tour[i]][tour[(i + 1) % n]];
        ++ops.assignments;
    }
    result.valid = isfinite(result.cost) && verify_tour(g, tour, result.cost);
    result.ops = ops;
    return result;
}

}  // namespace tsp
