# 05. Hướng Dẫn Giải 3 Bài Luyện Tập Đề 2 (CSES & LeetCode)

Tài liệu này hướng dẫn chi tiết cách phân tích, lập công thức quy hoạch động / BFS theo trạng thái bitmask và cài đặt bằng **C++17** cho cả 3 bài luyện tập được đề bài Đề 2 (TSP) gợi ý:
1. **CSES 1690 — Hamiltonian Flights** *(đếm số đường đi Hamilton trên đồ thị có hướng — dùng đúng khung Bitmask DP như Held–Karp)*
2. **LeetCode 847 — Shortest Path Visiting All Nodes** *(đường đi ngắn nhất thăm mọi đỉnh được phép đi lặp — BFS đa nguồn trên trạng thái bitmask)*
3. **LeetCode 943 — Find the Shortest Superstring** *(tìm xâu cha chung ngắn nhất — quy về bài toán TSP có hướng + Held–Karp truy vết)*

---

## Bài 1. CSES — Hamiltonian Flights (CSES 1690)

- **Link bài**: `https://cses.fi/problemset/task/1690`
- **Liên hệ với đồ án**: Nếu Held–Karp giải bài toán tối ưu (`min` độ dài chu trình quay về $0$) trên trạng thái `(mask, u)`, thì bài này thay phép `min` bằng phép **đếm số đường đi** (`+` modulo $10^9 + 7$) từ đỉnh $0$ đến đỉnh $n-1$ đi qua toàn bộ $n$ thành phố.

### 1.1. Tóm tắt đề bài & Cạm bẫy
- Cho đồ thị **có hướng** gồm $n$ thành phố ($2 \le n \le 20$) và $m$ chuyến bay (cạnh một chiều $a \to b$, có thể có **cạnh song song / lặp lại**).
- Tính số hành trình bay xuất phát tại thành phố `1` (`0-indexed` là `0`), kết thúc tại thành phố `n` (`0-indexed` là `n-1`), đi qua **mỗi thành phố đúng 1 lần**, lấy dư theo $10^9 + 7$.
- **Hai cạm bẫy cần tránh**:
  1. Đỉnh cuối `n-1` **không được phép** xuất hiện giữa chừng trước khi `mask` chứa đủ $n$ bit, vì đến `n-1` rồi không bay đi tiếp nữa. (Hoặc cứ chuyển, nhưng không mở rộng tiếp từ `u == n-1`).
  2. $n = 20 \Rightarrow 2^{20} \cdot 20 \approx 2,1 \times 10^7$ trạng thái: trên CSES giới hạn `1.00 s` nên **không dùng `unordered_map`**, chỉ duyệt các trạng thái `dp[mask][u] > 0`, đặt điều kiện bỏ qua nếu bit `0` không bật (`(mask & 1) == 0`), và dùng `adj[u]` (hoặc đếm bậc cạnh `cnt[u][v]` để gộp cạnh song song!).

### 1.2. Công thức Bitmask DP
- Gọi `dp[mask][u]` là số cách đi từ đỉnh `0` tới đỉnh `u`, đã thăm đúng tập đỉnh có bit bật trong `mask`.
- Khởi tạo: `dp[1][0] = 1` *(chỉ thăm đỉnh 0, đứng tại 0)*.
- Chuyển trạng thái: Với mỗi `mask` có bit `0` bật và `mask != full`:
  - Với mỗi đỉnh `u` thuộc `mask` (nếu `u == n - 1` thì **bỏ qua**, vì đích chỉ được thăm ở bước cuối cùng!) và `dp[mask][u] > 0`:
    - Với mỗi cạnh đi ra `v` từ `u`: nếu `v` **chưa có** trong `mask` thì:
      $$\text{dp}[\text{mask} \mid (1 \ll v)][v] = \big(\text{dp}[\text{mask} \mid (1 \ll v)][v] + \text{dp}[\text{mask}][u]\big) \bmod (10^9 + 7).$$
- Kết quả: `dp[(1 << n) - 1][n - 1]`.
- **Độ phức tạp**: Thời gian $O(2^n \cdot (n + m))$ (nhanh hơn nhiều nếu gộp cạnh song song thành ma trận đếm $n \times n$ hoặc bỏ qua trạng thái `0`), bộ nhớ $\Theta(n \cdot 2^n)$ (với `int` 32-bit, $20 \times 2^{20} \times 4\text{ B} \approx 80\text{ MiB}$, hoàn toàn lọt giới hạn 512 MB của CSES).

