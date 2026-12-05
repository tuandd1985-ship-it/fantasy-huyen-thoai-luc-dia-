# FANTASY — HUD FINAL POLISH & INPUT OPTIMIZATION (đặc tả Do dán nguyên văn 2026-12-05 00:14 JST)

Sau khi kiểm tra bản test mới nhất, kích thước phím chiến đấu đã được cải thiện rõ rệt. Tuy nhiên, bố cục và phong cách đồ họa vẫn chưa thực sự đồng bộ.

## 1. Thanh thông tin nhân vật HP/MP
- Giảm chiều rộng tổng thể khoảng 25%. Giảm chiều cao khoảng 10–15%.
- Khung xanh đậm, viền vàng kim loại mảnh, đồng bộ với nút đánh thường.
- Giữ avatar, tên nhân vật, cấp độ, HP, MP và EXP. Avatar phải hiển thị đúng nhân vật đang chơi.
- Các thông số HP/MP phải rõ ràng, dễ đọc. Không để panel chiếm quá nhiều diện tích bản đồ.
- Tôn trọng safe area của iPhone khi chơi ngang.

## 2. Thiết kế lại Joystick
- Giữ kích thước hiện tại. Vòng ngoài xanh đen bán trong suốt. Viền kim loại vàng mảnh.
- Núm có hiệu ứng nổi 3D nhẹ. Không dùng màu vàng phẳng như hiện tại.
- Khi kéo, núm bám sát chuyển động ngón tay. Khi thả tay, nhân vật dừng ngay theo cơ chế hiện tại.
- Không kẹt hướng khi mất focus hoặc có cuộc gọi đến.

## 3. Bố trí lại cụm phím chiến đấu
Giữ kích thước phím của bản test mới nhất, không thu nhỏ về bản cũ.
- Nút đánh thường lớn nhất. Bốn kỹ năng chính theo vòng cung đều quanh nút đánh thường.
- Hai kỹ năng phụ phía trên, cân đối với cụm kỹ năng chính. Hai bình HP/MP thẳng hàng bên trái cụm chiến đấu.
- Nút AUTO phía trên bên trái cụm chiến đấu. Khoảng cách giữa các nút đồng đều.
- Không chồng nút/hitbox. Không sát mép màn hình. Tối ưu theo phạm vi ngón cái phải.
- Giữ nguyên bộ icon kỹ năng hiện tại.
- Kỹ năng chưa mở khóa: biểu tượng khóa rõ ràng nhưng giữ phong cách khung viền fantasy, không dùng mảng xám quá thô.

## 4. Đồng bộ phong cách toàn bộ HUD
Hệ thiết kế chung: xanh navy đậm chủ đạo; viền vàng kim loại; background panel bán trong suốt; đổ bóng nhẹ có chiều sâu; bo góc vừa phải; không lạm dụng phát sáng; font thống nhất dễ đọc trên điện thoại.
Áp dụng cho: thanh thông tin nhân vật, joystick, AUTO, phím đánh thường, phím kỹ năng, bình HP/MP, Menu, Minimap, thanh nhiệm vụ, tên bản đồ.
Giữ nguyên những asset đẹp hiện có, chỉ chỉnh những thành phần chưa đồng bộ.

## 5. Hiển thị nhiệm vụ
- Tối đa hai dòng khi cần. Bấm vào thanh nhiệm vụ để xem đầy đủ nội dung.
- Hiển thị tiến độ nhiệm vụ rõ ràng. Không che khuất quá nhiều bản đồ. Không thay đổi logic nhiệm vụ.

## 6. Hiệu ứng phản hồi điều khiển
- Bấm nút: scale 100% → 92% → 100%. Phản hồi hình ảnh ngay khi chạm.
- Kỹ năng đang hồi: lớp phủ đồng hồ + số giây còn lại. Hồi xong: viền sáng nhẹ.
- Không đủ MP: thông báo ngắn gọn. Bình HP/MP đang hồi: hiển thị thời gian còn lại.
- AUTO bật: viền vàng sáng nhẹ. AUTO tắt: về bình thường. HP dưới 20%: cảnh báo đỏ nhẹ, không chói.
- Hiệu ứng UI không được làm chậm thực thi lệnh điều khiển.

## 7. Tối ưu độ nhạy và cảm giác chiến đấu (ƯU TIÊN CAO)
- Xử lý ngay từ pointerdown với các phím chiến đấu phù hợp. Không độ trễ nhân tạo.
- Joystick deadzone mặc định khoảng 5–8%. Input Buffer khoảng 100–150 ms, có thể tinh chỉnh sau khi test.
- Multitouch thực sự: vừa di chuyển vừa đánh thường; vừa di chuyển vừa dùng kỹ năng nếu cơ chế cho phép.
- Giữ nút đánh thường để đánh liên tục theo tốc đánh hiện tại. Không mất lệnh khi thao tác nhanh.
- Không kích hoạt kỹ năng hai lần do trùng sự kiện. Xử lý pointerup, pointercancel, mất focus, visibilitychange. Không kẹt joystick khi chuyển ứng dụng.
- Mục tiêu phản hồi hình ảnh trong một frame ở 60 FPS khi thiết bị đủ khả năng.
- Không tăng độ nhạy bằng cách thay đổi sát thương, tốc đánh, cooldown hoặc bỏ qua giới hạn gameplay.

