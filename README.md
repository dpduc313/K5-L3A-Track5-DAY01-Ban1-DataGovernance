# K5-L3A-Track5-DAY01-Ban1-DataGovernance
Track 5 Day 01 - Data Governance - nhom Ban1

## Cách chạy lab mở rộng

1. **Chuẩn bị môi trường và dữ liệu:**
   - Cần có bản clone đề bài tại thư mục `_assignment/` (thư mục này đã được đưa vào `.gitignore`).
   - Cài đặt các gói phụ thuộc cần thiết:
     ```bash
     pip install -r requirements.txt
     ```
   - Chuẩn bị dữ liệu mô phỏng CaseCo:
     ```bash
     python _assignment/scripts/prepare_data.py
     ```

2. **Chạy notebook:**
   - Mở JupyterLab hoặc Jupyter Notebook:
     ```bash
     jupyter lab
     ```
   - Mở và chạy notebook `lab/ban1_lab_mo_rong.ipynb` để khám phá các bằng chứng dữ liệu, xuất các mẫu timeline/vai trò/FAM, và hoàn thành các ô phân tích của nhóm (các ô gắn tag `nhom-dien`).

3. **Kiểm tra báo cáo trước khi nộp:**
   - Kiểm tra tính đầy đủ về mặt hình thức của thư mục báo cáo:
     ```bash
     python tools/check_report.py capstone/Ban1
     ```

4. **Kiểm thử nghiệm thu (evals):**
   - Chạy bộ kiểm thử tự động để kiểm tra các hàm và ràng buộc:
     ```bash
     python -m pytest tests -q
     ```
