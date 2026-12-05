# FANTASY — CHARACTER CREATION PREMIUM REDESIGN (spec Do giao 2026-12-03 ~22:39 JST)

Thiết kế lại toàn bộ màn hình tạo nhân vật khi người chơi mới vào game. Màn hình tạo ấn tượng đầu tiên — chất lượng MMORPG mobile thương mại. Không vá CSS trên bố cục hiện tại; tổ chức lại toàn bộ layout/phân vùng/hiệu ứng. Phong cách đồng nhất với Premium Game UI V2. Quy trình như V2: dựng Preview độc lập → Do duyệt mỹ thuật → mới tích hợp. Không thay giao diện chính thức trước khi Do duyệt Preview.

## Lỗi hiện tại bắt buộc sửa
- Cung Thủ và Pháp Sư chồng lên nhau; icon và tên nghề bị đè lên nhau.
- Hiệu ứng ma pháp quá sáng, che mặt và thân nhân vật.
- Ô nhập tên quá lớn, che khu vực trình diễn.
- Biểu đồ thuộc tính bị cắt/che khuất.
- Nút Vào game thiếu nổi bật. UI không đồng nhất mỹ thuật. Bố cục chưa tận dụng màn hình ngang.

## Background
Giữ background thảo nguyên hiện tại. Có thể bổ sung nhẹ: mây trôi chậm, cỏ/hoa lay nhẹ, cối xay gió quay chậm (nếu có asset tách lớp), ánh sáng môi trường, hạt bụi/cánh hoa bay nhẹ. Không dày, không hại hiệu năng.

## Bố cục 3 vùng
- Vùng trên ~10% chiều cao: tiêu đề TẠO NHÂN VẬT giữa (font + hoa văn Fantasy), nút quay lại bên trái nếu luồng hiện tại hỗ trợ; hướng dẫn vuốt không chiếm nhiều diện tích.
- Vùng trình diễn ~60% bề rộng: đủ 3 nghề, carousel 3 vị trí — chọn ở giữa 100%, hai bên 65–75% + giảm sáng. BẮT BUỘC: không chồng nhau (nhân vật/icon/tên), hiện đủ đầu→chân, vũ khí không cắt, không kéo giãn/biến dạng, đúng hướng + tư thế nghề. Mỗi nhân vật 1 bệ đứng riêng; tên nghề DƯỚI bệ, không đè đầu. Chạm trực tiếp hoặc vuốt ngang để đổi nghề; chuyển động mượt 250–400ms. Không đổi logic chọn nghề hiện tại.
- Vùng thông tin ~38–40% bề rộng (panel Fantasy bên phải), thứ tự: 1) Tên nghề 2) Mô tả ngắn 3) Nút Nam/Nữ 4) Thuộc tính đặc trưng 5) Ô nhập tên 6) Thông báo kiểm tra tên 7) Nút BẮT ĐẦU HÀNH TRÌNH. Tất cả nằm trong panel, không tràn; không ô nhập nào đè khu vực nhân vật.

## Chọn giới tính
Hai nút Nam/Nữ phong cách Fantasy đồng nhất. Khi chọn: cập nhật đúng nhân vật ngay (hoặc chuyển cảnh nhẹ), giữ nguyên nghề + tên đã nhập, không tải lại màn hình. Kiểm tra đủ 6 tổ hợp (3 nghề × 2 giới).

## Hiệu ứng nhân vật
KHÔNG dùng hiệu ứng skill chiến đấu liên tục (thay hành vi bản videotest20login đang loop ultimate trên sân khấu). Chỉ hiệu ứng trình diễn nhẹ: Kiếm Sĩ — vòng sáng vàng/đỏ nhẹ dưới chân + sáng nhẹ trên lưỡi kiếm + idle thở/choàng; Pháp Sư — vòng ma pháp xanh lam/tím nhẹ + hạt năng lượng nhỏ quanh trượng, không che mặt; Cung Thủ — vòng sáng xanh lục nhẹ + lá/gió nhỏ + hiệu ứng nhẹ trên cung. Hiệu ứng chủ yếu ở dưới chân và quanh vũ khí; không bloom/additive/particle che mặt. Hiệu ứng mạnh khi chọn nghề chỉ xuất hiện ngắn rồi về idle. Chưa có animation tốt thì ưu tiên nhân vật đứng đẹp, rõ ràng.

## Thuộc tính nghề
Dùng THANH thuộc tính ngang có icon riêng thay biểu đồ radar: Tấn công / Phòng thủ / Sinh lực / Tốc độ / Chí mạng. Giá trị lấy từ dữ liệu nghề hiện tại hoặc tính từ đó — không bịa số làm đẹp; thanh tương đối phải cùng thang đo cho 3 nghề; không đổi chỉ số gốc/cân bằng.

## Ô nhập tên
Trong panel phải: khung Fantasy nhỏ gọn, icon bút lông, placeholder "Nhập tên anh hùng…", font hỗ trợ tiếng Việt, thông báo lỗi rõ ràng, giữ nguyên quy tắc đặt tên hiện tại. Khi bàn phím iPhone hiện: ô nhập vẫn nhìn thấy, không vỡ bố cục, không xoay sai hướng; đóng bàn phím thì giao diện về đúng kích thước.

