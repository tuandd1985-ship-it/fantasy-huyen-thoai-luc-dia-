# Kiếm Sĩ Nam — bộ bộ phận nhìn từ sau

Bàn giao cho Claude dùng làm hướng chạy lên và hoàn thiện vòng xoay Kiếm Vũ. Bộ này là ảnh mới nhìn thẳng từ phía sau, không phải lật bộ trước/nghiêng. Không có sửa code game, tạo hoạt ảnh hoặc tích hợp.

## File và quy ước

- 14 PNG RGBA: head, torso, cape; mỗi tay tách upper/forearm, tay phải có hand_r_sword; mỗi chân tách thigh/shin/foot.
- Mỗi mảnh 768×640, đặt sẵn đúng vị trí trên canvas chung; ghép dáng tĩnh bằng source-over theo z tăng dần và đặt mọi ảnh ở (0,0).
- Hai chân chạm hàng pixel y=620. Root thân ở (412,524), cùng hệ tọa độ các bộ trước.
- `parts.json`: pivot theo canvas, quan hệ parent và z của từng lớp. Không dùng lại pivot của bộ chính diện/nghiêng cho các hình mới.
- **Nhìn từ sau: bên trái nhân vật = bên trái ảnh; bên phải nhân vật = bên phải ảnh.** Tay kiếm nằm bên phải ảnh. Đây khác quy ước trái/phải theo hình chiếu của bộ chính diện.
- Choàng nằm trên thân và tay ở dáng sau nghỉ; đầu và tay kiếm ở lớp trên choàng. Claude quyết định thay đổi z theo từng khung của vòng xoay.
- `assembled.png`: ghép tĩnh từ đúng các PNG bàn giao.
- `comparison.png`: đối chiếu chính diện / nghiêng / sau ở cùng kích thước.
- `body-without-cape-QC.png`: tạm bỏ choàng để kiểm tra các phần bị che. Chỉ dùng QC.
- `parts-contact.png`: xem toàn bộ mảnh; không dùng làm atlas runtime.

## Kiểm tra đã thực hiện

- 14/14 lớp đúng 768×640; alpha nhị phân 0/255 theo chuẩn bộ trước; hai chân y=620.
- 13/13 pivot nằm trên pixel đặc của cả mảnh cha và con.
- Thử overlap khớp tại -20°, 0°, +20° trong cửa sổ 47×47; overlap nhỏ nhất 591 pixel.
- Ghép lại từ lớp PNG khớp RGBA từng pixel với assembled.png.
- Đã xem thủ công ảnh ghép và ảnh không choàng: không lộ mặt/nhìn nghiêng, có tóc xanh bạc sau gáy và mũ bạc chỏm đỏ, choàng phủ lưng, tay kiếm đúng bên và không cắt đầu kiếm.

## Nguồn và phạm vi QC

Tạo bằng công cụ ImageGen tích hợp, tham chiếu đúng bộ chính diện và nghiêng đã giao. Ba ảnh atlas sinh gốc được giữ nguyên trong sources/; prompt đầy đủ ở sources/prompts.json. Các mảnh được trích từ atlas, căn canvas và xuất alpha nhị phân để khớp chuẩn cũ. Không vẽ nhân vật bằng code.

Luna duyệt nhận diện, tỷ lệ đầu/choàng/kiếm, màu và đường ráp trước khi chốt. Chi tiết mặt sau là phần thiết kế mới dựa trên nhận diện đã có. Kiểm tra tĩnh và xoay khớp nhỏ không thay thế QC chạy lên hoặc vòng xoay Kiếm Vũ biên độ lớn; Claude phụ trách lắp hoạt ảnh và tích hợp.

qc.json ghi kết quả kỹ thuật; manifest-sha256.json ghi hash file. Không thay hoặc xóa các bộ gốc.

