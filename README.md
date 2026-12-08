# STLab03 – Unit Testing & Assertions (EduParking)

Dự án thực hành kiểm thử đơn vị (Unit Testing) tự động bằng **Python + Pytest** trên môi trường **Google Colab** cho hệ thống quản lý bãi giữ xe **EduParking** (bao phủ đầy đủ 12 Requirements).

---

## 1. Cấu trúc thư mục Repository

```text
├── 23110008_VuongThiHongDao_STLab03.ipynb   # Google Colab Notebook đã chạy và lưu đầy đủ output
├── 23110008_VuongThiHongDao_STLab03.pdf     # Báo cáo tổng hợp kết quả kiểm thử, Defect, Problem Solving & Interview
├── parking_app.py                     # Mã nguồn ứng dụng EduParking (phiên bản v2 đã sửa lỗi)
├── parking_app_v1.py                  # Mã nguồn ứng dụng EduParking gốc (phiên bản v1 chứa lỗi làm bằng chứng)
├── test_functions.py                  # Bộ unit test cho Phần A: các hàm thuần (REQ-01 đến REQ-05)
├── test_lot.py                        # Bộ unit test cho Phần B: lớp có state ParkingLot (REQ-06 đến REQ-12)
├── test_report.py                     # Công cụ tự động chạy pytest, đo coverage và xuất báo cáo đa định dạng
├── reports/
│   ├── v1/                            # Kết quả Test Report lần 1 trên bản gốc v1 (57 PASS, 8 FAIL)
│   └── v2/                            # Kết quả Regression Test Report trên bản đã sửa v2 (65 PASS, 0 FAIL)
└── README.md                          # Hướng dẫn cấu trúc và cách tái hiện quy trình chạy trên Google Colab
```

---

## 2. Hướng dẫn tái hiện quy trình chạy trên Google Colab (Từ môi trường sạch)

Để tái hiện toàn bộ quá trình từ cài đặt thư viện, chạy unit test lần 1 (`v1`), vá lỗi, chạy kiểm thử hồi quy (`v2`) đến kiểm thử đột biến (`Mutant Testing`), thực hiện tuần tự các bước sau:

### Bước 1: Mở Notebook trên Google Colab
1. Truy cập [https://colab.research.google.com](https://colab.research.google.com).
2. Chọn **File --> Upload notebook** và tải lên file `23110008_VuongThiHongDao_STLab03.ipynb` từ repository này (hoặc mở trực tiếp từ GitHub trên Colab).

### Bước 2: Chạy tuần tự các Cell từ trên xuống dưới
Nhấn `Shift + Enter` (hoặc **Runtime --> Run all**) để chạy lần lượt từng bước sau:

1. **Cell 1 – Chuẩn bị môi trường & thư mục làm việc:**
   - Cài đặt các thư viện cần thiết: `pytest`, `pytest-cov`, `pytest-html`, `openpyxl`, `matplotlib`, `pandas`.
   - Khởi tạo thư mục làm việc độc lập và tắt sinh file cache (`PYTHONDONTWRITEBYTECODE=1`).
2. **Cell 2 – Khai báo danh mục 12 Requirements:**
   - Khởi tạo từ điển `REQUIREMENTS` (`REQ-01` đến `REQ-12`) để phục vụ việc lập bảng truy vết (Traceability Matrix).
3. **Cell 3 – Tạo mã nguồn ứng dụng gốc (`parking_app.py` v1):**
   - Ghi nội dung ứng dụng EduParking phiên bản v1 (chưa sửa lỗi) ra file `parking_app.py`.
4. **Cell 4 & Cell 5 – Tạo bộ Unit Test (`test_functions.py` & `test_lot.py`):**
   - Ghi 2 file kiểm thử tự động bao phủ **65 test cases** (13 Positive, 21 Negative, 31 Edge) theo chuẩn **Arrange – Act – Assert (AAA)**, sử dụng `setup_method` để đảm bảo tính độc lập (isolation) và `@pytest.mark.parametrize`.
5. **Cell 6 – Chạy `pytest -v` kiểm tra chi tiết từng test case:**
   - Thực thi lệnh `!{sys.executable} -m pytest -p no:cacheprovider -v test_functions.py test_lot.py` để quan sát kết quả từng test case (`57 passed, 8 failed` trên bản v1).
6. **Cell 7 – Tạo công cụ xuất báo cáo (`test_report.py`) & Xuất Test Report lần 1 (`reports/v1`):**
   - Chạy `build_report("EduParking v1", ...)` để xuất tự động `test_report.xlsx`, `dashboard.html`, `pytest_report.html`, `test_execution.csv`, `junit.xml`, `coverage.json` và biểu đồ `chart.png` vào thư mục **`reports/v1`**.
7. **Cell 8 – Lưu bản cũ (`parking_app_v1.py`) & Áp dụng bản sửa lỗi (`v2`):**
   - Sao lưu bản gốc thành `parking_app_v1.py`, sau đó vá 4 lỗi logic trong `parking_app.py` (tại các hàm `parked_hours`, `can_enter`, `check_in`, `check_out`).
8. **Cell 9 – Chạy Regression Testing & Xuất Test Report lần 2 (`reports/v2`):**
   - Chạy lại toàn bộ 65 test cases trên `parking_app.py` v2, xuất báo cáo vào **`reports/v2`** (`65/65 PASS`, `100% Line & Branch Coverage`) và hiển thị bảng so sánh `v1` vs `v2`.
9. **Cell 10 – Kiểm thử đột biến (Mutant Testing) trên bản v2:**
   - Tạo 6 bản mã nguồn bị làm hỏng có chủ đích (`M1` đến `M6`) trong thư mục tạm và chạy lại bộ test để xác nhận cả **6/6 mutant đều bị tiêu diệt (`Killed = True`)**.
10. **Cell 11 – Nén thư mục báo cáo (`reports`):**
    - Đóng gói toàn bộ kết quả trong `reports/v1` và `reports/v2` thành file `.zip` để tải về máy.

---

## 3. Tóm tắt kết quả đạt được

| Phiên bản | Executed | PASS | FAIL | BLOCKED | Pass Rate | Req Covered | Line Coverage | Branch Coverage |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **EduParking v1** | 65 | 57 | 8 | 0 | 87.7% | 12/12 | 100.0% | 100.0% |
| **EduParking v2** | 65 | 65 | 0 | 0 | **100.0%** | **12/12** | **100.0%** | **100.0%** |

- **Số lỗi phát hiện trên v1:** 4 lỗi gốc trong mã nguồn (gây ra 8 test case `FAIL` ở `REQ-02`, `REQ-06`, `REQ-09`, `REQ-10`, `REQ-12`).
- **Chất lượng bộ test (Mutant Testing):** **6/6 mutant bị tiêu diệt (100%)**.
