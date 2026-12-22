# Đề Cương Chi Tiết Báo Cáo Tiểu Luận — Đề 2: Người Bán Hàng (TSP)

> Tài liệu này là khung báo cáo chuẩn theo đúng các mục yêu cầu trong đề. Mỗi mục đều ghi rõ thành viên phụ trách viết nháp trước khi cả nhóm ghép và rà soát.

---

## Thông Tin Chung & Cấu Hình Thực Nghiệm
- **Đề tài**: Đề 2 — Bài toán Người bán hàng (Traveling Salesperson Problem - TSP)
- **Nhóm thực hiện (3 thành viên)**:
  - Thành viên 1: `[Họ tên - MSSV]`
  - Thành viên 2: `[Họ tên - MSSV]`
  - Thành viên 3: `[Họ tên - MSSV]`
- **Cấu hình máy đo thực nghiệm** *(TV2 điền khi chạy benchmark)*:
  - CPU: `[...]`
  - RAM: `[...]`
  - Hệ điều hành: `[Windows ...]`
  - Ngôn ngữ & Trình biên dịch: `C++17 — Visual Studio 2022 (MSVC v143), cấu hình Release x64 (/O2)`
  - Công cụ xử lý số liệu & vẽ đồ thị: `Python 3.x (pandas, numpy, matplotlib)`

---

## Chương 1. Cơ Sở Lý Thuyết & Phát Biểu Bài Toán *(Phụ trách: TV1)*

### 1.1. Phát biểu bài toán hình thức
- **Đầu vào**: Số nguyên dương $n \ge 3$ biểu diễn $n$ thành phố $V = \{0, 1, \dots, n-1\}$ và ma trận khoảng cách $D = [d_{ij}]_{n \times n}$ với $d_{ij} \ge 0$, $d_{ii} = 0$. *(Phân biệt rõ TSP đối xứng $d_{ij} = d_{ji}$ và Metric TSP thỏa $d_{ik} \le d_{ij} + d_{jk}$).*
- **Đầu ra**: Một hoán vị $\pi = (v_0, v_1, \dots, v_{n-1})$ với $v_0 = 0$ sao cho tổng độ dài chu trình:
  $$L(\pi) = \sum_{k=0}^{n-2} d_{v_k, v_{k+1}} + d_{v_{n-1}, v_0}$$
  đạt giá trị nhỏ nhất.
- **Ràng buộc**: Mỗi thành phố đi qua đúng 1 lần rồi quay về điểm xuất phát.
- **Kích thước đầu vào**: Được đo bằng số thành phố $n$ (số đỉnh của đồ thị đầy đủ $K_n$; kích thước biểu diễn ma trận là $\Theta(n^2)$ phần tử).

### 1.2. Chứng minh tính NP-khó của TSP & Ý nghĩa với kích thước test
- Trình bày bài toán quyết định $\text{TSP-DECISION}(G, K)$ và quy dẫn đa thức từ bài toán $\text{HAMILTONIAN-CYCLE} \in \text{NP-complete}$:
  - Với đồ thị vô hướng $G = (V, E)$, xây dựng đồ thị đầy đủ $K_n$ với trọng số $d(u, v) = 1$ nếu $(u, v) \in E$, ngược lại $d(u, v) = 2$.
  - Chứng minh $G$ có chu trình Hamilton $\iff K_n$ có chu trình TSP độ dài $\le n$.
  - Vì $\text{TSP-DECISION}$ là NP-đầy đủ nên bài toán tối ưu TSP là **NP-khó**.
- **Ý nghĩa đối với kích thước test**:
  - Do chưa có thuật toán đa thức tìm nghiệm tối ưu, thời gian chạy các giải thuật chính xác tăng theo $O(n!)$ hoặc $O(n^2 \cdot 2^n)$.
  - Với máy tính thông thường: Vét cạn chỉ chạy được đến $n \approx 11\text{–}12$; Held–Karp đến $n \approx 20\text{–}22$; với $n \ge 30\text{–}500$, bắt buộc dùng giải thuật gần đúng/heuristic.

---

