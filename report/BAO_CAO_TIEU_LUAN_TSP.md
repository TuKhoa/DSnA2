# BÁO CÁO TIỂU LUẬN: ĐỀ 2 — BÀI TOÁN NGƯỜI BÁN HÀNG (TRAVELING SALESPERSON PROBLEM - TSP)

---

## Trang Bìa & Thông Tin Chung

- **Trường / Khoa**: Trường Đại học Mở Thành phố Hồ Chí Minh — Khoa Đào tạo đặc biệt
- **Học phần & Mã lớp**: COSC23040 — Phân tích và thiết kế thuật toán
- **Giảng viên hướng dẫn**: Dương Thái Bảo
- **Đề tài**: Đề 2 — Bài toán Người bán hàng (Traveling Salesperson Problem - TSP) ★★★

### Danh sách thành viên & Phân công đóng góp

| STT | Thành viên | Họ và tên — MSSV | Nhiệm vụ chính | Đóng góp |
| :---: | :---: | :--- | :--- | :---: |
| 1 | TV1 | Nguyễn Đình Đăng Khoa — 2351010101 | Chương 1, thuật toán Vét cạn & Nearest Neighbor, giao diện lõi và bộ kiểm thử tự động, Mục 2.1, 2.4, Chương 3 | 33% |
| 2 | TV2 | Nguyễn Trung Kiên — 2351010106 | Thuật toán Held–Karp & 2-opt (Best Improvement), bộ sinh dữ liệu test và chương trình đo thực nghiệm, Mục 2.2, 2.5, bảng số liệu | 33% |
| 3 | TV3 | Từ Ngọc Anh Khoa — 2351010103 | Thuật toán Nhánh cận & MST 2-Approximation, công cụ vẽ 15 biểu đồ, xuất báo cáo, Mục 2.3, 2.6, Chương 4–5 | 34% |

### Cấu hình máy & Môi trường đo thực nghiệm

| Thành phần | Thông số thực tế |
| --- | --- |
| **CPU** | `12th Gen Intel(R) Core(TM) i5-12450HX (12 luồng logic)` |
| **RAM** | `12 GB (11,71 GiB khả dụng)` |
| **Hệ điều hành** | `Windows 11 (Build 10.0.26300, 64-bit)` |
| **Ngôn ngữ & Trình biên dịch** | `C++17 — MSVC 19.44.35228 (x64), cấu hình Release x64 (/O2)` |
| **Phân tích & Vẽ đồ thị** | `Python 3.14.3 (pandas 3.0.1, numpy 2.4.3, matplotlib 3.10.8)` |

---

## Chương 1. Cơ Sở Lý Thuyết & Phát Biểu Bài Toán

### 1.1. Phát biểu bài toán hình thức

- **Ngữ cảnh**: Một xe giao hàng xuất phát từ kho, đi qua mỗi địa chỉ đúng một lần rồi quay về kho với tổng quãng đường ngắn nhất.
- **Đầu vào**: Số thành phố $n \ge 3$ ($V=\{0,\ldots,n-1\}$) và ma trận khoảng cách $D$ kích thước $n \times n$, trong đó $d_{ij}$ hữu hạn, không âm và $d_{ii}=0$.
- **Các biến thể**:
  - *TSP đối xứng*: $d_{ij}=d_{ji}$ với mọi $i,j$.
  - *TSP Metric*: đối xứng và thỏa bất đẳng thức tam giác $d_{ik}\le d_{ij}+d_{jk}$. Bảo đảm hệ số $2$ của phương pháp dựa trên MST **chỉ** áp dụng trên lớp Metric đối xứng.
- **Đầu ra**: Hoán vị $\pi=(v_0,\ldots,v_{n-1})$ với $v_0=0$ sao cho tổng độ dài nhỏ nhất:

$$L(\pi)=\sum_{i=0}^{n-2} d_{v_i,v_{i+1}}+d_{v_{n-1},0},\qquad OPT=\min_{\pi}L(\pi).$$

- **Kích thước đầu vào**: Đo bằng số thành phố $n$; ma trận gồm $n^2$ phần tử (`double`, $\Theta(n^2)$ ô nhớ hoặc $n^2b$ bit với trọng số $b$ bit). Một phép tra ma trận, so sánh hoặc cộng hai trọng số được tính là một bước cơ bản.

### 1.2. Chứng minh NP-khó & Ý nghĩa đối với kích thước test

- **Phiên bản quyết định thuộc NP**: Cho trước một hoán vị và ngưỡng $K$, kiểm tra tính hợp lệ và cộng $n$ cạnh mất $O(n)$ nên bài toán quyết định nằm trong **NP**.
- **Quy dẫn đa thức từ Chu trình Hamilton (NP-đầy đủ, Karp 1972)**: Cho đồ thị vô hướng $G=(V,E)$ có $n\ge 3$ đỉnh, dựng ma trận đầy đủ $D$ trong $O(n^2)$ với $d_{ii}=0$, $d_{ij}=1$ nếu $\{i,j\}\in E$ và $d_{ij}=2$ nếu thiếu cạnh; đặt ngưỡng $K=n$. Ma trận mới đối xứng và thỏa bất đẳng thức tam giác ($2 \le 1+1$).
  - *Chiều thuận*: Nếu $G$ có chu trình Hamilton thì $n$ cạnh đều nặng $1 \Rightarrow L(\pi)=n \le K$.
  - *Chiều đảo*: Mọi chu trình có $n$ cạnh nặng $\ge 1$; muốn tổng $\le n$ thì mọi cạnh phải nặng $1$ (thuộc $E$), tạo thành chu trình Hamilton trong $G$.
- **Kết luận**: Phiên bản quyết định là NP-đầy đủ nên **TSP tối ưu là NP-khó** ngay cả trên lớp Metric.
- **Hệ quả thực nghiệm**: Chưa có thuật toán đa thức cho nghiệm tối ưu (giả sử $\text{P}\ne\text{NP}$). Khi tăng $n$ từ $11$ lên $12$, số hoán vị của Vét cạn tăng $11$ lần từ $3\,628\,800$ lên $39\,916\,800$. Vì vậy nhóm **chính xác** chỉ khảo sát ở $n \in [5..20]$, còn $n$ lớn ($n \le 500$) phải dùng nhóm **gần đúng**. Sai lệch $100(L-OPT)/OPT$ chỉ tính khi có $OPT>0$ đã hoàn tất đúng hạn.

---

## Chương 2. Thiết Kế & Phân Tích 6 Giải Thuật

