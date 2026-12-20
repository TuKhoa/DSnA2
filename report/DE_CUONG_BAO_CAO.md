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

Đặt $U=\{1,\ldots,n-1\}$. Trạng thái $dp[S][u]$ là chi phí nhỏ nhất của đường đi từ $0$, qua đúng các đỉnh trong $S\subseteq U$ và kết thúc tại $u\in S$. Biểu diễn $S$ bằng bitmask, với bit $u-1$ dành cho đỉnh $u$. Bảng `parent` lưu đỉnh đứng trước $u$ để truy vết.

```text
Khởi tạo dp[S][u] = +∞
Với mỗi u trong U, đặt dp[{u}][u] = d(0,u), parent[{u}][u] = 0
Với mỗi S theo thứ tự bitmask tăng dần
    Với mỗi u trong S
        Với mỗi v trong S bỏ u
            Nếu dp[S bỏ u][v] + d(v,u) < dp[S][u]
                Cập nhật dp[S][u] và parent[S][u] = v
Chọn u làm nhỏ nhất dp[U][u] + d(u,0)
Truy vết lùi theo parent, mỗi bước bỏ bit của đỉnh vừa ghi
```

**Chạy tay với 4 đỉnh.** Xét ma trận đối xứng có $d_{01}=10$, $d_{02}=15$, $d_{03}=20$, $d_{12}=35$, $d_{13}=25$, $d_{23}=30$. Ví dụ $dp[\{1,3\}][3]=10+25=35$. Với $S=\{1,2,3\}$ và đỉnh cuối là $2$, hai ứng viên là $(10+25)+30=65$ và $(20+25)+35=80$, nên chọn đỉnh trước đó là $3$. Chi phí khép tour lần lượt là $70+10=80$, $65+15=80$, $75+20=95$ khi đỉnh cuối là $1,2,3$. Code ưu tiên đỉnh cuối nhỏ hơn khi hòa, vì vậy trả tour $0\to2\to3\to1\to0$ có tổng chi phí $80$.

**Tính đúng đắn.** Với $|S|=1$, chỉ có đường đi trực tiếp từ $0$ tới $u$. Với $|S|>1$, mọi đường đi tới $u$ đi qua một đỉnh $v\in S\setminus\{u\}$ ngay trước $u$. Theo giả thiết quy nạp, tiền tố tốt nhất kết thúc tại $v$ có chi phí $dp[S\setminus\{u\}][v]$. Xét tất cả $v$ cho giá trị nhỏ nhất của trạng thái. Cuối cùng, xét mọi đỉnh cuối và cộng cạnh về $0$ để tìm chu trình tối ưu.

**Độ phức tạp.** Với $m=n-1$, số chuyển trạng thái là $\sum_{k=2}^{m}\binom{m}{k}k(k-1)=m(m-1)2^{m-2}$. Do đó thời gian thuộc $\Theta(n^2 2^n)$ và có cả cận trên $O(n^2 2^n)$ lẫn cận dưới $\Omega(n^2 2^n)$. Hai bảng cấp phát $m2^m$ ô mỗi bảng, nên bộ nhớ phụ là $\Theta(n2^n)$, với cận trên và cận dưới cùng bậc.

### 2.3. Giải thuật chính xác 3: Nhánh cận (Branch & Bound) *(TV3)*
- Ý tưởng hàm cận dưới (Tổng hai cạnh nhỏ nhất tại mỗi đỉnh chia 2, hoặc ma trận rút gọn), Mã giả, Cây tìm kiếm chạy tay ($n=4$) có chỉ rõ nhánh bị cắt tỉa, Chứng minh không bỏ sót nghiệm tối ưu ($\text{LB} \le \text{Cost}$), Độ phức tạp: Best/Average phụ thuộc cắt tỉa, Worst-case $O(n!)$.

### 2.4. Giải thuật gần đúng 1: Tham lam Láng giềng gần nhất (Nearest Neighbor) *(TV1)*
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Lập luận luôn tạo chu trình Hamilton hợp lệ + phản ví dụ không tối ưu, Thời gian $\Theta(n^2)$, Bộ nhớ $\Theta(n)$.

### 2.5. Giải thuật gần đúng 2: Cải thiện cục bộ 2-opt *(TV2)*

Khởi tạo tour bằng Nearest Neighbor. Trên ma trận đối xứng, đảo đoạn từ vị trí $i$ đến $j$ chỉ làm thay đổi chi phí của hai cạnh ở biên. Với $(a,b)$ và $(c,d)$ là hai cạnh bị bỏ, mức thay đổi là $\Delta=d_{ac}+d_{bd}-d_{ab}-d_{cd}$.