## Chương 2. Thiết Kế & Phân Tích 6 Giải Thuật

*(Mỗi giải thuật trình bày đầy đủ 5 phần: Ý tưởng — Mã giả — Ví dụ chạy tay ($n=4$) — Chứng minh tính đúng đắn — Phân tích độ phức tạp $O, \Theta, \Omega$ thời gian & bộ nhớ)*

### 2.1. Giải thuật chính xác 1: Vét cạn (Brute Force) *(TV1)*
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Chứng minh đúng đắn (liệt kê toàn bộ $(n-1)!$ chu trình phân biệt), Độ phức tạp: Thời gian $\Theta((n-1)! \cdot n)$ hoặc $\Theta(n!)$ khi cộng dồn chi phí từng bước $\Theta((n-1)!)$; Bộ nhớ $\Theta(n)$.

### 2.2. Giải thuật chính xác 2: Quy hoạch động Held–Karp *(TV2)*
- Công thức truy hồi với $dp[\text{mask}][u]$:
  $$dp[\text{mask}][u] = \min_{v \in \text{mask} \setminus \{u\}} \left( dp[\text{mask} \setminus \{u\}][v] + d_{vu} \right)$$
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Chứng minh quy nạp theo $|\text{mask}|$, Phân tích tổng số trạng thái $n \cdot 2^n$ → Thời gian $\Theta(n^2 \cdot 2^n)$, Bộ nhớ $\Theta(n \cdot 2^n)$.

### 2.3. Giải thuật chính xác 3: Nhánh cận (Branch & Bound) *(TV3)*

#### Ý tưởng & Hàm cận dưới (Lower Bound)
**Nhánh cận (Branch & Bound)** cải tiến quay lui Vét cạn bằng cách duy trì:
1. **Cận trên (`best_cost`)**: Chi phí của chu trình Hamilton hợp lệ tốt nhất đã biết (khởi tạo ngay từ đầu bằng một hành trình tham lam nội bộ để có ngưỡng cắt tốt).
2. **Cận dưới (`LB`)**: Ước lượng lạc quan cho tổng độ dài khi mở rộng nhánh đang xét `0 -> ... -> curr`. Vì mỗi đỉnh trong chu trình Hamilton đều nối với đúng **2 cạnh**, tổng độ dài bất kỳ chu trình nào thỏa:
   $$2 \cdot \text{Cost} = \sum_{u \in V} (\text{tổng 2 cạnh kề } u \text{ trong tour}) \ge \sum_{u \in V} \big(\text{min1}[u] + \text{min2}[u]\big)$$
   với $\text{min1}[u], \text{min2}[u]$ là hai cạnh nhỏ nhất xuất phát từ đỉnh $u$. Tại trạng thái đang đi tới `curr` với chi phí đã đi `curr_cost`:
   - Đỉnh `0` còn thiếu $1$ cạnh quay về ($\ge \text{min1}[0]$).
   - Đỉnh `curr` còn thiếu $1$ cạnh đi tiếp ($\ge \text{min1}[\text{curr}]$).
   - Mỗi đỉnh $w$ chưa thăm còn thiếu $2$ cạnh ($\ge \text{min1}[w] + \text{min2}[w]$).
   Suy ra công thức cận dưới tính trong $O(1)$ mỗi bước mở rộng sang `nxt`:
   $$\text{LB} = \text{next\_cost} + \frac{1}{2}\left(\text{min1}[0] + \text{min1}[\text{nxt}] + \sum_{w \text{ chưa thăm} \setminus \{\text{nxt}\}} (\text{min1}[w] + \text{min2}[w])\right)$$
3. **Cắt tỉa (Pruning) & Thứ tự duyệt**: Nếu $\text{LB} \ge \text{best\_cost}$, toàn bộ cây con dưới nhánh đó bị cắt bỏ. Ngoài ra, các đỉnh kề được sắp xếp tăng dần theo trọng số (`std::sort`) để ưu tiên nhánh ngắn tìm cận trên tốt sớm hơn.

