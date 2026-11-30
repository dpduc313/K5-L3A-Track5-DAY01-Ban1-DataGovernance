# Bản đồ vai trò cho hai bảng của CaseCo · Ban1

Bản đồ này làm theo bước 3 của handout 06, cho bảng doanh thu theo kênh và bảng dữ liệu chuyến đi trong Hồ sơ CaseCo ở handout 01. Thuật ngữ luật lấy từ handout 08 về Luật Dữ liệu 60/2024 và handout 09 về Luật Bảo vệ dữ liệu cá nhân 91/2025.

| | Bảng doanh thu theo kênh | Bảng dữ liệu chuyến đi |
|---|---|---|
| Owner (một chức danh) | Giám đốc Tài chính | Giám đốc Vận hành |
| Steward | Trưởng nhóm Phân tích kinh doanh. Người này giữ định nghĩa "doanh thu theo kênh" và quy tắc tổng hợp. | Product Owner của ứng dụng đặt xe. Người này giữ định nghĩa các trường và quy tắc ghi bản ghi khi chuyến kết thúc. |
| Custodian | Kỹ sư trưởng Data Engineering, người chạy khâu xử lý. | Kỹ sư trưởng Data Engineering, người lưu bảng trong kho và quản lý quyền truy cập. |
| Consumer | Ban điều hành và Giám đốc Marketing, xem số qua dashboard. | Khối Vận hành và nhóm Phân tích kinh doanh. Đối tác bảo hiểm chưa là consumer cho tới khi CaseCo có căn cứ hợp lệ để cung cấp dữ liệu. |
| Thuật ngữ Luật Dữ liệu tương ứng (chủ sở hữu, chủ quản) | CaseCo là chủ sở hữu dữ liệu theo Điều 3 khoản 14. Giám đốc Tài chính quyết thay mặt CaseCo. Bảng này không có chủ quản bên ngoài. Data Engineering vận hành nội bộ theo yêu cầu, gần nghĩa chủ quản ở Điều 3 khoản 13. | CaseCo là chủ sở hữu dữ liệu theo Điều 3 khoản 14. Hành khách là chủ thể dữ liệu theo Điều 3 khoản 12 và không phải vai trò quản trị. |
| Vai trò theo Luật 91/2025, nếu là dữ liệu cá nhân | Luật 91/2025 không áp dụng nếu bảng chỉ có doanh thu tổng hợp theo kênh và ngày, không xác định được người cụ thể (Điều 2 khoản 1). Nhóm cần kiểm lại các nguồn đầu vào của bảng. | CaseCo là bên kiểm soát và xử lý dữ liệu cá nhân theo Điều 2 khoản 9, vì CaseCo quyết định mục đích và trực tiếp xử lý dữ liệu. Bảng có tên, số điện thoại, điểm đón và điểm trả của hành khách. Điểm đón và điểm trả là dữ liệu vị trí theo Điều 31. Nếu CaseCo cung cấp dữ liệu cho đối tác bảo hiểm, CaseCo cần sự đồng ý của hành khách theo Điều 15 khoản 2 điểm b. Nhóm chưa xếp dữ liệu này vào loại cơ bản hay nhạy cảm, vì cần tra danh mục trong nghị định. |
| Dữ liệu này của ai? | CaseCo. | CaseCo nắm giữ dữ liệu và quyết định cách dùng. Dữ liệu phản ánh hành khách, và hành khách có quyền theo Luật 91/2025. |
| Ai được dùng, vào mục đích gì? | Ban điều hành dùng để quyết ngân sách. Marketing dùng để phân bổ chi tiêu theo kênh. Nhóm Phân tích kinh doanh dùng để làm dashboard. | Khối Vận hành dùng để điều phối và xử lý khiếu nại. Nhóm Phân tích kinh doanh dùng để tính doanh thu. Mọi mục đích phải nằm trong phạm vi hành khách đã đồng ý theo Điều 9 khoản 2 điểm a. |
| Thế nào là đúng? | Tổng doanh thu các kênh theo tháng khớp sổ cái kế toán, lệch không quá 0,5%. Ngưỡng 0,5% là giả định của nhóm. Mọi nguồn phải nạp đủ trước khi dashboard cập nhật. | Mỗi chuyến đã kết thúc có đúng một bản ghi. Bản ghi có đủ điểm đón, điểm trả, thời gian và giá. Giá khớp bảng giá cước của ngày đó. |
| Hỏng thì ai sửa, ai ký? | Data Engineering sửa lỗi nạp. Nhóm Phân tích kinh doanh sửa cách tổng hợp. Giám đốc Tài chính ký số đã sửa trước khi Ban điều hành dùng lại. | Đội ứng dụng đặt xe sửa lỗi ghi. Data Engineering sửa lỗi lưu. Giám đốc Vận hành ký. Nếu dữ liệu cá nhân bị lộ, CaseCo phải thông báo vi phạm theo Điều 23 Luật 91/2025. |
| Câu nào nhóm chưa trả lời được? | Khi dashboard báo một kênh giảm bất thường, như vụ giảm 18%, ai được quyền treo số đó trước khi Ban điều hành dùng nó để cắt ngân sách? | CaseCo có được cung cấp dữ liệu chuyến đi cho đối tác bảo hiểm không, dựa trên sự đồng ý nào, và ai ở CaseCo ký quyết định đó? Ai ký thông báo vi phạm theo Điều 23? |

## Tự kiểm trước khi nộp

- [x] Không ô owner nào ghi tên một phòng ban.
- [x] Data Engineering không là owner của bảng nào.
- [x] Bảng chuyến đi có ghi vai trò theo Luật 91/2025.
- [x] Hành khách (chủ thể dữ liệu) không bị ghi là một vai trò quản trị.
- [x] Dòng cuối có ít nhất một câu: câu chưa trả lời được là chỗ cần governance.
