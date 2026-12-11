# 02. Kế Hoạch Thực Hiện & Phân Công Nhiệm Vụ (Nhóm 3 Thành Viên)

Để cân bằng khối lượng code, lý thuyết và thực nghiệm, 6 thuật toán được chia đều **mỗi thành viên phụ trách 1 thuật toán chính xác + 1 thuật toán gần đúng**, đi kèm phần hạ tầng và phần báo cáo tương ứng.

---

## 1. Tóm tắt vai trò 3 thành viên

| Thành viên | Thuật toán phụ trách (Code + Báo cáo lý thuyết) | Hạ tầng & Thực nghiệm | Phần báo cáo chung phụ trách |
| :--- | :--- | :--- | :--- |
| **Thành viên 1 (TV1 — Core & Testing)** | 1. Vét cạn $O(n!)$<br>2. Láng giềng gần nhất (Nearest Neighbor) | Thiết lập Repo GitHub, `common.hpp` (`OpCounter`), `io_utils.hpp`, Bộ kiểm thử `tests.cpp` | Phát biểu hình thức bài toán, Chứng minh TSP là NP-khó & ý nghĩa kích thước test |
| **Thành viên 2 (TV2 — Data & Benchmark)** | 3. Quy hoạch động Held–Karp $O(n^2 \cdot 2^n)$<br>4. Cải thiện cục bộ 2-opt | Script sinh data `generate_data.py`, luồng `--benchmark` trong `main.cpp`, chạy đo thu CSV | Thiết kế thực nghiệm, cấu hình máy & trình biên dịch, chuẩn hóa số liệu thô |
| **Thành viên 3 (TV3 — Analysis & Plots)** | 5. Nhánh cận (Branch & Bound)<br>6. Xấp xỉ 2 dựa trên MST (MST 2-Approx) | Script Python `plot_charts.py` (thời gian, số phép toán, đường lý thuyết, sai lệch %) | Biện luận đồ thị & sai lệch lý thuyết-thực nghiệm, khuyến nghị lựa chọn thuật toán, Tài liệu tham khảo & Kê khai AI |

---

## 2. Danh sách toàn bộ công việc cần làm (Đánh số 1 → 27)

### Giai đoạn 1: Khởi tạo khung & Thống nhất chuẩn (Tuần 1)
- **[1] TV1 (Cả nhóm tham gia)**: Khởi tạo repo GitHub từ `tsp-team-repo/`, tạo nhánh `dev` và 3 nhánh cá nhân; cả 3 thành viên clone về mở thử `TSP_Project.sln` trên Visual Studio 2022 ở cấu hình `x64`.
- **[2] TV1**: Hoàn thiện/kiểm tra `common.hpp` (`Graph`, `OpCounter`, `TSPResult`) và `io_utils.hpp` (đọc ma trận từ file `.tsp`, xuất dòng CSV thô).
- **[3] TV2**: Thống nhất quy ước tên file test trong `data/` và cấu trúc cột của `results/raw_results.csv`.
- **[4] TV1**: Soạn phần **Phát biểu bài toán hình thức** (Đầu vào, Đầu ra, Ràng buộc, Metric vs General TSP, kích thước đầu vào $n, n^2$) vào `report/DE_CUONG_BAO_CAO.md`.
- **[5] TV1**: Soạn phần **Chứng minh TSP là NP-khó** (quy dẫn từ Chu trình Hamilton) và **ý nghĩa đối với kích thước test**.

