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
- Ý tưởng hàm cận dưới (Tổng hai cạnh nhỏ nhất tại mỗi đỉnh chia 2, hoặc ma trận rút gọn), Mã giả, Cây tìm kiếm chạy tay ($n=4$) có chỉ rõ nhánh bị cắt tỉa, Chứng minh không bỏ sót nghiệm tối ưu ($\text{LB} \le \text{Cost}$), Độ phức tạp: Best/Average phụ thuộc cắt tỉa, Worst-case $O(n!)$.

### 2.4. Giải thuật gần đúng 1: Tham lam Láng giềng gần nhất (Nearest Neighbor) *(TV1)*
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Lập luận luôn tạo chu trình Hamilton hợp lệ + phản ví dụ không tối ưu, Thời gian $\Theta(n^2)$, Bộ nhớ $\Theta(n)$.

### 2.5. Giải thuật gần đúng 2: Cải thiện cục bộ 2-opt *(TV2)*
- Ý tưởng loại bỏ 2 cạnh cắt nhau $(a, b), (c, d)$ thay bằng $(a, c), (b, d)$ và đảo đoạn ở giữa, Mã giả, Chạy tay, Chứng minh hội tụ (mỗi bước giảm nghiêm ngặt tổng độ dài hữu hạn trạng thái), Độ phức tạp $O(n^2)$ mỗi vòng cải thiện.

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
- Danh mục tệp đính kèm nộp bài (`src/`, `scripts/generate_data.py`, `results/raw_results.csv`, `charts/`).