## Nút bắt đầu
Nhãn: BẮT ĐẦU HÀNH TRÌNH. Asset nút Fantasy vàng kim có hoa văn + chiều sâu. 3 trạng thái: Disabled (giảm sáng, vẫn dễ nhận diện) / Enabled (vàng kim nổi bật) / Pressed-Loading (hiệu ứng nhấn, chống bấm liên tục). Chỉ tạo nhân vật khi dữ liệu hợp lệ; không đổi logic lưu nhân vật + khởi tạo game.

## Asset
Tạo/tái sử dụng asset đồng nhất Premium UI V2: khung tiêu đề, khung panel, nút giới tính, khung tên nghề, bệ đá, vòng ma pháp từng nghề, khung nhập tên, nút bắt đầu, icon thuộc tính, hoa văn. PNG/WebP alpha hoặc Nine-Slice khi phù hợp. KHÔNG dùng nguyên 1 ảnh giao diện làm nền rồi đặt vùng bấm lên trên — text/dữ liệu/nhân vật/chức năng là thành phần độc lập.

## Mobile layout — kiểm thử bắt buộc
1280×720, 1920×1080, 844×390, 932×430, 956×440 (viewport CSS thực). Full màn hình landscape, tôn trọng Safe Area, không bị Dynamic Island che, không cuộn ngang, không chồng chéo, không chữ/biểu đồ bị cắt, không biến dạng nhân vật, nút dễ bấm. Kiểm thử Safari + PWA trên iPhone.

## Phạm vi bảo vệ
Không thay đổi: 3 nghề, 6 nhân vật nam/nữ, công thức thuộc tính, logic chiến đấu, logic tạo nhân vật, hệ thống lưu game, dữ liệu người chơi, các màn gameplay khác. Không thêm nghề/tính năng mới.

## Quy trình nghiệm thu (7 bước)
1) Kiểm tra code + asset hiện tại. 2) Dựng Character Creation Preview độc lập. 3) Hoàn thiện mỹ thuật + animation. 4) Chụp ảnh đủ 6 tổ hợp nghề × giới. 5) Quay VIDEO: chuyển nghề, chuyển giới, nhập tên, bắt đầu game. 6) Kiểm tra responsive + hiệu năng. 7) Gửi URL Preview + ảnh + video + danh sách asset + kết quả kiểm thử. Không báo hoàn thành nếu chỉ xong chức năng mà mỹ thuật vẫn thấp.

## ẢNH MẪU CHÍNH THỨC (Do gửi 2026-12-03 ~22:40 JST: "Kiểu giống ảnh này nhé")
- File: `~/workspace/user/files/51C54D8A-FF50-4E15-B40C-84672F1D1B3E-photo-4A78586B-2038-46FD-B293-865DF246A808.jpg`
- Nội dung mẫu: nền thảo nguyên sáng ban ngày (lâu đài + cối xay gió + hoa anh đào); tiêu đề TẠO NHÂN VẬT trên plaque navy/vàng có cánh ở giữa trên; nút back tròn góc trái; ribbon gợi ý "Chạm nhân vật hoặc vuốt ngang để chọn nghề nghiệp"; 3 hero trên bệ đá (giữa lớn + vòng ma pháp vàng phát sáng, hai bên nhỏ hơn), plaque tên nghề dưới bệ; panel phải navy/vàng: icon + tên nghề, tagline nghề ("Tầm xa · Linh hoạt · Chí mạng cao"), toggle Nam/Nữ vàng, 5 thanh thuộc tính có icon + SỐ ở cuối thanh, ô "Tên nhân vật" (icon lông vũ + nút XÚC XẮC random tên ở bên phải ô), nút BẮT ĐẦU HÀNH TRÌNH vàng lớn dưới cùng.
- Mẫu là chuẩn BỐ CỤC + PHONG CÁCH (như cách xử lý ảnh mẫu ở V2): không dùng nguyên ảnh làm nền giao diện; asset vẽ riêng theo hệ navy/vàng của Premium UI V2.
- Khác biệt cần nhớ khi dựng: (1) nhân vật trong ảnh mẫu là tranh chibi minh họa — bản dựng dùng CHÍNH figure in-game theo quyết định của Do (22:06/22:21), giữ nguyên bố cục bệ/vòng/panel của mẫu; (2) ảnh mẫu có nút xúc xắc random tên — spec chữ không nhắc; khi dựng Preview sẽ đặt theo ảnh mẫu, nếu logic random tên chưa có trong game thì báo Do quyết trước khi tích hợp (không tự thêm tính năng).

## Ghi chú của Luna khi lưu (đối chiếu quyết định đã chốt của Do)
- Figure trình diễn: dùng CHÍNH nhân vật in-game (Do chốt 2026-12-03 22:06 + duyệt 22:21) — nhất quán với màn Nhân Vật V2.
- Hàng đợi: spec này xếp sau các sửa #1–#3 trong DANH-SACH-SUA.md (quy tắc 1 việc 1 lần của Do).