### Giai đoạn 2: Hiện thực 6 giải thuật C++17 & Bộ kiểm thử (Tuần 1–2)
- **[6] TV1**: Hiện thực **Vét cạn (`brute_force.cpp`)** — cố định đỉnh xuất phát `0`, quay lui hoán vị $n-1$ đỉnh còn lại, gắn đầy đủ `OpCounter`, viết chú thích chi tiết.
- **[7] TV1**: Hiện thực **Nearest Neighbor (`nearest_neighbor.cpp`)** — chọn đỉnh chưa thăm gần nhất tại mỗi bước, gắn `OpCounter`, chú thích chi tiết.
- **[8] TV2**: Hiện thực **Held–Karp (`held_karp.cpp`)** — bảng DP `dp[mask][u]` + mảng `parent[mask][u]` để truy vết lại chu trình tối ưu, gắn `OpCounter`, chú thích chi tiết.
- **[9] TV2**: Hiện thực **2-opt (`two_opt.cpp`)** — nhận hành trình khởi tạo từ Nearest Neighbor, lặp hoán đổi 2 cạnh (đảo ngược đoạn $[i..j]$) khi giảm tổng chi phí cho tới tối ưu cục bộ, gắn `OpCounter`.
- **[10] TV3**: Hiện thực **Nhánh cận (`branch_and_bound.cpp`)** — cài đặt hàm cận dưới (Lower Bound theo tổng 2 cạnh nhỏ nhất / ma trận rút gọn), cắt tỉa nhánh khi `lower_bound >= best_cost`, ưu tiên duyệt đỉnh gần trước để sớm có cận trên tốt, gắn `OpCounter`.
- **[11] TV3**: Hiện thực **MST 2-Approx (`mst_approx.cpp`)** — tìm MST bằng thuật toán Prim $O(n^2)$, duyệt DFS preorder trên cây MST để tạo chu trình Hamilton, gắn `OpCounter`.
- **[12] TV1 (TV2 & TV3 review)**: Hoàn thiện **`tests.cpp`** (`--test`):
  - Tự kiểm tra chu trình trả về của cả 6 thuật toán (đủ $n$ đỉnh, không trùng, khép kín về `0`, tổng chi phí khớp).
  - So khớp `cost` của Vét cạn, Held–Karp và Nhánh cận phải bằng nhau tuyệt đối trên 20+ test ngẫu nhiên ($n = 4..9$).

### Giai đoạn 3: Sinh Data Test & Chạy Thực Nghiệm (Tuần 2–3)
- **[13] TV2**: Hoàn thiện `scripts/generate_data.py` theo đúng kế hoạch trong `docs/03_KE_HOACH_DATA_TEST.md` (ít nhất 8 mức Exact, 8 mức Approx, $\ge 5$ lần/mức, gồm Euclid 2D, Worst-Case cho Nhánh cận & Nearest Neighbor, và Non-Metric nhỏ).
- **[14] TV2**: Chuyển Visual Studio sang **`Release | x64`**, chạy `--benchmark` trên một máy cố định (không mở ứng dụng nặng song song), lưu toàn bộ `results/raw_results.csv` và `results/summary.csv`; ghi lại thông số phần cứng (CPU, RAM, OS, phiên bản MSVC).

### Giai đoạn 4: Vẽ Đồ Thị & Hoàn Thiện Báo Cáo (Tuần 3)
- **[15] TV3**: Hoàn thiện `scripts/plot_charts.py` vẽ các đồ thị từ CSV:
  - Thời gian thực thi (thang thường + thang log) **vẽ chồng đường lý thuyết** $c \cdot f(n)$.
  - Số phép toán cơ bản (thang log) **vẽ chồng đường lý thuyết**.
- **[16] TV3**: Vẽ biểu đồ **Chất lượng lời giải** (tỉ lệ sai lệch % so với nghiệm tối ưu $OPT$ trên miền $n \in [5..20]$ và so sánh độ dài tour ở $n$ lớn $30..500$).
- **[17] TV1**: Viết mục báo cáo **Vét cạn**: Ý tưởng, Mã giả, Ví dụ chạy tay ($n=4$), Chứng minh đúng đắn, Độ phức tạp $O, \Theta, \Omega$.
- **[18] TV1**: Viết mục báo cáo **Nearest Neighbor**: Ý tưởng, Mã giả, Ví dụ chạy tay ($n=4$), Lập luận đúng đắn + phản ví dụ không tối ưu, Độ phức tạp $O, \Theta, \Omega$.
- **[19] TV2**: Viết mục báo cáo **Held–Karp**: Ý tưởng, Mã giả, Ví dụ chạy tay ($n=4$), Chứng minh đúng đắn (quy nạp theo kích thước tập `mask`), Hệ thức truy hồi & Độ phức tạp $O, \Theta, \Omega$.
- **[20] TV2**: Viết mục báo cáo **2-opt**: Ý tưởng, Mã giả, Ví dụ chạy tay ($n=4$ hoặc $5$), Chứng minh tính hội tụ đơn điệu giảm, Độ phức tạp mỗi bước & tổng thể.
- **[21] TV3**: Viết mục báo cáo **Nhánh cận**: Ý tưởng cận dưới, Mã giả, Ví dụ chạy tay cây tìm kiếm có cắt tỉa ($n=4$), Chứng minh đúng đắn (cận dưới không vượt quá tối ưu), Độ phức tạp best/avg/worst case.
- **[22] TV3**: Viết mục báo cáo **MST 2-Approx**: Ý tưởng, Mã giả, Ví dụ chạy tay ($n=4$), Chứng minh tỉ lệ xấp xỉ $\le 2$ (với bất đẳng thức tam giác) & phản ví dụ khi Non-Metric, Độ phức tạp $O, \Theta, \Omega$.
- **[23] TV2**: Viết phần **Thiết kế thực nghiệm** trong báo cáo (mô tả dữ liệu test, cấu hình máy, cách đo thời gian và phép toán).
- **[24] TV3**: Viết phần **Biện luận kết quả thực nghiệm** (khớp/lệch lý thuyết, hằng số ẩn, cache CPU, cấp phát bộ nhớ, tỉ lệ cắt tỉa, kết luận khi nào dùng thuật toán nào).
- **[25] TV3 (Cả nhóm rà soát)**: Tổng hợp **Tài liệu tham khảo**, kê khai **công cụ AI đã dùng**, kiểm tra đủ file nộp kèm (mã nguồn, script sinh dữ liệu, file số liệu thô CSV, đồ thị).

