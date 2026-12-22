#include "algorithms.hpp"

#include <algorithm>
#include <cmath>

namespace tsp {

// ============================================================================
// [TV2] GIẢI THUẬT GẦN ĐÚNG 2: CẢI THIỆN CỤC BỘ 2-OPT (LOCAL SEARCH 2-OPT)
// Hướng dẫn:
// 1. Khởi tạo hành trình ban đầu bằng Nearest Neighbor (cộng dồn OpCounter từ NN).
// 2. Lặp: duyệt mọi cặp chỉ số (i, j) với 1 <= i < j <= n - 1.
// 3. Tính delta chi phí khi thay 2 cạnh (tour[i-1], tour[i]) và (tour[j], tour[(j+1)%n])
//    bằng (tour[i-1], tour[j]) và (tour[i], tour[(j+1)%n]).
// 4. Nếu delta < -1e-9, đảo ngược đoạn [i..j], cập nhật chi phí và tăng ops.extra_steps++.
// 5. Dừng khi không còn cặp nào cải thiện được nữa (tối ưu cục bộ).
// ============================================================================
TSPResult solve_two_opt(const Graph& g, OpCounter& ops) {
    using std::isfinite;
    using std::reverse;

    // Dùng cùng bộ đếm để kết quả bao gồm chi phí tạo tour ban đầu.
    TSPResult res = solve_nearest_neighbor(g, ops);
    res.algorithm = "TwoOpt";
    if (!res.valid || res.timed_out) {
        res.ops = ops;
        return res;
    }

    // Công thức đổi hai cạnh giả định chi phí các cạnh bên trong đoạn
    // giữ nguyên khi đảo chiều (ma trận khoảng cách đối xứng).
    for (int u = 0; u < g.n; ++u) {
        for (int v = u + 1; v < g.n; ++v) {
            ++ops.comparisons;
            if (g.dist[u][v] != g.dist[v][u]) {
                res.valid = false;
                res.ops = ops;
                return res;
            }
        }
    }

    constexpr double improvement_epsilon = 1e-9;
    auto& tour = res.tour;
    // Mỗi vòng chọn cặp cải thiện tốt nhất rồi quét lại tour mới.
    while (true) {
        int best_first = -1;
        int best_last = -1;
        double best_delta = -improvement_epsilon;
        ops.assignments += 3;
        for (int first = 1; first < g.n - 1; ++first) {
            const int a = tour[first - 1];
            const int b = tour[first];
            for (int last = first + 1; last < g.n; ++last) {
                const int c = tour[last];
                const int d = tour[(last + 1) % g.n];
                const double delta = (g.dist[a][c] + g.dist[b][d])
                                   - (g.dist[a][b] + g.dist[c][d]);
                ++ops.comparisons;  // So mức cải thiện của cặp cạnh đang xét.
                if (delta < best_delta) {
                    best_first = first;
                    best_last = last;
                    best_delta = delta;
                    ops.assignments += 3;
                }
            }
        }
        if (best_first == -1) break;

        reverse(tour.begin() + best_first, tour.begin() + best_last + 1);
        // Mỗi lần đổi chỗ ghi lại hai ô trong tour, tính cả lần đảo thành công.
        ops.assignments += 2ULL * ((best_last - best_first + 1) / 2);
        ++ops.extra_steps;
    }

    // Cộng lại các cạnh của tour cuối để tránh tích lũy sai số từ các delta.
    res.cost = 0.0;
    ++ops.assignments;
    for (int i = 0; i < g.n; ++i) {
        res.cost += g.dist[tour[i]][tour[(i + 1) % g.n]];
        ++ops.assignments;
    }
    res.valid = isfinite(res.cost) && verify_tour(g, tour, res.cost);
    res.ops = ops;
    return res;
}

}  // namespace tsp
