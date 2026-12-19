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
- Công thức truy hồi với $dp[\text{mask}][u]$:
  $$dp[\text{mask}][u] = \min_{v \in \text{mask} \setminus \{u\}} \left( dp[\text{mask} \setminus \{u\}][v] + d_{vu} \right)$$
- Ý tưởng, Mã giả, Chạy tay ($n=4$), Chứng minh quy nạp theo $|\text{mask}|$, Phân tích tổng số trạng thái $n \cdot 2^n$ → Thời gian $\Theta(n^2 \cdot 2^n)$, Bộ nhớ $\Theta(n \cdot 2^n)$.

### 2.3. Giải thuật chính xác 3: Nhánh cận (Branch & Bound) *(TV3)*
- Ý tưởng hàm cận dưới (Tổng hai cạnh nhỏ nhất tại mỗi đỉnh chia 2, hoặc ma trận rút gọn), Mã giả, Cây tìm kiếm chạy tay ($n=4$) có chỉ rõ nhánh bị cắt tỉa, Chứng minh không bỏ sót nghiệm tối ưu ($\text{LB} \le \text{Cost}$), Độ phức tạp: Best/Average phụ thuộc cắt tỉa, Worst-case $O(n!)$.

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
- Ý tưởng loại bỏ 2 cạnh cắt nhau $(a, b), (c, d)$ thay bằng $(a, c), (b, d)$ và đảo đoạn ở giữa, Mã giả, Chạy tay, Chứng minh hội tụ (mỗi bước giảm nghiêm ngặt tổng độ dài hữu hạn trạng thái), Độ phức tạp $O(n^2)$ mỗi vòng cải thiện.

### 2.6. Giải thuật gần đúng 3: Xấp xỉ 2 dựa trên MST (MST 2-Approximation) *(TV3)*
- Ý tưởng (Prim $O(n^2)$ + DFS preorder + shortcutting), Mã giả, Chạy tay ($n=4$), Chứng minh chặt chẽ tỉ lệ xấp xỉ $\text{Cost} \le 2 \cdot \text{OPT}$ khi thỏa bất đẳng thức tam giác + phản ví dụ Non-Metric, Thời gian $\Theta(n^2)$, Bộ nhớ $\Theta(n)$.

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

### Nguồn và công cụ sử dụng cho phần TV1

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
