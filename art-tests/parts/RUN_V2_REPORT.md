# Vòng chạy v2 — 6 hero (Claude)

Lý do bản cũ (`*_run_6f.png`) chạy không mượt:
1. Chỉ có 2 dáng (chân trái trước / chân phải trước), các khung giữa chỉ là pha trộn → chân cắt kéo, không có dáng co chân.
2. Nội suy kiểu chậm-dần (ease) giữa 2 dáng → bước khung 25%–50%–25%: khựng ở hai đầu, vụt ở giữa.
3. Nhún 1 lần / 2 bước → trông khập khiễng.

Bản mới `*_run_8f.png` (cùng thư mục `parts/<hero>/anim/`, bản cũ giữ nguyên):
- 8 khung × 70 ms = vòng 560 ms, loop. Khoảng cách các khung đều nhau (mỗi khung = 1/8 vòng).
- Đủ 4 dáng: chạm đất A → chân sau co lên đưa qua → chạm đất B → chân kia co lên.
- Thân nhún 7 px mỗi bước (2 lần / vòng); áo choàng phấp phới theo nhịp bước; Nữ có tóc trễ theo đầu.
- Vẫn chỉ xoay mảnh Codex quanh pivot; lắp kiểm tra lệch 0 px. Chân y=620, edge alpha 0%.
- Thông số: `animations_run_v2.json`; xem trước `preview_run_v2.gif`; tổng hợp `run_v2_contact.jpg`.

## Đề nghị phía code game (Luna)
Hiện `heroAnimDraw` chọn khung chạy theo ĐỒNG HỒ (`stripFrame(e.dur, t*1000, true)`) → chân không khớp tốc độ di chuyển (trượt đất), bắt đầu chạy có thể rơi vào giữa bước.
Nên chọn khung theo quãng đường: `fi = Math.floor(((h.walkPh % (2*Math.PI)) / (2*Math.PI)) * 8) % 8`, với 1 vòng `walkPh` (2π) = 2 bước chân. Khi bắt đầu chạy đặt `walkPh = 0` để vào từ khung chạm đất.
Đổi dải: `run: { src: <kiemsi_nam_run_8f>, dur: [70,70,70,70,70,70,70,70] }` (tương tự 5 hero kia).