### 1.3. Code C++17 tham khảo (đạt chuẩn AC trên CSES)
```cpp
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    const int MOD = 1000000007;
    int n, m;
    if (!(cin >> n >> m)) return 0;

    vector<vector<int>> adj(n);
    for (int i = 0; i < m; ++i) {
        int a, b;
        cin >> a >> b;
        --a;
        --b;
        adj[a].push_back(b); // Giữ nguyên mọi cạnh song song vì đề tính theo từng chuyến bay
    }

    const int FULL = (1 << n) - 1;
    // Dùng vector 1D phẳng [mask * n + u] để tối ưu cache L2/L3 giống held_karp.cpp
    vector<int> dp((1 << n) * n, 0);
    dp[1 * n + 0] = 1;

    for (int mask = 1; mask < FULL; ++mask) {
        if ((mask & 1) == 0) continue; // Luôn phải bắt đầu từ đỉnh 0
        // Nếu đã thăm đỉnh đích n-1 mà chưa thăm hết tất cả đỉnh thì không đi tiếp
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

    cout << dp[FULL * n + (n - 1)] << '\n';
    return 0;
}
```

---

## Bài 2. LeetCode 847 — Shortest Path Visiting All Nodes

- **Link bài**: `https://leetcode.com/problems/shortest-path-visiting-all-nodes/`
- **Liên hệ với đồ án**: Trong TSP chuẩn, mỗi đỉnh thăm **đúng 1 lần** trên đồ thị đầy đủ. Ở bài 847, đồ thị vô hướng cho trước **không nhất thiết đầy đủ**, đỉnh xuất phát **tự chọn**, và bạn **được phép đi lặp lại đỉnh/cạnh** để thăm đủ cả $n$ đỉnh ($1 \le n \le 12$) với tổng số cạnh đi qua ít nhất.

### 2.1. Ý tưởng cốt lõi (BFS trên đồ thị trạng thái)
- Vì mỗi bước đi qua 1 cạnh có trọng số bằng nhau (`1`), bài toán quy về tìm **đường đi ngắn nhất theo số bước** trên không gian trạng thái `(mask, u)`:
  - `u`: đỉnh hiện tại đang đứng ($0 \le u < n$).
  - `mask`: tập các đỉnh đã thăm ít nhất 1 lần ($1 \le \text{mask} < 2^n$).
- **Khởi tạo đa nguồn (Multi-source BFS)**: Vì được bắt đầu tại *bất kỳ đỉnh nào*, ta đưa đồng thời tất cả $n$ trạng thái `(1 << i, i)` vào hàng đợi `queue` ở bước `dist = 0`.
- **Dừng sớm**: Khi lấy ra trạng thái đầu tiên có `mask == (1 << n) - 1`, độ dài tương ứng chính là đáp án tối ưu (nhờ tính chất loang đều theo từng lớp của BFS).
- **Độ phức tạp**: Tổng số trạng thái tối đa là $n \cdot 2^n \le 12 \times 4096 = 49\,152$. Thời gian là $O((n + m) \cdot 2^n) \subseteq O(n^2 \cdot 2^n)$, bộ nhớ $O(n \cdot 2^n)$. *(Cách khác: tính trước khoảng cách ngắn nhất giữa mọi cặp bằng Floyd–Warshall rồi chạy Held–Karp cho phép đi lặp đường đi, nhưng BFS trạng thái trực tiếp ngắn gọn và nhanh hơn nhiều!)*

### 2.2. Code C++17 tham khảo (lớp `Solution` LeetCode)
```cpp
#include <queue>
#include <utility>
#include <vector>

using namespace std;

class Solution {
public:
    int shortestPathLength(vector<vector<int>>& graph) {
        int n = static_cast<int>(graph.size());
        if (n <= 1) return 0;

        int full = (1 << n) - 1;
        vector<vector<int>> dist(1 << n, vector<int>(n, -1));
        queue<pair<int, int>> q;

        // Khởi tạo đa nguồn tại mọi đỉnh i = 0..n-1
        for (int i = 0; i < n; ++i) {
            int start_mask = 1 << i;
            dist[start_mask][i] = 0;
            q.push({start_mask, i});
        }

        while (!q.empty()) {
            auto [mask, u] = q.front();
            q.pop();

            int d = dist[mask][u];
            if (mask == full) return d;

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
```

---

## Bài 3. LeetCode 943 — Find the Shortest Superstring

- **Link bài**: `https://leetcode.com/problems/find-the-shortest-superstring/`
- **Liên hệ trực tiếp nhất với đồ án (Held–Karp + Truy vết `parent`)**: Đề đảm bảo không có chuỗi nào là chuỗi con của chuỗi khác ($1 \le n \le 12$). Khi nối `words[i]` rồi nối tiếp `words[j]`, ta muốn tận dụng phần **hậu tố của `words[i]` trùng với tiền tố của `words[j]`** dài nhất có thể!

