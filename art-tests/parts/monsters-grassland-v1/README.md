# Rig tĩnh — 4 quái Thảo Nguyên

Chỉ thiết kế/tách bộ phận. Claude ráp hoạt hình, Luna làm code/tích hợp và QC. Không chỉnh game, không có dải hoạt hình hoặc GIF được tạo trong lô này. Không đụng bộ Kiếm Sĩ Nam đã giao.

## Đã kiểm tra phần có sẵn

Đối chiếu cây repo main tại d780433: chưa có parts.json cho đúng goblin, wolf, goblinArcher, goblinShaman. Goblin có dải key-pose cũ nhưng chưa có rig tách mảnh. Sói Băng (iceWolf) và Chúa Sói (wolfLord) là tạo hình khác, không thay thế Sói hoang (wolf). Giữ nguyên mọi tài nguyên cũ.

## Các rig

| Thư mục | PNG bộ phận | Vũ khí / phụ kiện riêng |
|---|---:|---|
| goblin/ | 10 | weapon.png kiếm ngắn; scarf.png |
| wolf/ | 7 | head/body/front_l/front_r/rear_l/rear_r/tail |
| goblinArcher/ | 13 | bow.png, arrow.png, quiver.png, hood.png, cape.png |
| goblinShaman/ | 12 | staff.png, hat.png bộ sừng, cape.png, collar.png cổ lá cam |

Goblin đổi gậy gỗ sang kiếm ngắn theo lựa chọn rõ ràng của anh Do trong lượt giao việc này. Ba quái còn lại bám vũ khí/tạo hình gốc. Phần thiết kế đều dùng chính ảnh đang nhúng trong ASSETS.monster làm tham chiếu: goblin k103; wolf k104; goblinArcher k105; goblinShaman k106.

Mỗi thư mục có reference.png thật sự ở định dạng PNG, reference-original.webp giữ nguyên byte nguồn game, assembled.png, comparison.png, parts.json, export-checks.json và nguồn ImageGen/prompt trong sources/.

## Quy ước kỹ thuật

- Tất cả 42 lớp PNG RGBA 768×640, vị trí nghỉ đã đặt trên canvas chung; hai chân quái hình người và **cả 4 chân Sói** có pixel chạm đất y=620.
- Ghép source-over theo z tăng dần trong parts.json, mọi lớp ở (0,0). Pivot là tọa độ canvas, truyền biến đổi cha xuống con trước. Metadata ghi rõ anatomical left/right; với các humanoid nhìn trước, trái giải phẫu ở bên phải ảnh.
- Chân hình người là nguyên chi từ hông đến bàn chân; chân Sói cũng là nguyên chi. Không có khớp gối/hàm Sói riêng trong lô này.
- Cung là một PNG riêng bao gồm dây tĩnh chưa kéo. Arrow và quiver độc lập. Claude cần tính giới hạn này khi ráp động tác; thay đổi hình/vẽ thêm cần Luna chốt.
- Hat Shaman là bộ sừng/phụ kiện đang có trên đầu, không phải mũ nhọn mới. Cổ lá cam ở lớp collar riêng để giữ nhận diện khi che khuất với thân.
- Sources giữ nguyên alpha ImageGen; lớp xuất dùng alpha 0/255 theo chuẩn các rig cũ. Việc cắt atlas/căn vị trí/xuất PNG là xử lý đóng gói, không tạo hoạt hình.

## Kiểm tra xuất file

4/4 composite ghép lại từ các PNG bàn giao: **0 pixel sai lệch, max sai khác kênh RGBA = 0**. Đây là so với assembled.png của chính rig, không phải khẳng định hình đã ghép giống từng pixel với reference gốc ở tư thế khác.

38/38 liên kết có pivot trên pixel đặc ở cả cha và con; thử vùng chồng tại -20°, 0°, +20° trong cửa sổ 47×47. Overlap nhỏ nhất: Goblin 141 px, Sói 1411 px, cung thủ 59 px (tên mảnh), Shaman 173 px. Đây là kiểm tra tĩnh, không thay thế kiểm tra các khung hoạt hình lớn.

Luna QC nhận diện/tỷ lệ/màu và composite trước khi giao Claude. Tất cả ghi PENDING Luna review. Xem static-rigs-overview.png và từng comparison.png.

## Bàn giao

Đọc HANDOFF_CLAUDE.md. ROLE_AND_BALANCE.md ghi vai trò vũ khí khác nhau và chỉ số gốc hiện tại để Luna tham khảo; lô ảnh không thay chỉ số hoặc AI.

