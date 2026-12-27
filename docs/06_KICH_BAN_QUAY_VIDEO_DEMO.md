# 06. Kịch Bản Quay & Hậu Kỳ Video Demo Thực Nghiệm (5–10 Phút, 1080p)

Tài liệu này mô tả kịch bản chi tiết 6 phân cảnh quay video demo thực nghiệm cho **Đề 2 — Bài toán Người bán hàng (TSP)** nhằm đáp ứng đầy đủ yêu cầu của giảng viên:
- Thời lượng: **5–10 phút** (~7–8 phút sau hậu kỳ).
- Chất lượng hình ảnh: tối thiểu **1080p (`1920×1080`)**, chữ trên terminal và biểu đồ đọc rõ ràng.
- Thuyết minh & Phụ đề: có giọng đọc **AI Voice tiếng Việt** và **phụ đề tiếng Việt** đồng bộ.
- Tính tái lập: quay trên đúng commit nộp bài trên nhánh `main`, hiển thị rõ mã commit ở đầu video; đoạn `--benchmark` chạy dài (~11 phút) được **tua nhanh 10×** kèm dòng chữ ghi rõ khoảng thời gian đã bỏ qua trên màn hình, giữ nguyên log và kết quả.

---

## Phần A. Hai cách thực hiện quay màn hình

### Cách 1: Tự động hóa quay màn hình bằng script (`auto_record_demo.py`) — *Khuyến nghị khi bạn bận*
1. Đảm bảo laptop **cắm sạc**, đã **mở khóa màn hình desktop** (không khóa `Win + L`) và tạm đặt tắt màn hình (`Screen timeout`) ở mức `30 phút` hoặc `Never` (script cũng tự gọi Win32 `SetThreadExecutionState` chống ngủ màn hình).
2. Đóng các cửa sổ riêng tư không liên quan; không chạm chuột/bàn phím trong ~13 phút quay.
3. Chạy lệnh tại thư mục `tsp-team-repo/`:
   ```powershell
   python .\scripts\auto_record_demo.py --out-dir ..\demo_build
   ```
   Script tự động mở cửa sổ Terminal phóng to chữ (`24 px`), quay toàn màn hình `1920×1080` bằng `ffmpeg gdigrab`, thực thi lần lượt 6 phân cảnh (dùng `--output-dir ..\demo_build\repro_results` để giữ sạch `git status`) và lưu `demo_raw.mp4` + `demo_raw_meta.json`.
4. Ghép AI Voice + burn-in phụ đề + tua nhanh đoạn chờ benchmark:
   ```powershell
   python .\scripts\build_demo_video.py --video ..\demo_build\demo_raw.mp4 --meta ..\demo_build\demo_raw_meta.json --out ..\demo_build\demo_final.mp4
   ```

### Cách 2: Quay thủ công bằng Windows 11 Snipping Tool + Hậu kỳ tự động
1. Trước khi bấm quay: phóng chữ terminal lên `16–18 pt`, zoom Word/CSV lên `120%`.
2. Mở **Snipping Tool** → chọn biểu tượng **Quay video** → bấm **New**, **kéo khung chọn kín toàn màn hình `1920×1080`**, tắt micro trên thanh công cụ rồi nhấn **Start**.
3. Thao tác chậm rãi theo 6 phân cảnh ở **Phần B** bên dưới (dừng `2–3 giây` ở mỗi màn hình kết quả), sau đó bấm **Stop** và lưu file `.mp4` sang ổ **`D:`** (ví dụ `demo_raw.mp4`).
4. Chạy `build_demo_video.py` với cờ `--fast-forward <giây_bắt_đầu>-<giây_kết_thúc>:10` để tự tua nhanh, lồng AI Voice và chèn phụ đề.

---

## Phần B. Kịch bản 6 phân cảnh (khớp `docs/video_narration.json`)

| Cảnh | Mục tiêu theo đề bài | Thao tác hiển thị trên màn hình | Thời lượng sau dựng |
| :---: | :--- | :--- | :---: |
| **1** | **Giới thiệu ngắn & Mã commit** *(Mục 1, tối đa 1 phút)* | Chạy `git log -1 --oneline` và `git status` hiển thị mã commit nộp bài sạch trên `main`; nêu khái quát bài toán TSP (NP-khó) và 6 giải thuật (3 chính xác + 3 gần đúng). | `~0:50` |
| **2** | **Môi trường & Cài đặt** *(Mục 2)* | Hiển thị CPU `i5-12450HX`, RAM `12 GB`, Windows 11, trình biên dịch MSVC C++17 & Python 3.14; lướt qua `README.md` và chạy `msbuild TSP_Project.sln /p:Configuration=Release /p:Platform=x64`. | `~1:00` |
| **3** | **Chạy thực nghiệm chính** *(Mục 3)* | Chạy `python .\scripts\generate_data.py` (`185` tệp `.tsp`) → `.\x64\Release\TSP_Project.exe --test` (`275 passed, 0 failed`) → `.\x64\Release\TSP_Project.exe --benchmark` *(tua nhanh `10×` phần chờ timeout `wc_nn`, hiện banner ghi rõ mốc thời gian bỏ qua)* → `python .\scripts\plot_charts.py` (`15` biểu đồ PNG). | `~2:30` |
| **4** | **Kết quả trong báo cáo** *(Mục 4)* | Hiển thị `results/summary.csv` đối chiếu nhanh mốc `random_euclid n=20` và `n=500`, mở báo cáo `BAO_CAO_TIEU_LUAN_TSP.pdf` lướt qua các bảng `4.2–4.4` và các biểu đồ `07`, `01`, `05`, `15`. | `~1:25` |
| **5** | **Mở rộng & Điểm thưởng** *(Mục 6)* | Trình bày thuật toán tùy chọn **MST 2-Approx**, đối chiếu trường hợp xấu nhất (`wc_bnb` tăng `10,43×`, `wc_nn`) và ngoại lệ `non_metric` (`+28.090%`) trên `Hình 4.14–4.15`; lướt qua thư mục `practice/` và 3 ảnh AC (`CSES 1690`, `LC 847`, `LC 943`). | `~1:20` |
| **6** | **Kết thúc & Gói nộp** | Hiển thị cấu trúc thư mục nộp và đường dẫn `url.txt` chuẩn bị chia sẻ. | `~0:25` |

---

## Phần C. Checklist nộp video
- [ ] Kiểm tra lại `demo_final.mp4`: độ phân giải `1920×1080`, thời lượng nằm gọn trong `5–10 phút`, tiếng AI Voice rõ, phụ đề không che mất dòng log quan trọng, mã commit hiển thị rõ ở đầu video.
- [ ] Tải `demo_final.mp4` lên **Google Drive** hoặc **OneDrive**, bật quyền **Bất kỳ ai có đường liên kết đều có thể xem (Viewer)** (hoặc chia sẻ trực tiếp cho GVHD Dương Thái Bảo).
- [ ] Dán đường dẫn vừa tạo vào tệp `url.txt` ở thư mục gốc của repo/gói nộp.