#### Mã giả (Pseudocode)
```text
BRANCH-AND-BOUND(D, n):
    (best_tour, best_cost) ← GREEDY-INITIAL-TOUR(D, n)
    Tiền xử lý min1[u], min2[u] và sắp xếp sorted_neighbors[u] tăng dần theo D[u][v]
    rem_sum ← ∑_{u = 1..n-1} (min1[u] + min2[u])
    visited ← {0}; current_tour ← [0]
    DFS-BNB(curr=0, depth=1, curr_cost=0, rem_sum)
    return (best_tour, best_cost)

DFS-BNB(curr, depth, curr_cost, rem_sum):
    if depth == n:
        if curr_cost + D[curr][0] < best_cost:
            best_cost ← curr_cost + D[curr][0]
            best_tour ← current_tour
        return
    for nxt in sorted_neighbors[curr]:
        if nxt ∈ visited: continue
        next_cost ← curr_cost + D[curr][nxt]
        next_rem  ← rem_sum - (min1[nxt] + min2[nxt])
        LB ← next_cost + 0.5 * (min1[0] + min1[nxt] + next_rem)
        if LB >= best_cost: continue          // Cắt tỉa nhánh
        visited.add(nxt); current_tour[depth] ← nxt
        DFS-BNB(nxt, depth + 1, next_cost, next_rem)
        visited.remove(nxt)
```

#### Ví dụ chạy tay ($n = 4$)
Xét ma trận khoảng cách đối xứng thỏa bất đẳng thức tam giác:
$$D = \begin{pmatrix} 0 & 10 & 19 & 12 \\ 10 & 0 & 14 & 11 \\ 19 & 14 & 0 & 18 \\ 12 & 11 & 18 & 0 \end{pmatrix}$$
- **Tiền xử lý**:
  - Đỉnh $0$: $\text{min1}=10, \text{min2}=12$ | Đỉnh $1$: $\text{min1}=10, \text{min2}=11$ (tổng $21$)
  - Đỉnh $2$: $\text{min1}=14, \text{min2}=18$ (tổng $32$) | Đỉnh $3$: $\text{min1}=11, \text{min2}=12$ (tổng $23$)
  - `rem_sum = 21 + 32 + 23 = 76`.
- **Cận trên ban đầu (tham lam từ $0$)**: $0 \to 1 (10) \to 3 (11) \to 2 (18) \to 0 (19) \Rightarrow \text{best\_cost} = 58$.
- **Cây tìm kiếm từ gốc $0$** *(thứ tự kề: $1, 3, 2$)*:
  1. **Nhánh $0 \to 1$** (`cost=10, rem=55`): $\text{LB} = 10 + 0.5(10 + 10 + 55) = 47.5 < 58$ (Mở):
     - $0 \to 1 \to 3 \to 2 \to 0$: $\text{LB}=47.5$, chạm lá được $58$ (không đổi).
     - $0 \to 1 \to 2 \to 3 \to 0$: $\text{LB}=47.5$, chạm lá được $10+14+18+12 = 54 < 58 \Rightarrow$ **Cập nhật `best_cost = 54`**.
  2. **Nhánh $0 \to 3$** (`cost=12, rem=53`): $\text{LB} = 12 + 0.5(10 + 11 + 53) = 49 < 54$ (Mở):
     - $0 \to 3 \to 1 \to 2 \to 0$: tổng $56 > 54$.
     - $0 \to 3 \to 2 \to 1 \to 0$: tổng $54$ (bằng kỷ lục).
  3. **Nhánh $0 \to 2$** (`cost=19, rem=44`): $\text{LB} = 19 + 0.5(10 + 14 + 44) = 53 < 54$ (Mở):
     - $0 \to 2 \to 1$: `cost=33, rem=23` $\Rightarrow \text{LB} = 33 + 0.5(10 + 10 + 23) = 54.5 \ge 54 \Rightarrow$ **CẮT TỈA**.
     - $0 \to 2 \to 3$: `cost=37, rem=21` $\Rightarrow \text{LB} = 37 + 0.5(10 + 11 + 21) = 58 \ge 54 \Rightarrow$ **CẮT TỈA**.
