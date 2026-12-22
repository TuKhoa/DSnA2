# 03. Kế Hoạch Thiết Kế Data Test & Đo Đạc Thực Nghiệm

Tài liệu này quy định chuẩn dữ liệu đầu vào và quy trình đo đạc để đáp ứng **100% yêu cầu mục 3 (Thực nghiệm và vẽ đồ thị)** và **yêu cầu riêng của Đề 2**.

---

## 1. Yêu cầu đề bài về Data Test
- Sinh dữ liệu test với **ít nhất 8 mức kích thước** đầu vào.
- Gồm cả **dữ liệu ngẫu nhiên** và **dữ liệu ứng với trường hợp xấu nhất (nếu có)**.
- Mỗi mức kích thước chạy **ít nhất 5 lần**, tính **trung bình (mean)** và **độ lệch chuẩn (std)**.
- Với Đề 2:
  - Giải thuật chính xác thử nghiệm với $n$ từ $5$ đến khoảng $20$.
  - Giải thuật gần đúng thử nghiệm với $n$ lớn hơn.
  - Bắt buộc so sánh thêm **chất lượng lời giải (tỉ lệ sai lệch so với tối ưu)**.
- Phải **nộp kèm script sinh dữ liệu** và **file số liệu thô**.

---

## 2. Cấu trúc các bộ dữ liệu test (Datasets)

### Bộ 1: Dữ liệu Ngẫu nhiên Euclid 2D (`random_euclid`) — Dữ liệu chính
- **Cách sinh**: Chọn ngẫu nhiên $n$ thành phố có tọa độ $(x_i, y_i) \in [0, 1000]^2$ theo phân phối đều. Khoảng cách giữa thành phố $i$ và $j$ là khoảng cách Euclid làm tròn thành số thực hoặc số nguyên (`double`, chính xác tới 2 chữ số hoặc giữ nguyên `double`):
  $$d(i, j) = \sqrt{(x_i - x_j)^2 + (y_i - y_j)^2}$$
- **Tính chất**: Đồ thị đầy đủ, vô hướng (đối xứng $d(i, j) = d(j, i)$) và **thỏa bất đẳng thức tam giác** ($d(i, k) \le d(i, j) + d(j, k)$) → dùng công bằng cho **tất cả 6 thuật toán** (bao gồm MST 2-Approx).
- **Các mức kích thước ($n$)**:
  - **Nhóm Chính xác (10 mức $\ge 8$)**: `n = 5, 7, 9, 10, 11, 12, 14, 16, 18, 20`
    - *Vét cạn $O((n-1)!)$*: chạy từ `n = 5` đến `n = 11` (tại $n=12$, $(11)! \approx 3.99 \times 10^7$ phép thử bắt đầu rất chậm; thiết lập `timeout = 30s` để ghi nhận giới hạn thực tế mà không treo máy).
    - *Nhánh cận*: chạy từ `n = 5` đến `n = 20` (có `timeout = 30s` cho các test khó).
    - *Held–Karp $O(n^2 2^n)$*: chạy đầy đủ từ `n = 5` đến `n = 20` để lấy **giá trị tối ưu chuẩn ($OPT$)**.
  - **Nhóm Gần đúng — Miền giao đối chiếu tối ưu (10 mức)**: Chạy cả 3 thuật toán gần đúng (NN, 2-opt, MST 2-Approx) trên chính bộ `n = 5, 7, 9, 10, 11, 12, 14, 16, 18, 20` để tính trực tiếp:
    $$\text{Gap (\%)} = \frac{\text{Cost}_{\text{approx}} - \text{OPT}}{\text{OPT}} \times 100\%$$
  - **Nhóm Gần đúng — Miền kích thước lớn (8 mức $\ge 8$)**: `n = 30, 50, 100, 150, 200, 300, 400, 500` để đo thời gian thực thi và số phép toán trên quy mô lớn.
- **Số lần chạy mỗi mức**: **5 file độc lập** (`run = 1..5`), `seed = 1000 * n + run` để tái lập hoàn toàn.

### Bộ 2. Dữ liệu có chủ đích để khảo sát hiệu năng (`worst_case`)

