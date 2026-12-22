#include "algorithms.hpp"

#include <limits>
#include <utility>
#include <vector>

using namespace std;

namespace tsp {

namespace {

// Duyệt cây MST theo thứ tự tiền tự (DFS Preorder) để thu thập danh sách đỉnh thăm lần đầu
void dfs_preorder(
    int u,
    const vector<vector<int>>& adj,
    vector<bool>& visited,
    vector<int>& tour,
    OpCounter& ops
) {
    ops.recursive_calls++;
    visited[u] = true;
    tour.push_back(u);
    ops.assignments += 2;

    for (int v : adj[u]) {
        ops.comparisons++;
        if (!visited[v]) {
            dfs_preorder(v, adj, visited, tour, ops);
        }
    }
}

}  // namespace

// ============================================================================
// [TV3] GIẢI THUẬT GẦN ĐÚNG 3: XẤP XỈ 2 DỰA TRÊN MST (PRIM + DFS PREORDER)
// Áp dụng bảo chứng <= 2 * OPT khi khoảng cách thỏa bất đẳng thức tam giác (Metric TSP).
// Gồm 3 bước:
//   1. Tìm cây bao trùm nhỏ nhất (MST) bằng thuật toán Prim O(n^2) từ đỉnh 0.
//   2. Duyệt DFS tiền tự (preorder) trên cây MST -> tạo chu trình Hamilton (shortcutting).
//   3. Cộng dồn tổng độ dài chu trình.
// ============================================================================
TSPResult solve_mst_approx(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult res;
    res.algorithm = "MST2Approx";

    const int n = g.n;
    if (n <= 0) return res;
    if (n == 1) {
        res.tour = {0};
        res.cost = 0.0;
        res.valid = true;
        res.ops = ops;
        return res;
    }

    // Bước 1: Thuật toán Prim O(n^2) trên đồ thị đầy đủ (tối ưu cho ma trận kề)
    const double INF = numeric_limits<double>::infinity();
    vector<double> key(n, INF);
    vector<int> parent(n, -1);
    vector<bool> in_mst(n, false);

    key[0] = 0.0;
    ops.assignments++;

    for (int iter = 0; iter < n; ++iter) {
        int u = -1;
        double min_key = INF;
        for (int v = 0; v < n; ++v) {
            ops.comparisons++;
            if (!in_mst[v]) {
                ops.comparisons++;
                if (key[v] < min_key) {
                    min_key = key[v];
                    u = v;
                    ops.assignments += 2;
                }
            }
        }

        if (u == -1) return res;
        in_mst[u] = true;
        ops.assignments++;

        // Cập nhật khóa kết nối MST cho các đỉnh chưa vào cây
        for (int v = 0; v < n; ++v) {
            ops.comparisons++;
            if (!in_mst[v]) {
                ops.comparisons++;
                if (g.dist[u][v] < key[v]) {
                    key[v] = g.dist[u][v];
                    parent[v] = u;
                    ops.assignments += 2;
                }
            }
        }
    }

    // Bước 2: Dựng danh sách kề của MST và duyệt DFS Preorder (shortcutting tự động)
    vector<vector<int>> mst_adj(n);
    for (int v = 1; v < n; ++v) {
        if (parent[v] != -1) {
            mst_adj[parent[v]].push_back(v);
            ops.assignments++;
        }
    }

    vector<bool> visited(n, false);
    vector<int> tour;
    tour.reserve(n);
    dfs_preorder(0, mst_adj, visited, tour, ops);

    // Bước 3: Tính tổng độ dài chu trình Hamilton thu được
    double total_cost = 0.0;
    for (int i = 0; i < n; ++i) {
        total_cost += g.dist[tour[i]][tour[(i + 1) % n]];
        ops.assignments++;
    }

    res.tour = move(tour);
    res.cost = total_cost;
    res.ops = ops;
    res.valid = verify_tour(g, res.tour, res.cost);
    return res;
}

}  // namespace tsp
