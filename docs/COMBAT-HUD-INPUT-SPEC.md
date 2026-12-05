# COMBAT HUD & INPUT OPTIMIZATION — Đặc tả của Do (dán nguyên văn 2026-12-04 12:34 JST)

Tối ưu giao diện điều khiển chiến đấu FANTASY trên mobile landscape.

1. Tăng kích thước nút đánh thường 15–20%.
2. Tăng kích thước 4 nút kỹ năng chính 25–30%.
3. Tăng kích thước 2 nút kỹ năng phụ 15–20%.
4. Tăng kích thước bình HP/MP 20%.
5. Nâng toàn bộ cụm phím chiến đấu lên 4–6% chiều cao màn hình.
6. Bố trí phím theo vòng cung phù hợp tầm với ngón cái phải.
7. Giữ nguyên bộ icon và phong cách đồ họa hiện tại.
8. Tối ưu touch hitbox, không để vùng nhận cảm ứng chồng lấn.
9. Tối ưu joystick deadzone, input latency và input buffer.
10. Hỗ trợ vừa di chuyển vừa đánh và sử dụng kỹ năng bằng multitouch.
11. Thêm tùy chỉnh kích thước, vị trí, độ hiển thị phím và độ nhạy joystick trong Cài đặt.
12. Lưu cấu hình điều khiển riêng trên thiết bị.

Không thay đổi sát thương, tốc đánh, cooldown hoặc công thức chiến đấu.

Kiểm tra các sự kiện pointerdown, pointerup, pointercancel và xử lý đa điểm. Không để kẹt joystick, mất thao tác hoặc kích hoạt kỹ năng hai lần.

Test trên màn hình landscape 932×430, 844×390 và 1280×720.

Đo độ trễ đầu vào và FPS trước/sau khi tối ưu. Gửi ảnh so sánh và video vừa di chuyển vừa chiến đấu.

Triển khai trên bản test trước, chưa cập nhật production.

## Ghi chú của Luna khi triển khai (không đổi ý Do)
- Nền hiện tại: nút Đánh đang Ø108 (bản 36hudfix), cụm phím đang theo logic safe-area của bản 39 (applySafeSide — mép phía Dynamic Island giữ inset đầy đủ, phía trống sát mép +4/+6px); việc nâng cụm 4–6% chiều cao phải tôn trọng vùng an toàn đó và không đè lên nút "Mặc ngay" (bản 42, nằm trên cột bình HP/MP).
- Cấu hình điều khiển lưu localStorage key riêng trên thiết bị; có nút khôi phục mặc định trong Cài đặt.
- CONFIG/công thức chiến đấu giữ byte-identical như mọi vòng.
