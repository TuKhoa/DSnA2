#include "algorithms.hpp"

#include <algorithm>
#include <chrono>
#include <limits>
#include <utility>
#include <vector>

using namespace std;
using namespace std::chrono;

namespace tsp {

namespace {

// Hàm helper nội bộ tạo cận trên ban đầu theo chiến lược tham lam láng giềng gần nhất.
// Đặt nội bộ tại đây để Branch & Bound chạy độc lập 100%, không phụ thuộc file của TV1.
double compute_greedy_upper_bound(const Graph& g, OpCounter& ops, vector<int>& out_tour) {
    const int n = g.n;
    vector<bool> visited(n, false);
    out_tour.clear();
    out_tour.reserve(n);

    int curr = 0;
    visited[curr] = true;
    out_tour.push_back(curr);
    double total_cost = 0.0;
    ops.assignments += 3;

    for (int step = 1; step < n; ++step) {
        int best_next = -1;
        double best_dist = numeric_limits<double>::infinity();
        ops.assignments += 2;

        for (int cand = 0; cand < n; ++cand) {
            ops.comparisons++;
            if (!visited[cand]) {
                ops.comparisons++;
                if (g.dist[curr][cand] < best_dist) {
                    best_dist = g.dist[curr][cand];
                    best_next = cand;
                    ops.assignments += 2;
                }
            }
        }

        if (best_next == -1) return numeric_limits<double>::infinity();

        visited[best_next] = true;
        out_tour.push_back(best_next);
        total_cost += best_dist;
        curr = best_next;
        ops.assignments += 4;
    }

    total_cost += g.dist[curr][0];
    ops.assignments++;
    return total_cost;
}

// Hàm đệ quy Nhánh cận (Branch and Bound)
// Công thức cận dưới hợp lệ (chặt và cập nhật O(1) mỗi bước):
//   Mỗi chu trình Hamilton có bậc 2 tại mọi đỉnh. Với hành trình bộ phận 0 -> ... -> curr:
//   - Đỉnh 0 cần thêm 1 cạnh quay về (trọng số >= min1[0]).
//   - Đỉnh curr cần thêm 1 cạnh đi tiếp (trọng số >= min1[curr]).
//   - Mỗi đỉnh w chưa thăm cần 2 cạnh vào/ra (tổng >= min1[w] + min2[w]).
//   => 2 * TotalCost >= 2 * curr_cost + min1[0] + min1[curr] + rem_bound_sum
void dfs_bnb(
    const Graph& g,
    int curr,
    int depth,
    double curr_cost,
    double rem_bound_sum,
    const vector<double>& min1,
    const vector<double>& min2,
    const vector<vector<int>>& sorted_neighbors,
    vector<bool>& visited,
    vector<int>& current_tour,
    double& best_cost,
    vector<int>& best_tour,
    OpCounter& ops,
    const steady_clock::time_point& start_time,
    double timeout_sec,
    bool& timed_out
) {
    ops.recursive_calls++;
    ops.extra_steps++;  // Số nút mở rộng trên cây tìm kiếm

    // Kiểm tra timeout định kỳ mỗi 32768 lần gọi
    if ((ops.recursive_calls & 32767ULL) == 0ULL) {
        double elapsed = duration<double>(steady_clock::now() - start_time).count();
        if (elapsed > timeout_sec) {
            timed_out = true;
            return;
        }
    }
    if (timed_out) return;

    // Điều kiện dừng: đã thăm đủ n thành phố, cộng cạnh quay về đỉnh 0
    ops.comparisons++;
    if (depth == g.n) {
        double total_cost = curr_cost + g.dist[curr][0];
        ops.assignments++;
        ops.comparisons++;
        if (total_cost < best_cost) {
            best_cost = total_cost;
            best_tour = current_tour;
            ops.assignments += 2;
        }
        return;
    }

    // Duyệt các đỉnh kề theo thứ tự trọng số tăng dần để sớm gặp nghiệm tối ưu
    for (int nxt : sorted_neighbors[curr]) {
        ops.comparisons++;
        if (visited[nxt]) continue;

        double next_cost = curr_cost + g.dist[curr][nxt];
        double next_rem_sum = rem_bound_sum - (min1[nxt] + min2[nxt]);
        double lower_bound = next_cost + 0.5 * (min1[0] + min1[nxt] + next_rem_sum);
        ops.assignments += 3;

        // Cắt tỉa nhánh nếu cận dưới không thể tốt hơn kỷ lục hiện tại (+1e-9 tránh sai số dấu phẩy động)
        ops.comparisons++;
        if (lower_bound >= best_cost + 1e-9) {
            continue;
        }

        visited[nxt] = true;
        current_tour[depth] = nxt;
        ops.assignments += 2;

        dfs_bnb(
            g,
            nxt,
            depth + 1,
            next_cost,
            next_rem_sum,
            min1,
            min2,
            sorted_neighbors,
            visited,
            current_tour,
            best_cost,
            best_tour,
            ops,
            start_time,
            timeout_sec,
            timed_out
        );

        visited[nxt] = false;
        ops.assignments++;
        if (timed_out) return;
    }
}

}  // namespace

// ============================================================================
// [TV3] GIẢI THUẬT CHÍNH XÁC 3: NHÁNH CẬN (BRANCH AND BOUND)
// ============================================================================
TSPResult solve_branch_and_bound(const Graph& g, OpCounter& ops, double timeout_sec) {
    ops.reset();
    TSPResult res;
    res.algorithm = "BranchAndBound";

    const int n = g.n;
    if (n <= 0) return res;
    if (n == 1) {
        res.tour = {0};
        res.cost = 0.0;
        res.valid = true;
        res.ops = ops;
        return res;
    }

    // Bước 1: Tạo cận trên ban đầu tốt để cắt tỉa ngay từ đầu
    vector<int> best_tour;
    double best_cost = compute_greedy_upper_bound(g, ops, best_tour);

    // Bước 2: Tiền xử lý hai cạnh nhỏ nhất (min1, min2) và sắp xếp đỉnh kề tăng dần bằng sort
    vector<double> min1(n, numeric_limits<double>::infinity());
    vector<double> min2(n, numeric_limits<double>::infinity());
    vector<vector<int>> sorted_neighbors(n);
    double rem_bound_sum = 0.0;

    for (int u = 0; u < n; ++u) {
        sorted_neighbors[u].reserve(n - 1);
        for (int v = 0; v < n; ++v) {
            if (u == v) continue;
            sorted_neighbors[u].push_back(v);
            double w = g.dist[u][v];
            ops.comparisons++;
            if (w < min1[u]) {
                min2[u] = min1[u];
                min1[u] = w;
                ops.assignments += 2;
            } else {
                ops.comparisons++;
                if (w < min2[u]) {
                    min2[u] = w;
                    ops.assignments++;
                }
            }
        }
        sort(sorted_neighbors[u].begin(), sorted_neighbors[u].end(), [&](int a, int b) {
            return g.dist[u][a] < g.dist[u][b];
        });
        if (u != 0) {
            rem_bound_sum += (min1[u] + min2[u]);
        }
    }

    // Bước 3: Chạy DFS Nhánh cận bắt đầu từ đỉnh 0
    auto start_time = steady_clock::now();
    bool timed_out = false;
    vector<bool> visited(n, false);
    vector<int> current_tour(n, 0);
    visited[0] = true;
    current_tour[0] = 0;
    ops.assignments += 2;

    dfs_bnb(
        g,
        0,
        1,
        0.0,
        rem_bound_sum,
        min1,
        min2,
        sorted_neighbors,
        visited,
        current_tour,
        best_cost,
        best_tour,
        ops,
        start_time,
        timeout_sec,
        timed_out
    );

    res.ops = ops;
    res.timed_out = timed_out;
    if (!timed_out && !best_tour.empty()) {
        res.tour = move(best_tour);
        res.cost = best_cost;
        res.valid = verify_tour(g, res.tour, res.cost);
    }
    return res;
}

}  // namespace tsp
