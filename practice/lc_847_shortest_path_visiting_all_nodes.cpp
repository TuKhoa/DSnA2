// LeetCode 847 - Shortest Path Visiting All Nodes
// Dang bai: Duong di ngan nhat qua tat ca dinh (duoc phep di lap dinh/canh, bat dau tu dinh bat ky).
// Chien luoc: Multi-source BFS tren khong gian trang thai (mask, u) voi chi phi O((n + m) * 2^n).

#include <queue>
#include <utility>
#include <vector>

using namespace std;

class Solution {
public:
    int shortestPathLength(vector<vector<int>>& graph) {
        int n = static_cast<int>(graph.size());
        if (n <= 1) return 0;

        const int FULL = (1 << n) - 1;
        vector<vector<int>> dist(1 << n, vector<int>(n, -1));
        queue<pair<int, int>> q;

        // Khoi tao dong thoi n trang thai xuat phat tai moi dinh i = 0..n-1.
        for (int i = 0; i < n; ++i) {
            int start_mask = 1 << i;
            dist[start_mask][i] = 0;
            q.push({start_mask, i});
        }

        // BFS loang tung buoc (moi canh co trong so 1), trang thai dau tien dat FULL la toi uu.
        while (!q.empty()) {
            auto [mask, u] = q.front();
            q.pop();

            int d = dist[mask][u];
            if (mask == FULL) return d;

            for (int v : graph[u]) {
                int next_mask = mask | (1 << v);
                if (dist[next_mask][v] == -1) {
                    dist[next_mask][v] = d + 1;
                    q.push({next_mask, v});
                }
            }
        }
        return -1;
    }
};
