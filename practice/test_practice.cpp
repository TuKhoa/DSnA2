// Bo kiem thu cuc bo cho 3 bai luyen tap: CSES 1690, LeetCode 847, LeetCode 943.
// Bien dich bang MSVC C++17:
//   cl /EHsc /O2 /std:c++17 /utf-8 /DPRACTICE_TEST_HARNESS test_practice.cpp /Fe:test_practice.exe

#include <algorithm>
#include <iostream>
#include <limits>
#include <numeric>
#include <queue>
#include <random>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "cses_1690_hamiltonian_flights.cpp"

namespace lc847 {
#include "lc_847_shortest_path_visiting_all_nodes.cpp"
}

namespace lc943 {
#include "lc_943_find_the_shortest_superstring.cpp"
}

using namespace std;

namespace {

struct TestStats {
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

// Ham doi chung CSES 1690 bang vet can hoan vi O((n-2)! * ...).
long long brute_hamiltonian_flights(int n, const vector<pair<int, int>>& edges) {
    const long long MOD = 1000000007LL;
    vector<vector<int>> cnt(n, vector<int>(n, 0));
    for (auto [u, v] : edges) {
        ++cnt[u][v];
    }
    if (n == 1) return 1;
    if (n == 2) return cnt[0][1] % MOD;

    vector<int> mid(n - 2);
    iota(mid.begin(), mid.end(), 1);
    long long total = 0;
    do {
        long long ways = cnt[0][mid[0]];
        for (size_t i = 0; i + 1 < mid.size() && ways > 0; ++i) {
            ways = (ways * cnt[mid[i]][mid[i + 1]]) % MOD;
        }
        ways = (ways * cnt[mid.back()][n - 1]) % MOD;
        total = (total + ways) % MOD;
    } while (next_permutation(mid.begin(), mid.end()));
    return total;
}

long long run_cses_solver(int n, const vector<pair<int, int>>& edges) {
    ostringstream input;
    input << n << ' ' << edges.size() << '\n';
    for (auto [u, v] : edges) {
        input << (u + 1) << ' ' << (v + 1) << '\n';
    }
    istringstream iss(input.str());
    ostringstream oss;
    solve_hamiltonian_flights(iss, oss);
    long long ans = -1;
    istringstream res(oss.str());
    res >> ans;
    return ans;
}

// Ham kiem tra chuoi ket qua hop le va tinh do dai toi uu bang vet can cho LC 943.
bool contains_all_words(const string& sup, const vector<string>& words) {
    for (const string& w : words) {
        if (sup.find(w) == string::npos) return false;
    }
    return true;
}

size_t brute_shortest_superstring_len(const vector<string>& words) {
    int n = static_cast<int>(words.size());
    vector<vector<int>> ov(n, vector<int>(n, 0));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            if (i == j) continue;
            int max_k = static_cast<int>(min(words[i].size(), words[j].size()));
            for (int k = max_k; k > 0; --k) {
                if (words[i].compare(words[i].size() - k, k, words[j], 0, k) == 0) {
                    ov[i][j] = k;
                    break;
                }
            }
        }
    }

    vector<int> perm(n);
    iota(perm.begin(), perm.end(), 0);
    size_t best = numeric_limits<size_t>::max();
    do {
        size_t len = words[perm[0]].size();
        for (int i = 1; i < n; ++i) {
            len += words[perm[i]].size() - ov[perm[i - 1]][perm[i]];
        }
        best = min(best, len);
    } while (next_permutation(perm.begin(), perm.end()));
    return best;
}

void test_cses_1690(TestStats& stats) {
    // 1. Vi du chuan CSES: n=4, m=6 -> 2
    vector<pair<int, int>> sample = {{0, 1}, {0, 2}, {1, 2}, {2, 1}, {1, 3}, {2, 3}};
    stats.check(run_cses_solver(4, sample) == 2, "CSES 1690: sample n=4 -> 2");

    // 2. Canh song song: 1->2 (2 cach), 2->3 (3 cach) -> 6 cach
    vector<pair<int, int>> parallel = {{0, 1}, {0, 1}, {1, 2}, {1, 2}, {1, 2}, {0, 2}};
    stats.check(run_cses_solver(3, parallel) == 6, "CSES 1690: parallel edges -> 6");

    // 3. Khong duoc di qua dinh dich som: 1->4->2->3 (khong co duong hop le)
    vector<pair<int, int>> early_goal = {{0, 3}, {3, 1}, {1, 2}};
    stats.check(run_cses_solver(4, early_goal) == 0, "CSES 1690: goal must be visited last");

    // 4. Doi chung ngau nhien n=3..7 voi ham vet can hoan vi
    mt19937 rng(20261226);
    for (int n = 3; n <= 7; ++n) {
        for (int tc = 0; tc < 3; ++tc) {
            vector<pair<int, int>> edges;
            int m = n * 2 + tc;
            uniform_int_distribution<int> dist(0, n - 1);
            for (int e = 0; e < m; ++e) {
                int u = dist(rng);
                int v = dist(rng);
                if (u != v) edges.push_back({u, v});
            }
            long long got = run_cses_solver(n, edges);
            long long exp = brute_hamiltonian_flights(n, edges);
            stats.check(got == exp, "CSES 1690: brute cross-check n=" + to_string(n) + " tc=" + to_string(tc));
        }
    }
}

