# 04. Hướng Dẫn Liêm Chính Học Thuật & Chuẩn Bị Vấn Đáp

## 1. Quy định bắt buộc từ đề bài
1. **Nguồn tham khảo & Công cụ AI**:
   - Được phép tham khảo giáo trình, tài liệu và các công cụ AI (ChatGPT, Claude, Gemini, Copilot...) nhưng **phải ghi rõ nguồn và cách sử dụng** trong mục *Tài liệu tham khảo & Liêm chính học thuật* của báo cáo.
2. **Số liệu thực nghiệm tự đo**:
   - Mọi bảng biểu, biểu đồ trong báo cáo phải bắt nguồn từ số liệu do nhóm **tự chạy trên máy của nhóm**.
   - Hồ sơ nộp bài bắt buộc đính kèm:
     - Toàn bộ mã nguồn C++ và Python.
     - Script sinh dữ liệu (`scripts/generate_data.py`).
     - File số liệu thô (`results/raw_results.csv`, `results/summary.csv`).
3. **Vấn đáp**:
   - **Cả 3 thành viên** đều phải giải thích được **mọi dòng mã** và **mọi bước phân tích / chứng minh**, không phân biệt phần ai code.

---

## 2. Checklist ôn vấn đáp cho cả 3 thành viên

### Về Lý thuyết & Thiết kế
- [ ] Giải thích được kích thước đầu vào của TSP ($n$ đỉnh, ma trận $n \times n$ có $n^2$ phần tử).
- [ ] Trình bày được ý tưởng quy dẫn **Hamiltonian Cycle $\le_p$ TSP (quyết định)** để chứng minh TSP là NP-khó.
- [ ] Tự chạy tay được trên bảng ví dụ $n = 4$ cho từng giải thuật trong 6 giải thuật.
- [ ] Giải thích được tại sao Held–Karp có độ phức tạp $O(n^2 \cdot 2^n)$ thời gian và $O(n \cdot 2^n)$ bộ nhớ (với $n=20$: $20 \times 2^{20} \approx 2.1 \times 10^7$ trạng thái).
- [ ] Giải thích được công thức tính cận dưới của Nhánh cận và vì sao nó **không bao giờ lớn hơn chi phí tối ưu thật** (điều kiện để cắt tỉa không làm mất nghiệm đúng).
- [ ] Chứng minh được bất đẳng thức $\text{Cost}(\text{MST-Approx}) \le 2 \cdot \text{Cost}(\text{MST}) \le 2 \cdot \text{OPT}$ (dựa vào bước xóa đỉnh trùng / *shortcutting* nhờ bất đẳng thức tam giác).

### Về Mã nguồn C++17
- [ ] Giải thích được cách biểu diễn tập hợp đỉnh đã đi qua bằng **bitmask** (`mask | (1 << v)`, `mask & (1 << v)`) trong Held–Karp.
- [ ] Giải thích được cách hoán đổi cạnh trong **2-opt** (đảo ngược đoạn từ `i` đến `j` bằng `std::reverse` và công thức tính nhanh `delta` chi phí $O(1)$ thay vì cộng lại cả tour $O(n)$).
- [ ] Giải thích được cơ chế đếm phép toán `OpCounter` trong từng thuật toán.
- [ ] Giải thích được vì sao phải biên dịch ở chế độ **Release (`/O2`)** thay vì **Debug** khi đo thời gian thực thi.

### Về Thực nghiệm & Đồ thị
- [ ] Đọc được ý nghĩa của **thang log** trên đồ thị (vì sao đường hàm mũ $2^n$ hoặc giai thừa $n!$ trông gần thẳng/cong nhẹ trên trục log).
- [ ] Giải thích được vì sao **số phép toán** và **thời gian chạy** có thể lệch nhau một chút ở $n$ nhỏ hoặc giữa Held–Karp và Nhánh cận (do cache miss khi truy cập bảng DP $n \cdot 2^n$, cấp phát vector, bộ nhớ đệm CPU).
- [ ] Giải thích được đường **tỉ lệ sai lệch %**: 2-opt cải thiện mạnh ra sao so với Nearest Neighbor và MST 2-Approx.
