# Báo cáo nhóm · Mổ xẻ một sự cố

- **Nhóm:** Ban1
- **Thành viên:** Đậu Phúc Đức, Võ Công Minh, Trương Việt Công
- **Ca được giao:** Tàu sao Hỏa (Mars Climate Orbiter, NASA, 1999)

> [!TIP]
> **Viết theo lối "không đổ lỗi"** (blameless): tìm quyết định và quy trình còn thiếu, không tìm người để trách. Ghi chức danh, không ghi tên người.

## Tóm tắt cho lãnh đạo (viết sau cùng, tối đa 3 câu)

Người đọc chỉ đọc phần này vẫn phải biết chuyện gì xảy ra và cần làm gì. Đưa kết luận lên đầu, chi tiết để ở dưới.

- **Kết luận:** Tàu mất ngày 23/9/1999 vì không ai quyết định đưa sai lệch quỹ đạo, đã thấy từ tháng 4/1999, vào quy trình xử lý bất thường chính thức, còn lỗi dùng lbf·s thay cho N·s chỉ là nguyên nhân kỹ thuật.
- **Con số đáng chú ý nhất:** Thiệt hại trực tiếp là 125 đến 327,6 triệu USD, và đội điều hướng vận hành đã thấy sai lệch khoảng 5 tháng trước khi xác định ra lỗi.
- **Đề nghị:** Giám đốc vận hành sứ mệnh phê duyệt phép kiểm tra tự động file dữ liệu xả mô-men động lượng (file AMD) theo hợp đồng dữ liệu, trước khi tàu đổ bộ Mars Polar Lander (MPL) tới sao Hỏa vào tháng 12/1999 (tr.6).

## Dòng thời gian

Từ lúc lỗi bắt đầu đến lúc được phát hiện và xử lý. Khoảng cách giữa "bắt đầu" và "phát hiện" là thời gian phát hiện; ghi rõ nó.

| Ngày | Sự kiện | Ai thấy hoặc làm (chức danh) | Nguồn (tệp, dòng) |
|---|---|---|---|
| 11/12/1998 | Lỗi bắt đầu. Tàu được phóng, và phần mềm SM_FORCES của nhà thầu xuất xung lực theo lbf·s. | Đội phần mềm small forces của nhà thầu | tr.6, tr.16 |
| 12/1998 đến 4/1999 | File AMD lỗi định dạng nên đội điều hướng vận hành chưa dùng được. Đội này dựa vào email báo của nhà thầu. | Kỹ sư điều hướng vận hành | tr.17, tr.18 |
| 4/1999 | Đội điều hướng vận hành bắt đầu dùng được file AMD và thấy dữ liệu bất thường trong vòng một tuần. Đội chỉ trao đổi việc này qua email. | Kỹ sư điều hướng vận hành | tr.18; D3, D4 |
| Mùa xuân và mùa hè 1999 | Các lời giải quỹ đạo lệch nhau. Đội điều hướng vận hành chỉ báo cáo không chính thức, và không ai giải quyết các sai lệch này. | Kỹ sư điều hướng vận hành | tr.13 |
| 15/9/1999 | Đội điều hướng vận hành thực hiện lần hiệu chỉnh quỹ đạo thứ tư (TCM-4), nhắm cận điểm 226 km. | Đội điều hướng vận hành | tr.13 |
| 15/9 đến 23/9/1999 | Cận điểm ước tính giảm còn 150 đến 170 km, rồi còn 110 km một giờ trước khi tàu vào quỹ đạo. Cận điểm thấp nhất tàu chịu được là 80 km. Hai đội chỉ bàn miệng về lần hiệu chỉnh thứ năm (TCM-5) và không thực hiện nó. | Đội vận hành tàu, đội điều hướng vận hành | tr.13, tr.19 |
| 23/9/1999 | Đội vận hành tàu mất tín hiệu lúc 09:04:52 UTC, khi tàu vào quỹ đạo sao Hỏa. | Đội vận hành tàu | D6; tr.13 |
| 29/9/1999 | Được phát hiện. Đội điều hướng vận hành tìm ra rằng độ thay đổi vận tốc (ΔV) do các lực nhỏ gây ra bị tính thấp 4,45 lần, vì file AMD ghi lbf·s. | Kỹ sư điều hướng cùng kỹ sư tàu | tr.14 |
| 10/11/1999 | Được xử lý. Ban điều tra sự cố công bố báo cáo giai đoạn I, kèm khuyến nghị cho tàu MPL. | Chủ tịch Ban điều tra sự cố | D7; tr.6, tr.7, tr.8 |