```text
tour = NearestNeighbor(G)
Lặp
    Tìm cặp (i,j) có delta nhỏ nhất với 1 <= i < j < n
    Nếu không có delta < -1e-9, trả tour
    Đảo đoạn tour[i..j] và tăng extra_steps
```

**Chạy tay.** Với $d_{01}=2$, $d_{02}=3$, $d_{03}=4$, $d_{12}=2$, $d_{13}=3$ và $d_{23}=20$, Nearest Neighbor tạo $0\to1\to2\to3\to0$, chi phí $28$. Đảo đoạn $[1,2]$ thay hai cạnh có chi phí $2+20$ bằng hai cạnh có chi phí $3+3$, nên $\Delta=-16$. Tour mới $0\to2\to1\to3\to0$ có chi phí $12$. Quét tiếp không tìm được cặp cải thiện.

**Tính hợp lệ và hội tụ.** Đảo đoạn giữ nguyên tập đỉnh, giữ đỉnh $0$ tại vị trí đầu và vẫn có cạnh khép chu trình. Mỗi lần đảo hạ chi phí một lượng vượt ngưỡng sai số. Số tour hữu hạn nên quá trình dừng ở nghiệm tối ưu cục bộ theo lân cận 2-opt và ngưỡng đã chọn.

**Độ phức tạp.** Một vòng quét xét $\binom{n-1}{2}$ cặp, mỗi cặp tính $\Delta$ trong $\Theta(1)$. Đảo đoạn tốn $O(n)$. Với $k$ lần đảo thành công và một lượt quét kết thúc, tổng thời gian là $\Theta((k+1)n^2)$, bao gồm khởi tạo Nearest Neighbor. Cận dưới là $\Omega(n^2)$ và đạt được khi $k=0$. Vì có nhiều nhất $(n-1)!$ tour bắt đầu tại $0$ và mỗi bước giảm chi phí, cận trên thô là $O(n^2(n-1)!)$. Bộ nhớ phụ là $\Theta(n)$ cho tour và cấu trúc của Nearest Neighbor.

### 2.6. Giải thuật gần đúng 3: Xấp xỉ 2 dựa trên MST (MST 2-Approximation) *(TV3)*
- Ý tưởng (Prim $O(n^2)$ + DFS preorder + shortcutting), Mã giả, Chạy tay ($n=4$), Chứng minh chặt chẽ tỉ lệ xấp xỉ $\text{Cost} \le 2 \cdot \text{OPT}$ khi thỏa bất đẳng thức tam giác + phản ví dụ Non-Metric, Thời gian $\Theta(n^2)$, Bộ nhớ $\Theta(n)$.

---

## Chương 3. Hiện Thực & Kiểm Thử Tính Đúng *(TV1 + Cả nhóm)*
- Kiến trúc chương trình C++17 (`Graph`, `OpCounter`, `TSPResult`).
- Cách định nghĩa và gắn bộ đếm phép toán cơ bản (`comparisons`, `assignments`, `recursive_calls`, `extra_steps`).
- Kết quả bộ kiểm thử tính đúng (`--test`): đối chiếu Vét cạn = Held–Karp = Nhánh cận trên dữ liệu ngẫu nhiên, kiểm tra chu trình hợp lệ của 6 thuật toán, minh họa trường hợp Non-Metric.

---

## Chương 4. Thực Nghiệm, Đồ Thị & Biện Luận *(TV2 & TV3)*

### 4.1. Thiết kế thực nghiệm *(TV2)*

| Bộ dữ liệu | Mức $n$ | Mục đích |
| --- | --- | --- |
| `random_euclid` | 5, 7, 9, 10, 11, 12, 14, 16, 18, 20 | So sánh chính xác và heuristic trên cùng đầu vào, dùng Held–Karp làm mốc OPT |
| `random_euclid` | 30, 50, 100, 150, 200, 300, 400, 500 | Đo khả năng mở rộng của các heuristic |
| `wc_bnb` | 5, 7, 9, 10, 11, 12, 13, 14 | Quan sát mức cắt tỉa khi các đỉnh nằm trong những cụm sát nhau |
| `wc_nn` | 6, 8, 10, 12, 14, 16, 18, 20 | Quan sát chi phí tour khi Nearest Neighbor đổi phía liên tiếp trên một trục |
| `non_metric` | 6, 8, 10 | Minh họa ảnh hưởng của việc vi phạm bất đẳng thức tam giác |

