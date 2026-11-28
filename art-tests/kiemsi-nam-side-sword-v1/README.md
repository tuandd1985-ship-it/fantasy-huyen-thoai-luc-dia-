# Kiếm Sĩ Nam — bộ nghiêng và hai tay kiếm mới

## Bàn giao Claude / Luna

Chỉ tài nguyên hình ảnh. Claude phụ trách ghép hoạt ảnh và tích hợp; không có sửa đổi code game hoặc triển khai trong lô này. `assembled.png` và `comparison.png` chỉ là ảnh ghép tĩnh để QC các mảnh.

- `side/`: 14 lớp PNG RGBA, mỗi lớp 768×640, chân chạm y=620. Profile nhìn sang phải; Claude có thể lật ngang cả rig để nhìn sang trái. Đầu nhìn nghiêng vẽ mới, không phải nén ngang bộ chính diện.
- `side/parts.json`: pivot theo tọa độ canvas, quan hệ cha–con, thứ tự z tăng dần. Ghép dáng gốc bằng cách đặt mọi ảnh tại (0,0). Trái/phải là bên giải phẫu của nhân vật.
- `front-variants/overhead/`: tay kiếm lấy đà hướng lên trên.
- `front-variants/backswing/`: tay kiếm kéo về sau, lưỡi hướng sang trái.
- Mỗi biến thể tay có `arm_r_sword.png` nguyên cụm và ba mảnh `arm_r_upper.png`, `arm_r_forearm.png`, `hand_r_sword.png` để Claude chọn cách lắp. **Dùng nguyên cụm HOẶC ba mảnh, không dùng đồng thời.**
- Điểm vai gốc của cả hai biến thể giữ `(358,426)` đúng bộ chính diện. Chúng thay cả ba lớp tay phải cũ, không chỉ riêng bàn tay. Khuỷu và cổ tay mới được khai báo trong `parts.json` từng biến thể; không áp pivot cũ cho hình mới.
- Tay/kiếm lấy đà cần vẽ trên đầu để tránh bị đầu che. Preview đặt cụm mới ở z=14; Claude điều khiển z theo khung khi làm xoay người.

## Kiểm tra đã làm

- 14/14 lớp side đúng canvas, alpha nhị phân 0/255 theo chuẩn bộ cũ; hai chân đều có pixel thấp nhất y=620.
- 13/13 pivot side nằm trên pixel đặc của cả mảnh cha và con. Thử overlap khớp tại −20°, 0°, +20°; nhỏ nhất 213 pixel trong cửa sổ 47×47.
- `assembled.png` side ghép từ đúng PNG bàn giao, đối chiếu RGBA từng pixel trùng khớp.
- Hai biến thể có pivot vai/khuỷu/cổ tay trên vùng đặc của hai mảnh liên quan; không chạm mép canvas và không cắt đầu kiếm.
- Đã xem thủ công `side/comparison.png` và `front-variants/comparison.png` trên nền caro.

## Nguồn và giới hạn

Tạo bằng công cụ ImageGen tích hợp. Ảnh sinh gốc được giữ nguyên trong `sources/`; prompt đầy đủ trong `sources/prompts.json`. Các PNG bàn giao được cắt từ atlas, căn tỷ lệ/vị trí và xuất alpha nhị phân giống chuẩn cũ. Không có vẽ lại bằng code.

Giữ nhận diện tóc xanh bạc, mắt xanh, mũ bạc chỏm đỏ, giáp bạc viền vàng, choàng đỏ. Hình mới có khác biệt chi tiết và tỷ lệ thanh kiếm so với bộ chính diện; cần Luna duyệt thẩm mỹ, nhất là độ lớn kiếm và pauldron trước khi Claude chốt hoạt ảnh. Kiểm tra tĩnh/khớp không thay thế nghiệm thu chạy, Kiếm Vũ và vung kiếm biên độ lớn.

Xem `qc.json` và `manifest-sha256.json` để kiểm tra kỹ thuật và tính toàn vẹn file. Không thay hoặc xóa bộ chính diện gốc.
