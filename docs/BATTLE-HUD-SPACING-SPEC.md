# FANTASY — BATTLE HUD FINAL POLISH & MONSTER SPACING (đặc tả Do dán 2026-12-05 20:51; ảnh mẫu = ảnh Do gửi 20:47 cùng ngày)

Hãy sử dụng ảnh thiết kế đính kèm làm mẫu chuẩn để chỉnh sửa giao diện chiến đấu hiện tại.
Mục tiêu: giao diện đẹp, gọn gàng, cân đối, đồng bộ với màn hình Nhân Vật và Trang Bị, đồng thời cải thiện trải nghiệm chiến đấu.

## 1. Thiết kế lại HUD góc trên bên trái
Vấn đề hiện tại: Avatar bị lệch xuống dưới khi xuất hiện buff. Khung HP/MP tự tăng chiều cao. Biểu tượng lực chiến nằm lơ lửng bên ngoài. Các buff chiếm quá nhiều diện tích.
Sửa theo ảnh mẫu:
- Avatar hình tròn, viền vàng, cố định bên trái.
- Tên nhân vật và cấp độ nằm phía trên.
- Thanh HP màu đỏ. Thanh MP màu xanh.
- Lực chiến nằm ngay dưới thanh MP, bên trong cùng một khung HUD.
- Biểu tượng lực chiến nền đỏ, cánh vàng, có chữ LỰC CHIẾN và giá trị hiện tại.
- Khung HUD nền xanh navy bán trong suốt, viền vàng mảnh.
- Kích thước khung không được thay đổi khi có thêm hoặc mất buff.
- Không để lực chiến nằm tách rời giữa bản đồ như hiện tại.
- Khi bấm vào lực chiến, mở màn hình Nhân Vật.

## 2. Thiết kế lại trạng thái Buff
Không hiển thị buff thành nhiều dòng chữ như hiện tại. Chuyển sang các icon hình vuông nhỏ, xếp ngang ngay dưới HUD nhân vật.
Ví dụ: Lá chắn: biểu tượng khiên. Cuồng nộ: biểu tượng ngọn lửa. Bước gió: biểu tượng giày hoặc gió.
Mỗi icon có: Hình ảnh nhận diện riêng. Thời gian đếm ngược. Hiệu ứng mờ dần hoặc vòng cooldown. Bấm vào để xem tên và tác dụng của buff.
Khi buff hết thời gian, icon tự biến mất. Không để buff làm thay đổi vị trí avatar, HP, MP, lực chiến hoặc nhiệm vụ. Nếu có nhiều buff, sử dụng cơ chế thu gọn hợp lý, không mở rộng HUD xuống khu vực chiến đấu.

## 3. Thanh nhiệm vụ
- Đặt phía dưới khu vực buff. Giữ một dòng nhỏ gọn. Có nhãn NHIỆM VỤ màu vàng. Nội dung nhiệm vụ màu trắng. Trạng thái hoàn thành có dấu tích. Nút nhận thưởng hoặc Xong chỉ xuất hiện khi phù hợp với trạng thái nhiệm vụ. Không để nội dung dài làm khung mở rộng quá mức.

## 4. Joystick di chuyển
Thiết kế lại theo ảnh mẫu: Nền xanh navy bán trong suốt. Viền vàng kim loại. Nút điều khiển trung tâm màu vàng ánh kim. Bốn hướng chỉ dẫn mờ. Có chiều sâu và bóng nhẹ. Giữ kích thước đủ lớn để thao tác bằng ngón cái.
Kiểm tra và tối ưu độ nhạy: Phản hồi ngay khi chạm và kéo. Giảm dead zone xuống mức hợp lý, thử nghiệm khoảng 5–8%. Không có độ trễ nhân tạo khi đổi hướng. Thả tay phải dừng di chuyển ngay theo cơ chế điều khiển hiện tại. Không bị kẹt hướng khi ngón tay trượt ra ngoài joystick. Hỗ trợ vừa di chuyển vừa sử dụng kỹ năng bằng hai ngón tay.
Không thay đổi tốc độ chạy thực tế của nhân vật để tạo cảm giác joystick nhạy hơn.

