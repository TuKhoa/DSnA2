# Đề Cương Chi Tiết Báo Cáo Tiểu Luận — Đề 2: Người Bán Hàng (TSP)

> Tài liệu này là khung báo cáo chuẩn theo đúng các mục yêu cầu trong đề. Mỗi mục đều ghi rõ thành viên phụ trách viết nháp trước khi cả nhóm ghép và rà soát.

---

## Thông Tin Chung & Cấu Hình Thực Nghiệm
- **Đề tài**: Đề 2 — Bài toán Người bán hàng (Traveling Salesperson Problem - TSP)
- **Nhóm thực hiện (3 thành viên)**:
  - Thành viên 1: `[Họ tên - MSSV]`
  - Thành viên 2: `[Họ tên - MSSV]`
  - Thành viên 3: `[Họ tên - MSSV]`
- **Cấu hình máy đo thực nghiệm**:
  - CPU: `12th Gen Intel(R) Core(TM) i5-12450HX (12 luồng logic)`
  - RAM: `12 GB (11,71 GiB khả dụng)`
  - Hệ điều hành: `Windows 11 (Build 10.0.26300, 64-bit)`
  - Ngôn ngữ & Trình biên dịch: `C++17 — MSVC 19.44.35228 (x64), cấu hình Release x64 (/O2)`
  - Công cụ xử lý số liệu & vẽ đồ thị: `Python 3.14.3 (pandas 3.0.1, numpy 2.4.3, matplotlib 3.10.8)`

---

## Chương 1. Cơ Sở Lý Thuyết & Phát Biểu Bài Toán *(Phụ trách: TV1)*

### 1.1. Phát biểu bài toán hình thức

Một xe xuất phát từ kho, giao hàng tại từng địa chỉ đúng một lần rồi về kho. Nếu chỉ xét tổng quãng đường và biết trước khoảng cách giữa từng cặp địa chỉ, có thể mô hình hóa chuyến xe bằng bài toán người bán hàng (TSP).

**Đầu vào.** Xét $n \ge 3$ thành phố $V=\{0,\ldots,n-1\}$ và ma trận $D$ gồm $n$ hàng, $n$ cột. Phần tử $d_{ij}$ là chi phí hữu hạn, không âm để đi trực tiếp từ $i$ đến $j$, với $d_{ii}=0$. Một cung đi và cung về có thể khác chi phí. Trong TSP đối xứng, $d_{ij}=d_{ji}$. Với TSP metric, khoảng cách còn thỏa bất đẳng thức tam giác $d_{ik}\le d_{ij}+d_{jk}$ với mọi bộ ba đỉnh. Chỉ áp dụng bảo đảm hệ số 2 của phương pháp dựa trên MST cho trường hợp metric đối xứng.

**Đầu ra.** Cần tìm một hoán vị $\pi=(v_0,\ldots,v_{n-1})$ của $V$ với $v_0=0$ sao cho chi phí sau nhỏ nhất.

$$L(\pi)=\sum_{i=0}^{n-2} d_{v_i,v_{i+1}}+d_{v_{n-1},0},\qquad OPT=\min_{\pi}L(\pi).$$

Mỗi thành phố xuất hiện đúng một lần trong hoán vị. Cạnh cuối đưa xe về kho. Đổi vị trí bắt đầu trên cùng một chu trình giữ nguyên các cung và tổng chi phí, nên có thể cố định đỉnh 0. Đảo chiều có thể làm thay đổi chi phí nếu ma trận bất đối xứng.

**Kích thước.** Biến $n$ đếm số thành phố. Ma trận chứa $n^2$ giá trị, chiếm $\Theta(n^2)$ ô nhớ với kiểu `double`. Nếu mã hóa mỗi trọng số bằng $b$ bit thì riêng ma trận cần $n^2b$ bit. Các phân tích dưới đây tính một phép tra ma trận, so sánh hoặc cộng hai trọng số có kích thước cố định là một bước.

### 1.2. Quy dẫn từ chu trình Hamilton và ý nghĩa đối với kích thước test

Xét phiên bản quyết định với trọng số nguyên và ngưỡng $K$. Ta cần trả lời liệu có hành trình hợp lệ có tổng chi phí không vượt quá $K$ hay không. Cho trước một hoán vị, có thể kiểm tra các đỉnh, cộng chi phí của $n$ cạnh và so với $K$ trong thời gian đa thức. Vì vậy phiên bản này thuộc NP.

Xuất phát từ bài toán chu trình Hamilton trên đồ thị vô hướng, một bài toán NP-đầy đủ. Với đồ thị $G=(V,E)$ có $n\ge 3$ đỉnh, dựng đồ thị đầy đủ trên cùng tập đỉnh. Đặt $d_{ii}=0$. Với $i\ne j$, gán $d_{ij}=1$ nếu $\{i,j\}\in E$ và $d_{ij}=2$ nếu thiếu cạnh. Chọn $K=n$. Việc lập ma trận tốn $O(n^2)$ thời gian khi dùng ma trận kề. Ma trận mới đối xứng và thỏa bất đẳng thức tam giác vì với ba đỉnh phân biệt, cạnh trực tiếp dài nhiều nhất 2 còn hai cạnh nối tiếp dài ít nhất 2.

- **Chiều thuận.** Nếu $G$ có chu trình Hamilton thì cả $n$ cạnh của nó đều có trọng số 1 trong ma trận mới. Tổng bằng $n$, đạt ngưỡng.
- **Chiều đảo.** Mỗi hành trình có đúng $n$ cạnh với trọng số ít nhất 1. Để tổng không vượt $n$, mọi cạnh phải có trọng số 1. Tất cả các cạnh ấy thuộc $E$, nên hành trình chính là một chu trình Hamilton của $G$.

