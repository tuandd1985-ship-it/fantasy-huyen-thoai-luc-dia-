# FANTASY — CHARACTER & EQUIPMENT FINAL POLISH (đặc tả Do dán nguyên văn 2026-12-05 00:25 JST)

Qua kiểm tra hai màn hình Nhân Vật và Trang Bị trên điện thoại, bố cục đã được tách riêng đúng yêu cầu. Phong cách đồ họa hiện tại được chấp nhận. Tiếp tục hoàn thiện các chi tiết sau trước khi nghiệm thu chính thức. Đây là FINAL POLISH, không phải thiết kế lại.

## 1. Chỉnh sửa chung cho hai màn hình
- Giữ nguyên background hiện tại. Giữ nguyên hình ảnh và tỷ lệ nhân vật.
- Giảm kích thước tổng thể bệ đứng khoảng 10–15%, ưu tiên giảm chiều cao phần đế đá để thanh thoát hơn.
- Nâng biểu tượng lực chiến lên một chút, không để sát mép dưới.
- Căn chỉnh nhân vật, bệ đứng và lực chiến theo cùng một trục giữa.
- Đồng bộ nút đóng X và nút Danh sách nhân vật với phong cách xanh navy, viền vàng hiện tại.
- Avatar phải đúng nghề, giới tính và nhân vật đang chơi. Kiểm tra safe area trên iPhone landscape.

## 2. Màn hình Nhân Vật
- Giữ nguyên bố cục bốn cột hiện tại.
- Tăng nhẹ 8 ô trang bị khoảng 5–10% nếu không gây chồng lấn. Căn khoảng cách giữa các ô đồng đều.
- Còn điểm thuộc tính: nút cộng sáng rõ, dễ bấm. Hết điểm: nút cộng disabled.
- Hạn chế thông tin trùng lặp như tên, avatar và số vàng.
- Giữ HP/MP hiện tại và HP/MP tối đa vì có mục đích khác nhau.
- Kiểm tra hai nút "Trang bị" và "% theo nguồn" phía trên nhân vật: nút Trang bị dễ nhầm với menu Trang Bị bên trái — nếu chức năng là chuyển chế độ hiển thị thì đổi tên phù hợp chức năng thực tế.
- Không tự thêm chỉ số hoặc chức năng chưa tồn tại.

## 3. Màn hình Trang Bị
Giữ bố cục ba cột (menu trái / nhân vật + 8 ô ở giữa / chi tiết bên phải). Không đưa panel cộng điểm hoặc tổng chỉ số trở lại màn này.
Ô trang bị:
- 8 ô kích thước thống nhất; hai hàng dọc đối xứng qua nhân vật.
- Chọn một ô: viền vàng sáng nhẹ; chỉ một ô được chọn tại một thời điểm.
- Ô trống: hình bóng vật phẩm mờ, dễ phân biệt với ô có đồ. Ô có đồ: icon thật.
- Viền phẩm chất đúng hệ độ hiếm hiện tại. Hiển thị cấp cường hóa nếu đã cường hóa.
- Icon ô VŨ KHÍ trống theo nghề: Kiếm Sĩ = kiếm, Pháp Sư = trượng, Cung Thủ = cung. Không dùng icon kiếm mặc định cho cả ba nghề.
Panel chi tiết khi ô trống (Empty State):
- Biểu tượng lớn của loại trang bị đang chọn; tên loại trang bị; thông báo chưa trang bị.
- Danh sách vật phẩm phù hợp đang có trong túi đồ; nếu không có thì thông báo rõ ràng.
- Nút Mở Túi Đồ. Không tạo vật phẩm giả để lấp giao diện.
Panel chi tiết khi có trang bị — thứ tự hiển thị:
1. Icon 2. Tên 3. Phẩm chất 4. Cấp cường hóa 5. Cấp độ yêu cầu 6. Nghề phù hợp 7. Chỉ số cơ bản 8. Chỉ số bổ sung 9. Hiệu ứng đặc biệt nếu có 10. Lực chiến đóng góp nếu hệ thống hiện tại hỗ trợ tính toán 11. Các nút thao tác (Trang bị / Thay thế / Tháo trang bị / Cường hóa — chỉ chức năng đã triển khai thật).
So sánh trang bị: chọn vật phẩm khác cùng loại trong túi → so với món đang mặc: tăng = xanh lá + mũi tên lên; giảm = đỏ + mũi tên xuống; không đổi = trung tính. Không tính sai hoặc cộng trùng chỉ số.