- $\Rightarrow$ Kết quả tối ưu: `[0, 1, 2, 3]` với $\text{OPT} = 54$.

#### Chứng minh tính đúng đắn
Giả sử tồn tại một cách hoàn thành nhánh `0 -> ... -> curr` thành chu trình hợp lệ $C^*$ với tổng chi phí $W(C^*)$. Gọi $E_{\text{rem}}$ là tập các cạnh chưa đi trong $C^*$ (từ `curr` đi qua mọi đỉnh chưa thăm rồi về `0`). Khi lấy tổng hai lần trọng số các cạnh trong $E_{\text{rem}}$ theo từng đầu mút đỉnh:
- Đỉnh `0` có đúng $1$ cạnh thuộc $E_{\text{rem}}$ (trọng số $\ge \text{min1}[0]$).
- Đỉnh `curr` có đúng $1$ cạnh thuộc $E_{\text{rem}}$ (trọng số $\ge \text{min1}[\text{curr}]$).
- Mỗi đỉnh $w$ chưa thăm có đúng $2$ cạnh phân biệt thuộc $E_{\text{rem}}$ (tổng $\ge \text{min1}[w] + \text{min2}[w]$).
Do đó $2 \cdot W(E_{\text{rem}}) \ge \text{min1}[0] + \text{min1}[\text{curr}] + \sum_{w \text{ chưa thăm}} (\text{min1}[w] + \text{min2}[w])$, suy ra $\text{LB} \le \text{curr\_cost} + W(E_{\text{rem}}) = W(C^*)$. Vậy khi thuật toán cắt tỉa vì $\text{LB} \ge \text{best\_cost}$, mọi nghiệm trong nhánh con đó chắc chắn có chi phí $\ge \text{best\_cost}$, nên **không bao giờ bỏ sót nghiệm tối ưu**.

#### Phân tích độ phức tạp
- **Thời gian**:
  - *Trường hợp xấu nhất (Worst-case)*: $O(n!)$ — xảy ra khi cận dưới quá lỏng (ví dụ các đỉnh chia thành từng cụm 3 đỉnh sát nhau đặt xa nhau, khiến $\text{min1}, \text{min2}$ rất nhỏ trong khi đường đi thật phải nhảy qua các cụm lớn), làm điều kiện $\text{LB} \ge \text{best\_cost}$ hầu như không cắt tỉa được ở các tầng trên.
  - *Trường hợp tốt nhất / trung bình*: $\Omega(n^2)$ (tiền xử lý + sắp xếp kề) và trên dữ liệu Euclid 2D thực tế số nút mở rộng giảm đi hàng nghìn lần so với Vét cạn $O((n-1)!)$.
- **Bộ nhớ**: Chỉ lưu ma trận phụ nhỏ và ngăn xếp đệ quy độ sâu $n$ $\Rightarrow$ $\Theta(n)$ cho đệ quy (hoặc $O(n^2)$ nếu tính cả danh sách `sorted_neighbors`).

### 2.4. Giải thuật gần đúng 1: Tham lam Láng giềng gần nhất (Nearest Neighbor) *(TV1)*
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Lập luận luôn tạo chu trình Hamilton hợp lệ + phản ví dụ không tối ưu, Thời gian $\Theta(n^2)$, Bộ nhớ $\Theta(n)$.

### 2.5. Giải thuật gần đúng 2: Cải thiện cục bộ 2-opt *(TV2)*
- Ý tưởng loại bỏ 2 cạnh cắt nhau $(a, b), (c, d)$ thay bằng $(a, c), (b, d)$ và đảo đoạn ở giữa, Mã giả, Chạy tay, Chứng minh hội tụ (mỗi bước giảm nghiêm ngặt tổng độ dài hữu hạn trạng thái), Độ phức tạp $O(n^2)$ mỗi vòng cải thiện.

### 2.6. Giải thuật gần đúng 3: Xấp xỉ 2 dựa trên MST (MST 2-Approximation) *(TV3)*

