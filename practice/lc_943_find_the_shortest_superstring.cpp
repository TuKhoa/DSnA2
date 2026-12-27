// LeetCode 943 - Find the Shortest Superstring
// Dang bai: Tim chuoi ngan nhat chua tat ca n tu (khong tu nao la xau con cua tu khac).
// Lien he do an TSP: Quy ve Duong di Hamilton ngan nhat bat doi xung + Held-Karp + truy vet parent.

#include <algorithm>
#include <limits>
#include <string>
#include <vector>

using namespace std;

class Solution {
public:
    string shortestSuperstring(vector<string>& words) {
        int n = static_cast<int>(words.size());
        if (n == 1) return words[0];

        // Buoc 1: Tinh overlap[i][j] = do dai hau to lon nhat cua words[i] khop tien to words[j].
        vector<vector<int>> overlap(n, vector<int>(n, 0));
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < n; ++j) {
                if (i == j) continue;
                int max_k = static_cast<int>(min(words[i].size(), words[j].size()));
                for (int k = max_k; k > 0; --k) {
                    if (words[i].compare(words[i].size() - k, k, words[j], 0, k) == 0) {
                        overlap[i][j] = k;
                        break;
                    }
                }
            }
        }

        // Buoc 2: Held-Karp DP tim duong di Hamilton chi phi nho nhat qua tat ca tu.
        const int FULL = (1 << n) - 1;
        const int INF = numeric_limits<int>::max() / 4;
        vector<vector<int>> dp(1 << n, vector<int>(n, INF));
        vector<vector<int>> parent(1 << n, vector<int>(n, -1));

        for (int i = 0; i < n; ++i) {
            dp[1 << i][i] = static_cast<int>(words[i].size());
        }

        for (int mask = 1; mask <= FULL; ++mask) {
            for (int u = 0; u < n; ++u) {
                if (!((mask >> u) & 1) || dp[mask][u] == INF) continue;
                for (int v = 0; v < n; ++v) {
                    if ((mask >> v) & 1) continue;
                    int next_mask = mask | (1 << v);
                    int add_len = static_cast<int>(words[v].size()) - overlap[u][v];
                    int cand = dp[mask][u] + add_len;
                    if (cand < dp[next_mask][v]) {
                        dp[next_mask][v] = cand;
                        parent[next_mask][v] = u;
                    }
                }
            }
        }

        // Buoc 3: Tim tu cuoi toi uu va lan nguoc mang parent de khoi phuc thu tu ghep.
        int last = 0;
        for (int i = 1; i < n; ++i) {
            if (dp[FULL][i] < dp[FULL][last]) {
                last = i;
            }
        }

        vector<int> order;
        order.reserve(n);
        int mask = FULL;
        int curr = last;
        while (curr != -1) {
            order.push_back(curr);
            int prev = parent[mask][curr];
            mask ^= (1 << curr);
            curr = prev;
        }
        reverse(order.begin(), order.end());

        // Buoc 4: Ghep chuoi ket qua theo thu tu order va do chong lap overlap.
        string ans = words[order[0]];
        for (int i = 1; i < n; ++i) {
            int u = order[i - 1];
            int v = order[i];
            ans += words[v].substr(overlap[u][v]);
        }
        return ans;
    }
};
