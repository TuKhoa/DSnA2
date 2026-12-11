# Tiểu Luận Giải Thuật 2 — Đề 2: Người Bán Hàng (TSP)

Repo làm việc chung cho **nhóm 3 thành viên** thực hiện đề tài **Người bán hàng (Traveling Salesperson Problem - TSP)** theo chuẩn **Visual Studio C++17** (hiện thực & đo đạc 6 giải thuật) kết hợp **Python** (sinh dữ liệu test & vẽ đồ thị).

---

## 1. Cấu trúc thư mục

```text
tsp-team-repo/
├── AGENTS.md                   # Quy ước ngắn gọn cho thành viên & trợ lý AI
├── README.md                   # Hướng dẫn cài đặt, build, workflow Git
├── TSP_Project.sln             # Visual Studio 2022 Solution (ISO C++17)
├── TSP_Project/
│   ├── TSP_Project.vcxproj
│   └── src/                    # Mã nguồn C++17 (6 thuật toán, test, benchmark)
├── docs/                       # Tài liệu tổng quan yêu cầu, phân công, data test, vấn đáp
├── report/                     # Đề cương chi tiết báo cáo (Markdown + LaTeX math)
├── scripts/                    # Script Python sinh dữ liệu & vẽ đồ thị
├── data/                       # Các file bộ test sinh từ generate_data.py
├── results/                    # File CSV số liệu thô & bảng tổng hợp từ C++
└── charts/                     # Ảnh đồ thị PNG xuất từ plot_charts.py
```

---

## 2. Tài liệu bắt buộc đọc trước khi bắt đầu

1. [Tổng quan yêu cầu đề bài](docs/01_TONG_QUAN_YEU_CAU.md) — Toàn bộ yêu cầu chung + Đề 2 + quy trình C++ → CSV → Python.
2. [Kế hoạch & Phân công 27 công việc](docs/02_KE_HOACH_VA_PHAN_CONG.md) — Danh sách đánh số từ 1 đến 27 và nhiệm vụ chi tiết của TV1, TV2, TV3.
3. [Kế hoạch thiết kế Data Test](docs/03_KE_HOACH_DATA_TEST.md) — Các mức kích thước $n$, dữ liệu ngẫu nhiên Euclid 2D, Worst-Case và Non-Metric.
4. [Hướng dẫn Liêm chính học thuật & Vấn đáp](docs/04_HUONG_DAN_VAN_DAP_LIEM_CHINH.md) — Hồ sơ nộp kèm và checklist ôn vấn đáp.
5. [Đề cương Báo cáo](report/DE_CUONG_BAO_CAO.md) — Khung báo cáo chuẩn để 3 thành viên điền nội dung.

---

## 3. Hướng dẫn nhanh Build & Chạy thực nghiệm

### Bước 1: Sinh dữ liệu test (Python)
Cài đặt thư viện nếu chưa có:
```bash
pip install numpy pandas matplotlib
```
Chạy script sinh dữ liệu:
```bash
python scripts/generate_data.py
```

### Bước 2: Mở & Biên dịch bằng Visual Studio (C++17)
1. Mở file `TSP_Project.sln` bằng **Visual Studio 2022** (hoặc mới hơn).
2. Chọn cấu hình:
   - Khi lập trình & kiểm thử: có thể dùng `Debug | x64`.
   - **Khi chạy đo thời gian thực nghiệm (BẮT BUỘC)**: chuyển thanh công cụ sang **`Release | x64`** (bật tối ưu `/O2`). Không bao giờ lấy số liệu thời gian ở chế độ `Debug`.
3. Chạy kiểm thử tính đúng:
   ```cmd
   x64\Release\TSP_Project.exe --test
   ```
4. Chạy benchmark xuất số liệu thô CSV:
   ```cmd
   x64\Release\TSP_Project.exe --benchmark
   ```

### Bước 3: Vẽ đồ thị từ số liệu thô (Python)
```bash
python scripts/plot_charts.py
```

---

## 4. Quy ước Git cho nhóm 3 thành viên
- `main`: Luôn chứa bản ổn định, build thành công.
- `dev`: Nhánh tích hợp chung.
- Mỗi thành viên làm trên nhánh riêng: `feat/tv1-core-bf-nn`, `feat/tv2-hk-2opt-data`, `feat/tv3-bnb-mst-plot`.
- Pull từ `dev` trước khi mở Pull Request mới; review chéo ít nhất 1 thành viên còn lại trước khi merge.