#### Ý tưởng
Với bài toán **Metric TSP** (ma trận khoảng cách thỏa bất đẳng thức tam giác $d_{ik} \le d_{ij} + d_{jk}$), ta có thể xây dựng nhanh một hành trình hợp lệ có tổng độ dài **đảm bảo không vượt quá $2$ lần tối ưu** qua 3 bước:
1. Tìm **Cây bao trùm nhỏ nhất (MST)** của đồ thị đầy đủ $K_n$ xuất phát từ đỉnh $0$ bằng thuật toán **Prim**.
2. Duyệt cây MST theo **thứ tự tiền tự (DFS Preorder)** từ gốc $0$, ghi lại mỗi đỉnh ở lần ghé thăm đầu tiên.
3. Khi bỏ qua các đỉnh đã thăm trong lúc quay lui trên cây để nhảy thẳng tới đỉnh mới tiếp theo (gọi là bước **đi tắt — shortcutting**), ta thu được một chu trình Hamilton hợp lệ khép kín về $0$.

#### Mã giả (Pseudocode)
```text
MST-2-APPROX(D, n):
    // Bước 1: Prim O(n^2) tìm MST gốc tại 0
    key[0..n-1] ← +∞; parent[0..n-1] ← -1; in_mst[0..n-1] ← false
    key[0] ← 0
    for iter ← 0 to n - 1:
        u ← đỉnh chưa thuộc in_mst có key[u] nhỏ nhất
        in_mst[u] ← true
        for v ← 0 to n - 1:
            if not in_mst[v] and D[u][v] < key[v]:
                key[v] ← D[u][v]; parent[v] ← u

    // Bước 2: Dựng cây kề MST và duyệt DFS Preorder
    T ← danh sách kề từ mảng parent
    tour ← []
    DFS-PREORDER(0, T, visited, tour)

    // Bước 3: Tính tổng độ dài chu trình
    cost ← ∑_{i=0..n-1} D[tour[i]][tour[(i + 1) mod n]]
    return (tour, cost)
```

#### Ví dụ chạy tay ($n = 4$)
Dùng cùng ma trận Metric $D$ ở Mục 2.3:
- **Bước 1 (Prim từ $0$)**:
  - Khởi tạo từ $\{0\}$: `key = [0, 10, 19, 12]`.
  - Chọn $1$ (`0–1` = $10$), cập nhật `key[2]=min(19, 14)=14 (p=1)`, `key[3]=min(12, 11)=11 (p=1)`.
  - Chọn $3$ (`1–3` = $11$).
  - Chọn $2$ (`1–2` = $14$).
  - Cây MST gồm 3 cạnh: $(0,1)=10, (1,3)=11, (1,2)=14 \Rightarrow \text{Cost}(\text{MST}) = 35$.
- **Bước 2 (DFS Preorder)**: Dựng danh sách kề theo thứ tự chỉ số đỉnh tăng dần: `adj[0]=[1]`, `adj[1]=[2, 3]` $\Rightarrow$ thứ tự thăm lần đầu: `[0, 1, 2, 3]` (đi tắt `2 -> 3` rồi quay về `3 -> 0`).
- **Bước 3 (Tính độ dài)**:
  $$\text{Cost} = d(0,1) + d(1,2) + d(2,3) + d(3,0) = 10 + 14 + 18 + 12 = 54$$
  So với $\text{OPT} = 54$: $54 \le 2 \times 54 = 108$ (trùng khớp nghiệm tối ưu trên ví dụ nhỏ này). *(Lưu ý: nếu đảo thứ tự duyệt kề thành `adj[1]=[3, 2]` thì ra `0 -> 1 -> 3 -> 2 -> 0` chi phí $58 \le 108$, cũng thỏa cận trên $2 \times \text{OPT}$).*

