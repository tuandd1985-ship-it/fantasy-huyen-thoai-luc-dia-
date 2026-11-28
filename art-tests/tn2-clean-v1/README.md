# Thảo Nguyên 2 / Rừng Xanh — nền sạch để Luna QC

Chỉ tài nguyên ảnh; Claude phụ trách tách lớp, ghép và tích hợp. Không sửa `index.html`, dữ liệu asset đang nạp, lưới va chạm hoặc code game.

## Hai phương án, đều 2804×2244

1. **`tn2-faithful-2804x2244.png`** — dọn hoa, sỏi và chi tiết vụn; bám bố cục sông/cầu/cụm cây/đá của tranh cũ. Đây là bản để đối chiếu khi ưu tiên giữ cấu trúc thế giới. ImageGen vẫn có thể dịch chuyển rìa vật thể, nên **chưa được xác nhận khớp từng pixel với lưới cũ**.
2. **`tn2-clean80-2804x2244.png`** — bản hướng nghệ thuật 75–85% đất trống, trung tâm thoáng, cây/đá gom góc và hai dòng sông ở rìa. **Đã thay địa hình, cần Claude dựng lại va chạm; không dùng nguyên lưới cũ.** Tỷ lệ trống là mục tiêu bố cục, chưa phải diện tích đã đo bằng collision.

Có `.webp` chất lượng 94, `comparison.jpg` (cũ / bám bố cục / thoáng) và `*-old-grid-QC.jpg` phủ đỏ các ô chặn cũ để Luna/Claude đối chiếu.

## Vì sao không cam kết giữ nguyên collision

Từ `FOREST_GRID_RLE` trên main tại bản checkout ban đầu `63c15eb`: lưới 100×80 có 2209/8000 ô chặn (27,6125%), phần đi được 72,3875%. Chuyển vật cản ra rìa để có 75–85% đất trống làm thay đổi hình học. Giữ kích thước 2804×2244 chỉ giữ hệ tọa độ, không tự bảo toàn vị trí cây/đá/sông.

Bản gốc và bản sao lưới tham chiếu nằm trong `reference/`; đây là dữ liệu đối chiếu, không thay thế hoặc sửa dữ liệu game. Hai bản bàn giao đều **QC_PENDING** cho tính khớp collision; bản `clean80` xác định rõ cần dựng lưới mới. Yêu cầu giữ nguyên lưới cũ chưa được nghiệm thu trong lô ảnh này.

## Nguồn và kiểm tra

- Tạo/chỉnh bằng ImageGen tích hợp, dùng chính tranh Thảo Nguyên 2 gốc làm tham chiếu.
- Ảnh sinh gốc 1402×1122 giữ nguyên trong `sources/`; xuất Lanczos ×2 thành 2804×2244. Không phải sinh native 2804 hoặc upscale AI.
- Một lớp RGB phẳng, không có nhân vật/HUD/chữ. Đã xem ảnh toàn cảnh so sánh; hoa và chi tiết rải đều giảm mạnh ở bản bám bố cục; bản thoáng giữ giữa map không có vật cản vẽ sẵn.
- Prompt, kích thước nguồn/đích và trạng thái QC ghi trong `generation-and-qc.json`.

Luna chọn hướng thẩm mỹ và QC độ nét khi zoom. Claude quyết định phương án va chạm tương ứng trước tích hợp. Các ảnh này không tự mở/thay map đang chạy.