void test_lc_847(TestStats& stats) {
    lc847::Solution sol;

    vector<vector<int>> s1 = {{1, 2, 3}, {0}, {0}, {0}};
    stats.check(sol.shortestPathLength(s1) == 4, "LC 847: sample 1 (star n=4) -> 4");

    vector<vector<int>> s2 = {{1}, {0, 2, 4}, {1, 3, 4}, {2}, {1, 2}};
    stats.check(sol.shortestPathLength(s2) == 4, "LC 847: sample 2 (n=5) -> 4");

    vector<vector<int>> single = {{}};
    stats.check(sol.shortestPathLength(single) == 0, "LC 847: single node -> 0");

    vector<vector<int>> two = {{1}, {0}};
    stats.check(sol.shortestPathLength(two) == 1, "LC 847: two nodes -> 1");

    // Do thi sao n=6 (tam 0 noi voi 1..5): can di tham 5 la, quay lai tam 4 lan -> 2*(5) - 2 = 8 buoc
    vector<vector<int>> star6 = {{1, 2, 3, 4, 5}, {0}, {0}, {0}, {0}, {0}};
    stats.check(sol.shortestPathLength(star6) == 8, "LC 847: star n=6 -> 8");

    // Do thi day du K_6: chi can 5 buoc
    vector<vector<int>> k6(6);
    for (int i = 0; i < 6; ++i) {
        for (int j = 0; j < 6; ++j) {
            if (i != j) k6[i].push_back(j);
        }
    }
    stats.check(sol.shortestPathLength(k6) == 5, "LC 847: complete K6 -> 5");
}

void test_lc_943(TestStats& stats) {
    lc943::Solution sol;

    vector<string> s1 = {"alex", "loves", "leetcode"};
    string r1 = sol.shortestSuperstring(s1);
    stats.check(r1.size() == 17 && contains_all_words(r1, s1),
                "LC 943: sample 1 length 17 and valid");

    vector<string> s2 = {"catg", "ctaagt", "gcta", "ttca", "atgcatc"};
    string r2 = sol.shortestSuperstring(s2);
    stats.check(r2.size() == 16 && contains_all_words(r2, s2),
                "LC 943: sample 2 length 16 and valid");

    vector<string> one = {"abc"};
    stats.check(sol.shortestSuperstring(one) == "abc", "LC 943: single word -> abc");

    vector<string> disjoint = {"ab", "cd", "ef"};
    string rd = sol.shortestSuperstring(disjoint);
    stats.check(rd.size() == 6 && contains_all_words(rd, disjoint),
                "LC 943: zero overlaps -> length 6");

    // Doi chung voi ham vet can hoan vi tren nhieu bo tu chong lap khac nhau
    vector<vector<string>> extra_cases = {
        {"ab", "bc", "cd", "da"},
        {"abcde", "cdefg", "efghi", "bcdef"},
        {"xyz", "yzab", "abcd", "bcde", "efg"},
        {"gat", "atg", "tga", "ggat", "catg", "atgc"},
    };
    for (size_t i = 0; i < extra_cases.size(); ++i) {
        string got = sol.shortestSuperstring(extra_cases[i]);
        size_t exp_len = brute_shortest_superstring_len(extra_cases[i]);
        stats.check(got.size() == exp_len && contains_all_words(got, extra_cases[i]),
                    "LC 943: brute cross-check case " + to_string(i));
    }
}

}  // namespace

int main() {
    TestStats stats;
    test_cses_1690(stats);
    test_lc_847(stats);
    test_lc_943(stats);
    cout << "[PRACTICE TEST] " << stats.passed << " passed, " << stats.failed << " failed\n";
    return stats.failed == 0 ? 0 : 1;
}