### 3.1. Quy dẫn về bài toán Đường đi Hamilton ngắn nhất (TSP có hướng mở)
- Định nghĩa `overlap[i][j]` là độ dài lớn nhất $k$ sao cho `k` ký tự cuối của `words[i]` trùng khít `k` ký tự đầu của `words[j]` ($0 \le k < \min(|words[i]|, |words[j]|)$).
- Khi đã chọn xong `words[i]`, chi phí **thêm ký tự mới** để nối tiếp `words[j]` vào sau là:
  $$\text{add}[i][j] = |\text{words}[j]| - \text{overlap}[i][j].$$
  *(Lưu ý: ma trận `add[i][j]` là **bất đối xứng** và đây là bài toán **đường đi Hamilton** có điểm đầu/cuối tự do chứ không phải chu trình khép kín về 0!)*
- Thiết lập Held–Karp:
  - `dp[mask][last]`: tổng độ dài ngắn nhất của xâu chứa đủ các chuỗi trong `mask`, kết thúc bằng chuỗi `last`.
  - Cơ sở: `dp[1 << i][i] = words[i].size()`.
  - Chuyển trạng thái: từ `(mask, u)` sang `v` chưa trong `mask`:
    $$\text{cand} = \text{dp}[\text{mask}][u] + \text{add}[u][v].$$
    Nếu `cand < dp[mask | (1 << v)][v]`, cập nhật `dp` và lưu `parent[mask | (1 << v)][v] = u`.
  - Kết thúc: Chọn đỉnh `last` sao cho `dp[full][last]` nhỏ nhất, lần ngược theo mảng `parent` (hệt cách truy vết trong `held_karp.cpp`) để lấy thứ tự hoán vị rồi ghép các chuỗi theo độ chồng lấp `overlap`.
- **Độ phức tạp**: Tính `overlap` mất $O(n^2 \cdot L^2)$ ($L \le 20$); DP mất $O(n^2 \cdot 2^n)$ ($n \le 12 \Rightarrow \approx 5,9 \times 10^5$ phép toán).

### 3.2. Code C++17 tham khảo (lớp `Solution` LeetCode)
```cpp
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

        // 1. Tính overlap[i][j]: độ dài hậu tố của words[i] khớp tiền tố của words[j]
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

        // 2. Held-Karp DP trên mask = 1..(1<<n)-1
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

        // 3. Tìm đỉnh cuối tối ưu và truy vết lại thứ tự chuỗi
        int last = 0;
        for (int i = 1; i < n; ++i) {
            if (dp[FULL][i] < dp[FULL][last]) {
                last = i;
            }
        }

        vector<int> order;
        int mask = FULL;
        int curr = last;
        while (curr != -1) {
            order.push_back(curr);
            int prev = parent[mask][curr];
            mask ^= (1 << curr);
            curr = prev;
        }
        reverse(order.begin(), order.end());

        // 4. Ghép chuỗi kết quả theo thứ tự vừa khôi phục
        string ans = words[order[0]];
        for (int i = 1; i < n; ++i) {
            int u = order[i - 1];
            int v = order[i];
            ans += words[v].substr(overlap[u][v]);
        }
        return ans;
    }
};
```

---

## Checklist tự ôn & nộp bài luyện tập
- [ ] Đăng nhập CSES & LeetCode, tự cài đặt (hoặc tham khảo cấu trúc trên để hiểu từng dòng rồi tự gõ lại) và nộp AC cả 3 bài.
- [ ] Chụp màn hình kết quả **Accepted** của từng bài để chèn vào **Mục 5.2** trong file Word [BAO_CAO_TIEU_LUAN_TSP.docx](file:///d:/Download%20(D)/Từ%20Khoa's/Giải%20thuật%202%20(DSnA2)/Tiểu%20luận/tsp-team-repo/report/BAO_CAO_TIEU_LUAN_TSP.docx).
- [ ] Khi vấn đáp, nhớ được điểm khác biệt cốt lõi giữa 3 bài và Held–Karp trong đồ án:
  - **CSES 1690**: Đếm số đường đi (`+` mod `10^9+7`) từ `0` đến `n-1`, đồ thị có hướng có cạnh song song.
  - **LC 847**: Cho phép đi lặp đỉnh trên đồ thị thưa -> dùng Multi-source BFS theo `(mask, u)` thay vì DP tăng dần theo `mask`.
  - **LC 943**: Quy đổi `overlap` sang chi phí cạnh bất đối xứng rồi dùng Held–Karp + truy vết `parent`, chỉ khác TSP chuẩn ở chỗ không khép vòng về điểm xuất phát.