### Giai đoạn 5: Review Chéo & Chuẩn Bị Vấn Đáp (Tuần 4)
- **[26] Cả 3 thành viên**: Đọc chéo code và báo cáo của 2 người còn lại; kiểm tra lại toàn bộ công thức, hình ảnh, trích dẫn trong `report/DE_CUONG_BAO_CAO.md` trước khi xuất bản nộp.
- **[27] Cả 3 thành viên**: Họp thử vấn đáp nội bộ — mỗi thành viên tự giải thích bằng lời từng dòng code C++ của cả 6 thuật toán và các biểu đồ thực nghiệm.

---

## 3. Hướng dẫn cụ thể từng thành viên cần làm gì ngay khi bắt đầu

### Hướng dẫn cho Thành viên 1 (TV1)
1. Tạo GitHub repository, push khung `tsp-team-repo/` lên nhánh `main` và tạo nhánh `dev`.
2. Đọc kỹ `TSP_Project/src/common.hpp` và `io_utils.hpp`.
3. Code `brute_force.cpp` và `nearest_neighbor.cpp` trên nhánh `feat/tv1-core-bf-nn`, sau đó cài đặt `tests.cpp`.
4. Chạy `TSP_Project.exe --test` để đảm bảo khung kiểm thử hoạt động tốt trước khi TV2 và TV3 merge code vào.
5. Viết phần Lý thuyết chung (Hình thức bài toán, NP-khó) + phần báo cáo của Vét cạn & Nearest Neighbor.

### Hướng dẫn cho Thành viên 2 (TV2)
1. Clone repo, checkout nhánh `feat/tv2-hk-2opt-data`.
2. Code `held_karp.cpp` và `two_opt.cpp` theo đúng chữ ký trong `algorithms.hpp` và gắn đầy đủ `OpCounter`.
3. Viết `scripts/generate_data.py` để sinh đủ bộ dữ liệu vào `data/`, chạy `TSP_Project.exe --test` để kiểm tra Held–Karp khớp 100% với Vét cạn của TV1.
4. Khi cả 6 thuật toán đã merge vào `dev`, chuyển Visual Studio sang **`Release | x64`** và chạy `TSP_Project.exe --benchmark` để thu về `results/raw_results.csv` và `results/summary.csv`.
5. Viết phần báo cáo của Held–Karp, 2-opt và Thiết kế thực nghiệm.

### Hướng dẫn cho Thành viên 3 (TV3)
1. Clone repo, checkout nhánh `feat/tv3-bnb-mst-plot`.
2. Code `branch_and_bound.cpp` và `mst_approx.cpp`, chạy `--test` kiểm tra Nhánh cận ra đúng bằng kết quả của Vét cạn/Held–Karp và MST 2-Approx có chi phí $\le 2 \times \text{OPT}$ trên dữ liệu Euclid 2D.
3. Viết `scripts/plot_charts.py` đọc `results/raw_results.csv` và `results/summary.csv` để vẽ toàn bộ biểu đồ xuất ra `charts/`.
4. Viết phần báo cáo của Nhánh cận, MST 2-Approx, Biện luận đồ thị và tổng hợp Tài liệu tham khảo + Liêm chính học thuật.