| STT | Giải thuật | Nhóm | Ý tưởng cốt lõi | Thời gian ($O, \Theta, \Omega$) | Bộ nhớ phụ | Đặc tính nổi bật |
| :---: | --- | --- | --- | --- | --- | --- |
| 1 | **Vét cạn** | Chính xác | Quay lui duyệt toàn bộ $(n-1)!$ hoán vị từ $0$ | $\Theta(n!)$ ($O(n!)$, $\Omega(n!)$) | $\Theta(n)$ | Đơn giản, luôn đúng nhưng bùng nổ ở $n \ge 12$ |
| 2 | **Held–Karp** | Chính xác | Quy hoạch động bitmask `dp[S][u]` tăng dần cỡ $S$ | $\Theta(n^2 2^n)$ ($O, \Omega$ cùng bậc) | $\Theta(n 2^n)$ | Thời gian ổn định tới $n=20$, tốn RAM hàm mũ |
| 3 | **Nhánh cận** | Chính xác | Quay lui + cận trên tham lam + cận dưới $2$ cạnh nhỏ nhất | Xấu nhất $O(n!)$, tốt nhất $\Omega(n^2)$ | $\Theta(n)$ đệ quy / $O(n^2)$ | Cắt tỉa rất nhanh trên Euclid nhỏ, biến thiên lớn |
| 4 | **Nearest Neighbor** | Gần đúng | Tham lam chọn đỉnh chưa thăm gần nhất tại mỗi bước | $\Theta(n^2)$ ($O, \Omega$ cùng bậc) | $\Theta(n)$ | Ít phép toán nhất, dễ rơi vào bẫy tham lam $1$-D |
| 5 | **2-opt** | Gần đúng | Khởi tạo NN + lặp đảo đoạn giảm $\Delta$ tốt nhất | $\Theta((k+1)n^2)$, $\Omega(n^2)$ | $\Theta(n)$ | Tour thực tế ngắn nhất nhóm gần đúng |
| 6 | **MST 2-Approx** | Gần đúng | Prim tìm MST từ $0$ + DFS Preorder + shortcutting | $\Theta(n^2)$ ($O, \Omega$ cùng bậc) | $\Theta(n)$ | Bảo chứng $\le 2\cdot OPT$ trên Metric TSP |

*Bảng 2.1: Tổng hợp so sánh lý thuyết và độ phức tạp của 6 giải thuật giải bài toán TSP.*

---

### 2.1. Vét cạn (Brute Force)

- **Ý tưởng**: Xuất phát từ đỉnh $0$, đệ quy thử mọi đỉnh chưa thăm, cộng dồn chi phí rồi quay lui; tại lá ($n$ đỉnh) cộng cạnh về $0$ để cập nhật kỷ lục nhỏ nhất.
- **Mã giả**:
```text
VET_CAN(D, giới_hạn)
    đường ← [0], đã_thăm ← {0}, tốt_nhất ← +∞, nghiệm ← rỗng
    DUYỆT(0)
    nếu hết giờ thì trả về quá hạn và bỏ nghiệm tạm; trả về (nghiệm, tốt_nhất)

DUYỆT(chi_phí)
    nếu hết giờ thì báo quá hạn và dừng
    nếu đường có n đỉnh: cập nhật tốt_nhất ← min(tốt_nhất, chi_phí + D[cuối, 0]); trả về
    với mỗi v ∈ {1..n-1} chưa thăm: đánh dấu v, gọi DUYỆT(chi_phí + D[cuối, v]), hoàn tác v
```
- **Chạy tay ($n = 4$)** với ma trận $d_{01}=2, d_{02}=3, d_{03}=4, d_{12}=2, d_{13}=3, d_{23}=5$ (đối xứng):

| Thứ tự xét | 0→1→2→3→0 | 0→1→3→2→0 | 0→2→1→3→0 | 0→2→3→1→0 | 0→3→1→2→0 | 0→3→2→1→0 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tổng chi phí** | $2+2+5+4=13$ | $2+3+5+3=13$ | $3+2+3+4=12$ | $3+5+3+2=13$ | $4+3+2+3=12$ | $4+5+2+2=13$ |
| **Kỷ lục** | $13$ | $13$ | **$12$** (`[0,2,1,3]`) | $12$ | $12$ | $12$ |

*Bảng 2.2: Minh họa các bước chạy tay thuật toán Vét cạn trên đồ thị đối xứng 4 đỉnh.*

- **Tính đúng đắn**: Bất biến đệ quy đảm bảo danh sách đỉnh khớp tập đã đánh dấu và không lặp; $m!=(n-1)!$ lá quét qua duy nhất một lần mọi hoán vị nên kỷ lục cuối luôn bằng $OPT$ (khi không quá hạn).
- **Độ phức tạp**: Đặt $m=n-1$, số nút trong là $I=\sum_{k=0}^{m-1}\frac{m!}{(m-k)!}=\Theta(m!)$; mỗi nút trong quét $m$ ứng viên nên thời gian là **$\Theta(n!)$** ($\Omega(n!)$ và $O(n!)$). Bộ nhớ phụ là **$\Theta(n)$**.

---

### 2.2. Quy hoạch động Held–Karp

- **Ý tưởng**: Gọi $U=\{1,\dots,n-1\}$ và $dp[S][u]$ là chi phí nhỏ nhất đi từ $0$ qua đúng tập $S \subseteq U$, dừng tại $u \in S$ (dùng bit $u-1$ biểu diễn đỉnh $u$, lưu `parent[S][u]` để truy vết).
- **Mã giả**:
```text
HELD_KARP(D, n):
    dp[*][*] ← +∞; parent[*][*] ← -1
    với mỗi u ∈ {1..n-1}: dp[{u}][u] ← D[0][u]; parent[{u}][u] ← 0
    với mỗi S tăng dần từ 1 đến 2^(n-1)-1:
        với mỗi u ∈ S và v ∉ S:
            cập nhật dp[S ∪ {v}][v] ← min(..., dp[S][u] + D[u][v]) và parent
    chọn u* tối thiểu hóa dp[U][u] + D[u][0]; lần ngược parent khôi phục tour
```
- **Chạy tay ($n = 4$)** với $d_{01}=10, d_{02}=15, d_{03}=20, d_{12}=35, d_{13}=25, d_{23}=30$:

| Bước | Trạng thái xét | Giá trị $dp$ tối ưu ghi nhận |
| :---: | --- | --- |
| Cơ sở | Tập $1$ đỉnh | $dp[\{1\}][1]=10$, $dp[\{2\}][2]=15$, $dp[\{3\}][3]=20$ |
| Mở rộng | Tập $2$ đỉnh | $dp[\{1,2\}][2]=45$, $dp[\{1,3\}][3]=35$, $dp[\{1,3\}][1]=45$, $dp[\{2,3\}][3]=45$, $dp[\{1,2\}][1]=50$, $dp[\{2,3\}][2]=50$ |
| Đầy đủ | $U=\{1,2,3\}$ | $dp[U][1]=70$ (qua $3$), $dp[U][2]=65$ (qua $3$), $dp[U][3]=75$ (qua $2$) |
| Khép vòng | Cộng $D[u][0]$ | Kết thúc tại $1$: $70+10=80$, tại $2$: $65+15=80$, tại $3$: $95 \Rightarrow$ tour `0→2→3→1→0`, $OPT=80$ |

*Bảng 2.3: Quá trình cập nhật bảng quy hoạch động Held–Karp trên đồ thị đối xứng 4 đỉnh.*

