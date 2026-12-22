#pragma once

#include "common.hpp"

namespace tsp {

// TV1: Vét cạn xét (n-1)! hành trình, thời gian O(n!) khi quét mọi ứng viên.
TSPResult solve_brute_force(const Graph& g, OpCounter& ops, double timeout_sec = 30.0);

// TV1: Giải thuật gần đúng 1 — Tham lam Láng giềng gần nhất O(n^2)
TSPResult solve_nearest_neighbor(const Graph& g, OpCounter& ops);

// TV2: Giải thuật chính xác 2 — Quy hoạch động Held-Karp O(n^2 * 2^n)
TSPResult solve_held_karp(const Graph& g, OpCounter& ops);

// TV2: Giải thuật gần đúng 2 — Cải thiện cục bộ 2-opt
TSPResult solve_two_opt(const Graph& g, OpCounter& ops);

// TV3: Giải thuật chính xác 3 — Nhánh cận (Branch and Bound)
TSPResult solve_branch_and_bound(const Graph& g, OpCounter& ops, double timeout_sec = 30.0);

// TV3: Giải thuật gần đúng 3 — Xấp xỉ 2 dựa trên MST (Prim + DFS Preorder)
TSPResult solve_mst_approx(const Graph& g, OpCounter& ops);

// Khai báo hàm chạy bộ kiểm thử (TV1 phụ trách)
int run_correctness_tests();

}  // namespace tsp
