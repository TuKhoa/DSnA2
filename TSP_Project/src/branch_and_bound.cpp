#include "algorithms.hpp"

namespace tsp {

// ============================================================================
// [TV3] GIẢI THUẬT CHÍNH XÁC 3: NHÁNH CẬN (BRANCH AND BOUND)
// Hướng dẫn:
// 1. Tính sẵn cạnh nhỏ nhất min1[u] và nhỏ thứ hai min2[u] cho mỗi đỉnh u.
// 2. Khởi tạo upper_bound ban đầu từ Nearest Neighbor (giúp cắt tỉa sớm!).
// 3. Trong DFS đệ quy: tính hàm cận dưới LB từ các đỉnh chưa thăm và các cạnh đang mở.
// 4. Nếu LB >= best_cost - 1e-9 -> cắt tỉa nhánh (prune).
// 5. Gợi ý: sắp xếp thứ tự thử các đỉnh kề theo trọng số tăng dần để tìm cận tốt nhanh hơn.
// 6. Ghi nhận ops.recursive_calls, ops.extra_steps (số nút mở rộng), ops.comparisons, ops.assignments.
// ============================================================================
TSPResult solve_branch_and_bound(const Graph& g, OpCounter& ops, double timeout_sec) {
    ops.reset();
    TSPResult res;
    res.algorithm = "BranchAndBound";

    // TODO (TV3): Cài đặt thuật toán Nhánh cận tại đây.
    (void)g;
    (void)timeout_sec;

    res.valid = false;
    return res;
}

}  // namespace tsp