Như vậy hai câu trả lời tương đương. Phiên bản quyết định là NP-đầy đủ. Nếu tìm được tối ưu trong thời gian đa thức, ta cũng giải được phiên bản quyết định chỉ bằng cách so $OPT$ với $K$. Do đó TSP tối ưu là **NP-khó**, ngay cả trên lớp ma trận metric vừa dựng.

**Hệ quả thực nghiệm.** Tính NP-khó không ấn định một ngưỡng $n$ chung cho mọi máy. Với Vét cạn, tăng từ 11 lên 12 thành phố làm số thứ tự cần thử tăng từ $10!=3\,628\,800$ lên $11!=39\,916\,800$. Đây là số lượng tính từ công thức. Đề yêu cầu khảo sát nhóm chính xác từ $n=5$ đến khoảng 20 và nhóm gần đúng ở kích thước lớn hơn. Trên miền giao, chỉ tính sai lệch $100(L-OPT)/OPT$ khi có nghiệm chính xác đã hoàn tất trên cùng đầu vào và $OPT>0$. Khi hết thời gian, ghi nhận trạng thái dừng. Nếu chưa có nghiệm chuẩn, chỉ báo cáo chi phí hành trình hợp lệ và các đại lượng đo được.

---

## Chương 2. Thiết Kế & Phân Tích 6 Giải Thuật

*(Mỗi giải thuật trình bày đầy đủ 5 phần: Ý tưởng — Mã giả — Ví dụ chạy tay ($n=4$) — Chứng minh tính đúng đắn — Phân tích độ phức tạp $O, \Theta, \Omega$ thời gian & bộ nhớ)*

### 2.1. Giải thuật chính xác 1: Vét cạn (Brute Force) *(TV1)*
**Ý tưởng.** Giữ một đường đi bắt đầu tại 0. Mỗi lần chọn một đỉnh chưa thăm, cộng chi phí đi đến đó rồi xét tiếp. Sau khi quay lui, khôi phục đường đi và cờ đã thăm. Khi đã đủ $n$ đỉnh, cộng cạnh về 0 và chỉ lưu hành trình nếu tổng nhỏ hơn kỷ lục. Cách làm này thử tất cả thứ tự, kể cả hai chiều của một chu trình đối xứng.

**Mã giả**

```text
VET_CAN(D, giới_hạn)
    đường ← [0], đã_thăm ← {0}, tốt_nhất ← +∞, nghiệm ← rỗng
    DUYỆT(0)
    nếu hết giờ thì trả về trạng thái quá hạn và bỏ nghiệm tạm
    trả về (nghiệm, tốt_nhất)

DUYỆT(chi_phí)
    nếu đến kỳ kiểm tra và hết giờ thì báo quá hạn và dừng
    nếu đường có n đỉnh
        tổng ← chi_phí + D[cuối(đường), 0]
        nếu tổng < tốt_nhất
            tốt_nhất ← tổng
            nghiệm ← bản sao của đường
        trả về
    với v từ 1 đến n − 1 chưa được thăm
        mới ← chi_phí + D[cuối(đường), v]
        thêm v vào đường và đánh dấu v
        DUYỆT(mới)
        bỏ đánh dấu v và xóa đỉnh cuối
        nếu đã báo quá hạn thì trả về
```

**Chạy tay với 4 đỉnh.** Dùng cùng ma trận này cho cả hai thuật toán của TV1.

| Từ / đến | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 0 | 2 | 3 | 4 |
| 1 | 2 | 0 | 2 | 3 |
| 2 | 3 | 2 | 0 | 5 |
| 3 | 4 | 3 | 5 | 0 |

| Thứ tự xét, gồm cạnh về 0 | Tổng chi phí | Kỷ lục sau bước này |
|---|---:|---:|
| 0 → 1 → 2 → 3 → 0 | 2 + 2 + 5 + 4 = 13 | 13 |
| 0 → 1 → 3 → 2 → 0 | 2 + 3 + 5 + 3 = 13 | 13 |
| 0 → 2 → 1 → 3 → 0 | 3 + 2 + 3 + 4 = 12 | 12 |
| 0 → 2 → 3 → 1 → 0 | 3 + 5 + 3 + 2 = 13 | 12 |
| 0 → 3 → 1 → 2 → 0 | 4 + 3 + 2 + 3 = 12 | 12 |
| 0 → 3 → 2 → 1 → 0 | 4 + 5 + 2 + 2 = 13 | 12 |

Ở bước 5, chi phí bằng kỷ lục nên thuật toán giữ thứ tự tìm được ở bước 3. Kết quả lưu trong `tour` là `[0, 2, 1, 3]` và $OPT=12$.

**Tính đúng.** Khi vào mỗi lời gọi, đường đi chứa đúng các đỉnh đã đánh dấu, mỗi đỉnh một lần, và chi phí tích lũy bằng tổng các cạnh trên đường ấy. Điều này đúng lúc khởi tạo tại 0. Việc thêm một đỉnh chưa thăm và cộng đúng cạnh nối bảo toàn tính chất trên. Khi quay lui, hai thao tác hoàn tác đưa trạng thái về trước khi rẽ nhánh. Mỗi hoán vị của $n-1$ đỉnh còn lại xác định duy nhất một đường từ gốc tới lá và được xét đúng một lần. Tại lá, cạnh về 0 hoàn thành chu trình. Sau mỗi lá, kỷ lục là chi phí nhỏ nhất trong các lá đã xét. Khi duyệt xong, kỷ lục bằng $OPT$. Nếu dừng giữa chừng, lập luận này chỉ áp dụng cho phần đã duyệt.

**Thời gian.** Đặt $m=n-1$. Ở độ sâu $k$ có $m!/(m-k)!$ tiền tố, nên có $m!$ lá. Tổng số nút trong là

$$I=\sum_{k=0}^{m-1}\frac{m!}{(m-k)!}=m!\sum_{j=1}^{m}\frac{1}{j!}=\Theta(m!).$$

