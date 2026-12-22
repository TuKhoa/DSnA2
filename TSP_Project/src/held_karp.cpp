#include "algorithms.hpp"

#include <cmath>
#include <cstddef>
#include <limits>
#include <vector>

namespace tsp {

TSPResult solve_held_karp(const Graph& g, OpCounter& ops) {
    using std::isfinite;
    using std::numeric_limits;
    using std::size_t;
    using std::vector;

    ops.reset();
    TSPResult result;
    result.algorithm = "HeldKarp";
    if (g.n < 1 || g.n > 20 || g.dist.size() != static_cast<size_t>(g.n)) return result;
    for (int vertex = 0; vertex < g.n; ++vertex) {
        const auto& row = g.dist[vertex];
        if (row.size() != g.dist.size() || row[vertex] != 0.0) return result;
        for (double weight : row) {
            if (!isfinite(weight) || weight < 0.0) return result;
        }
    }
    if (g.n == 1) {
        result.tour = {0};
        result.valid = true;
        ++ops.assignments;  // Ghi đỉnh duy nhất vào tour.
        result.ops = ops;
        return result;
    }

    // mask chỉ chứa các đỉnh 1..n-1. Đỉnh 0 luôn là điểm xuất phát.
    const int width = g.n - 1;
    const unsigned full_mask = (1U << width) - 1;
    const auto bit = [](int vertex) { return 1U << (vertex - 1); };
    const auto index = [width](unsigned mask, int last) {
        return static_cast<size_t>(mask) * width + last - 1;
    };

    const double infinity = numeric_limits<double>::infinity();
    const size_t cells = (static_cast<size_t>(full_mask) + 1) * width;
    vector<double> dp(cells, infinity);
    vector<int> parent(cells, -1);
    ops.assignments += 2 * cells;  // Mỗi ô trạng thái của hai bảng được khởi tạo.
    for (int first = 1; first < g.n; ++first) {
        const auto cell = index(bit(first), first);
        dp[cell] = g.dist[0][first];
        parent[cell] = 0;
        ops.assignments += 2;
    }

    // Mỗi lần thêm đỉnh làm mask tăng. Khi đến một mask, các tiền tố đã được xét.
    for (unsigned mask = 1; mask < full_mask; ++mask) {
        for (int last = 1; last < g.n; ++last) {
            ++ops.comparisons;  // Kiểm tra đỉnh cuối thuộc tập đã đi.
            if ((mask & bit(last)) == 0) continue;
            const double prefix_cost = dp[index(mask, last)];
            for (int next = 1; next < g.n; ++next) {
                ++ops.comparisons;  // Chỉ mở rộng tới đỉnh chưa thăm.
                if ((mask & bit(next)) != 0) continue;
                const auto cell = index(mask | bit(next), next);
                const double candidate = prefix_cost + g.dist[last][next];
                ++ops.comparisons;
                if (candidate < dp[cell]) {
                    dp[cell] = candidate;
                    parent[cell] = last;
                    ops.assignments += 2;  // Lưu chi phí và đỉnh trước để truy vết.
                }
            }
        }
    }

    double best_cost = infinity;
    int end = -1;
    ops.assignments += 2;
    for (int last = 1; last < g.n; ++last) {
        const double candidate = dp[index(full_mask, last)] + g.dist[last][0];
        ++ops.comparisons;  // So chi phí tour đã khép về 0.
        if (candidate < best_cost) {
            best_cost = candidate;
            end = last;
            ops.assignments += 2;
        }
    }

    if (end != -1) {
        result.tour.resize(g.n, 0);
        unsigned mask = full_mask;
        ops.assignments += g.n + 1;
        for (int position = g.n - 1; position > 0; --position) {
            result.tour[position] = end;
            const int previous = parent[index(mask, end)];
            mask ^= bit(end);
            end = previous;
            ops.assignments += 3;  // Ghi một đỉnh rồi lùi một trạng thái.
        }
        result.cost = best_cost;
        ++ops.assignments;
        result.valid = verify_tour(g, result.tour, result.cost);
    }
    result.ops = ops;
    return result;
}

}  // namespace tsp
