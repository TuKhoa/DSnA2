#include "algorithms.hpp"

namespace tsp {

// ============================================================================
// [TV1] GIẢI THUẬT CHÍNH XÁC 1: VÉT CẠN (BRUTE FORCE) - O((n-1)!)
// Hướng dẫn:
// 1. Cố định thành phố xuất phát là đỉnh 0 để loại bỏ các chu trình xoay vòng trùng nhau.
// 2. Dùng quay lui (backtracking) hoặc std::next_permutation trên {1, ..., n-1}.
// 3. Nhớ tăng ops.recursive_calls, ops.comparisons, ops.assignments đúng chỗ.
// 4. Kiểm tra timeout_sec định kỳ để không treo máy khi n >= 12.
// ============================================================================
TSPResult solve_brute_force(const Graph& g, OpCounter& ops, double timeout_sec) {
    ops.reset();
    TSPResult res;
    res.algorithm = "BruteForce";

    // TODO (TV1): Cài đặt thuật toán Vét cạn tại đây.
    (void)g;
    (void)timeout_sec;

    res.valid = false;
    return res;
}

}  // namespace tsp