Mỗi nút trong quét đủ $m$ ứng viên, kể cả đỉnh đã thăm. Do đó riêng phần quét tốn $\Theta(m\cdot m!)$. Mỗi lá cộng cạnh cuối trong $O(1)$, sao chép $n$ đỉnh khi cải thiện, tổng chi phí sao chép tối đa $O(n\cdot m!)$. Với một lần duyệt hoàn tất, cả trường hợp tốt nhất, trung bình và xấu nhất đều có cận dưới $\Omega(n!)$ và cận trên $O(n!)$, tức $\Theta(n!)$. Số lá $(n-1)!$ chỉ đếm các hoán vị. Việc cộng dồn chi phí vẫn phải đi kèm vòng quét ứng viên trong bản cài đặt này.

**Bộ nhớ.** Đường đang xét, cờ đã thăm, nghiệm tốt nhất và ngăn xếp đệ quy sâu tối đa $n$ cùng cần $\Theta(n)$ bộ nhớ phụ trong cả ba trường hợp. Tính cả ma trận đầu vào, tổng bộ nhớ là $\Theta(n^2)$.

### 2.2. Giải thuật chính xác 2: Quy hoạch động Held–Karp *(TV2)*

**Ý tưởng.** Cố định đỉnh xuất phát $0$. Gọi $U=\{1,\dots,n-1\}$ và $dp[S][u]$ là chi phí nhỏ nhất để đi từ $0$ qua đúng tập $S\subseteq U$ và kết thúc tại $u\in S$. Bit thứ $u-1$ biểu diễn đỉnh $u$. Bảng `parent` lưu đỉnh trước $u$ trong đường đi tốt nhất đang ghi.

```text
Khởi tạo toàn bộ dp bằng vô cực và parent bằng -1
Với mỗi u trong U, đặt dp[{u}][u] = d(0,u) và parent[{u}][u] = 0
Với mỗi tập S theo thứ tự bitmask tăng dần
    Với mỗi u trong S và v trong U chưa có trong S
        Nếu dp[S][u] + d(u,v) nhỏ hơn dp[S hợp {v}][v]
            Cập nhật chi phí và lưu parent[S hợp {v}][v] = u
Chọn u cho dp[U][u] + d(u,0) nhỏ nhất
Đi ngược theo parent và bỏ bit của đỉnh vừa ghi để khôi phục tour
```

**Chạy tay.** Xét ma trận đối xứng 4 đỉnh có $d_{01}=10$, $d_{02}=15$, $d_{03}=20$, $d_{12}=35$, $d_{13}=25$, $d_{23}=30$. Từ $dp[\{1\}][1]=10$ mở rộng tới $3$ được $dp[\{1,3\}][3]=35$, rồi tới $2$ được $dp[U][2]=65$. Với đỉnh cuối lần lượt là $1$, $2$, $3$, chi phí khép tour là $80$, $80$, $95$. Chọn đỉnh cuối $1$ theo thứ tự duyệt và truy vết được $0\to2\to3\to1\to0$, chi phí $80$.

**Tính đúng.** Trạng thái một đỉnh có đúng đường đi trực tiếp từ $0$. Mọi đường đi của một trạng thái lớn hơn có một tiền tố kết thúc ở đỉnh trước đó. Theo quy nạp, tiền tố tốt nhất đã được lưu vì bỏ bit làm giảm mask. Xét mọi cạnh mở rộng nên tìm được chi phí nhỏ nhất của mỗi trạng thái. Sau cùng, xét mọi cạnh về $0$ để tìm chi phí tối ưu của chu trình.

**Độ phức tạp.** Với $m=n-1$, có $m(m-1)2^{m-2}$ cạnh mở rộng giữa các trạng thái khi $m\ge2$. Thời gian là $\Theta(n^2 2^n)$, gồm cả cận trên $O(n^2 2^n)$ và cận dưới $\Omega(n^2 2^n)$. Mỗi bảng chứa $m2^m$ ô nên bộ nhớ phụ là $\Theta(n2^n)$, với cận trên và dưới cùng bậc.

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
**Ý tưởng.** Từ thành phố hiện tại, chọn thành phố chưa thăm có chi phí đi đến thấp nhất. Khi nhiều ứng viên cùng chi phí, chọn đỉnh có chỉ số nhỏ nhất. Sau khi thăm đủ đỉnh, khép chu trình về 0.

**Mã giả**

```text
LANG_GIENG_GAN_NHAT(D)
    đường ← [0], còn_lại ← [1, …, n − 1], tổng ← 0
    trong khi còn_lại chưa rỗng
        u ← cuối(đường)
        v ← đỉnh đầu tiên trong còn_lại có D[u, v] nhỏ nhất
        tổng ← tổng + D[u, v]
        thêm v vào đường
        xóa v khỏi còn_lại, giữ thứ tự các đỉnh khác
    trả về (đường, tổng + D[cuối(đường), 0])
```

**Chạy tay trên ma trận mục 2.1**

| Đỉnh hiện tại | Các lựa chọn còn lại và chi phí | Cạnh chọn | Tổng tích lũy |
|---|---|---|---:|
| 0 | Đến 1 mất 2, đến 2 mất 3, đến 3 mất 4 | 0 → 1 | 2 |
| 1 | Đến 2 mất 2, đến 3 mất 3 | 1 → 2 | 4 |
| 2 | Chỉ còn đỉnh 3, chi phí 5 | 2 → 3 | 9 |
| 3 | Quay lại điểm xuất phát | 3 → 0 | 13 |