## 5. Cụm nút chiến đấu bên phải
Bám sát bố cục ảnh mẫu: Nút đánh thường lớn nhất. Bốn nút kỹ năng bố trí theo hình vòng cung. Hai nút chức năng phụ nằm phía trên. Bình HP và MP xếp dọc bên trái cụm kỹ năng. Nút AUTO nằm phía trên, bên trái cụm chiến đấu. Đồng bộ toàn bộ viền vàng và nền xanh navy.
Kích thước đề xuất theo đường kính nút đánh thường: Đánh thường: 100%. Kỹ năng chính: 60–65%. Kỹ năng phụ: 45–50%. Bình HP/MP: 45–50%.
Tăng kích thước icon bên trong nút, tránh tình trạng khung nút lớn nhưng hình kỹ năng quá nhỏ. Giữ khoảng cách đủ để không bấm nhầm. Toàn bộ cụm nút phải nằm trong vùng thao tác tự nhiên của ngón cái phải, không quá sát mép màn hình.
Phản hồi khi bấm nút: Hiệu ứng nhấn xuất hiện ngay khi chạm. Nút thu nhỏ nhẹ rồi trở về kích thước ban đầu. Viền sáng khi kích hoạt. Hiển thị cooldown rõ ràng. Hiển thị số giây cooldown. Kỹ năng chưa mở khóa có biểu tượng khóa. Kỹ năng thiếu MP có trạng thái riêng.
Không sử dụng hiệu ứng giao diện làm chậm việc thi triển kỹ năng. Giữ nguyên cooldown, tốc đánh và cơ chế chiến đấu hiện tại.

## 6. Menu và minimap
Giữ vị trí góc trên bên phải. Đồng bộ viền vàng cho Nhân Vật, Túi Đồ và Menu. Giữ thông báo số lượng màu đỏ. Minimap có viền vàng mảnh. Tên bản đồ và cấp độ đề xuất nằm ngay dưới minimap. Không làm minimap lớn thêm.

## 7. Tỷ lệ nhân vật, quái vật và Boss
Lấy chiều cao thân nhân vật làm chuẩn 100%, không tính vũ khí, hào quang hoặc hiệu ứng kỹ năng.
- Nhân vật 100%
- Slime 45–55%
- Quái nhỏ 50–70%
- Quái thường 75–100%
- Quái lớn 110–140%
- Quái tinh anh 120–160%
- Mini Boss 160–200%
- Boss 200–280%
- Đại Boss 280–350%
Đây là tỷ lệ tham chiếu, cần điều chỉnh theo hình dáng thực tế của từng họ quái. Hiện tại Slime quá lớn và che khuất phần thân nhân vật. Cần giảm kích thước để tạo cảm giác đây là quái cấp thấp. Không thu nhỏ tất cả quái theo cùng một hệ số. Boss phải tạo được cảm giác to lớn, nguy hiểm và có uy lực khi xuất hiện. Không thay đổi tỷ lệ nhân vật đang hoạt động tốt nếu không cần thiết.

## 8. Xử lý quái vật chồng lên nhau
Đây là vấn đề quan trọng, không được chỉ sửa bằng cách thu nhỏ hình ảnh.
Kiểm tra hệ thống: Collision radius. Hitbox. Attack range. Monster separation. Local avoidance. Pathfinding. Y-sort. Sprite anchor. Foot position.
Yêu cầu:
- Quái không được đứng trùng tâm với nhân vật.
- Nhiều quái cùng tấn công phải tự phân bố quanh nhân vật.
- Quái cận chiến dừng ở khoảng cách tấn công phù hợp.
- Quái đánh xa giữ khoảng cách theo cơ chế của chúng.
- Quái không được liên tục chen vào cùng một vị trí.
- Không tạo lực đẩy quá mạnh khiến nhân vật mất kiểm soát.
- Không để người chơi bị kẹt vĩnh viễn khi nhiều quái bao quanh.
- Sử dụng vị trí chân làm chuẩn sắp xếp lớp hiển thị Y-sort.
- Cho phép sprite che khuất một phần nhau tự nhiên theo chiều sâu, nhưng không để các đối tượng đứng chồng hoàn toàn lên nhau.
- Nếu sói là quái vật, áp dụng quy tắc khoảng cách tấn công. Nếu sói là thú đồng hành, áp dụng vị trí theo sau hoặc bên cạnh nhân vật. Không tự thay đổi loại đối tượng hoặc thêm hệ thống thú cưng mới.

