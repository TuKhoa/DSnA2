// CSES 1690 - Hamiltonian Flights
// Dang bai: Dem so duong di Hamilton tu thanh pho 1 den thanh pho n (modulo 1e9 + 7).
// Lien he do an TSP: Dung Quy hoach dong Bitmask tuong tu Held-Karp nhung thay min bang phep cong so cach.

#include <iostream>
#include <vector>

using namespace std;

void solve_hamiltonian_flights(istream& in, ostream& out) {
    const int MOD = 1000000007;
    int n, m;
    if (!(in >> n >> m)) return;

    if (n == 1) {
        out << 1 << '\n';
        return;
    }

    // Do thi co huong 0-indexed; giu nguyen canh song song vi moi chuyen bay la mot lua chon rieng.
    vector<vector<int>> adj(n);
    for (int i = 0; i < m; ++i) {
        int a, b;
        in >> a >> b;
        --a;
        --b;
        adj[a].push_back(b);
    }

    const int FULL = (1 << n) - 1;
    // Mang 1D phang dp[mask * n + u]: so cach di tu 0 toi u qua dung tap dinh trong mask.
    vector<int> dp((1 << n) * n, 0);
    dp[1 * n + 0] = 1;

    for (int mask = 1; mask < FULL; ++mask) {
        // Moi hanh trinh hop le phai xuat phat tai dinh 0.
        if ((mask & 1) == 0) continue;
        // Dinh dich (n - 1) chi duoc tham o buoc cuoi cung (khi dat mask == FULL).
        if ((mask >> (n - 1)) & 1) continue;

        for (int u = 0; u < n - 1; ++u) {
            if (!((mask >> u) & 1)) continue;
            int ways = dp[mask * n + u];
            if (ways == 0) continue;

            for (int v : adj[u]) {
                if ((mask >> v) & 1) continue;
                int next_mask = mask | (1 << v);
                int idx = next_mask * n + v;
                dp[idx] += ways;
                if (dp[idx] >= MOD) dp[idx] -= MOD;
            }
        }
    }

    out << dp[FULL * n + (n - 1)] << '\n';
}

#ifndef PRACTICE_TEST_HARNESS
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    solve_hamiltonian_flights(cin, cout);
    return 0;
}
#endif