**Tính đúng và giới hạn.** Sau $k$ lần chọn, đường đi có $k+1$ đỉnh phân biệt và bắt đầu tại 0. Khi $k<n-1$, đồ thị đầy đủ với trọng số hữu hạn bảo đảm có ít nhất một ứng viên. `iota` tạo danh sách đỉnh chưa thăm theo thứ tự tăng dần. `min_element` chọn đỉnh đầu tiên có khoảng cách nhỏ nhất. `erase` loại đỉnh vừa chọn và giữ nguyên thứ tự tương đối của các đỉnh còn lại. Vì vậy mỗi đỉnh được chọn đúng một lần và khi hòa, đỉnh có chỉ số nhỏ nhất được ưu tiên. Sau $n-1$ lần chọn, cạnh về 0 tạo thành chu trình Hamilton hợp lệ. Trong ví dụ, chọn cạnh $1\to 2$ có chi phí 2 khiến bước kế tiếp phải dùng cạnh $2\to 3$ có chi phí 5. Hành trình tham lam dài 13, trong khi tối ưu là 12. Sai lệch tính tay bằng $100(13-12)/12\approx 8{,}33\%$. Một lựa chọn rẻ nhất tại chỗ có thể dẫn đến tổng chi phí lớn hơn.

**Độ phức tạp.** Khi còn $k$ đỉnh, việc tìm phần tử nhỏ nhất cần $k-1$ lần so sánh trọng số. Tổng số phép so sánh trong cả hành trình là

$$C(n)=\sum_{k=1}^{n-1}(k-1)=\frac{(n-1)(n-2)}{2}.$$

Xóa một phần tử trong vector dịch tối đa $k-1$ đỉnh phía sau sang trái. Tổng số lần dịch thuộc $O(n^2)$. Riêng số so sánh đã có cận dưới $\Omega(n^2)$, nên thời gian tốt nhất, trung bình và xấu nhất đều là $\Theta(n^2)$. Danh sách đỉnh còn lại và hành trình cần $\Theta(n)$ bộ nhớ phụ. Tổng bộ nhớ gồm cả ma trận là $\Theta(n^2)$.

### 2.5. Giải thuật gần đúng 2: Cải thiện cục bộ 2-opt *(TV2)*

**Ý tưởng.** Dùng Nearest Neighbor tạo tour ban đầu. Trên ma trận đối xứng, khi đảo đoạn từ vị trí $i$ đến $j$, các cạnh bên trong đoạn giữ nguyên chi phí. Với hai cạnh biên $(a,b)$ và $(c,d)$, ta thay bằng $(a,c)$ và $(b,d)$. Mức thay đổi là $\Delta=d_{ac}+d_{bd}-d_{ab}-d_{cd}$.

```text
tour = NearestNeighbor(G)
Lặp
    Quét mọi cặp i, j với 1 <= i < j < n
    Lưu cặp có delta nhỏ nhất dưới -1e-9
    Nếu không có cặp, trả tour
    Đảo đúng một đoạn của cặp vừa chọn
```

**Chạy tay và phản ví dụ.** Dùng khoảng cách Manhattan với 5 đỉnh tại $(3,1),(2,2),(5,2),(0,5),(1,1)$ theo thứ tự chỉ số. Nearest Neighbor chọn $0\to1\to4\to2\to3\to0$, chi phí $24$. Cặp $(3,4)$ thay hai cạnh tổng $5+7$ bằng hai cạnh tổng $5+3$, giảm $4$. Best Improvement chọn cặp này và thu được $0\to1\to4\to3\to2\to0$, chi phí $20$. Quét tiếp không còn cải thiện, trong khi tour $0\to2\to1\to3\to4\to0$ có chi phí tối ưu $18$. Cặp cải thiện đầu tiên của tour khởi tạo chỉ giảm $2$, cho thấy thứ tự chọn của Best Improvement khác First Improvement.

**Tính hợp lệ và hội tụ.** Đảo đoạn giữ đỉnh $0$ ở đầu và giữ mỗi đỉnh đúng một lần. Mỗi vòng thay đổi tour giảm chi phí vượt ngưỡng đã chọn. Vì có hữu hạn tour, thuật toán dừng ở nghiệm tối ưu cục bộ theo lân cận 2-opt và ngưỡng này.

**Độ phức tạp.** Mỗi vòng xét $\binom{n-1}{2}$ cặp, tính $\Delta$ trong $\Theta(1)$ mỗi cặp và đảo tối đa một đoạn trong $O(n)$. Với $k$ lần đảo và một vòng dừng, thời gian là $\Theta((k+1)n^2)$, gồm cả khởi tạo. Cận dưới là $\Omega(n^2)$ khi chưa có cải thiện. Vì có tối đa $(n-1)!$ tour, cận trên thô là $O(n^2(n-1)!)$. Bộ nhớ phụ là $\Theta(n)$.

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
### 3.1. Biểu diễn và quy ước đếm của TV1

`Graph` lưu số đỉnh, ma trận khoảng cách và thông tin bộ dữ liệu. `TSPResult` lưu tên thuật toán, hành trình gồm đúng $n$ đỉnh, chi phí đã bao gồm cạnh quay về 0, bộ đếm và trạng thái. Trước khi giải, chương trình kiểm tra kích thước ma trận, đường chéo bằng 0 và trọng số hữu hạn, không âm. Hàm `verify_tour` kiểm tra điểm đầu, miền chỉ số, sự trùng lặp và tổng chi phí tính lại.

Mỗi lần gọi đặt lại `OpCounter` và sao chép số đếm vào kết quả. Quy ước đếm dưới đây áp dụng cho phần tìm hành trình. Chi phí đọc dữ liệu, kiểm tra đầu vào và đầu ra, đo giờ, điều khiển vòng lặp và cập nhật chính bộ đếm nằm ngoài số đếm.

| Trường | Vét cạn | Nearest Neighbor |
|---|---|---|
| `comparisons` | Kiểm tra đủ đỉnh, kiểm tra cờ và so chi phí với kỷ lục | So trọng số trong hàm so sánh của `min_element` |
| `assignments` | Khởi tạo, cập nhật chi phí, thêm và bỏ đỉnh, đổi cờ, ghi kỷ lục và từng đỉnh được sao chép | Khởi tạo danh sách, đỉnh đầu và chi phí, cập nhật chi phí, thêm đỉnh, giảm kích thước danh sách và dịch từng phần tử sau vị trí xóa |
| `recursive_calls` | Mỗi lần vào hàm duyệt, kể cả gốc | 0 |
| `extra_steps` | 0 | 0 |