## 9. Hiển thị thông tin quái
- Thanh HP nhỏ gọn phía trên quái. Cấp độ dễ đọc. Quái thường sử dụng màu trung tính. Tinh anh có biểu tượng hoặc màu nhận diện riêng. Boss có thanh HP nổi bật phù hợp với hệ thống Boss hiện tại. Hạn chế hiển thị quá nhiều thông tin khi có đông quái trên màn hình.
- Bóng dưới chân phải phù hợp kích thước và vị trí của từng đối tượng.

## 10. Yêu cầu kỹ thuật
Ảnh mẫu chỉ là tài liệu tham chiếu thiết kế. Không sử dụng nguyên ảnh làm background HUD hoặc gắn các vùng bấm lên ảnh. Phải triển khai bằng các thành phần UI độc lập: PlayerStatusHUD, CombatPowerHUD, BuffBar, QuestTracker, Joystick, CombatControls, MiniMap, MonsterNameplate. Tận dụng tài nguyên hiện có, chỉ tạo thêm asset khi cần. Toàn bộ dữ liệu HP, MP, lực chiến, buff, cooldown và nhiệm vụ phải lấy từ dữ liệu game thật. Responsive theo tỷ lệ màn hình landscape và safe area của thiết bị. Không sử dụng tọa độ pixel cố định khiến giao diện bị lệch trên điện thoại khác.

## 11. Kiểm thử bắt buộc
Không có buff. Có 1, 3 và nhiều buff đồng thời. Buff hết thời gian. Lực chiến tăng và giảm. Avatar không thay đổi vị trí. Di chuyển tám hướng. Đổi hướng liên tục. Vừa chạy vừa đánh thường. Vừa chạy vừa sử dụng kỹ năng. Bấm liên tục các nút chiến đấu. Chiến đấu với 1, 5, 10 và 20 quái. Kiểm tra quái cận chiến và đánh xa. Kiểm tra quái tinh anh và Boss. Kiểm tra collision và Y-sort. Kiểm tra FPS trước và sau chỉnh sửa. Kiểm tra độ trễ phản hồi điều khiển. Kiểm tra iPhone, Android và PC. Kiểm tra đủ sáu nhân vật.

## 12. Phạm vi bảo toàn
Không thay đổi: Công thức sát thương. Công thức lực chiến. Chỉ số nhân vật. HP và sát thương quái. Tốc độ di chuyển thực tế. Tốc đánh. Cooldown. Tỷ lệ rơi đồ. Dữ liệu người chơi. Animation và VFX đã hoàn thiện. Đợt này tập trung vào HUD, độ nhạy điều khiển, tỷ lệ hiển thị và khoảng cách giữa các đối tượng. Không tự ý cân bằng lại sức mạnh nhân vật và quái trong nhiệm vụ này.

## 13. Bàn giao
Thực hiện theo ba giai đoạn: Phase 1: HUD, lực chiến, buff và nhiệm vụ. Phase 2: Joystick, cụm nút chiến đấu và độ nhạy. Phase 3: Tỷ lệ quái, collision, separation và Y-sort. Sau mỗi Phase phải kiểm thử trước khi tiếp tục.
Gửi báo cáo cuối cùng gồm: Ảnh trước và sau chỉnh sửa. Ảnh HUD có ba buff. Ảnh chiến đấu với nhiều quái. Ảnh so sánh tỷ lệ nhân vật, quái thường, tinh anh và Boss. Ảnh video di chuyển và chiến đấu thực tế. Báo cáo FPS và độ trễ điều khiển. Danh sách file đã sửa. Kết quả PASS/FAIL/BLOCKED. Link bản TEST.
Chỉ triển khai TEST, không deploy production khi chưa được nghiệm thu. Mục tiêu cuối cùng: giao diện phải đẹp và cân đối như ảnh mẫu, thao tác nhạy, chiến đấu rõ ràng, không còn tình trạng quái vật đứng chồng lên nhân vật một cách bất hợp lý.