- **Tính đúng đắn**: Tiền tố của hành trình con tối ưu cũng phải tối ưu; do `S \ {u}` có chỉ số bitmask nhỏ hơn `S`, quy nạp theo $|S|$ đảm bảo mọi tiền tố đều tối ưu trước khi tính $S$.
- **Độ phức tạp**: Với $m=n-1$, số chuyển trạng thái là $\sum_{k=1}^{m-1}\binom{m}{k}k(m-k)=m(m-1)2^{m-2}$, nên thời gian là **$\Theta(n^2 2^n)$** (cả $O$ và $\Omega$). Hai bảng `dp` (`8 B`) và `parent` (`4 B`) có $(n-1)2^{n-1}$ ô $\Rightarrow$ bộ nhớ **$\Theta(n 2^n)$** ($25{,}5\text{ MiB}$ ở $n=18$ và **$114\text{ MiB}$** ở $n=20$).

---

### 2.3. Nhánh cận (Branch & Bound)

- **Ý tưởng**: Kết hợp quay lui với **cận trên tham lam ban đầu** (`best_cost`), sắp xếp đỉnh kề tăng dần theo trọng số và **cận dưới `LB`** dựa trên tổng $2$ cạnh nhỏ nhất ($\text{min1}[u], \text{min2}[u]$) tại mỗi đỉnh:

$$\text{LB} = \text{next\_cost} + \frac{1}{2}\left(\text{min1}[0] + \text{min1}[\text{nxt}] + \sum_{w \text{ chưa thăm} \setminus \{\text{nxt}\}} (\text{min1}[w] + \text{min2}[w])\right).$$

  Nếu $\text{LB} \ge \text{best\_cost} + 10^{-9}$, cắt bỏ toàn bộ nhánh con.
- **Mã giả**:
```text
DFS-BNB(curr, depth, curr_cost, rem_sum):
    nếu depth == n: cập nhật best_cost ← min(best_cost, curr_cost + D[curr][0]); trả về
    với nxt trong sorted_neighbors[curr] chưa thăm:
        next_cost ← curr_cost + D[curr][nxt]
        next_rem  ← rem_sum - (min1[nxt] + min2[nxt])
        LB ← next_cost + 0.5 * (min1[0] + min1[nxt] + next_rem)
        nếu LB >= best_cost: bỏ qua (cắt tỉa)
        đánh dấu nxt; gọi DFS-BNB(nxt, depth + 1, next_cost, next_rem); hoàn tác nxt
```
- **Chạy tay ($n = 4$)** với ma trận Metric $D$ sau (khởi tạo tham lam `0→1→3→2→0` được `best_cost = 58`):

$$D = \begin{pmatrix} 0 & 10 & 19 & 12 \\ 10 & 0 & 14 & 11 \\ 19 & 14 & 0 & 18 \\ 12 & 11 & 18 & 0 \end{pmatrix}$$

| Nhánh đang xét | Chi phí tích lũy | Cận dưới $\text{LB}$ | Quyết định & Kết quả |
| --- | :---: | :---: | --- |
| Tiền xử lý $\text{min1}+\text{min2}$ | — | `rem_sum = 76` | Đỉnh $0:(10,12)$, $1:(10,11)$, $2:(14,18)$, $3:(11,12)$ |
| `0 → 1` (`rem=55`) | $10$ | $10+0{,}5(10+10+55)=47{,}5 < 58$ | Mở nhánh; lá `0→1→2→3→0` đạt **$OPT = 54$** |
| `0 → 3` (`rem=53`) | $12$ | $12+0{,}5(10+11+53)=49 < 54$ | Mở nhánh; lá `0→3→2→1→0` đạt $54$ (không đổi) |
| `0 → 2 → 1` / `0 → 2 → 3` | $33$ / $37$ | $54{,}5 \ge 54$ / $58 \ge 54$ | **Cắt tỉa ngay** cả 2 nhánh con |

*Bảng 2.4: Cây tìm kiếm và quá trình tính cận dưới cắt tỉa của thuật toán Nhánh cận trên đồ thị Metric 4 đỉnh.*

- **Tính đúng đắn**: Mọi chu trình hợp lệ $C^*$ hoàn thành nhánh đang xét cần đúng $1$ cạnh ra khỏi `curr` ($\ge \text{min1}[\text{curr}]$), $1$ cạnh về `0` ($\ge \text{min1}[0]$) và $2$ cạnh tại mỗi đỉnh chưa thăm ($\ge \text{min1}[w]+\text{min2}[w]$), nên $\text{LB} \le W(C^*)$. Cắt tỉa khi $\text{LB}\ge\text{best\_cost}$ không bao giờ loại bỏ nghiệm tối ưu.
- **Độ phức tạp**: Xấu nhất **$O(n!)$** khi cận dưới lỏng (các cụm đỉnh tách rời); trung bình cắt giảm mạnh số nút ở $n\le 14$; tốt nhất **$\Omega(n^2)$**. Bộ nhớ: **$\Theta(n)$** cho đệ quy và **$O(n^2)$** cho `sorted_neighbors`.

---

### 2.4. Tham lam Láng giềng gần nhất (Nearest Neighbor)

- **Ý tưởng**: Từ đỉnh hiện tại $u$, chọn đỉnh chưa thăm $v$ có $d_{uv}$ nhỏ nhất (hòa thì lấy chỉ số nhỏ nhất) cho tới khi đủ $n$ đỉnh rồi nối về $0$.
- **Mã giả**:
```text
LANG_GIENG_GAN_NHAT(D):
    đường ← [0], còn_lại ← [1..n-1], tổng ← 0
    trong khi còn_lại khác rỗng: chọn v đầu tiên có D[cuối][v] nhỏ nhất, cộng vào tổng, xóa v
    trả về (đường, tổng + D[cuối][0])
```
- **Chạy tay ($n = 4$)** trên ma trận Mục 2.1:

| Đỉnh hiện tại | Ứng viên còn lại | Cạnh chọn | Tổng tích lũy |
| :---: | --- | :---: | ---: |
| `0` | $1(2), 2(3), 3(4)$ | `0 → 1` | $2$ |
| `1` | $2(2), 3(3)$ | `1 → 2` | $4$ |
| `2` | $3(5)$ | `2 → 3` | $9$ |
| `3` | Quay về `0` (`4`) | `3 → 0` | **$13$** ($> OPT=12$, lệch $+8{,}33\%$) |

*Bảng 2.5: Các bước chọn đỉnh tham lam của thuật toán Nearest Neighbor trên đồ thị 4 đỉnh.*

- **Tính đúng đắn**: Đồ thị đầy đủ hữu hạn luôn chọn được đủ $n-1$ đỉnh phân biệt, tạo chu trình hợp lệ; chạy tay $13 > 12$ là phản ví dụ chứng minh không đảm bảo tối ưu.
- **Độ phức tạp**: Tổng số phép so sánh trọng số là $C(n)=\sum_{k=1}^{n-1}(k-1)=\frac{(n-1)(n-2)}{2}$, nên thời gian là **$\Theta(n^2)$** ($O(n^2), \Omega(n^2)$); bộ nhớ phụ **$\Theta(n)$**.

---

### 2.5. Cải thiện cục bộ 2-opt (Best Improvement)

- **Ý tưởng**: Khởi tạo tour bằng Nearest Neighbor; mỗi vòng duyệt toàn bộ $\binom{n-1}{2}$ cặp $(i, j)$ ($1 \le i < j < n$) để tìm đảo đoạn `[i..j]` giảm chi phí nhiều nhất:

$$\Delta = d_{ac} + d_{bd} - d_{ab} - d_{cd} < -10^{-9}.$$

- **Mã giả**:
```text
TWO_OPT_BEST(G):
    tour ← NearestNeighbor(G)
    lặp: tìm cặp (i, j) cho delta nhỏ nhất; nếu delta >= -1e-9 thì dừng; đảo ngược tour[i..j]
```
- **Chạy tay & Phản ví dụ ($n = 5$)** theo khoảng cách Manhattan trên $(3,1), (2,2), (5,2), (0,5), (1,1)$:

| Bước | Hành trình hiện tại | Độ dài | Ghi chú |
| :---: | --- | :---: | --- |
| Khởi tạo NN | `0 → 1 → 4 → 2 → 3 → 0` | $24$ | Bắt đầu từ tham lam |
| Đảo `[3..4]` | `0 → 1 → 4 → 3 → 2 → 0` | **$20$** | Chọn $\Delta = -4$ tốt nhất (hơn cặp đầu chỉ giảm $2$) |
| Kiểm tra tiếp | Không còn $\Delta < -10^{-9}$ | $20$ | Dừng tại tối ưu cục bộ ($> OPT = 18$ của `0→2→1→3→4→0`) |

*Bảng 2.6: Quá trình cải thiện cục bộ 2-opt (Best Improvement) trên dữ liệu khoảng cách Manhattan 5 đỉnh.*

- **Tính hợp lệ & Hội tụ**: Đảo đoạn giữ nguyên $0$ ở đầu và tính hoán vị; mỗi bước giảm ngặt tối thiểu $10^{-9}$ trên tập hữu hạn $(n-1)!$ chu trình nên thuật toán luôn dừng.
- **Độ phức tạp**: Với $k$ vòng cải thiện ($k \ge 0$), thời gian là **$\Theta((k+1)n^2)$** ($\Omega(n^2)$ khi $k=0$, cận thô $O(n^2(n-1)!)$); bộ nhớ phụ **$\Theta(n)$**.

---

### 2.6. Xấp xỉ 2 dựa trên Cây bao trùm nhỏ nhất (MST 2-Approximation)

- **Ý tưởng**: Trên Metric TSP, dùng **Prim** tìm cây MST gốc $0$, duyệt cây theo **DFS Preorder** và **đi tắt (shortcutting)** qua các đỉnh đã thăm để khép chu trình về $0$.
- **Mã giả**:
```text
MST-2-APPROX(D, n):
    Prim O(n^2) trên ma trận D tìm mảng parent từ gốc 0 -> dựng danh sách kề T
    DFS-PREORDER(0, T) ghi thứ tự thăm lần đầu vào tour
    trả về (tour, ∑ D[tour[i]][tour[(i+1) mod n]])
```
- **Chạy tay ($n = 4$)** trên ma trận Metric Mục 2.3:

| Bước | Thao tác thực hiện | Kết quả trung gian / cuối |
| :---: | --- | --- |
| 1. Prim từ `0` | Nạp `0`, chọn cạnh nhỏ nhất nối `1(10)`, `3(11)`, `2(14)` | MST gồm `(0,1), (1,3), (1,2)`, tổng trọng số $35$ |
| 2. DFS Preorder | `adj[0]=[1]`, `adj[1]=[2,3]` $\Rightarrow$ thăm `0, 1, 2, 3` | Đi tắt `2 → 3` rồi quay về `3 → 0` |
| 3. Tính độ dài | $d(0,1)+d(1,2)+d(2,3)+d(3,0) = 10+14+18+12$ | **$54 \le 2 \times \text{OPT} = 108$** |

*Bảng 2.7: Minh họa từng bước thuật toán MST 2-Approximation trên đồ thị Metric 4 đỉnh.*

- **Chứng minh tỉ lệ $\le 2$ & Phản ví dụ Non-Metric**:
  1. Xóa $1$ cạnh khỏi $C^*$ tạo cây khung nên $\text{Cost}(\text{MST}) \le \text{OPT}$.
  2. Đi hai chiều qua mọi cạnh MST cho hành trình Euler dài $W(E)=2\cdot \text{Cost}(\text{MST})$.
  3. Nhờ **bất đẳng thức tam giác** $d(u,w)\le d(u,v_1)+\dots+d(v_k,w)$, bước đi tắt không tăng độ dài:

$$\text{Cost}(H) \le W(E) = 2 \cdot \text{Cost}(\text{MST}) \le 2 \cdot \text{OPT}.$$

  - *Phản ví dụ Non-Metric ($n=4$)*: Khi $d(0,1)=d(0,2)=1, d(2,3)=2, d(0,3)=d(1,3)=100$ nhưng $d(1,2)=1000$, MST chọn qua $0,1,2,3$ và dính cạnh nhảy $1000$, cho tour $1103 > 10\times OPT(104)$.
- **Độ phức tạp**: Prim dạng mảng trên đồ thị đầy đủ tốn $\Theta(n^2)$, DFS preorder tốn $\Theta(n)$ $\Rightarrow$ thời gian **$\Theta(n^2)$** (cả $O, \Omega$); bộ nhớ phụ **$\Theta(n)$**.

---

## Chương 3. Hiện Thực C++17 & Kiểm Thử Tính Đúng

### 3.1. Kiến trúc mã nguồn & Quy ước đếm phép toán

| Thành phần mô-đun | Vai trò chính trong chương trình C++17 |
| --- | --- |
| Cấu trúc dữ liệu lõi | Định nghĩa `Graph`, `TSPResult`, bộ đếm `OpCounter` (`comparisons`, `assignments`, `recursive_calls`, `extra_steps`), hàm kiểm tra ma trận và xác minh chu trình `verify_tour` (sai số $10^{-6}$). |
| Giao diện đọc dữ liệu & giải thuật | Đọc tập đầu vào chuẩn hóa đường dẫn Unicode tiếng Việt và khai báo giao diện thống nhất cho 6 hàm giải thuật. |
| 6 mô-đun thuật toán độc lập | Cài đặt tách biệt cho từng thành viên, đặt lại `OpCounter` trước khi chạy; Vét cạn & Nhánh cận tự kiểm tra giới hạn $30\text{ s}$ qua đồng hồ `steady_clock`. |

*Bảng 3.1: Phân tách kiến trúc các thành phần cốt lõi trong chương trình C++17.*