## 8. Cài đặt điều khiển cá nhân
| Tùy chọn | Phạm vi |
|---|---|
| Kích thước phím | 80–150% |
| Vị trí cụm phím | 0–15% chiều cao màn hình |
| Độ nhạy Joystick | 30–100% |
| Độ hiển thị phím | 30–100% |
| Rung phản hồi | ON/OFF |
| Khôi phục mặc định | Có |
- Preview trực tiếp khi điều chỉnh. Lưu cấu hình trên thiết bị, không mất khi đóng/mở lại game.
- Kiểm tra không chồng lấn phím ở mọi mức tùy chỉnh. Không để phím vượt ra ngoài safe area.

## 9. Chuẩn bị cho Online-Ready
Thiết kế HUD dạng module độc lập: PlayerHUD, JoystickController, CombatHUD, SkillButton, PotionButton, AutoCombatButton, MinimapHUD, QuestTracker, InputManager, ControlSettings. Tách phần nhận thao tác khỏi logic thực thi chiến đấu. Sau này có thể chuyển lệnh sang Game Server mà không viết lại toàn bộ HUD. Dành không gian hợp lý cho chức năng online tương lai (chat, tổ đội, thông tin đồng đội). Chưa triển khai chức năng online trong nhiệm vụ này.

## 10. Bắt buộc giữ nguyên
Hình ảnh nhân vật; tỷ lệ nhân vật; bản đồ; animation; VFX kỹ năng; hệ thống trang bị; công thức chiến đấu; dữ liệu nhân vật; tiến độ nhiệm vụ; các chức năng đang hoạt động ổn định. Không thiết kế lại toàn bộ game.

## 11. Kiểm thử bắt buộc
Landscape: 844×390, 932×430, 956×440, 1280×720, 1920×1080.
- TC01: Di chuyển liên tục 60 giây. TC02: Vừa di chuyển vừa đánh thường. TC03: Vừa di chuyển vừa dùng kỹ năng hợp lệ.
- TC04: Bấm nhanh luân phiên các kỹ năng. TC05: Dùng bình HP/MP khi chiến đấu. TC06: Bật/tắt AUTO liên tục.
- TC07: Thay đổi kích thước và vị trí phím. TC08: Đóng/mở game, kiểm tra lưu cấu hình. TC09: Chuyển ứng dụng rồi quay lại.
- TC10: Kiểm tra kẹt joystick và mất input. TC11: Kiểm tra phím không chồng lấn ở kích thước tối đa.
- TC12: Kiểm tra FPS và input latency khi nhiều quái và VFX.
Báo cáo PASS/FAIL/BLOCKED từng test case.

## 12. Bàn giao
- Ảnh BEFORE/AFTER toàn màn hình. Ảnh cận cảnh HUD mới. Video chiến đấu thực tế. Video vừa di chuyển vừa dùng kỹ năng.
- Kết quả FPS và input latency trước/sau. Báo cáo PASS/FAIL/BLOCKED từng TC. Danh sách file đã sửa. Link bản test mới nhất.
- Chỉ triển khai trên TEST. Chưa deploy production khi chưa được nghiệm thu.
- Không báo hoàn thành nếu chỉ sửa giao diện mà chưa kiểm tra cảm giác điều khiển thực tế.
- Mục tiêu cuối: giao diện fantasy cao cấp, gọn gàng, đồng bộ, dễ thao tác, phản hồi nhanh, sẵn sàng mở rộng MMORPG Online.

## Ghi chú của Luna khi triển khai
- Việc 21 (tốc độ chân Cung Thủ nam) đang chạy trên cùng file — việc này làm SAU việc 21.
- Thanh nhân vật: việc 5 (bản 41) từng KÉO DÀI khung lên 404px theo lệnh Do lúc đó; đặc tả này yêu cầu GIẢM 25% bề ngang → áp dụng đặc tả mới nhất (404 → ~303px), ghi rõ trong báo cáo.
- Input Buffer: bản 52 đang để 0,3s; đặc tả này chốt 100–150ms → chỉnh mặc định ~150ms.
- Cỡ phím: bản 52 đang 85–125% (chặn 115% ở khung thấp); đặc tả yêu cầu 80–150% → phải kiểm chồng lấn TC11 ở mức tối đa trên mọi cỡ máy và báo cáo trung thực cách xử lý.
- Rung phản hồi: iOS Safari/PWA không hỗ trợ navigator.vibrate — triển khai cho nền tảng hỗ trợ, báo cáo trung thực giới hạn này.
- Module hoá mục 9 = tổ chức lại tầng HUD/input trong code (ranh giới module + InputManager tách lệnh khỏi thực thi), KHÔNG viết lại game, không đổi hành vi ngoài các mục 1–8.