Mỗi mức có 5 ma trận độc lập, tái lập bằng `seed = 1000 * n + run_id`. Benchmark chạy Vét cạn đến $n=11$, Held–Karp và Nhánh cận đến $n=20$, các heuristic đến $n=500$. Vét cạn và Nhánh cận có giới hạn 30 giây mỗi lượt. Nhóm dùng cùng một máy và cấu hình MSVC Release x64 `/O2` cho toàn bộ lần đo chính thức.

Runner đo quanh lời gọi thuật toán bằng `steady_clock`. Với heuristic ở $n\le 30$, runner lấy thời gian trung bình của 200 lời gọi trên cùng input và dùng `OpCounter` của một lời gọi. Tổng phép toán là tổng của bốn bộ đếm trong CSV. Với 2-opt, phép đếm và thời gian bao gồm Nearest Neighbor tạo tour ban đầu.

`raw_results.csv` lưu số đo từng input, kể cả lượt timeout hoặc tour lỗi. `summary.csv` gom theo bộ dữ liệu, kích thước và thuật toán. Mean và độ lệch chuẩn mẫu dùng các lượt hoàn thành hợp lệ. Sai lệch được tính khi có $OPT>0$ theo công thức $(\mathrm{Cost}-\mathrm{OPT})/\mathrm{OPT}\times100\%$. Bảng kết quả và cấu hình máy sẽ được điền sau lần đo chính thức của nhóm.

### 4.2. Đồ thị so sánh thời gian & số phép toán *(TV3)*
- Chèn ảnh từ `charts/`:
  - `01_exact_time_log.png`: Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết $c \cdot n!$, $c \cdot n^2 2^n$.
  - `02_exact_ops_log.png`: Số phép toán cơ bản nhóm chính xác (thang log) + đường lý thuyết.
  - `03_approx_time.png`: Thời gian thực thi nhóm gần đúng + đường lý thuyết $c \cdot n^2$.
  - `04_approx_ops.png`: Số phép toán nhóm gần đúng + đường lý thuyết.
  - `05_solution_quality_gap.png`: Tỉ lệ sai lệch chất lượng lời giải (%) so với tối ưu $OPT$ trên $n \in [5..20]$ và so sánh độ dài tour ở $n$ lớn.
  - `06_worst_case_comparison.png`: So sánh Average-case vs Worst-case (Nhánh cận & Nearest Neighbor).

### 4.3. Biện luận kết quả *(TV3)*
- **Khớp và sai lệch lý thuyết**: Giải thích ảnh hưởng của hằng số ẩn, tốc độ truy cập bộ nhớ đệm (CPU cache) của bảng DP $2^n$ trong Held–Karp, chi phí cấp phát bộ nhớ, hiệu quả cắt tỉa của Nhánh cận trên dữ liệu ngẫu nhiên so với Worst-case.
- **Khuyến nghị sử dụng theo tình huống**:
  - $n \le 11$: Vét cạn hoặc Nhánh cận.
  - $12 \le n \le 20$: Held–Karp (ổn định tuyệt đối) hoặc Nhánh cận (nếu dữ liệu phân bố rộng).
  - $n > 20$ cần tốc độ cực nhanh: Nearest Neighbor hoặc MST 2-Approx (nếu cần đảm bảo cận trên lý thuyết $\le 2 \times \text{OPT}$ trên dữ liệu Metric).
  - $n > 20$ cần chất lượng cao: Nearest Neighbor + 2-opt (thường chỉ lệch tối ưu vài phần trăm).

---

## Chương 5. Kết Luận, Tài Liệu Tham Khảo & Liêm Chính Học Thuật *(TV3 + Cả nhóm)*
- Tổng kết những gì đạt được và hướng mở rộng (3-opt, Lin–Kernighan, Simulated Annealing / Ant Colony).
- Danh mục tài liệu tham khảo (Cormen CLRS, tài liệu môn Giải thuật 2...).
- **Mục kê khai sử dụng công cụ AI**: Ghi rõ công cụ đã dùng, phạm vi hỗ trợ (gợi ý khung cấu trúc, kiểm tra code/trình bày) và khẳng định cả 3 thành viên đã tự kiểm tra, tự đo số liệu thực nghiệm và nắm vững toàn bộ mã nguồn/phân tích.
  - **TV2** dùng OpenAI Codex để hỗ trợ hiện thực Held–Karp, 2-opt, script sinh dữ liệu, runner benchmark, kiểm tra code và soạn nháp các mục 2.2, 2.5, 4.1. Nhóm sẽ xác nhận số liệu sau khi tự chạy benchmark trên máy đo đã chọn.
- Danh mục tệp đính kèm nộp bài (`src/`, `scripts/generate_data.py`, `results/raw_results.csv`, `charts/`).