1. **Dữ liệu phân cụm cho Nhánh cận (`wc_bnb`)**
   - **Kích thước** `n = 5, 7, 9, 10, 11, 12, 13, 14` (8 mức, mỗi mức 5 lần).
   - Xếp tối đa 3 đỉnh quanh mỗi tâm cụm, trong bán kính 2. Các tâm nằm trên đường tròn bán kính 450. Cạnh ngắn trong cụm có thể làm cận dưới dựa trên hai cạnh nhỏ nhất đánh giá thấp chi phí nối giữa các cụm. Mức độ ảnh hưởng còn phụ thuộc vào vị trí đỉnh, cận trên ban đầu và thứ tự duyệt. Dùng số nút mở rộng, thời gian và số lượt timeout để đối chiếu với `random_euclid` ở các kích thước chung.
2. **Dữ liệu một chiều cho Nearest Neighbor (`wc_nn`)**
   - **Kích thước** `n = 6, 8, 10, 12, 14, 16, 18, 20` (8 mức, mỗi mức 5 lần).
   - Đặt đỉnh 0 tại gốc và các đỉnh còn lại luân phiên hai phía. Độ lớn tọa độ tăng với hệ số từ 1,8 đến 1,95. Cách bố trí này khuyến khích Nearest Neighbor đổi phía nhiều lần và có thể làm tour dài hơn tối ưu. Tour tối ưu trên một trục có chi phí bằng hai lần khoảng cách giữa hai đầu mút. Đánh giá mức sai lệch bằng Gap so với OPT trên từng bộ.

Các tên `wc_bnb` và `wc_nn` được dùng để nhận diện nhóm dữ liệu trong CSV. Mức độ khó được đánh giá bằng kết quả đo trên các bộ đã sinh.

### Bộ 3: Bộ minh họa Non-Metric (`non_metric`) — Minh họa giới hạn MST 2-Approx
- **Kích thước**: `n = 6, 8, 10` (mỗi mức 5 lần).
- **Cách sinh**: Ma trận đối xứng vi phạm bất đẳng thức tam giác (đa số cạnh nhỏ $1..5$, nhưng một số cạnh nối trực tiếp có trọng số rất lớn $1000$).
- **Mục đích thực nghiệm**: Chứng minh thực tế rằng khi **không thỏa bất đẳng thức tam giác**, bước *shortcutting* của MST 2-Approx có thể đi qua cạnh $1000$, làm sai lệch vượt xa ngưỡng $2 \times \text{OPT}$, trong khi Held–Karp / Vét cạn vẫn tìm đúng đường tối ưu.

---

## 3. Định dạng File Input (`.tsp`) & File Output (`.csv`)

### Định dạng file test trong `data/`
Mỗi file `.tsp` dùng định dạng ma trận khoảng cách đơn giản để C++ đọc cực nhanh và đồng nhất cho cả Euclid 2D lẫn Non-Metric:
```text
# dataset_type n run_id seed is_metric
random_euclid 10 1 10001 1
10
0.0000 342.1500 ...
342.1500 0.0000 ...
...
```
Tên file có dạng `<dataset_type>_n<ba chữ số>_r<run_id>.tsp`. Sau dòng chú thích tùy chọn là dòng metadata, dòng kích thước và đúng $n$ dòng ma trận. Script sinh **185 file** từ 37 nhóm, mỗi nhóm 5 seed. Đường chéo bằng 0, trọng số hữu hạn, không âm và đối xứng. Benchmark kiểm tra thêm bất đẳng thức tam giác với dung sai tương đối cho bộ metric và yêu cầu có ít nhất một vi phạm ở bộ non-metric. File thiếu, dư hoặc không khớp metadata làm benchmark dừng trước khi ghi CSV.

### Định dạng file số liệu thô `results/raw_results.csv`
```csv
dataset_type,n,run_id,algorithm,cost,optimal_cost,gap_percent,time_ms,comparisons,assignments,recursive_calls,extra_steps,valid,timed_out
```
- **Lưu ý đo thời gian cho $n$ nhỏ**: Với các thuật toán nhanh như Nearest Neighbor / 2-opt ở $n \le 20$, thời gian một lần chạy có thể $< 0.01$ ms. Chương trình C++ có thể lặp nội bộ $K$ lần (ví dụ $K = 200$ hoặc $1000$ khi $n \le 30$) rồi chia trung bình để `time_ms` chính xác mà vẫn giữ nguyên `OpCounter` của 1 lần chạy.

