# Hướng Dẫn & Kịch Bản Quay Video Demo Thực Nghiệm (5–10 Phút, Chuẩn Nộp Bài)

Tài liệu này mô tả kịch bản **6 phân cảnh** (tổng thời lượng thành phẩm **~6–7 phút** sau khi tua nhanh **10x** đoạn chờ benchmark) nhằm chứng minh toàn bộ số liệu trong báo cáo được sinh ra trực tiếp từ đúng mã nguồn và commit đã nộp.

---

## 1. Quy chuẩn kỹ thuật bắt buộc
- **Độ phân giải**: Tối thiểu `1920x1080` (`1080p`), chữ trên terminal lớn (`Consolas 34px` đậm, `UTF-8` sạch), không che khuất chữ.
- **Vùng quay 2 màn hình**: Khóa `ffmpeg gdigrab` chỉ thu **Màn hình 1** (`offset_x=0, offset_y=0, video_size=1920x1080, draw_mouse=0`). Không thu âm hệ thống/micro nên trao đổi Discord trên Màn hình 2 hoàn toàn không ảnh hưởng.
- **Mã commit**: Hiển thị `git log -1 --oneline` và `git status -s` ở đầu video trên đúng commit nộp bài.
- **Giọng đọc & Phụ đề**: Ghép 100% **một giọng nam AI duy nhất (`vi-VN-NamMinhNeural`)** kèm phụ đề burn-in `.ass` ở vùng đáy và tệp `.srt` rời. Các thuật ngữ tiếng Anh được phiên âm riêng trong trường `tts` của [video_narration.json](video_narration.json) còn phụ đề `sub` giữ chuẩn tên học thuật.
- **Tua nhanh minh bạch**: Đoạn benchmark dài (~10 phút) được tua nhanh **10x** (~62 giây), giữ nguyên toàn bộ log và gắn nhãn `[TUA NHANH 10x] Bo qua cho thuc nghiem: ...` ở góc trên màn hình.
- **Không lưu rác trong repo**: Mọi tệp tạm & video xuất nằm tại `..\demo_build\` bên ngoài `tsp-team-repo`.

---

## 2. Cấu trúc 6 phân cảnh (`~6 phút 40 giây` sau tua 10x)

| Cảnh | Mốc | Nội dung hiển thị trên màn hình (`DISPLAY1`) | Lời thoại chính |
|---|---|---|---|
| **1** | `~28s` | `git log -1 --oneline`, `git status -s`, tóm tắt đề tài NP-khó & 6 giải thuật | Chào thầy, giới thiệu mã commit nộp bài & bài toán TSP |
| **2** | `~22s` | Cấu hình máy đo, cấu trúc kho mã & biên dịch `Release \| x64` qua `MSBuild` | Môi trường đo thực tế & build tối ưu tốc độ |
| **3** | `~105s` | Sinh `185` tệp `.tsp` -> `--test` (`275 passed`) -> `--benchmark` (tua **10x**) -> `15` biểu đồ PNG | Quy trình tái lập thực nghiệm & giải thích tua nhanh 10x |
| **4** | `~139s` | Terminal bảng `summary.csv` + trình chiếu `slide_viewer.py` (Bảng 2.1 lý thuyết trang 7, Hình 4.1, 4.2, 4.5, 4.15, Bảng 4.3/4.4 trang 22) | Tóm tắt lý thuyết độ phức tạp & phân tích kết quả thực nghiệm |
| **5** | `~94s` | Terminal `non_metric`, `wc_bnb`, `wc_nn` + trình chiếu Hình 4.14 (`non_metric`/`wc_nn`), Bảng 4.5 trang 26, 3 ảnh AC (`CSES 1690`, `LC 847`, `LC 943`) | Phân tích phá vỡ bảo chứng `2·OPT`, bẫy tham lam & 3 bài AC |
| **6** | `~14s` | Terminal tổng kết repo sạch & mã commit (giữ nguyên tới sau khi `ffmpeg` dừng quay) | Khẳng định tính khớp giữa mã nguồn, báo cáo và kết thúc |

---

## 3. Lệnh chạy tự động hoàn chỉnh

```powershell
# Bước 1: Tự động quay Màn hình 1 (1920x1080) với trình chiếu slide_viewer.py
python .\scripts\auto_record_demo.py --out-dir ..\demo_build

# Bước 2: Hậu kỳ 1 giọng nam duy nhất + tua nhanh 10x + phụ đề .ass/.srt
python .\scripts\build_demo_video.py --video ..\demo_build\demo_raw.mp4 --meta ..\demo_build\demo_raw_meta.json --out ..\demo_build\demo_final.mp4
```

Sau khi xem lại `..\demo_build\demo_final.mp4`, tải lên Google Drive hoặc OneDrive (quyền xem cho giảng viên) và dán liên kết vào `url.txt` ở thư mục gốc repo.