Ví dụ 4 đỉnh có $1+3+6+6=16$ lời gọi Vét cạn. Trong đó 10 nút trong quét 3 ứng viên và 6 lá so kỷ lục, nên số so sánh là $16+10\cdot 3+6=52$. Nearest Neighbor so sánh $2+1+0=3$ lần. Mỗi lượt đều xóa phần tử đầu nên có $2+1+0=3$ lần dịch. Tổng số phép gán là $5+3\cdot 3+3+1=18$, gồm 5 lần khởi tạo, 3 cập nhật mỗi lượt, 3 lần dịch và 1 lần cộng cạnh về 0.

Vét cạn kiểm tra đồng hồ đơn điệu tại gốc, sau mỗi 1.024 lời gọi tiếp theo và trước khi trả kết quả. Khi quá hạn, chương trình giữ các bộ đếm, đặt `timed_out=true`, `valid=false`, xóa hành trình tạm và đặt chi phí bằng vô cùng. Khi ghi CSV, giá trị chi phí không hữu hạn được mã hóa bằng `-1`. Chỉ chọn OPT từ thuật toán chính xác có `valid=true` và `timed_out=false`. Giá trị `gap_percent=-1` biểu thị thiếu cơ sở tính tỉ lệ, kể cả khi OPT bằng 0.

### 3.2. Kiểm thử tính đúng

Bộ `--test` dùng ma trận mục 2.1 có đáp án biết trước, trường hợp đồng hạng, chi phí bằng 0, ma trận bất đối xứng, dữ liệu lỗi và hai tình huống quá hạn. Trên mỗi kích thước từ 4 đến 9, bộ kiểm thử tạo 5 đồ thị Euclid và 1 đồ thị phi metric theo seed $1000n+r$, với $r=1,\ldots,6$. Với $r=6$, cạnh giữa 0 và 1 dài 1.000 trong khi đường qua 2 dài tối đa 10.

Hàm đối chứng dùng `std::next_permutation` rồi cộng lại từng cạnh của mỗi chu trình. Bộ kiểm thử so chi phí Vét cạn với giá trị nhỏ nhất này và kiểm tra từng lựa chọn tham lam, kể cả cách xử lý hòa. Sai số so chi phí cho phép là $10^{-9}(1+OPT)$ để dung nạp chênh lệch số thực.

Khi ghép đủ mã, bộ kiểm thử còn kiểm tra hành trình của từng thuật toán, so Held–Karp và Nhánh cận với đáp án đối chứng, kiểm tra 2-opt không làm tăng chi phí ban đầu của Nearest Neighbor và chỉ áp dụng cận $2\,OPT$ cho MST trên dữ liệu metric. Trạng thái `PENDING` cho biết hàm chỉ trả kết quả rỗng trên toàn bộ mẫu. Các mẫu kiểm thử tính đúng này phục vụ kiểm tra mã trước khi đo thực nghiệm.

**Kết quả kiểm thử riêng TV1.** Bản C++17 biên dịch bằng Visual Studio Community 2026, MSVC v145, Release x64, `/O2` đạt 127 kiểm tra, 0 lỗi. Trên 36 đồ thị có 72 kiểm tra lời giải và 36 kiểm tra số lần so sánh của Nearest Neighbor. 19 kiểm tra còn lại xét ví dụ, bộ đếm, dữ liệu biên, đọc đầu vào và xử lý quá hạn. Bốn hàm Held–Karp, Nhánh cận, 2-opt và MST đều trả kết quả rỗng ở phiên bản này, nên chưa thể xác nhận kết quả tích hợp. Cấu hình trên dùng cho kiểm thử TV1. Phần thực nghiệm cần ghi riêng môi trường đo thực tế của nhóm.

---

## Chương 4. Thực Nghiệm, Đồ Thị & Biện Luận *(TV2 & TV3)*

### 4.1. Thiết kế thực nghiệm *(TV2)*

| Bộ | Các mức $n$ |
| --- | --- |
| `random_euclid` | 5, 7, 9, 10, 11, 12, 14, 16, 18, 20, 30, 50, 100, 150, 200, 300, 400, 500 |
| `wc_bnb` | 5, 7, 9, 10, 11, 12, 13, 14 |
| `wc_nn` | 6, 8, 10, 12, 14, 16, 18, 20 |
| `non_metric` | 6, 8, 10 |

Mỗi mức dùng 5 ma trận với `seed = 1000 * n + run_id`, tổng cộng 185 ma trận. Vét cạn chạy đến $n=11$, Held–Karp và Nhánh cận đến $n=20$, nhóm heuristic đến $n=500$. Vét cạn và Nhánh cận có giới hạn 30 giây mỗi lượt. Runner kiểm tra đủ lịch đo, chọn Held–Karp làm OPT trên cùng đầu vào và kiểm tra chéo các thuật toán chính xác hoàn thành đúng hạn.

**Quy ước đếm của TV2.** `comparisons` đếm các kiểm tra thuộc tập và so chi phí của Held–Karp, cùng các so sánh để chọn cặp và dừng của 2-opt. `assignments` đếm ghi vào bảng DP, parent, tour và cập nhật trạng thái chọn nghiệm hoặc truy vết. Với đảo đoạn, mỗi lần đổi chỗ ghi hai ô. `extra_steps` đếm đoạn đảo của 2-opt. Hai thuật toán TV2 không dùng đệ quy. 2-opt giữ các phép đếm của Nearest Neighbor đã dùng để khởi tạo. Kiểm tra đầu vào và xác minh tour không thuộc bộ đếm cốt lõi. Tổng phép toán là tổng bốn trường theo interface chung.

