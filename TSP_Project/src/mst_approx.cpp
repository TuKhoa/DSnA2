#include "algorithms.hpp"

namespace tsp {

// ============================================================================
// [TV3] GIẢI THUẬT GẦN ĐÚNG 3: XẤP XỈ 2 DỰA TRÊN MST (PRIM + DFS PREORDER)
// Hướng dẫn:
// 1. Tìm cây bao trùm nhỏ nhất (MST) xuất phát từ đỉnh 0 bằng thuật toán Prim O(n^2).
// 2. Xây dựng danh sách kề của MST, duyệt DFS theo thứ tự tiền tự (preorder) từ đỉnh 0.
// 3. Thứ tự các đỉnh thăm lần đầu chính là chu trình Hamilton (tự động shortcutting).
// 4. Tính tổng độ dài chu trình, kiểm tra tính đúng trên dữ liệu thỏa bất đẳng thức tam giác.
// ============================================================================
TSPResult solve_mst_approx(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult res;
    res.algorithm = "MST2Approx";

    // TODO (TV3): Cài đặt thuật toán Xấp xỉ 2 dựa trên MST tại đây.
    (void)g;

    res.valid = false;
    return res;
}

}  // namespace tsp
