# 01. Tổng Quan Yêu Cầu Tiểu Luận — Đề 2: Người Bán Hàng (TSP)

Tài liệu này tổng hợp đầy đủ mọi yêu cầu từ đề bài (**Yêu cầu chung cho mọi đề** + **Đề 2: Người bán hàng (TSP) ★★★**) để cả 3 thành viên nắm chính xác những gì phải hoàn thành.

---

## 1. Mô tả đề tài (Đề 2 — Người bán hàng / TSP)
- Cho $n$ thành phố và ma trận khoảng cách $D$ kích thước $n \times n$.
- Người bán hàng xuất phát từ một thành phố, đi qua mỗi thành phố còn lại **đúng một lần** rồi quay về thành phố xuất phát.
- **Mục tiêu**: Tìm hành trình (chu trình Hamilton) có **tổng độ dài nhỏ nhất**.
- **Bài luyện tập tham khảo trong đề**:
  - CSES – *Hamiltonian Flights*
  - LeetCode 847 – *Shortest Path Visiting All Nodes*
  - LeetCode 943 – *Find the Shortest Superstring*

---

## 2. Yêu cầu chi tiết theo 4 phần

### Phần A. Thiết kế và Phân tích lý thuyết
1. **Phát biểu bài toán hình thức**:
   - Nêu rõ **Đầu vào**, **Đầu ra**, **Ràng buộc**.
   - Chỉ rõ **kích thước đầu vào** được đo bằng gì: số thành phố $n$ (số đỉnh) và kích thước ma trận khoảng cách $n^2$ (số phần tử).
2. **Tính NP-khó (yêu cầu riêng Đề 2)**:
   - Trình bày vì sao TSP là bài toán **NP-khó** (quy dẫn từ bài toán Chu trình Hamilton NP-đầy đủ).
   - Nêu **ý nghĩa đối với kích thước test**: không có thuật toán đa thức cho lời giải tối ưu ($P \ne NP$ giả định), thời gian bùng nổ theo giai thừa/hàm mũ nên thuật toán chính xác chỉ chạy được với $n$ nhỏ (khoảng $n \le 20$), còn $n$ lớn bắt buộc dùng giải thuật gần đúng/heuristic.
3. **Thiết kế 6 giải thuật** (Đề 2 yêu cầu 3 chính xác + 2 gần đúng + 1 tùy chọn):
   - **Giải thuật chính xác**:
     1. Vét cạn (Brute Force): $O(n!)$ (hoặc $O((n-1)!)$ khi cố định đỉnh xuất phát).
     2. Quy hoạch động Held–Karp: $O(n^2 \cdot 2^n)$.
     3. Nhánh cận (Branch and Bound).
   - **Giải thuật gần đúng**:
     4. Tham lam láng giềng gần nhất (Nearest Neighbor).
     5. Cải thiện cục bộ 2-opt (Local Search 2-opt).
     6. *(Tùy chọn)* Xấp xỉ 2 dựa trên cây bao trùm nhỏ nhất (MST 2-Approximation, áp dụng khi khoảng cách thỏa bất đẳng thức tam giác).
   - **Với mỗi giải thuật, bắt buộc trình bày đủ**:
     - Ý tưởng thuật toán.
     - Mã giả (Pseudocode).
     - Ví dụ chạy tay trên một bộ dữ liệu nhỏ (ví dụ $n = 4$ hoặc $n = 5$).
     - Chứng minh (hoặc lập luận chặt chẽ) tính đúng đắn (với heuristic: chứng minh trả về chu trình hợp lệ, tính hội tụ/tỉ lệ xấp xỉ $\le 2$ của MST, và nêu phản ví dụ không tối ưu của NN/2-opt).
     - Phân tích độ phức tạp thời gian và bộ nhớ: lập hệ thức truy hồi/tổng, giải và biểu diễn theo $O, \Theta, \Omega$.

### Phần B. Hiện thực mã nguồn (C++17 trên Visual Studio)
- **Thống nhất ngôn ngữ**: Toàn bộ **6 giải thuật** đều viết bằng **C++17** trong cùng `TSP_Project.sln` (Visual Studio) để so sánh công bằng trên cùng một trình biên dịch (MSVC Release `/O2`).
- **Kết hợp Python vẽ đồ thị**: Chương trình C++ xuất toàn bộ kết quả đo đạc ra file CSV thô (`results/raw_results.csv`), sau đó script Python đọc CSV để vẽ đồ thị. Cách làm này hoàn toàn hợp lệ vì mọi giải thuật đều chạy và đo bằng cùng một ngôn ngữ C++.
- **Chú thích & Kiểm thử**:
  - Mã nguồn có chú thích rõ ràng.
  - Có bộ kiểm thử tính đúng (`--test`): so khớp nghiệm tối ưu giữa 3 thuật toán chính xác trên nhiều test ngẫu nhiên nhỏ, và kiểm tra tính hợp lệ của chu trình trên mọi thuật toán.

### Phần C. Thực nghiệm và Vẽ đồ thị
- **Dữ liệu test**:
  - Ít nhất **8 mức kích thước** đầu vào (với Đề 2: chính xác từ $n = 5$ đến khoảng $20$; gần đúng với $n$ lớn hơn, đồng thời có miền giao để so sánh với tối ưu).
  - Gồm **dữ liệu ngẫu nhiên** và **dữ liệu trường hợp xấu nhất (nếu có)**.
- **Đo đạc**:
  - Mỗi mức kích thước chạy **ít nhất 5 lần**, lấy **trung bình (mean)** và **độ lệch chuẩn (std)**.
  - Ghi rõ **cấu hình máy** (CPU, RAM, OS), **ngôn ngữ**, **trình biên dịch & cấu hình tối ưu** (MSVC C++17 Release `/O2`).
  - Đo **cả hai**: **thời gian thực thi** và **số phép toán cơ bản** (phép so sánh, phép gán, số lời gọi đệ quy...).
  - Yêu cầu riêng Đề 2: So sánh **chất lượng lời giải** — tính **tỉ lệ sai lệch so với tối ưu** $\frac{\text{Cost} - \text{OPT}}{\text{OPT}} \times 100\%$.
- **Vẽ đồ thị & Biện luận**:
  - Vẽ đồ thị thời gian và số phép toán theo $n$; **vẽ chồng đường lý thuyết** (nhân hằng số $c$ phù hợp) lên số liệu thực nghiệm.
  - Dùng **thang log** cho giải thuật hàm mũ/giai thừa hoặc khi các đường chênh lệch nhiều bậc.
  - Biện luận: kết quả có khớp lý thuyết không, vì sao lệch (hằng số ẩn, bộ nhớ đệm/cache, cấp phát bộ nhớ, cắt tỉa nhánh cận...), giải thuật nào nên dùng trong tình huống nào.

### Phần D. Liêm chính học thuật & Hồ sơ nộp bài
- Được tham khảo tài liệu và công cụ AI nhưng **phải ghi rõ nguồn**.
- **Mọi thành viên** (cả 3 người) phải giải thích được **mọi dòng mã** và **mọi bước phân tích** khi vấn đáp.
- Số liệu thực nghiệm phải do **nhóm tự đo**; **nộp kèm**: mã nguồn, **script sinh dữ liệu**, **file số liệu thô** (CSV), đồ thị và báo cáo.