**Đo và tổng hợp.** Thời gian tính bằng mili giây quanh lời gọi solver với `steady_clock`. Với heuristic ở $n\le30$, lấy trung bình 200 lời gọi trên cùng đầu vào và bộ đếm của lượt đầu. CSV thô giữ từng lượt, gồm các cờ hợp lệ và timeout. CSV tổng hợp lấy mean và độ lệch chuẩn mẫu từ các lượt hợp lệ hoàn thành đúng hạn, tính gap khi $OPT>0$. Số liệu chi tiết đầy đủ cho toàn bộ 185 tệp đầu vào được lưu tại `results/summary.csv`; bảng dưới đây trích các mốc tiêu biểu trên bản tích hợp (`Release x64 /O2`):

| Bộ dữ liệu & $n$ | Thuật toán | Thời gian TB ± Std (ms) | Số phép toán TB | Độ dài tour TB / Sai lệch TB so với OPT |
| --- | --- | ---: | ---: | ---: |
| `random_euclid`, $n=11$ | Vét cạn (`BruteForce`) | $227{,}59 \pm 39{,}47$ | $138\,659\,678{,}8$ | $2\,903{,}50$ ($0{,}00\%$) |
| `random_euclid`, $n=14$ | Nhánh cận (`BranchAndBound`) | $3{,}70 \pm 3{,}35$ | $1\,706\,927{,}6$ | $3\,274{,}09$ ($0{,}00\%$) |
| `random_euclid`, $n=14$ | Held–Karp (`HeldKarp`) | $4{,}09 \pm 0{,}79$ | $1\,582\,515{,}8$ | $3\,274{,}09$ ($0{,}00\%$) |
| `random_euclid`, $n=20$ | Held–Karp (`HeldKarp`) | $505{,}52 \pm 42{,}35$ | $195\,890\,999{,}4$ | $4\,061{,}81$ ($0{,}00\%$) |
| `random_euclid`, $n=20$ | Nhánh cận (`BranchAndBound`) | $5\,393{,}64 \pm 11\,351{,}83$ | $3\,463\,316\,217{,}2$ | $4\,061{,}81$ ($0{,}00\%$) |
| `random_euclid`, $n=20$ | `2-opt` | $0{,}0045 \pm 0{,}0010$ | $1\,250{,}8$ | $4\,189{,}59$ ($+3{,}04\%$) |
| `random_euclid`, $n=20$ | `NearestNeighbor` | $0{,}0028 \pm 0{,}0015$ | $339{,}8$ | $4\,660{,}32$ ($+14{,}14\%$) |
| `random_euclid`, $n=20$ | `MST2Approx` | $0{,}0024 \pm 0{,}0012$ | $1\,621{,}0$ | $5\,095{,}75$ ($+25{,}33\%$) |
| `random_euclid`, $n=500$ | `MST2Approx` | $1{,}46 \pm 0{,}19$ | $789\,563{,}8$ | $22\,816{,}16$ (không có OPT) |
| `random_euclid`, $n=500$ | `NearestNeighbor` | $1{,}53 \pm 0{,}32$ | $188\,175{,}4$ | $20\,994{,}65$ (không có OPT) |
| `random_euclid`, $n=500$ | `2-opt` | $45{,}83 \pm 6{,}03$ | $10\,730\,165{,}8$ | $17\,251{,}61$ (không có OPT) |
| `wc_bnb`, $n=14$ | Nhánh cận (`BranchAndBound`) | $19{,}78 \pm 0{,}93$ | $17\,800\,439{,}4$ | $2\,650{,}24$ ($0{,}00\%$) |
| `wc_nn`, $n=18$ | `NearestNeighbor` / `2-opt` / `MST2Approx` | $0{,}0028$ / $0{,}0059$ / $0{,}0040$ | $264{,}0$ / $1\,297{,}2$ / $1\,364{,}2$ | $+22{,}84\%$ / $0{,}00\%$ / $0{,}00\%$ |
| `non_metric`, $n=10$ | `MST2Approx` / `NearestNeighbor` / `2-opt` | $0{,}0008$ / $0{,}0006$ / $0{,}0011$ | $414{,}6$ / $99{,}8$ / $250{,}2$ | $+28\,090{,}02\%$ / $+1\,380{,}84\%$ / $0{,}00\%$ |

### 4.2. Đồ thị so sánh thời gian & số phép toán *(TV3)*
- Chèn ảnh từ `charts/`:
  - `01_exact_time_log.png`: Thời gian thực thi nhóm chính xác (thang log) + đường lý thuyết $c \cdot n!$, $c \cdot n^2 2^n$.
  - `02_exact_ops_log.png`: Số phép toán cơ bản nhóm chính xác (thang log) + đường lý thuyết.
  - `03_approx_time.png`: Thời gian thực thi nhóm gần đúng + đường lý thuyết $c \cdot n^2$.
  - `04_approx_ops.png`: Số phép toán nhóm gần đúng + đường lý thuyết.
  - `05_solution_quality_gap.png`: Tỉ lệ sai lệch chất lượng lời giải (%) so với tối ưu $OPT$ trên $n \in [5..20]$ và so sánh độ dài tour ở $n$ lớn.
  - `06_worst_case_comparison.png`: So sánh Average-case vs Worst-case (Nhánh cận & Nearest Neighbor).

### 4.3. Biện luận kết quả *(TV3)*
*(Các số liệu thực nghiệm bên dưới được trích trực tiếp từ tệp `results/summary.csv` đo trên bản tích hợp 6 thuật toán của cả 3 thành viên).*