#### Chứng minh tỉ lệ xấp xỉ $\le 2$ (trên Metric TSP) & Phản ví dụ Non-Metric
1. **$\text{Cost}(\text{MST}) \le \text{OPT}$**: Nếu xóa $1$ cạnh bất kỳ khỏi chu trình tối ưu $C^*$ (chi phí $\text{OPT}$), ta thu được một cây khung $T'$ nối đủ $n$ đỉnh. Vì MST là cây khung có trọng số nhỏ nhất nên $\text{Cost}(\text{MST}) \le W(T') \le \text{OPT}$.
2. **Hành trình Euler kép $W(E) = 2 \cdot \text{Cost}(\text{MST})$**: Nếu đi dọc theo mỗi cạnh của cây MST đúng $2$ lần theo thứ tự duyệt DFS đầy đủ (xuống và quay lên), ta tạo được hành trình khép kín có tổng độ dài đúng bằng $2 \cdot \text{Cost}(\text{MST})$.
3. **Đi tắt (Shortcutting)**: Khi xóa các đỉnh lặp lại để đi thẳng từ $u$ sang $w$ thay vì đi qua các đỉnh đã thăm $v_1, \dots, v_k$, nhờ **bất đẳng thức tam giác**:
   $$d(u, w) \le d(u, v_1) + \dots + d(v_k, w)$$
   nên tổng độ dài chu trình Hamilton $H$ thu được thỏa mãn:
   $$\text{Cost}(H) \le W(E) = 2 \cdot \text{Cost}(\text{MST}) \le 2 \cdot \text{OPT}$$
- **Phản ví dụ khi vi phạm bất đẳng thức tam giác (Non-Metric)**: Giả sử $n=4$ với $d(0,1)=1, d(0,2)=1, d(2,3)=2, d(0,3)=100, d(1,3)=100$, còn $d(1,2)=1000$ (vi phạm $d(1,2) \le d(1,0)+d(0,2)=2$). Prim chọn MST gồm $(0,1)=1, (0,2)=1, (2,3)=2$; DFS preorder tạo `0 -> 1 -> 2 -> 3 -> 0` dính cạnh $d(1,2)=1000$, tổng chi phí $1103$, lớn gấp $> 10\times$ so với $\text{OPT} = 104$ (`0 -> 1 -> 3 -> 2 -> 0`).

#### Phân tích độ phức tạp
- **Thời gian**: Thuật toán Prim cài đặt bằng mảng thường trên ma trận kề $n \times n$ chạy $n$ vòng, mỗi vòng quét $n$ đỉnh tìm `min_key` và $n$ đỉnh cập nhật `key` $\Rightarrow \Theta(n^2)$ (tối ưu cho đồ thị đầy đủ $K_n$ hơn dùng binary heap $O(n^2 \log n)$). Bước DFS preorder trên cây $n - 1$ cạnh tốn $\Theta(n)$. Tổng thời gian: **$\Theta(n^2)$** (cả $O(n^2)$ và $\Omega(n^2)$).
- **Bộ nhớ**: Lưu các mảng `key`, `parent`, `in_mst`, `visited`, `tour` và danh sách kề MST có $n - 1$ cạnh $\Rightarrow$ **$\Theta(n)$**.

---

## Chương 3. Hiện Thực & Kiểm Thử Tính Đúng *(TV1 + Cả nhóm)*
- Kiến trúc chương trình C++17 (`Graph`, `OpCounter`, `TSPResult`).
- Cách định nghĩa và gắn bộ đếm phép toán cơ bản (`comparisons`, `assignments`, `recursive_calls`, `extra_steps`).
- Kết quả bộ kiểm thử tính đúng (`--test`): đối chiếu Vét cạn = Held–Karp = Nhánh cận trên dữ liệu ngẫu nhiên, kiểm tra chu trình hợp lệ của 6 thuật toán, minh họa trường hợp Non-Metric.

---

## Chương 4. Thực Nghiệm, Đồ Thị & Biện Luận *(TV2 & TV3)*

### 4.1. Thiết kế thực nghiệm *(TV2)*
- Bảng tổng hợp các mức kích thước ($\ge 8$ mức Exact, $\ge 8$ mức Approx), số lần chạy ($\ge 5$/mức), bộ dữ liệu ngẫu nhiên Euclid 2D và bộ Worst-Case.
- Bảng tóm tắt số liệu (Mean ± Std) trích từ `results/summary.csv`.