Chạy benchmark từ thư mục có `data/`. Runner bình quân 200 lời gọi đối với heuristic ở $n\le30$, ghi thời gian bằng mili giây và lấy `OpCounter` của lượt đầu. Có thể dùng `--benchmark --output-dir <thu_muc>` cho từng lượt đo. Runner yêu cầu thư mục đích chưa chứa CSV kết quả nào và kiểm tra khởi động cả sáu solver trước khi đo. Khi TV1 còn ở nhánh riêng, dùng bản tích hợp với TV1 để chạy kiểm thử và benchmark.

### Định dạng file tổng hợp `results/summary.csv`

```csv
dataset_type,n,algorithm,total_runs,valid_runs,timed_out_runs,invalid_runs,time_ms_mean,time_ms_std,ops_mean,ops_std,cost_mean,cost_std,gap_mean_pct,gap_std_pct
```

Giữ nguyên các tên thuật toán `BruteForce`, `HeldKarp`, `BranchAndBound`, `NearestNeighbor`, `TwoOpt`, `MST2Approx` để script TV3 nhận diện. Mỗi dòng tổng hợp cùng bộ dữ liệu, kích thước và thuật toán. `valid_runs` đếm các tour hợp lệ hoàn thành trong thời hạn. Những lượt timeout hoặc không hợp lệ được ghi trong CSV thô và loại khỏi mean/std. Std là độ lệch chuẩn mẫu. Mean trống khi thiếu mẫu và std trống khi có dưới hai mẫu. Tổng phép toán là tổng bốn trường `OpCounter`. Gap chỉ tính khi OPT dương và có nghiệm hợp lệ, hoàn thành trong thời hạn. CSV thô dùng `-1` cho trường chưa xác định và cờ `valid`, `timed_out` để phân biệt trạng thái.

## 4. Chạy benchmark chính thức bằng Visual Studio

1. Trên máy nhóm chọn để đo, mở `TSP_Project.sln` của bản tích hợp đủ sáu thuật toán bằng Visual Studio có bộ công cụ MSVC v143. Chọn **Release | x64**. Trong **Project Properties > C/C++ > Optimization**, xác nhận **Maximize Speed (/O2)** rồi chọn **Build > Rebuild Solution**. [Tùy chọn tối ưu hóa của MSVC](https://learn.microsoft.com/en-us/cpp/build/reference/o1-o2-minimize-size-maximize-speed?view=msvc-170)
2. Mở PowerShell tại thư mục chứa `TSP_Project.sln`. Chạy lệnh dưới đây để sinh bộ 185 file, kiểm thử và đo vào một thư mục kết quả mới. Nếu Visual Studio dùng đường dẫn đầu ra khác, thay `$exe` bằng đường dẫn `TSP_Project.exe` trong Build Output của **Release | x64**.

   ```powershell
   $exe = '.\x64\Release\TSP_Project.exe'
   $runDir = Join-Path 'results' ('official-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))

   python scripts/generate_data.py
   if ($LASTEXITCODE -ne 0) { throw 'Sinh dữ liệu thất bại.' }

   & $exe --test
   if ($LASTEXITCODE -ne 0) { throw 'Kiểm thử thất bại.' }

   & $exe --benchmark --output-dir $runDir
   if ($LASTEXITCODE -ne 0) { throw "Benchmark báo lỗi. Kiểm tra CSV và thông báo trong $runDir." }
   ```

3. Giữ cùng một máy và cấu hình build trong suốt lượt đo. Ghi mã commit, CPU, RAM, phiên bản Windows, Visual Studio và phiên bản MSVC từ Build Output hoặc `cl /Bv` trong Developer PowerShell. Lưu cả `raw_results.csv` và `summary.csv` trong thư mục kết quả của lượt đo.
4. Với đủ lịch đo, đối chiếu **925 dòng dữ liệu thô** và **185 dòng tổng hợp**, không tính dòng tiêu đề. Kiểm tra cờ `valid`, `timed_out` và số mẫu trước khi dùng mean/std để vẽ biểu đồ. Các lượt timeout vẫn nằm trong CSV thô. Chuyển `summary.csv` của lượt đo đã xác nhận cho TV3.
