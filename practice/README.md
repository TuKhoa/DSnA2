# Thư Mục Mã Nguồn 3 Bài Luyện Tập (CSES & LeetCode)

Thư mục này chứa lời giải **C++17** độc lập, có chú thích đầy đủ và bộ kiểm thử cục bộ cho 3 bài luyện tập được gợi ý trong **Đề 2 — Bài toán Người bán hàng (TSP)**.

## Danh sách file
- `cses_1690_hamiltonian_flights.cpp`: Lời giải **CSES 1690 — Hamiltonian Flights** (Bitmask DP đếm số đường đi).
- `lc_847_shortest_path_visiting_all_nodes.cpp`: Lời giải **LeetCode 847 — Shortest Path Visiting All Nodes** (Multi-source BFS trạng thái `(mask, u)`).
- `lc_943_find_the_shortest_superstring.cpp`: Lời giải **LeetCode 943 — Find the Shortest Superstring** (Held–Karp + truy vết `parent`).
- `test_practice.cpp`: Bộ kiểm thử tự động đối chiếu ví dụ chuẩn và vét cạn hoán vị cho cả 3 bài.

---

## Cách biên dịch & chạy test cục bộ (Windows / MSVC)

Mở **x64 Native Tools Command Prompt for VS** tại `tsp-team-repo\practice\` và chạy:

```powershell
# 1. Kiểm tra file CSES biên dịch độc lập
cl /EHsc /O2 /std:c++17 /utf-8 cses_1690_hamiltonian_flights.cpp /Fe:cses_1690.exe

# 2. Chạy bộ kiểm thử chéo cả 3 bài
cl /EHsc /O2 /std:c++17 /utf-8 /DPRACTICE_TEST_HARNESS test_practice.cpp /Fe:test_practice.exe
.\test_practice.exe
```

---

## Cách copy nộp thủ công lên CSES & LeetCode

1. **CSES 1690 (`https://cses.fi/problemset/task/1690`)**:
   - Copy **toàn bộ nội dung** file `cses_1690_hamiltonian_flights.cpp`, chọn ngôn ngữ **C++17**, dán vào ô nộp bài và bấm **Submit**.
2. **LeetCode 847 (`https://leetcode.com/problems/shortest-path-visiting-all-nodes/`)**:
   - Chọn ngôn ngữ **C++**, copy phần từ dòng `class Solution {` đến hết `};` trong `lc_847_shortest_path_visiting_all_nodes.cpp` (hoặc copy cả file cũng hợp lệ trên LeetCode) rồi dán vào trình soạn thảo và bấm **Submit**.
3. **LeetCode 943 (`https://leetcode.com/problems/find-the-shortest-superstring/`)**:
   - Chọn ngôn ngữ **C++**, copy phần `class Solution { ... };` trong `lc_943_find_the_shortest_superstring.cpp`, dán vào trình soạn thảo và bấm **Submit**.
4. Sau khi đạt **Accepted**, chụp màn hình kết quả của từng bài để chèn vào **Mục 5.2** trong file Word [BAO_CAO_TIEU_LUAN_TSP.docx](../report/BAO_CAO_TIEU_LUAN_TSP.docx).