| Giải thuật | `comparisons` | `assignments` | `recursive_calls` | `extra_steps` |
| --- | --- | --- | --- | --- |
| **Vét cạn** *(TV1)* | Đủ đỉnh, cờ thăm, so với kỷ lục | Cộng chi phí, thêm/bỏ đỉnh, lưu kỷ lục | Mỗi lần vào `DUYỆT` | `0` |
| **Nearest Neighbor** *(TV1)* | So sánh trọng số trong `min_element` | Khởi tạo, cập nhật tổng, dịch `erase` | `0` | `0` |
| **Held–Karp** *(TV2)* | Kiểm tra bitmask, so cập nhật `dp` | Ghi `dp`, `parent`, truy vết `tour` | `0` | `0` |
| **2-opt** *(TV2)* | Đếm khởi tạo NN + so `delta` chọn cặp | Đếm NN + `best_delta` + $2$ gán mỗi `swap` | `0` | Số đoạn đảo |
| **Nhánh cận** *(TV3)* | Tham lam + tìm `min1/2` + `LB >= best_cost` | Tham lam + `min1/2` + `LB` + `visited/tour` | Mỗi lần gọi `dfs_bnb` | Số nút mở rộng |
| **MST 2-Approx** *(TV3)* | Quét `min_key`, cập nhật `key[v]`, DFS `visited` | Cập nhật `key/parent/in_mst`, `mst_adj`, tổng tour | Mỗi lần `dfs_preorder` | `0` |

*Bảng 3.2: Quy ước đếm phép toán cơ bản của 6 giải thuật trong cấu trúc OpCounter.*

### 3.2. Bộ kiểm thử tích hợp & Kết quả xác minh tự động

| Tầng kiểm thử | Nội dung xác minh | Kết quả đạt |
| --- | --- | --- |
| Kiểm thử ví dụ & đầu vào | Kiểm chứng đồ thị $n=4$ (`BruteForce=12` khớp đúng `16` lời gọi/`52` so sánh/`98` gán; `NN=13`), xử lý quá hạn $0\text{ s}$ và loại bỏ dữ liệu sai định dạng | Đạt |
| Kiểm thử giá trị biên | Loại bỏ chu trình lặp/thiếu đỉnh, ma trận khuyết/rỗng/`NaN`, xử lý đồng hạng trọng số $0$ và ma trận bất đối xứng | Đạt |
| Kiểm tra chéo 6 giải thuật | **30 đồ thị Euclid + 6 phi metric** ($n=4..9$), đối chứng `std::next_permutation`: `BF = HK = BnB = OPT` (36/36), `TwoOpt <= NN`, `MST2Approx <= 2*OPT` trên Metric | **275 passed, 0 failed** |

*Bảng 3.3: Tổng hợp các tầng kiểm thử tự động và kết quả xác minh tích hợp 6 giải thuật (Release x64 /O2).*

---

## Chương 4. Thực Nghiệm, Bảng Thống Kê, Đồ Thị & Biện Luận

### 4.1. Thiết kế bộ dữ liệu thực nghiệm (185 bộ đầu vào)

Bộ sinh dữ liệu tự động của nhóm tạo **185 bộ đồ thị** (`5` bộ độc lập/mức kích thước với `seed = 1000*n + run_id`). Thời gian chạy được đo bằng `steady_clock`; ở $n \le 30$, nhóm giải thuật gần đúng chạy lặp $200$ lần liên tiếp lấy trung bình để khử nhiễu phân giải đồng hồ hệ điều hành.

| Bộ dữ liệu | Các mức kích thước $n$ | Số bộ | Mục đích & Giới hạn đo |
| --- | --- | :---: | --- |
| `random_euclid` | 5, 7, 9, 10, 11, 12, 14, 16, 18, 20, 30, 50, 100, 150, 200, 300, 400, 500 | 90 | Mặt phẳng 2D $[0,1000]^2$: `BruteForce` $n\le 11$, `HeldKarp`/`BnB` $n\le 20$, Heuristic $n\le 500$ |
| `wc_bnb` | 5, 7, 9, 10, 11, 12, 13, 14 | 40 | Cụm $3$ đỉnh rời rạc làm lỏng cận dưới $2$-cạnh-nhỏ-nhất của Nhánh cận |
| `wc_nn` | 6, 8, 10, 12, 14, 16, 18, 20 | 40 | Bẫy tham lam $1$-D đẩy Nearest Neighbor vào bước nhảy lớn cuối tour |
| `non_metric` | 6, 8, 10 | 15 | Vi phạm bất đẳng thức tam giác (cạnh nhảy $1000$) kiểm tra ngoại lệ MST 2-Approx |

*Bảng 4.1: Cấu hình thiết kế 4 bộ dữ liệu thực nghiệm gồm tổng cộng 185 bộ đồ thị kiểm thử.*

![Hình 4.1: So sánh tổng hợp cả 6 giải thuật trên toàn miền n=5..500 (thang log-log)](../charts/07_all_algorithms_compare_log.png)
*Hình 4.1: Toàn cảnh thời gian thực thi và số phép toán của cả 6 giải thuật từ $n=5$ đến $n=500$, phân tách rõ miền bùng nổ hàm mũ ($n \le 20$) và miền đa thức ($n \le 500$).*

---

### 4.2. Kết quả & Phân tích Nhóm Chính xác ($n = 5..20$)

| $n$ | $OPT$ TB | `BruteForce` (ms / ops) | `HeldKarp` (ms / ops) | `BranchAndBound` (ms / ops) |
| ---: | ---: | ---: | ---: | ---: |
| **5** | $1\,901{,}05$ | $0{,}0037 \pm 0{,}0022$ / $691{,}6$ | $0{,}0077 \pm 0{,}0089$ / $457{,}0$ | $0{,}0053 \pm 0{,}0033$ / $602{,}4$ |
| **7** | $2\,598{,}12$ | $0{,}0405 \pm 0{,}0086$ / $22\,634{,}8$ | $0{,}0201 \pm 0{,}0102$ / $3\,425{,}4$ | $0{,}0142 \pm 0{,}0053$ / $3\,882{,}4$ |
| **9** | $2\,750{,}77$ | $2{,}23 \pm 0{,}53$ / $1\,402\,232{,}0$ | $0{,}099 \pm 0{,}042$ / $21\,853{,}0$ | $0{,}107 \pm 0{,}070$ / $40\,780{,}2$ |
| **10** | $3\,060{,}76$ | $23{,}43 \pm 3{,}46$ / $13\,242\,639{,}0$ | $0{,}190 \pm 0{,}014$ / $52\,693{,}8$ | $0{,}289 \pm 0{,}229$ / $80\,898{,}0$ |
| **11** | $2\,903{,}50$ | $227{,}59 \pm 39{,}47$ / $138\,659\,678{,}8$ | $0{,}430 \pm 0{,}091$ / $127\,021{,}8$ | $0{,}428 \pm 0{,}442$ / $221\,324{,}6$ |
| **12** | $2\,955{,}49$ | — | $0{,}956 \pm 0{,}081$ / $297\,871{,}8$ | $1{,}538 \pm 1{,}385$ / $557\,041{,}4$ |
| **14** | $3\,274{,}09$ | — | $4{,}09 \pm 0{,}79$ / $1\,582\,515{,}8$ | **$3{,}70 \pm 3{,}35$** / $1\,706\,927{,}6$ |
| **16** | $3\,449{,}47$ | — | **$23{,}59 \pm 3{,}87$** / $8\,125\,485{,}0$ | $50{,}69 \pm 72{,}22$ / $24\,279\,941{,}6$ |
| **18** | $3\,541{,}66$ | — | **$130{,}22 \pm 12{,}13$** / $40\,681\,708{,}6$ | $1\,043{,}47 \pm 1\,760{,}04$ / $566\,154\,294{,}4$ |
| **20** | $4\,061{,}81$ | — | **$505{,}52 \pm 42{,}35$** / $195\,890\,999{,}4$ | $5\,393{,}64 \pm 11\,351{,}83$ / $3\,463\,316\,217{,}2$ |

