#include "algorithms.hpp"
#include "io_utils.hpp"

#include <algorithm>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <sstream>

using namespace std;

namespace tsp {
namespace {

struct Checks {
    int passed = 0;
    int failed = 0;

    void check(bool ok, const string& name) {
        if (ok) {
            ++passed;
        } else {
            ++failed;
            cerr << "[FAIL] " << name << '\n';
        }
    }
};

Graph example_graph() {
    Graph g;
    g.n = 4;
    g.dist = {{0, 2, 3, 4}, {2, 0, 2, 3}, {3, 2, 0, 5}, {4, 3, 5, 0}};
    return g;
}

void check_example(Checks& tests) {
    const Graph g = example_graph();
    OpCounter ops{1, 2, 3, 4};
    const auto exact = solve_brute_force(g, ops);
    tests.check(exact.valid && !exact.timed_out && exact.cost == 12 &&
                exact.tour == vector<int>{0, 2, 1, 3}, "BruteForce: OPT = 12");
    tests.check(ops.recursive_calls == 16 && ops.comparisons == 52 && ops.assignments == 98 &&
                ops.extra_steps == 0 && exact.ops.total_ops() == ops.total_ops(), "BruteForce: OpCounter");

    const auto greedy = solve_nearest_neighbor(g, ops);
    tests.check(greedy.valid && !greedy.timed_out && greedy.cost == 13 &&
                greedy.tour == vector<int>{0, 1, 2, 3}, "NearestNeighbor: 13 > OPT");
    tests.check(ops.comparisons == 3 && ops.assignments == 18 && ops.recursive_calls == 0 &&
                ops.extra_steps == 0 && greedy.ops.total_ops() == ops.total_ops(), "NearestNeighbor: OpCounter");

    const auto interrupted = solve_brute_force(g, ops, 0.0);
    tests.check(interrupted.timed_out && !interrupted.valid && interrupted.tour.empty() &&
                !isfinite(interrupted.cost), "Timeout cannot supply OPT");
    tests.check(!verify_tour(g, {0, 4, 2, 3}, 13), "Out-of-range successor");
}

void check_boundaries(Checks& tests) {
    OpCounter ops;
    Graph g = example_graph();
    tests.check(!verify_tour(g, {0, 1, 1, 3}, 9) && !verify_tour(g, {0, 1, 2}, 7) &&
                !verify_tour(g, {1, 2, 3, 0}, 13) && !verify_tour(g, {0, -1, 2, 3}, 13),
                "Repeated, missing, rotated or negative vertex");
    tests.check(!verify_tour(g, {0, 1, 2, 3}, 9), "Missing return cost");
    g.dist[1].pop_back();
    tests.check(!solve_brute_force(g, ops).valid && !solve_nearest_neighbor(g, ops).valid &&
                !verify_tour(g, {0, 1, 2, 3}, 13), "Ragged matrix");
    tests.check(!solve_brute_force({}, ops).valid && !solve_nearest_neighbor({}, ops).valid, "Empty graph");
    g = example_graph();
    g.dist[1][2] = numeric_limits<double>::quiet_NaN();
    tests.check(!solve_brute_force(g, ops).valid && !solve_nearest_neighbor(g, ops).valid, "NaN edge");

    g.dist.assign(4, vector<double>(4, 0.0));
    const auto ties = solve_nearest_neighbor(g, ops);
    tests.check(ties.valid && ties.tour == vector<int>{0, 1, 2, 3} && ties.cost == 0 &&
                solve_brute_force(g, ops).valid, "Zero costs and ties");
    g.dist = {{0, 2, 9, 8}, {7, 0, 1, 6}, {5, 8, 0, 3}, {4, 9, 7, 0}};
    g.is_metric = false;
    const auto exact = solve_brute_force(g, ops);
    const auto greedy = solve_nearest_neighbor(g, ops);
    tests.check(exact.valid && greedy.valid && exact.cost == 10 && greedy.cost == 10, "Directed return edge");

    g.n = 14;
    g.dist.assign(g.n, vector<double>(g.n, 0.0));
    const auto partial = solve_brute_force(g, ops, 0.002);
    tests.check(partial.timed_out && !partial.valid && partial.tour.empty() && !isfinite(partial.cost) &&
                partial.ops.recursive_calls == ops.recursive_calls, "Discard incomplete search");
}

void check_input(Checks& tests) {
    Graph g;
    istringstream input("# dataset_type n run_id seed is_metric\nexample 4 1 4001 1\n4\n"
                             "0 2 3 4\n2 0 2 3\n3 2 0 5\n4 3 5 0\n");
    tests.check(read_tsp(input, g) && g.dist == example_graph().dist && g.dataset_type == "example" &&
                g.is_metric && g.run_id == 1 && g.seed == 4001, "Read .tsp metadata and matrix");
    for (const char* data : {"bad 4 1 1 0\n-1\n", "bad 3 1 1 0\n3\n0 1\n", "bad metadata\n3\n",
                             "bad 2 1 1 0\n2\n0 -1 -1 0\n"}) {
        istringstream invalid(data);
        tests.check(!read_tsp(invalid, g) && g.dist == example_graph().dist,
                    "Reject malformed input without replacing graph");
    }
}

// Đối chứng độc lập: sinh hoán vị theo thứ tự từ điển và cộng lại cả chu trình.
double reference_cost(const Graph& g) {
    vector<int> order(g.n);
    iota(order.begin(), order.end(), 0);
    double best = numeric_limits<double>::infinity();
    do {
        double cost = 0.0;
        for (int i = 0; i < g.n; ++i) {
            cost += g.dist[order[i]][order[(i + 1) % g.n]];
        }
        best = min(best, cost);
    } while (next_permutation(order.begin() + 1, order.end()));
    return best;
}

bool follows_greedy_rule(const Graph& g, const vector<int>& tour) {
    for (int i = 1; i < g.n; ++i) {
        const auto& distances = g.dist[tour[i - 1]];
        for (int j = i + 1; j < g.n; ++j) {
            if (distances[tour[j]] < distances[tour[i]] ||
                (distances[tour[j]] == distances[tour[i]] && tour[j] < tour[i])) return false;
        }
    }
    return true;
}

Graph make_graph(int n, int run) {
    Graph g;
    g.n = n;
    g.run_id = run;
    g.seed = 1000 * n + run;
    g.is_metric = run <= 5;
    g.dataset_type = g.is_metric ? "random_euclid" : "non_metric";
    mt19937 rng(g.seed);
    vector<int> x(n), y(n);
    g.dist.assign(n, vector<double>(n));
    for (int i = 0; i < n; ++i) {
        x[i] = 10 * static_cast<int>(rng() % 1000) + i;
        y[i] = static_cast<int>(rng() % 10000);
        for (int j = 0; j < i; ++j) {
            const double distance = g.is_metric ? hypot(x[i] - x[j], y[i] - y[j]) : 1 + rng() % 5;
            g.dist[i][j] = g.dist[j][i] = distance;
        }
    }
    if (!g.is_metric) g.dist[0][1] = g.dist[1][0] = 1000.0;
    return g;
}

bool complete(const Graph& g, const TSPResult& result) {
    return result.valid && !result.timed_out && verify_tour(g, result.tour, result.cost, 1e-9);
}

// Chỉ báo chờ khi mọi lần gọi đều trả đúng trạng thái rỗng của khung ban đầu.
struct Integration {
    string name;
    int empty = 0;
    int checked = 0;

