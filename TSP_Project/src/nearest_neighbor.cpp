#include "algorithms.hpp"

namespace tsp {

// ============================================================================
// [TV1] GIẢI THUẬT GẦN ĐÚNG 1: THAM LAM LÁNG GIỀNG GẦN NHẤT (NEAREST NEIGHBOR)
// Hướng dẫn:
// 1. Xuất phát từ đỉnh 0, đánh dấu visited[0] = true.
// 2. Ở mỗi bước, chọn đỉnh chưa thăm v có g.dist[current][v] nhỏ nhất.
// 3. Cộng dồn trọng số quay về đỉnh 0 ở cuối hành trình.
// 4. Ghi nhận ops.comparisons và ops.assignments trong vòng lặp tìm min.
// ============================================================================
TSPResult solve_nearest_neighbor(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult res;
    res.algorithm = "NearestNeighbor";

    // TODO (TV1): Cài đặt thuật toán Nearest Neighbor tại đây.
    (void)g;

    res.valid = false;
    return res;
}

}  // namespace tsp