*Bảng 4.2: So sánh thời gian thực thi và số phép toán của 3 giải thuật Chính xác trên 10 mức dữ liệu ngẫu nhiên Euclid.*

![Hình 4.2: Thời gian thực thi nhóm chính xác theo thang log + đường lý thuyết](../charts/01_exact_time_log.png)
*Hình 4.2: Thời gian thực thi nhóm chính xác (bộ ngẫu nhiên Euclid, $n=5..20$, thang log) kèm đường lý thuyết $c \cdot (n-1)!$ và $c \cdot n^2 \cdot 2^n$.*

![Hình 4.3: Số phép toán cơ bản nhóm chính xác theo thang log + đường lý thuyết](../charts/02_exact_ops_log.png)
*Hình 4.3: Tổng số phép toán cơ bản của 3 thuật toán chính xác trên bộ ngẫu nhiên Euclid kèm đường lý thuyết.*

![Hình 4.4: Biểu đồ riêng Vét cạn (Brute Force)](../charts/08_indiv_brute_force.png)
*Hình 4.4: Vét cạn ($n=5..11$) bám sát tuyệt đối đường lý thuyết $c \cdot (n-1)!$.*

![Hình 4.5: Biểu đồ riêng Quy hoạch động Held–Karp](../charts/09_indiv_held_karp.png)
*Hình 4.5: Held–Karp ($n=5..20$) bám khít đường lý thuyết $c \cdot n^2 \cdot 2^n$ với độ lệch chuẩn rất nhỏ.*

![Hình 4.6: Biểu đồ riêng Nhánh cận (Branch & Bound)](../charts/10_indiv_branch_and_bound.png)
*Hình 4.6: Nhánh cận trên dữ liệu ngẫu nhiên Euclid ($n=5..20$) và trường hợp xấu cụm rời rạc ($n=5..14$), thể hiện phương sai lớn khi $n \ge 16$.*

- **Nhận xét chính**:
  - **Vét cạn** khớp lý thuyết $c\cdot(n-1)!$ và vượt $0{,}22\text{ s}$ ngay ở $n=11$ ($138{,}66\times 10^6$ ops); nếu tăng lên $n=12$ thời gian dự kiến vượt $2{,}5\text{ s}$ và $n=14$ chạm vài phút.
  - **Held–Karp** khớp rất sát đường $c\cdot n^2 2^n$ với độ lệch chuẩn nhỏ (`8,4%` tại $n=20$); ở $n=20$ hai bảng `dp`+`parent` chiếm **$114\text{ MiB}$** vượt dung lượng L3 Cache của CPU `i5-12450HX`, gây *cache miss* làm thời gian thực tăng đáng kể từ $130{,}22\text{ ms}$ ($n=18$) lên $505{,}52\text{ ms}$ ($n=20$).
  - **Nhánh cận** nhanh hơn Held–Karp về trung bình tại $n=14$ ($3{,}70\text{ ms}$ vs $4{,}09\text{ ms}$) nhờ cắt tỉa sớm, nhưng từ $n=16$ trở đi phương sai bùng nổ (`5.393,64 ± 11.351,83 ms` tại $n=20$, chậm hơn Held–Karp $\approx 10{,}7\times$) vì xuất hiện bộ test ít cắt tỉa được.

---

### 4.3. Kết quả & Phân tích Nhóm Gần đúng ($n = 5..500$)

| $n$ | $OPT$ TB | `NearestNeighbor` (% lệch) | `2-opt` (% lệch) | `MST2Approx` (% lệch) |
| ---: | ---: | ---: | ---: | ---: |
| **5** | $1\,901{,}05$ | $+7{,}17 \pm 3{,}97\%$ | **`0,00%`** | $+5{,}76 \pm 3{,}39\%$ |
| **7** | $2\,598{,}12$ | $+6{,}13 \pm 6{,}12\%$ | **`0,00%`** | $+13{,}39 \pm 10{,}04\%$ |
| **9** | $2\,750{,}77$ | $+8{,}44 \pm 4{,}40\%$ | **`0,00%`** | $+12{,}91 \pm 10{,}07\%$ |
| **10** | $3\,060{,}76$ | $+9{,}97 \pm 8{,}51\%$ | **`0,00%`** | $+15{,}02 \pm 8{,}92\%$ |
| **11** | $2\,903{,}50$ | $+14{,}56 \pm 11{,}70\%$ | **`0,00%`** | $+23{,}41 \pm 16{,}22\%$ |
| **12** | $2\,955{,}49$ | $+9{,}06 \pm 6{,}21\%$ | **`+0,56 ± 1,26%`** | $+7{,}61 \pm 7{,}87\%$ |
| **14** | $3\,274{,}09$ | $+19{,}25 \pm 6{,}69\%$ | **`+0,62 ± 1,38%`** | $+23{,}93 \pm 10{,}82\%$ |
| **16** | $3\,449{,}47$ | $+22{,}45 \pm 2{,}42\%$ | **`+1,44 ± 2,89%`** | $+19{,}42 \pm 5{,}32\%$ |
| **18** | $3\,541{,}66$ | $+7{,}29 \pm 7{,}78\%$ | **`+0,14 ± 0,32%`** | $+21{,}15 \pm 7{,}17\%$ |
| **20** | $4\,061{,}81$ | $+14{,}14 \pm 9{,}37\%$ | **`+3,04 ± 3,68%`** | $+25{,}33 \pm 11{,}41\%$ |

*Bảng 4.3: Tỉ lệ sai lệch chất lượng lời giải (%) so với tối ưu OPT trên miền giao (n = 5..20).*

| $n$ | `NearestNeighbor` (ms / ops / tour TB) | `2-opt` (ms / ops / tour TB) | `MST2Approx` (ms / ops / tour TB) |
| ---: | ---: | ---: | ---: |
| **30** | $0{,}0037$ / $746{,}2$ / $5\,560{,}73$ | $0{,}0141$ / $4\,841{,}0$ / **`4.658,51`** | $0{,}0033$ / $3\,437{,}4$ / $6\,141{,}16$ |
| **50** | $0{,}0174$ / $1\,964{,}6$ / $6\,870{,}13$ | $0{,}0447$ / $17\,367{,}6$ / **`5.690,08`** | $0{,}0217$ / $9\,013{,}4$ / $7\,416{,}93$ |
| **100** | $0{,}0718$ / $7\,555{,}0$ / $9\,859{,}91$ | $0{,}4324$ / $98\,508{,}0$ / **`8.170,26`** | $0{,}1085$ / $33\,996{,}6$ / $10\,221{,}79$ |
| **150** | $0{,}1208$ / $17\,452{,}6$ / $11\,758{,}17$ | $0{,}7887$ / $331\,790{,}2$ / **`9.933,04`** | $0{,}1699$ / $74\,448{,}6$ / $12\,728{,}84$ |
| **200** | $0{,}1718$ / $30\,335{,}8$ / $13\,427{,}51$ | $1{,}7097$ / $760\,833{,}8$ / **`11.283,67`** | $0{,}1639$ / $129\,663{,}8$ / $14\,982{,}56$ |
| **300** | $0{,}4349$ / $68\,206{,}4$ / $16\,307{,}59$ | $6{,}2281$ / $2\,387\,928{,}2$ / **`13.535,54`** | $0{,}3564$ / $288\,675{,}0$ / $17\,919{,}37$ |
| **400** | $0{,}8818$ / $119\,952{,}4$ / $18\,498{,}09$ | $18{,}2405$ / $5\,380\,795{,}4$ / **`15.673,58`** | $0{,}6714$ / $508\,053{,}8$ / $20\,928{,}91$ |
| **500** | $1{,}53 \pm 0{,}32$ / $188\,175{,}4$ / $20\,994{,}65$ | $45{,}83 \pm 6{,}03$ / $10\,730\,165{,}8$ / **`17.251,61`** | **`1,46 ± 0,19`** / $789\,563{,}8$ / $22\,816{,}16$ |

