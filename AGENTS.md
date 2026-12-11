# AGENTS.md — Quy ước hỗ trợ dự án Tiểu luận TSP (Nhóm 3 thành viên)

## 1. Bối cảnh dự án & Kiến trúc luồng xử lý
- **Đề tài**: Tiểu luận Giải thuật 2 — Đề 2: Người bán hàng (Traveling Salesperson Problem - TSP).
- **Ngôn ngữ & Luồng dữ liệu**:
  1. **C++17 (Visual Studio `.sln`)**: Sinh thực thi cả **6 thuật toán TSP** trên cùng một nền tảng để so sánh công bằng, chạy kiểm thử tính đúng và chạy benchmark xuất số liệu thô ra `results/raw_results.csv` và `results/summary.csv`.
  2. **Python**: Sinh bộ dữ liệu test vào `data/` (`scripts/generate_data.py`) và đọc file CSV thô để vẽ biểu đồ vào `charts/` (`scripts/plot_charts.py`).
- **Thư mục chính**:
  - `TSP_Project/src/`: Mã nguồn C++17 (thuật toán, bộ đếm phép toán, kiểm thử, benchmark).
  - `scripts/`: Script Python sinh dữ liệu và vẽ đồ thị.
  - `data/`, `results/`, `charts/`: Lưu dữ liệu test, số liệu thô CSV và ảnh biểu đồ.
  - `docs/`, `report/`: Tài liệu phân công nhóm và khung đề cương báo cáo.

## 2. Chuẩn Interface & Bộ đếm phép toán (`OpCounter`)
- Mọi thuật toán phải tuân thủ đúng khai báo trong `TSP_Project/src/algorithms.hpp`:
  - Trả về `TSPResult` (gồm `tour`, `cost`, `ops`, `valid`, `timed_out`).
  - Nhận `const Graph& g` và `OpCounter& ops`.
- Khi hiện thực hoặc chỉnh sửa thuật toán, **bắt buộc đếm trung thực các phép toán cơ bản** qua `OpCounter`:
  - `comparisons`: phép so sánh trọng số / cận / điều kiện nhánh.
  - `assignments`: phép gán cập nhật đường đi / bảng DP / biến trạng thái.
  - `recursive_calls`: số lời gọi đệ quy (Vét cạn, Nhánh cận, DFS trên MST).
  - `extra_steps`: số nút mở rộng (Branch & Bound) hoặc số lần hoán đổi cải thiện (2-opt).
- Không được bỏ trống `OpCounter` hoặc sửa chữ ký hàm làm gãy runner benchmark/test chung.

## 3. Quy chuẩn Code dễ đọc & Chú thích phục vụ vấn đáp
- **Ưu tiên sự rõ ràng hơn tối ưu khó hiểu**: Đặt tên biến có nghĩa, tránh macro phức tạp hoặc kỹ thuật viết tắt khó giải thích.
- **Chú thích bắt buộc**: Mỗi file/hàm thuật toán phải có comment giải thích:
  - Ý tưởng chính, điều kiện dừng, và ý nghĩa từng bước biến đổi/cắt tỉa.
  - Vì sao đoạn code này gắn `ops.comparisons++` hay `ops.assignments++` ở vị trí đó.
- Mục tiêu là bất kỳ thành viên nào trong nhóm 3 người cũng đọc hiểu và giải thích được từng dòng code khi vấn đáp.

## 4. Phân vùng sở hữu file theo 3 Thành viên
Không tự ý thay đổi code thuật toán thuộc phần phụ trách của thành viên khác nếu chưa trao đổi (chỉ đọc để học chéo hoặc review qua Pull Request):
- **Thành viên 1 (TV1)**: `brute_force.cpp`, `nearest_neighbor.cpp`, `tests.cpp`, phần khung chung `common.hpp` / `io_utils.hpp`.
- **Thành viên 2 (TV2)**: `held_karp.cpp`, `two_opt.cpp`, `scripts/generate_data.py`, luồng benchmark trong `main.cpp`.
- **Thành viên 3 (TV3)**: `branch_and_bound.cpp`, `mst_approx.cpp`, `scripts/plot_charts.py`.

## 5. Quy tắc Liêm chính học thuật & Dữ liệu thật
- **Tuyệt đối không bịa đặt hoặc tự điền số liệu thực nghiệm** vào file CSV hay báo cáo. Mọi số liệu thời gian, số phép toán và sai lệch lời giải phải được đo trực tiếp từ chương trình C++ biên dịch ở chế độ **Release (`/O2`)**.
- Mọi nguồn tài liệu tham khảo và công cụ AI đã dùng để tra cứu/gợi ý phải được ghi nhận rõ vào mục kê khai trong `report/DE_CUONG_BAO_CAO.md`.