## 4. Đồng bộ ngoại hình nhân vật
Khi mặc/tháo: icon trang bị cập nhật; chỉ số cập nhật; lực chiến cập nhật; dữ liệu túi cập nhật; ngoại hình nhân vật cập nhật NẾU hệ thống hiện tại có asset tương ứng. Nếu chưa có asset ngoại hình cho từng món, báo rõ giới hạn hiện tại. Không tạo overlay sai tỷ lệ, che mặt hoặc làm hỏng animation. Không làm mất chất lượng figure hiện tại.

## 5. Hiệu ứng tương tác
- Bấm ô trang bị: thu nhỏ nhẹ rồi trở lại. Chọn ô: viền vàng sáng.
- Trang bị thành công: hiệu ứng sáng ngắn. Tăng lực chiến: số lực chiến chuyển động nhẹ.
- Cộng thuộc tính: số chỉ số cập nhật rõ ràng.
- Đồng bộ với AUDIO CORE đang phát triển bằng gameplay event. Hiệu ứng không quá dài, không gây chậm thao tác.

## 6. Kiểm thử bắt buộc
TC01 chuyển Nhân Vật ↔ Trang Bị liên tục 20 lần · TC02 đủ 8 ô · TC03 trạng thái ô trống · TC04 trang bị vũ khí · TC05 thay thế vũ khí · TC06 tháo vũ khí · TC07 mặc/tháo áo giáp · TC08 cập nhật túi đồ · TC09 cập nhật chỉ số · TC10 cập nhật lực chiến · TC11 so sánh 2 vật phẩm · TC12 cộng điểm thuộc tính · TC13 hết điểm thuộc tính · TC14 đủ 6 nhân vật nam/nữ 3 nghề · TC15 đóng/mở game kiểm tra dữ liệu trang bị · TC16 không nhân đôi/mất vật phẩm · TC17 giao diện các kích thước mobile landscape · TC18 FPS khi mở 2 màn hình.
Chức năng chưa tồn tại → báo BLOCKED hoặc NOT IMPLEMENTED, không báo PASS giả.

## 7. Bảo toàn hệ thống
Không thay đổi: background, phong cách đồ họa hiện tại, hình ảnh nhân vật, animation, VFX, công thức chiến đấu, công thức lực chiến, dữ liệu nhân vật, hệ thống cấp độ, tỷ lệ rơi vật phẩm. Không viết lại toàn bộ giao diện. Không làm ảnh hưởng đến HUD FINAL POLISH và AUDIO CORE đang thực hiện.

## 8. Bàn giao
Ảnh màn Nhân Vật; ảnh Trang Bị ô trống; ảnh Trang Bị có vũ khí; ảnh so sánh 2 vật phẩm; ảnh đủ 6 nhân vật; video mặc/thay thế/tháo trang bị; báo cáo PASS/FAIL/BLOCKED; danh sách file đã sửa; link TEST. Chỉ deploy TEST. Sau nghiệm thu thành công, chốt giao diện Nhân Vật và Trang Bị để chuyển sang hạng mục gameplay tiếp theo.

## Ghi chú của Luna
- Hàng đợi: việc 21 → 22 (HUD) → 23 (Audio Phase 1) → 24 (đặc tả này). Mục 5 yêu cầu đồng bộ AUDIO CORE bằng gameplay event — làm sau việc 23 thì các hook sự kiện đã có sẵn.
- Giới hạn ngoại hình đã biết (báo Do từ trước, vẫn giữ nguyên tắc báo thật): figure trong 2 panel có lớp mặc thật (worn2) cho Áo/Giày/Mũ/Vũ Khí × phẩm; ngoài thế giới chỉ mũ hiển thị trên hero. Vòng này chỉ đồng bộ trong phạm vi asset thật sự có.
- Nút "Trang bị" phía trên nhân vật ở CharacterView là công tắc chế độ hiển thị đồ đang mặc (kèm "% theo nguồn") từ bản V2 — khi triển khai phải mở code xác nhận chức năng thật rồi đặt tên đúng chức năng đó.