*Bảng 4.4: Hiệu năng thời gian, số phép toán và độ dài hành trình nhóm Gần đúng trên miền kích thước lớn (n = 30..500).*

![Hình 4.7: Thời gian thực thi nhóm gần đúng với n=20..500 (thang log)](../charts/03_approx_time.png)
*Hình 4.7: Thời gian thực thi nhóm gần đúng ($n=20..500$) kèm đường tham chiếu đa thức $c \cdot n^2$.*

![Hình 4.8: Số phép toán cơ bản nhóm gần đúng với n=20..500 (thang log)](../charts/04_approx_ops.png)
*Hình 4.8: Tổng số phép toán cơ bản của nhóm gần đúng theo $n$ (thang log).*

![Hình 4.9: Chất lượng lời giải và tổng độ dài hành trình](../charts/05_solution_quality_gap.png)
*Hình 4.9: Sai lệch (%) so với tối ưu OPT ở $n=5..20$ kèm ngưỡng $+100\%$ ($2\cdot\text{OPT}$) và độ dài tour ở $n=30..500$.*

![Hình 4.10: Đánh đổi Tốc độ và Chất lượng lời giải tại n=20 và n=500](../charts/15_tradeoff_speed_vs_quality.png)
*Hình 4.10: Mặt phẳng đánh đổi Tốc độ với Sai lệch tại $n=20$ (trái) và Tốc độ với Độ dài tour tại $n=500$ (phải).*

![Hình 4.11: Biểu đồ riêng Láng giềng gần nhất (Nearest Neighbor)](../charts/11_indiv_nearest_neighbor.png)
*Hình 4.11: Biểu đồ log-log của Nearest Neighbor ($n=5..500$), số phép toán song song tuyệt đối đường lý thuyết $c \cdot n^2$.*

![Hình 4.12: Biểu đồ riêng Cải thiện cục bộ 2-opt](../charts/12_indiv_two_opt.png)
*Hình 4.12: Thời gian và số phép toán của 2-opt ($n=5..500$), dốc hơn $c \cdot n^2$ do số vòng cải thiện $k(n)$ tăng theo $n$.*

![Hình 4.13: Biểu đồ riêng Xấp xỉ 2 dựa trên MST](../charts/13_indiv_mst_approx.png)
*Hình 4.13: Thời gian và số phép toán của MST 2-Approx ($n=5..500$), khớp đường $\Theta(n^2)$ của Prim.*

- **Nhận xét chính**:
  - **Nearest Neighbor** và **MST 2-Approx** chạy trong $1{,}46\text{–}1{,}53\text{ ms}$ tại $n=500$ và bám khít $\Theta(n^2)$; ở $n \le 20$ các giá trị thời gian dưới $0{,}01\text{ ms}$ dao động nhẹ do lập lịch hệ điều hành dù đã lặp $200$ lần.
  - **2-opt** đạt chất lượng vượt trội nhất (**$0{,}00\%\text{–}3{,}04\%$** ở $n \le 20$; tại $n=500$ rút ngắn tour xuống $17\,251{,}61$, tốt hơn Nearest Neighbor **~17,8%** và MST 2-Approx **~24,4%**), chỉ đánh đổi thời gian lên $45{,}83\text{ ms}$ ở $n=500$.
  - **MST 2-Approx** tuy có độ dài tour dài nhất trên ngẫu nhiên ($+5{,}76\%\text{–}+25{,}33\%$) nhưng luôn cách rất xa trần lý thuyết $+100\%$ ($2\cdot\text{OPT}$).

---

### 4.4. Trường hợp xấu nhất, Ngoại lệ phi Metric & Khuyến nghị lựa chọn

| Bộ dữ liệu | $n$ | Kết quả đo nổi bật | Ý nghĩa rút ra |
| --- | :---: | --- | --- |
| `wc_bnb` | 11 | `BnB`: $1{,}89\text{ ms}$ ($812{,}5\text{K}$ ops) vs `HK`: $0{,}39\text{ ms}$ ($127{,}3\text{K}$ ops) | Cận dưới lỏng làm Nhánh cận chậm hơn Held–Karp |
| `wc_bnb` | 14 | `BnB`: **$19{,}78\text{ ms}$ ($17{,}80\text{M}$ ops)** vs `HK`: $3{,}10\text{ ms}$ ($1{,}59\text{M}$ ops) | Số phép toán của BnB tăng gấp **$10{,}43\times$** so với ngẫu nhiên |
| `wc_nn` | 6–12 | `NN` lệch $+18{,}18\%$, $+5{,}45\%$, $+11{,}13\%$, **`+22,23%`** | `2-opt` & `MST2Approx` đều đạt **`0,00%`**; `BnB` tới $438{,}6\text{ ms}$ |
| `wc_nn` | 14–20 | `BnB` **quá hạn $30\text{ s}$ ($5/5$ lượt)**; `NN` lệch **`+22,84%`** ($n=18$) | Chỉ `HK` lấy được `OPT`; `2-opt` & `MST2Approx` giữ **`0,00%`** |
| `non_metric` | 6 / 8 / 10 | `MST`: **`+21.773,78%`** / **`+26.294,18%`** / **`+28.090,02%`** | Mất bất đẳng thức tam giác làm MST phá sản bảo chứng $2\cdot\text{OPT}$ |
| `non_metric` | 6 / 8 / 10 | `NN`: `+2.166,76%` / `+911,52%` / `+1.380,84%`; `2-opt`: `2,18%` / `3,56%` / **`0,00%`** | `2-opt` vẫn khôi phục lại gần hoặc đúng `OPT` |

*Bảng 4.5: Tổng hợp kết quả thực nghiệm trên ba bộ dữ liệu đặc biệt (trường hợp xấu nhất và phi Metric).*

![Hình 4.14: So sánh Average-case và Worst-case (Nhánh cận & Nearest Neighbor)](../charts/06_worst_case_comparison.png)
*Hình 4.14: Số phép toán của Nhánh cận trên trường hợp xấu nhất (trái) và sai lệch % của Nearest Neighbor trên bẫy tham lam (phải) so với ngẫu nhiên Euclid.*