### 4.2. Đồ thị so sánh thời gian & số phép toán *(TV3)*
- Chèn ảnh từ `charts/`:
  - `01_exact_time_log.png`: Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết $c \cdot n!$, $c \cdot n^2 2^n$.
  - `02_exact_ops_log.png`: Số phép toán cơ bản nhóm chính xác (thang log) + đường lý thuyết.
  - `03_approx_time.png`: Thời gian thực thi nhóm gần đúng + đường lý thuyết $c \cdot n^2$.
  - `04_approx_ops.png`: Số phép toán nhóm gần đúng + đường lý thuyết.
  - `05_solution_quality_gap.png`: Tỉ lệ sai lệch chất lượng lời giải (%) so với tối ưu $OPT$ trên $n \in [5..20]$ và so sánh độ dài tour ở $n$ lớn.
  - `06_worst_case_comparison.png`: So sánh Average-case vs Worst-case (Nhánh cận & Nearest Neighbor).

### 4.3. Biện luận kết quả *(TV3)*
*(Ghi chú: Các nhận định dưới đây dựa trên đặc tính lý thuyết và cấu trúc thực nghiệm; nhóm sẽ bổ sung các con số đo thực tế từ `results/summary.csv` vào các vị trí `[...]` sau khi ghép đủ 6 thuật toán của cả 3 thành viên).*

1. **So khớp giữa số liệu thực nghiệm và đường lý thuyết**:
   - **Nhóm Chính xác**: Trên thang log, đường thực nghiệm của Vét cạn bám sát đường lý thuyết $c \cdot (n-1)!$ và nhanh chóng vượt ngưỡng thời gian thực tế quanh $n \approx 11\text{–}12$. Held–Karp có độ dốc ổn định theo $c \cdot n^2 \cdot 2^n$ tới $n = 20$ (`[... ms]` tại $n=20$).
   - **Nhánh cận (Average vs Worst-case)**: Trên dữ liệu `random_euclid`, nhờ cận trên tham lam và sắp xếp đỉnh kề, Nhánh cận cắt tỉa hiệu quả và thường nhanh hơn Held–Karp ở dải $n \approx 14\text{–}18$; tuy nhiên phương sai (`std`) rất lớn và ở $n=20$ có thể xuất hiện bộ test khó làm thời gian tăng vọt. Trên bộ `wc_bnb` (cụm 3 đỉnh rời rạc), số phép toán của Nhánh cận tăng gấp `[...]` lần so với ngẫu nhiên do cận dưới $2$-cạnh-nhỏ-nhất bị lỏng.
   - **Nhóm Gần đúng**: Cả Nearest Neighbor, MST 2-Approx và 2-opt đều có tốc độ tăng đa thức (quanh $O(n^2)$), chạy $n = 500$ chỉ mất `[... ms]`.
2. **Nguyên nhân sai lệch giữa lý thuyết $O/\Theta$ và thời gian chạy thực tế**:
   - **Hằng số ẩn & Chi phí tổ chức dữ liệu**: Held–Karp dùng mảng phẳng $(2^n \cdot n)$ nên có tính cục bộ bộ nhớ tốt ở $n \le 16$, nhưng khi $n = 18\text{–}20$ kích thước bảng DP (~188 MB) vượt quá dung lượng L3 Cache của CPU gây tăng tỉ lệ *cache miss*, làm thời gian tăng nhanh hơn một chút so với tỉ lệ số phép toán.
   - **Độ nhạy theo phân bố dữ liệu**: Phép đếm thao tác cơ bản (`OpCounter`) của Nhánh cận và số vòng lặp của 2-opt phụ thuộc trực tiếp vào phân bố hình học của điểm đầu vào.