    void compare(Checks& tests, const Graph& g, const TSPResult& result, bool cost_ok) {
        if (result.algorithm == name && !result.valid && !result.timed_out && result.tour.empty() &&
            result.cost == 0.0 && result.ops.total_ops() == 0) {
            ++empty;
            return;
        }
        ++checked;
        tests.check(complete(g, result) && cost_ok, name + " seed=" + to_string(g.seed));
    }

    void report(Checks& tests) const {
        if (checked == 0) {
            cout << "[PENDING] " << name << " returned only empty results\n";
        } else {
            tests.check(empty == 0, name + " missing results");
            cout << "[CHECKED] " << name << ": " << checked << " cases\n";
        }
    }
};

void check_random_graphs(Checks& tests) {
    Integration held{"HeldKarp"}, branch{"BranchAndBound"}, opt{"TwoOpt"}, mst{"MST2Approx"};
    for (int n = 4; n <= 9; ++n) {
        for (int run = 1; run <= 6; ++run) {
            const Graph g = make_graph(n, run);
            const string id = g.dataset_type + " seed=" + to_string(g.seed);
            const double best = reference_cost(g);
            const double eps = 1e-9 * (1.0 + best);
            OpCounter ops;
            const auto exact = solve_brute_force(g, ops);
            tests.check(complete(g, exact) && abs(exact.cost - best) <= eps, "BruteForce " + id);
            const auto greedy = solve_nearest_neighbor(g, ops);
            const uint64_t expectedComparisons = (n - 1) * (n - 2) / 2;
            tests.check(ops.comparisons == expectedComparisons && greedy.ops.comparisons == expectedComparisons,
                        "NearestNeighbor comparisons " + id);
            tests.check(complete(g, greedy) && follows_greedy_rule(g, greedy.tour) &&
                        greedy.cost + eps >= best, "NearestNeighbor " + id);

            const auto dp = solve_held_karp(g, ops);
            held.compare(tests, g, dp, abs(dp.cost - best) <= eps);
            const auto bnb = solve_branch_and_bound(g, ops);
            branch.compare(tests, g, bnb, abs(bnb.cost - best) <= eps);
            const auto improved = solve_two_opt(g, ops);
            opt.compare(tests, g, improved, improved.cost <= greedy.cost + eps && improved.cost + eps >= best);
            const auto tree = solve_mst_approx(g, ops);
            mst.compare(tests, g, tree, tree.cost + eps >= best && (!g.is_metric || tree.cost <= 2 * best + eps));
        }
    }
    cout << "[TEST] 30 Euclidean + 6 non-metric graphs, n=4..9\n";
    for (const auto& algorithm : {held, branch, opt, mst}) algorithm.report(tests);
}

}  // namespace

int run_correctness_tests() {
    Checks tests;
    check_example(tests);
    check_boundaries(tests);
    check_input(tests);
    check_random_graphs(tests);
    cout << "[TEST] " << tests.passed << " passed, " << tests.failed << " failed\n";
    return tests.failed == 0 ? 0 : 1;
}

}  // namespace tsp
