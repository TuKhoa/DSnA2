#include "algorithms.hpp"

#include <algorithm>
#include <numeric>

using namespace std;

namespace tsp {

TSPResult solve_nearest_neighbor(const Graph& g, OpCounter& ops) {
    ops.reset();
    TSPResult result;
    result.algorithm = "NearestNeighbor";
    if (!valid_distance_matrix(g)) return result;

    vector<int> remaining(g.n - 1);
    iota(remaining.begin(), remaining.end(), 1);
    result.tour.reserve(g.n);
    result.tour.push_back(0);
    ops.assignments = remaining.size() + 2;  // Danh sách, đỉnh 0 và chi phí ban đầu.

    while (!remaining.empty()) {
        const auto& distances = g.dist[result.tour.back()];
        // min_element giữ đỉnh đầu tiên khi hòa. erase giữ thứ tự tăng của các đỉnh còn lại.
        auto nearest = min_element(remaining.begin(), remaining.end(), [&](int a, int b) {
            ++ops.comparisons;
            return distances[a] < distances[b];
        });

        result.cost += distances[*nearest];
        result.tour.push_back(*nearest);
        const auto shifted = remaining.end() - nearest - 1;
        remaining.erase(nearest);
        ops.assignments += 3 + shifted;  // Cộng chi phí, thêm đỉnh, giảm kích thước và dịch phần tử.
    }

    result.cost += g.dist[result.tour.back()][0];
    ++ops.assignments;
    result.valid = verify_tour(g, result.tour, result.cost);
    result.ops = ops;
    return result;
}

}  // namespace tsp
