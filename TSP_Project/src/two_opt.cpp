#include "algorithms.hpp"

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
    ops.reset();
    TSPResult res;
    res.algorithm = "TwoOpt";

    // TODO (TV2): Cài đặt thuật toán cải thiện cục bộ 2-opt tại đây.
    (void)g;

    res.valid = false;
    return res;
}

}  // namespace tsp