1. **So khớp giữa số liệu thực nghiệm và đường lý thuyết**:
   - **Nhóm Chính xác**: Trên thang log (`01_exact_time_log.png`, `02_exact_ops_log.png`), đường thực nghiệm của Vét cạn bám sát đường lý thuyết $c \cdot (n-1)!$ và đạt $227{,}59 \pm 39{,}47\text{ ms}$ ($138{,}66 \times 10^6$ phép toán) tại $n = 11$, nhanh chóng vượt ngưỡng thời gian thực tế quanh $n \approx 11\text{–}12$. Held–Karp có độ dốc ổn định theo $c \cdot n^2 \cdot 2^n$ tới $n = 20$ ($505{,}52 \pm 42{,}35\text{ ms}$ và $195{,}89 \times 10^6$ phép toán tại $n = 20$).
   - **Nhánh cận (Average vs Worst-case)**: Trên dữ liệu `random_euclid`, nhờ cận trên tham lam và sắp xếp đỉnh kề, Nhánh cận cắt tỉa hiệu quả và nhanh hơn Held–Karp về thời gian trung bình ở mốc $n = 14$ ($3{,}70\text{ ms}$ so với $4{,}09\text{ ms}$); tuy nhiên phương sai (`std`) rất lớn và từ $n = 16$ đến $n = 20$ xuất hiện bộ test khó làm thời gian trung bình tăng vọt lên $5\,393{,}64 \pm 11\,351{,}83\text{ ms}$ ($3\,463{,}32 \times 10^6$ phép toán tại $n = 20$). Trên bộ `wc_bnb` tại $n = 14$ (cụm 3 đỉnh rời rạc), số phép toán của Nhánh cận tăng gấp **$10{,}43$ lần** so với `random_euclid` ($17\,800\,439{,}4$ so với $1\,706\,927{,}6$ phép toán; thời gian tăng từ $3{,}70\text{ ms}$ lên $19{,}78\text{ ms}$) do cận dưới $2$-cạnh-nhỏ-nhất bị lỏng. Đáng chú ý, trên bộ `wc_nn` từ $n = 14$ đến $n = 20$, Nhánh cận cũng quá hạn 30 giây ($5/5$ lượt), nên Held–Karp đóng vai trò chuẩn `OPT` duy nhất hoàn thành đúng hạn trên dải này.
   - **Nhóm Gần đúng**: Cả Nearest Neighbor, MST 2-Approx và 2-opt đều có tốc độ tăng đa thức (quanh $O(n^2)$ trên `03_approx_time.png` và `04_approx_ops.png`), chạy $n = 500$ chỉ mất lần lượt **$1{,}53\text{ ms}$** (`NearestNeighbor`), **$1{,}46\text{ ms}$** (`MST2Approx`) và **$45{,}83\text{ ms}$** (`2-opt`).
2. **Nguyên nhân sai lệch giữa lý thuyết $O/\Theta$ và thời gian chạy thực tế**:
   - **Hằng số ẩn & Chi phí tổ chức dữ liệu**: Held–Karp bỏ đỉnh $0$ khỏi bitmask nên hai bảng `dp` (`double`, 8 byte) và `parent` (`int`, 4 byte) có tổng cộng $25{,}5\text{ MiB}$ ở $n = 18$ và lên tới **$114\text{ MiB}$** ở $n = 20$ ($(n-1)2^{n-1}$ trạng thái). Kích thước mảng phẳng $114\text{ MiB}$ tại $n = 20$ vượt xa dung lượng L3 Cache của CPU `i5-12450HX`, gây tăng tỉ lệ *cache miss*, khiến thời gian tăng từ $130{,}22\text{ ms}$ ($n=18$) lên $505{,}52\text{ ms}$ ($n=20$).
   - **Độ nhạy theo phân bố dữ liệu**: Phép đếm thao tác cơ bản (`OpCounter`) của Nhánh cận và số lần duyệt cải thiện của 2-opt phụ thuộc trực tiếp vào phân bố hình học của điểm đầu vào; ở $n \le 30$ chi phí đo siêu nhỏ cũng chịu ảnh hưởng nhiễu hệ điều hành dù đã lấy trung bình 200 lượt.
3. **So sánh chất lượng lời giải & Khuyến nghị lựa chọn giải thuật**:
   - **Chất lượng trên Metric TSP ($n \in [5..20]$)**: Trên `random_euclid`, `2-opt` đạt sai lệch thấp nhất (**$0{,}00\%\text{–}3{,}04\%$**, trung bình $3{,}04\%$ tại $n=20$), tiếp theo là `Nearest Neighbor` (**$6{,}13\%\text{–}22{,}45\%$**, $14{,}14\%$ tại $n=20$) và `MST 2-Approx` (**$5{,}76\%\text{–}25{,}33\%$**, luôn nằm rất xa dưới trần lý thuyết $+100\%$). Trên bộ `wc_nn` (bẫy tham lam 1D), `Nearest Neighbor` bị lệch từ **$5{,}45\%$ đến $22{,}84\%$** (đạt $22{,}23\%$ tại $n=12$ và $22{,}84\%$ tại $n=18$), trong khi cả `MST 2-Approx` và `2-opt` đều đạt sai lệch **$0{,}00\%$** trên mọi mức $n \in [6..20]$. Ở $n = 500$, `2-opt` đạt tour ngắn nhất ($17\,251{,}61$), vượt trội so với `Nearest Neighbor` ($20\,994{,}65$) và `MST 2-Approx` ($22\,816{,}16$).
   - **Ngoại lệ Non-Metric**: Khi phá vỡ bất đẳng thức tam giác (`non_metric` $n=6..10$), bảo chứng $2 \cdot \text{OPT}$ không còn hiệu lực — `MST 2-Approx` bị vọt sai lệch tới **$21\,773{,}78\%$** ($n=6$) và **$28\,090{,}02\%$** ($n=10$), còn `Nearest Neighbor` lệch tới **$2\,166{,}76\%$** ($n=6$).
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
- **TV2** dùng OpenAI Codex để hỗ trợ hiện thực và kiểm thử Held–Karp, Best Improvement 2-opt, script sinh dữ liệu, benchmark và các mục 2.2, 2.5, 4.1. Số liệu nộp bài do nhóm đo trên bản tích hợp.
- **Independent Code Review của TV2** có sử dụng ChatGPT để hỗ trợ rà soát mã nguồn, xác định ca kiểm thử bổ sung và đối chiếu kết quả kiểm thử. Bốn file lập trình TV2 đạt review.
- **Nguồn số liệu**: Toàn bộ số liệu trong `results/raw_results.csv` và `results/summary.csv` được sinh và đo trực tiếp bởi nhóm thông qua `scripts/generate_data.py` và `TSP_Project.exe --benchmark` trên cấu hình máy đã khai báo.
- **Công cụ AI đã sử dụng**: `[Ghi tên công cụ AI nhóm sử dụng, ví dụ: Antigravity / Gemini / Copilot]` — sử dụng để hỗ trợ gợi ý khung tổ chức repo, rà soát lỗi biên dịch C++17 trên Visual Studio MSVC, gợi ý cấu trúc script vẽ đồ thị `matplotlib` và chuẩn hóa định dạng Markdown báo cáo. Cả 3 thành viên cam kết đã tự kiểm chứng logic, tự giải thích được toàn bộ mã nguồn và các bước chứng minh toán học trong buổi vấn đáp.
- **Hồ sơ nộp kèm**: Mã nguồn (`TSP_Project/src/`), script sinh dữ liệu (`scripts/generate_data.py`), script vẽ đồ thị (`scripts/plot_charts.py`), tệp số liệu thô (`results/raw_results.csv`, `results/summary.csv`) và các biểu đồ (`charts/`).