3. **So sánh chất lượng lời giải & Khuyến nghị lựa chọn giải thuật**:
   - **Chất lượng trên Metric TSP ($n \in [5..20]$)**: `2-opt` đạt sai lệch thấp nhất (`[... %]`), tiếp theo là `Nearest Neighbor` (`[... %]`) và `MST 2-Approx` (`[... %]`, luôn nằm dưới trần $+100\%$). Trên bộ `wc_nn` (bẫy tham lam 1D), `Nearest Neighbor` bị lệch `[... %]` trong khi `MST 2-Approx` và `2-opt` xử lý tốt hơn nhiều.
   - **Bảng khuyến nghị tình huống sử dụng**:
     - **$n \le 11$**: Vét cạn (đơn giản, dễ kiểm chứng) hoặc Nhánh cận.
     - **$12 \le n \le 20$ cần nghiệm tối ưu**: Held–Karp (thời gian ổn định, dự đoán được) hoặc Nhánh cận (khi RAM bị giới hạn vì chỉ tốn $\Theta(n)$).
     - **$n > 20$ cần bảo chứng sai số lý thuyết trên Metric TSP**: **MST 2-Approximation** (chắc chắn $\le 2 \cdot \text{OPT}$, chạy $\Theta(n^2)$).
     - **$n > 20$ ưu tiên chất lượng thực tế cao & tốc độ nhanh**: **2-opt** (thường chỉ lệch tối ưu vài phần trăm với thời gian đa thức thấp).

---

## Chương 5. Kết Luận, Tài Liệu Tham Khảo & Liêm Chính Học Thuật *(TV3 + Cả nhóm)*

### 5.1. Tổng kết & Hướng phát triển
- Nhóm đã phát biểu hình thức bài toán TSP, chứng minh tính NP-khó, thiết kế, chứng minh đúng đắn và hiện thực đồng bộ **6 giải thuật** trên cùng một nền tảng **Visual Studio C++17 (`Release x64`)**, kiểm chứng thực nghiệm trên 185 bộ test (`random_euclid`, `wc_bnb`, `wc_nn`, `non_metric`).
- **Hướng mở rộng**: Nâng cấp thuật toán xấp xỉ lên **Christofides ($1.5$-Approximation)**, tìm kiếm cục bộ bậc cao (**3-opt**, **Lin–Kernighan**), hoặc áp dụng meta-heuristic (**Simulated Annealing**, **Ant Colony Optimization**, **Genetic Algorithm**) cho quy mô hàng nghìn thành phố.

### 5.2. Tài liệu tham khảo
1. Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein, *Introduction to Algorithms* (4th Edition), MIT Press, 2022 (Chương Graph Algorithms, Minimum Spanning Trees & Approximation Algorithms for TSP).
2. Michael Held & Richard M. Karp, *"A Dynamic Programming Approach to Sequencing Problems"*, Journal of the Society for Industrial and Applied Mathematics, 10(1), 1962.
3. Jon Kleinberg & Éva Tardos, *Algorithm Design*, Pearson, 2005 (NP-Completeness & Local Search).
4. Tài liệu bài giảng học phần **Giải thuật 2 (DSnA2)**.

### 5.3. Kê khai liêm chính học thuật & Sử dụng công cụ AI
- **Nguồn số liệu**: Toàn bộ số liệu trong `results/raw_results.csv` và `results/summary.csv` được sinh và đo trực tiếp bởi nhóm thông qua `scripts/generate_data.py` và `TSP_Project.exe --benchmark` trên cấu hình máy đã khai báo.
- **Công cụ AI đã sử dụng**: `[Ghi tên công cụ AI nhóm sử dụng, ví dụ: Antigravity / Gemini / Copilot]` — sử dụng để hỗ trợ gợi ý khung tổ chức repo, rà soát lỗi biên dịch C++17 trên Visual Studio MSVC, gợi ý cấu trúc script vẽ đồ thị `matplotlib` và chuẩn hóa định dạng Markdown báo cáo. Cả 3 thành viên cam kết đã tự kiểm chứng logic, tự giải thích được toàn bộ mã nguồn và các bước chứng minh toán học trong buổi vấn đáp.
- **Hồ sơ nộp kèm**: Mã nguồn (`TSP_Project/src/`), script sinh dữ liệu (`scripts/generate_data.py`), script vẽ đồ thị (`scripts/plot_charts.py`), tệp số liệu thô (`results/raw_results.csv`, `results/summary.csv`) và các biểu đồ (`charts/`).