**Thời gian phát hiện** là khoảng 9,5 tháng, tính từ lúc lỗi bắt đầu ngày 11/12/1998 đến ngày 29/9/1999. Nếu tính từ lúc đội điều hướng vận hành thấy dữ liệu bất thường vào tháng 4/1999, thời gian phát hiện là khoảng 5 tháng.

## Phần A · Phiếu mổ xẻ

Mã D1 đến D7 là dữ kiện của ca trong bản web của lab, chép nguyên văn ở cuối báo cáo. "tr.X" là trang X của báo cáo gốc của NASA, có link ở Phụ lục.

| # | Câu hỏi | Trả lời | Bằng chứng (tệp, ngày, dòng) |
|---|---|---|---|
| 1 | Tóm tắt sự cố trong một câu | Phần mềm mặt đất của nhà thầu xuất xung lực theo lbf·s thay vì N·s như đặc tả yêu cầu, đội điều hướng vận hành thấy sai lệch quỹ đạo từ tháng 4/1999 nhưng chỉ bàn qua email, và không ai ra quyết định chính thức nào trước khi tàu mất ngày 23/9/1999. | D7; tr.6 |
| 2 | Lỗi gì tồn tại? | File AMD do phần mềm SM_FORCES của nhà thầu xuất ra ghi xung lực theo lbf·s. Đặc tả giao tiếp phần mềm (Software Interface Specification, SIS) yêu cầu N·s. Phần mềm điều hướng đọc số đó như N·s, nên tính tác động lên quỹ đạo thấp đi 4,45 lần. | D1, D2; tr.16 |
| 3 | Ai đã thấy, khi nào? | Đội điều hướng vận hành (operations navigation team) thấy dữ liệu bất thường trong file AMD vào tháng 4/1999, trong vòng một tuần sau khi bắt đầu dùng được file. Đội này trao đổi với nhà thầu qua email. | D3, D4; tr.18 |
| 4 | Quyết định nào đã không được ra? | Không ai quyết định biến sai lệch trong file AMD thành một bất thường chính thức. Quyết định đó gồm ba việc: mở phiếu trong quy trình báo cáo sự cố, bất ngờ, bất thường (Incident, Surprise, Anomaly, viết tắt ISA), giao một người chịu trách nhiệm đóng phiếu, và cấm chốt quỹ đạo tiếp cận sao Hỏa khi phiếu còn mở. Chuỗi ba bước dừng ở bước 3. | D5; tr.22 ("the team relied on e-mail to solve problems, instead of formal problem resolution processes such as the Incident, Surprise, Anomaly (ISA) reporting procedure") |
| 5 | Vai trò nào lẽ ra phải ra quyết định đó (owner, steward, custodian, consumer)? Ghi một chức danh và lý do | Owner, với chức danh Giám đốc vận hành sứ mệnh (Mission Operations Manager). Người giữ chức danh này chịu trách nhiệm giải trình cho dữ liệu quỹ đạo dùng để ra lệnh điều khiển tàu. Người này có quyền mở phiếu ISA, giao việc và quyết thực hiện TCM-5. Đội điều hướng vận hành là consumer. Đội thấy lỗi nhưng không có quyền quyết. Đội phần mềm của nhà thầu là custodian. Đội này vận hành file nhưng không quyết file nào được dùng. | tr.19 ("A request to perform a TCM-5 was discussed verbally shortly before the MOI onboard procedure was initiated, but was never executed"; "The criticality to perform TCM-5 was not fully understood") |
| 6 | Gần với kiểu hỏng nào trong 5 kiểu? Dấu hiệu nào lẽ ra đo được từ trước? | Kiểu 2, Chính sách không ai thực thi. SIS đã quy định N·s, và quy trình ISA đã có. Không ai buộc nhà thầu tuân SIS, và không ai buộc đội điều hướng vận hành dùng ISA. Một số thành viên còn không biết ISA dùng để làm gì. Dấu hiệu đo được từ trước là tỉ lệ giữa ΔV của mỗi lần xả mô-men tính từ file AMD và ΔV do tàu tự tính rồi gửi về. Tỉ lệ đúng phải gần bằng 1. Tỉ lệ thực tế là 1 chia 4,45, khoảng 0,22. Dấu hiệu thứ hai là phần dư Doppler lệch về một phía suốt mùa xuân và mùa hè 1999 mà không có phiếu ISA nào. | tr.13 (phần dư Doppler "noted but only informally reported"); tr.14 (hệ số 4,45); tr.24 ("Some members of the MCO team did not recognize the purpose and the use of the ISA") |
| 7 | Thiệt hại theo 3 loại: trực tiếp, làm lại, cơ hội bị lỡ (ước đoán ghi khoảng và giả định) | Thiệt hại trực tiếp là 125 đến 327,6 triệu USD. IEEE Spectrum ghi 125 triệu USD cho tàu quỹ đạo. Guinness World Records ghi 327,6 triệu USD cho cả dự án, gồm tàu quỹ đạo và tàu MPL. Báo cáo gốc không ghi số tiền, nên nhóm lấy 125 triệu USD làm mức thấp.<br>Chi phí làm lại là 0,4 đến 1,8 triệu USD. Nhóm giả định Ban điều tra sự cố và việc rà soát lại đơn vị, giao diện cho tàu MPL cần 20 đến 40 kỹ sư làm 2 đến 3 tháng, với đơn giá 10.000 đến 15.000 USD mỗi người mỗi tháng.<br>Cơ hội bị lỡ không quy ra tiền. NASA mất vệ tinh thời tiết liên hành tinh đầu tiên và mất trạm chuyển tiếp liên lạc cho tàu MPL. Tàu MPL phải dùng tàu Mars Global Surveyor để chuyển tiếp thay. | D6; tr.11; số tiền: [IEEE Spectrum](https://spectrum.ieee.org/why-the-mars-probe-went-off-course), [Guinness World Records](https://www.guinnessworldrecords.com/world-records/101255-most-expensive-metric-imperial-conversion-error) |

### Chuỗi ba bước

| Bước | Có hay không | Cụ thể | Bằng chứng |
|---|---|---|---|
| 1 · Lỗi tồn tại | Có | File AMD ghi xung lực theo lbf·s, trong khi SIS yêu cầu N·s. | D1, D2; tr.16 |
| 2 · Có người thấy lỗi | Có | Đội điều hướng vận hành thấy dữ liệu bất thường từ tháng 4/1999 và trao đổi qua email. | D3, D4; tr.18 |
| 3 · Một quyết định chính thức được ra | Không | Không ai đưa vấn đề vào quy trình xử lý bất thường chính thức (ISA), nên không có quyết định chính thức nào. | D5; tr.22 |

## Phần B · Thẻ kiểm soát

Theo hướng dẫn của giảng viên trên lớp, mỗi nhóm làm 1 thẻ.

### Thẻ 1

| Mục | Nội dung |
|---|---|
| Tên kiểm soát | Hợp đồng dữ liệu và kiểm tra schema |
| Đặt ở đâu | Điểm hai hệ thống trao đổi số liệu, tức nơi file AMD đi từ nhà thầu sang đội điều hướng vận hành. Báo cáo gốc ghi rằng quy trình kiểm soát giao diện ở chỗ này "was not completed or was completed with insufficient rigor" (tr.25). |
| Ngưỡng hoặc điều kiện | Mỗi file AMD nhà thầu gửi phải khớp hoàn toàn với hợp đồng dữ liệu lập từ SIS. File phải dùng đơn vị N·s, đủ trường và đúng định dạng. ΔV tính từ file không được lệch quá 10% so với ΔV tàu tự gửi về. Ngưỡng 10% là giả định của nhóm. Nếu file sai một điều kiện, hệ thống chặn file và không nạp nó vào phần mềm điều hướng. |
| Người ký (một chức danh) | Giám đốc vận hành sứ mệnh |
| Tự động thế nào | Mỗi lần nhận file AMD, hệ thống so file với hợp đồng trước khi nạp vào phần mềm điều hướng. Nếu file sai, hệ thống chặn file, chuyển file vào vùng cách ly (quarantine), và cùng lúc gửi cảnh báo tới kênh của đội điều hướng vận hành và tới người ký. Nếu file khớp, hệ thống nạp file như bình thường. Người ký duyệt mọi thay đổi hợp đồng qua pull request. |
| Bằng chứng để lại | Log kiểm tra của từng lần chạy, ghi thời gian, tên file, kết quả đạt hay bị chặn và lý do. Danh sách file bị cách ly và cách xử lý từng file. Lịch sử pull request duyệt thay đổi hợp đồng dữ liệu. |
| Đáng làm không (chi phí × số lần chạy so với xác suất × thiệt hại; giả định) | Chi phí dựng là 30.000 đến 60.000 USD, với giả định 2 kỹ sư làm 1 đến 2 tháng, đơn giá 15.000 USD mỗi người mỗi tháng. Chi phí chạy là khoảng 1 USD mỗi lần cho 300 đến 600 file AMD trong 9,5 tháng bay, với giả định có 1 đến 2 lần xả mô-men mỗi ngày. Tổng vế chi phí là khoảng 30.300 đến 60.600 USD. Vế rủi ro bằng xác suất 1% đến 5% nhân thiệt hại 125 triệu USD ở câu 7, tức **1,25 đến 6,25 triệu USD**. Xác suất là giả định của nhóm cho một lỗi giao diện làm mất tàu trong một sứ mệnh. Vế rủi ro thấp nhất vẫn lớn hơn vế chi phí cao nhất khoảng 20 lần, nên kiểm soát này đáng làm. |

## Đề xuất của nhóm

Kiểm soát nhóm đề cử là "rẻ nhất mà vẫn chặn được sự cố", và lý do (một đoạn ngắn):

Nhóm đề cử Thẻ 1, phép kiểm tra hợp đồng dữ liệu tại điểm nhận file AMD. Đây là kiểm soát rẻ nhất trong chuỗi vì SIS đã có sẵn, và chỉ cần chuyển SIS thành phép so tự động chạy mỗi lần nhận file. Thẻ chặn lỗi ở bước 1 của chuỗi ba bước, nên không phải chờ có người thấy lỗi và có người ra quyết định. Theo phép tính ở Thẻ 1, vế rủi ro thấp nhất vẫn lớn hơn vế chi phí cao nhất khoảng 20 lần.

| Việc cần làm | Chủ trì (một chức danh) | Hạn | Ưu tiên (cao, vừa, thấp) |
|---|---|---|---|
| Lập hợp đồng dữ liệu cho file AMD từ SIS, gồm đơn vị N·s, định dạng và khoảng giá trị hợp lý | Giám đốc vận hành sứ mệnh | 24/11/1999 | cao |
| Bật kiểm tra tự động tại điểm nhận file, chặn và cách ly file sai | Lead Data Engineer | 01/12/1999 | cao |
| Ban hành quy định mỗi sai lệch quỹ đạo vượt ngưỡng phải có phiếu ISA trong 24 giờ, và chỉ Giám đốc vận hành sứ mệnh được đóng phiếu | Giám đốc vận hành sứ mệnh | 01/12/1999 | vừa |

Nhóm tính các hạn từ ngày công bố báo cáo gốc, 10/11/1999, để kịp trước khi tàu MPL tới sao Hỏa.

## Phụ lục · Dữ kiện của ca, mã D1 đến D7

Nhóm chép nguyên văn các dữ kiện này từ bản web của lab (`docs/lab/lab-ngay-1.html`, ca Tàu sao Hỏa). Báo cáo gốc là NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10/11/1999, https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf. Số trang "tr.X" trong báo cáo này là số in ở chân trang của bản PDF đó.

| Mã | Dữ kiện |
|---|---|
| D1 | Phần mềm mặt đất của nhà thầu xuất dữ liệu xung lực theo đơn vị Anh (lbf·s). |
| D2 | Đặc tả giao tiếp giữa hai hệ thống yêu cầu đơn vị hệ mét (N·s). |
| D3 | Theo báo cáo, sai lệch đã được nhận thấy từ tháng 4/1999, nhiều tháng trước khi tàu mất. |
| D4 | Những người nhận thấy sai lệch trao đổi với nhau qua email. |
| D5 | Vấn đề không được đưa vào quy trình xử lý bất thường chính thức, nên không có quyết định chính thức nào. |
| D6 | Con tàu bị mất khi tiến vào quỹ đạo sao Hỏa. |
| D7 | Ban điều tra của NASA công bố báo cáo giai đoạn I ngày 10/11/1999. |

Nguồn ngoài cho số tiền thiệt hại:

- IEEE Spectrum, *Why the Mars probe went off course*, https://spectrum.ieee.org/why-the-mars-probe-went-off-course.
- Guinness World Records, *Most expensive metric-imperial conversion error*, https://www.guinnessworldrecords.com/world-records/101255-most-expensive-metric-imperial-conversion-error.
