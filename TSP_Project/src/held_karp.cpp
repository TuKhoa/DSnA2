#include "algorithms.hpp"

namespace tsp {

// ============================================================================
// [TV2] GIẢI THUẬT CHÍNH XÁC 2: QUY HOẠCH ĐỘNG HELD-KARP - O(n^2 * 2^n)
// Hướng dẫn:
// 1. dp[mask][u]: chi phí nhỏ nhất đi từ 0, qua tập đỉnh trong bitmask, kết thúc tại u.
// 2. Khởi tạo: dp[1][0] = 0.0.
// 3. Chuyển trạng thái: với mỗi mask chứa đỉnh 0 và u, thử mở rộng sang đỉnh v chưa nằm trong mask.
// 4. Lưu mảng parent[mask][u] để truy vết lại chu trình tour đầy đủ.
// 5. Ghi nhận ops.comparisons và ops.assignments tại mỗi lần cập nhật min.
// ============================================================================
TSPResult solve_held_karp(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult res;
    res.algorithm = "HeldKarp";

    // TODO (TV2): Cài đặt thuật toán Held-Karp (DP Bitmask) tại đây.
    (void)g;

    res.valid = false;
    return res;
}

}  // namespace tsp
