# FANTASY — COMBAT POWER HUD (đặc tả Do dán 2026-12-05 18:02)

Bổ sung hệ thống hiển thị lực chiến trực tiếp trên màn hình chơi game.

## 1. Hiển thị lực chiến ngoài bản đồ
- Đặt ngay dưới thanh HP/MP và phía trên thanh nhiệm vụ.
- Sử dụng biểu tượng lực chiến cánh vàng, nền đỏ hiện tại trong màn hình Nhân Vật.
- Tạo phiên bản HUD nhỏ gọn, không che khuất bản đồ.
- Hiển thị số lực chiến hiện tại theo thời gian thực.
- Bấm vào biểu tượng lực chiến để mở màn hình Nhân Vật.
- Có tùy chọn bật/tắt hiển thị trong Cài đặt.

## 2. Hiệu ứng thay đổi lực chiến
Khi lực chiến thay đổi:
- Hiển thị giá trị cũ chuyển dần sang giá trị mới trong khoảng 500–800 ms.
- Tăng lực chiến: hiển thị ▲ +XXX màu xanh lá.
- Giảm lực chiến: hiển thị ▼ −XXX màu đỏ.
- Khi tăng lực chiến, biểu tượng phát sáng vàng nhẹ.
- Thông báo chênh lệch tự biến mất sau khoảng 2 giây.
- Đồng bộ âm thanh tăng lực chiến với AUDIO CORE.
- Không làm rung màn hình hoặc che khuất khu vực chiến đấu.

Nếu người chơi đang mở màn hình Nhân Vật hoặc Trang Bị, hiệu ứng phải xuất hiện tại biểu tượng lực chiến trong màn hình tương ứng. Khi đóng menu, HUD ngoài bản đồ phải hiển thị ngay giá trị mới nhất, không phát lại hiệu ứng trùng lặp.

## 3. Các sự kiện cập nhật
Kiểm tra và kết nối với các sự kiện hiện có: Lên cấp; Mặc trang bị; Thay trang bị; Tháo trang bị; Cường hóa; Cộng điểm thuộc tính; Nâng cấp kỹ năng; Các chức năng khác có ảnh hưởng thực tế đến lực chiến.
- Chỉ phát hiệu ứng khi giá trị lực chiến thực sự thay đổi.
- Nếu nhiều thay đổi xảy ra liên tiếp trong thời gian ngắn, gộp thông báo để tránh spam.
- Không phát hiệu ứng liên tục do thay đổi HP/MP hiện tại hoặc buff chiến đấu tạm thời.

## 4. Kiến trúc kỹ thuật
Sử dụng một nguồn dữ liệu lực chiến thống nhất cho toàn bộ game.
- CombatPowerCalculator: công thức hiện có.
- CombatPowerHUD: hiển thị ngoài bản đồ.
- CombatPowerBadge: hiển thị trong menu.
- CombatPowerChanged: sự kiện thay đổi lực chiến.
- CombatPowerAnimation: hiệu ứng số và ánh sáng.
- Không tạo công thức tính riêng cho từng màn hình.
- Không tính toán lại lực chiến mỗi frame nếu dữ liệu không thay đổi.
- Không thay đổi công thức lực chiến hiện tại trong nhiệm vụ này.
- Thiết kế Online-Ready để sau này có thể nhận giá trị lực chiến đã xác thực từ Game Server.

## 5. Kiểm thử
- Mặc/tháo trang bị.
- Thay trang bị mạnh hơn và yếu hơn.
- Cường hóa thành công/thất bại.
- Lên cấp.
- Cộng điểm thuộc tính.
- Nâng cấp kỹ năng.
- Thay đổi liên tiếp nhiều lần.
- Kiểm tra lực chiến thống nhất giữa HUD, Nhân Vật và Trang Bị.
- Kiểm tra lưu dữ liệu sau khi đóng/mở game.
- Kiểm tra không chồng lấn HUD trên mobile landscape.
- Kiểm tra không giảm FPS hoặc độ nhạy điều khiển.

Giữ nguyên HUD, gameplay, dữ liệu nhân vật và công thức chiến đấu đang hoạt động. Chỉ triển khai TEST. Gửi ảnh HUD mới, video hiệu ứng tăng/giảm lực chiến và báo cáo kiểm thử trước khi nghiệm thu.
