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
    // Giới hạn bộ nhớ theo miền thực nghiệm. Bit u - 1 biểu diễn đỉnh u.
    if (g.n < 1 || g.n > 20 || g.dist.size() != static_cast<size_t>(g.n)) {
        return result;
    }
    for (const auto& row : g.dist) {
        if (row.size() != g.dist.size()) return result;
    }
    if (g.n == 1) {
        result.tour = {0};
        result.cost = g.dist[0][0];
        ops.assignments = 2;
        result.valid = isfinite(result.cost) && result.cost == 0.0;
        result.ops = ops;
        return result;
    }

    const int width = g.n - 1;
    const unsigned full_mask = (1U << width) - 1U;
    const size_t cell_count = (static_cast<size_t>(full_mask) + 1) * width;
    const double infinity = numeric_limits<double>::infinity();
    vector<double> dp(cell_count, infinity);
    vector<int> parent(cell_count, -1);
    const auto index = [width](unsigned mask, int end) {
        return static_cast<size_t>(mask) * width + (end - 1);
    };
    ops.assignments = 2 * cell_count;  // Hai bảng trạng thái được khởi tạo.

    // Một đường đi chỉ có một đỉnh sau đỉnh xuất phát có chi phí d(0, end).
    for (int end = 1; end < g.n; ++end) {
        const auto cell = index(1U << (end - 1), end);
        dp[cell] = g.dist[0][end];
        parent[cell] = 0;
        ops.assignments += 2;
    }

    for (unsigned mask = 1; mask <= full_mask; ++mask) {
        for (int end = 1; end < g.n; ++end) {
            const unsigned end_bit = 1U << (end - 1);
            if ((mask & end_bit) == 0) continue;
            const unsigned previous_mask = mask ^ end_bit;
            const auto cell = index(mask, end);
            // previous_mask nhỏ hơn mask nên các đường đi tiền tố đã được tính.
            for (int previous = 1; previous < g.n; ++previous) {
                if ((previous_mask & (1U << (previous - 1))) == 0) continue;
                const double candidate = dp[index(previous_mask, previous)] + g.dist[previous][end];
                ++ops.comparisons;  // So chi phí của một chuyển trạng thái.
                if (candidate < dp[cell]) {
                    dp[cell] = candidate;
                    parent[cell] = previous;
                    ops.assignments += 2;  // Lưu chi phí tốt hơn và đỉnh truy vết.
                }
            }
        }
    }

    double best_cost = infinity;
    int last = -1;
    ops.assignments += 2;
    for (int end = 1; end < g.n; ++end) {
        const double candidate = dp[index(full_mask, end)] + g.dist[end][0];
        ++ops.comparisons;  // So chi phí sau khi thêm cạnh quay về 0.
        if (candidate < best_cost) {
            best_cost = candidate;
            last = end;
            ops.assignments += 2;
        }
    }
    if (last != -1) {
        result.tour.resize(g.n);
        ops.assignments += g.n;  // Khởi tạo các ô của tour.
        unsigned mask = full_mask;
        for (int position = g.n - 1; position > 0; --position) {
            result.tour[position] = last;
            const int previous = parent[index(mask, last)];
            mask ^= 1U << (last - 1);
            last = previous;
            ops.assignments += 3;  // Ghi đỉnh và cập nhật trạng thái truy vết.
        }
        result.tour.front() = 0;
        result.cost = best_cost;
        ops.assignments += 2;
        result.valid = verify_tour(g, result.tour, result.cost);
    }
    result.ops = ops;
    return result;
}

}  // namespace tsp