### 5.4. Nguồn và công cụ sử dụng cho phần TV1

- [Đề tài tiểu luận – Phân tích và Thiết kế Thuật toán](https://docs.google.com/document/d/1EDqguxVuRcVRDv3VykFo4rRfuiDixabk/edit), các mục yêu cầu chung, Đề 2, sản phẩm nộp và tiêu chí chấm điểm.
- [Khung dự án của nhóm, phiên bản c65a35c](https://github.com/TuKhoa/DSnA2/tree/c65a35c), gồm giao diện C++17, quy ước dữ liệu và gợi ý quy dẫn trọng số 1 và 2 trong đề cương.
- R. M. Karp (1972), *Reducibility Among Combinatorial Problems*, trong *Complexity of Computer Computations*, tr. 85–103. Kết quả nền được sử dụng là tính NP-đầy đủ của bài toán chu trình Hamilton vô hướng.
- OpenAI Codex hỗ trợ đối chiếu yêu cầu, viết và kiểm tra mã TV1, xây dựng ca kiểm thử và soạn phần phân tích. Thành viên nhóm cần rà soát, tự thực hiện phép đo và giải thích được cách làm khi vấn đáp.

---

### Việc còn cần phân công và đối chiếu trước khi nộp (ghi chú nội bộ)

- [ ] **Bài luyện tập.** Phân công đủ CSES – Hamiltonian Flights, LeetCode 847 – Shortest Path Visiting All Nodes và LeetCode 943 – Find the Shortest Superstring. Đề yêu cầu ít nhất 3 bài và danh sách Đề 2 có đúng 3 bài. Hoàn thành trước khi đo.
- [ ] **Tích hợp.** Hoàn tất bốn thuật toán TV2/TV3, kiểm tra chéo cả sáu thuật toán trên cùng dữ liệu. Rà soát mã giả, chạy tay, tính đúng, thời gian, bộ nhớ và bảng tổng hợp so sánh.
- [ ] **Bộ test.** Ít nhất 8 mức kích thước, ít nhất 5 bộ dữ liệu mỗi mức, mỗi mức chạy ít nhất 5 lần. Ghi riêng mã bộ dữ liệu và lần lặp nếu chạy lặp trên một bộ. Có dữ liệu ngẫu nhiên, tốt nhất và xấu nhất nếu có, kèm mẫu nhỏ có đáp án. Dùng seed cố định, nộp cả dữ liệu đã sinh và script. Repo dùng `data/`, đề yêu cầu thư mục `tests/` trong gói nộp. Mô tả định dạng và cách đọc trong README.
- [ ] **Miền đo.** Kế hoạch Euclid của repo chỉ có 5 mức cho Vét cạn đến $n=11$ (5, 7, 9, 10, 11). Nếu cần đủ 8 mức hoàn tất riêng cho Vét cạn, có thể bổ sung 6, 8 và 12 rồi kiểm tra giới hạn thời gian. Đánh dấu các lượt quá hạn. Khảo sát nhóm chính xác từ 5 đến khoảng 20, nhóm gần đúng cả trên miền giao và ở kích thước lớn hơn.
- [ ] **Số liệu.** Hoàn thiện luồng đo, lưu CSV thô mọi lần chạy, tính trung bình và độ lệch chuẩn, ghi cấu hình máy, công cụ biên dịch và tùy chọn tối ưu. Đo cả thời gian và số phép toán, so sai lệch với OPT đã kiểm chứng trên cùng bộ dữ liệu.
- [ ] **Đồ thị.** Tạo bằng script từ CSV, xuất PNG hoặc PDF. Mỗi thuật toán cần đồ thị riêng có đường lý thuyết đã điều chỉnh hệ số, thêm đồ thị so sánh chung cả sáu. Ghi trục, đơn vị và dùng thang log khi cần. Giải thích độ lệch và giới hạn. Thiếu bộ test hoặc đồ thị sẽ mất phần chấm thực nghiệm.
- [ ] **Bàn giao.** Hoàn thiện README, báo cáo PDF 15–25 trang, bảng phân công, nguồn và kê khai AI, giới hạn và hướng mở rộng. Chuẩn bị slide PDF hoặc PPTX trình bày 10–15 phút và gói nén đủ sản phẩm. Vấn đáp cá nhân chiếm 3/10 điểm. Đề ba sao được cộng tối đa 0,5 điểm nếu hoàn thành đầy đủ, tổng tối đa 10.