![Hình 4.15: Ngoại lệ Non-Metric & Đối chiếu 3 thuật toán gần đúng trên wc_nn](../charts/14_non_metric_and_wc_nn.png)
*Hình 4.15: Phá vỡ bảo chứng $2\cdot\text{OPT}$ trên dữ liệu phi Metric (trái, thang log) và so sánh 3 thuật toán gần đúng trên bẫy tham lam 1-D (phải).*

| Ngữ cảnh bài toán | Giải thuật khuyến nghị | Lý do cốt lõi từ lý thuyết & thực nghiệm |
| --- | --- | --- |
| $n \le 11$ | **Vét cạn** hoặc **Nhánh cận** | Đơn giản, dễ kiểm chứng, chạy dưới $0{,}3\text{ s}$. |
| $12 \le n \le 20$ cần nghiệm tối ưu | **Held–Karp** | Thời gian ổn định ($\approx 0{,}5\text{ s}$ ở $n=20$), tránh được timeout như Nhánh cận. |
| $12 \le n \le 20$ giới hạn RAM chặt | **Nhánh cận** | Chỉ dùng $\Theta(n)$ bộ nhớ đệ quy (tránh $114\text{ MiB}$ bảng DP). |
| $n > 20$ Metric TSP cần bảo chứng | **MST 2-Approximation** | Chạy rất nhanh ($\Theta(n^2)$, $1{,}46\text{ ms}$ ở $n=500$) và chắc chắn $\le 2\cdot\text{OPT}$. |
| $n > 20$ ưu tiên hành trình ngắn nhất | **2-opt (Best Improvement)** | Sai lệch thấp nhất ($0\text{–}3\%$ ở $n \le 20$, ngắn hơn NN ~18% ở $n=500$). |
| Đồ thị Non-Metric / Bất đối xứng | **Held–Karp** ($n$ nhỏ) / **2-opt** | Tuyệt đối không dùng MST 2-Approx khi thiếu bất đẳng thức tam giác. |

*Bảng 4.6: Khuyến nghị lựa chọn giải thuật TSP phù hợp theo từng ngữ cảnh ứng dụng thực tế.*

---

## Chương 5. Kết Luận, Bài Luyện Tập & Liêm Chính Học Thuật

### 5.1. Tổng kết & Hướng phát triển
- Nhóm đã chuẩn hóa thiết kế, chứng minh và hiện thực đồng bộ **6 giải thuật** trên **Visual Studio C++17 (`Release x64`)**, vượt qua **275/275 ca kiểm thử** và đo thực nghiệm trọn vẹn **185 bộ dữ liệu**.
- **Hướng mở rộng**: Nâng cấp thuật toán xấp xỉ lên **Christofides ($1{,}5$-Approx)**, tìm kiếm cục bộ bậc cao (**3-opt**, **Lin–Kernighan**) hoặc meta-heuristic (**Simulated Annealing**, **ACO**, **GA**) cho quy mô hàng nghìn đỉnh.

### 5.2. Liên hệ & Tóm tắt 3 bài luyện tập Đề 2 (CSES & LeetCode)

1. **CSES 1690 — Hamiltonian Flights**: Biến thể đếm số đường đi từ đỉnh $1$ đến $n$ ($n \le 20$) dùng khung Bitmask DP `dp[mask][u]` giống Held–Karp (cộng dồn modulo $10^9+7$).

![Hình 5.1: Kết quả Accepted bài CSES 1690 — Hamiltonian Flights](images/CSES_1690.png)
*Hình 5.1: Minh chứng hoàn thành (Accepted) bài CSES 1690 — Hamiltonian Flights bằng C++17.*

2. **LeetCode 847 — Shortest Path Visiting All Nodes**: Đồ thị không đầy đủ, được lặp đỉnh ($n \le 12$); giải bằng **BFS đa nguồn theo trạng thái `(mask, u)`** với độ phức tạp $O((n+m)2^n)$.

![Hình 5.2: Kết quả Accepted bài LeetCode 847 — Shortest Path Visiting All Nodes](images/LeetCode_847.png)
*Hình 5.2: Minh chứng hoàn thành (Accepted, 0 ms) bài LeetCode 847 — Shortest Path Visiting All Nodes.*

3. **LeetCode 943 — Find the Shortest Superstring**: Quy dẫn độ chồng lấp `overlap[i][j]` sang trọng số bất đối xứng $\text{add}[i][j]=|\text{words}[j]|-\text{overlap}[i][j]$ rồi giải bằng **Held–Karp + truy vết `parent`**.

![Hình 5.3: Kết quả Accepted bài LeetCode 943 — Find the Shortest Superstring](images/LeetCode_943.png)
*Hình 5.3: Minh chứng hoàn thành (Accepted, 0 ms) bài LeetCode 943 — Find the Shortest Superstring.*

### 5.3. Tài liệu tham khảo
1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, *Introduction to Algorithms* (4th Ed.), MIT Press, 2022.
2. M. Held & R. M. Karp, *"A Dynamic Programming Approach to Sequencing Problems"*, J. SIAM, 10(1), 1962.
3. J. Kleinberg & É. Tardos, *Algorithm Design*, Pearson, 2005.
4. R. M. Karp, *"Reducibility Among Combinatorial Problems"*, Complexity of Computer Computations, 1972.
5. Tài liệu bài giảng & Đề bài tiểu luận học phần **Phân tích và thiết kế thuật toán (COSC23040)**.

### 5.4. Kê khai liêm chính học thuật & Sử dụng công cụ AI
- **Nguồn số liệu**: Toàn bộ tập dữ liệu, số liệu đo thô/tổng hợp và 15 biểu đồ thực nghiệm đều do nhóm tự sinh và đo trực tiếp trên cùng cấu hình máy đã khai báo.
- **Công cụ AI đã sử dụng**:
  - **TV1**: *OpenAI Codex* hỗ trợ đối chiếu yêu cầu, hiện thực Vét cạn, Nearest Neighbor, bộ kiểm thử tự động và soạn Chương 1, 2.1, 2.4, 3.
  - **TV2**: *OpenAI Codex* & *ChatGPT* hỗ trợ hiện thực Held–Karp, 2-opt, bộ sinh dữ liệu, chương trình đo thực nghiệm và soạn Mục 2.2, 2.5, bảng số liệu Chương 4.
  - **TV3**: *Antigravity (Gemini)* hỗ trợ hiện thực Nhánh cận, MST 2-Approx, công cụ vẽ 15 biểu đồ, xuất báo cáo Word và rà soát trình bày báo cáo.
- **Cam kết vấn đáp & Hồ sơ nộp**: Cả 3 thành viên tự kiểm chứng mã nguồn và giải thích được mọi bước phân tích khi vấn đáp. Gói nộp gồm: mã nguồn C++17, script Python sinh dữ liệu & vẽ biểu đồ, bộ dữ liệu kiểm thử (`185` bộ), file số liệu CSV, `15` biểu đồ PNG, báo cáo PDF/Word và tệp `url.txt` chứa đường dẫn video demo.
