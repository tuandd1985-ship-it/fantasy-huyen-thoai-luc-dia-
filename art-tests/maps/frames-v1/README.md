# Khung map v1 — nền cho bộ map vẽ lại theo lớp

- **Nguồn:** anh Do nhờ ChatGPT vẽ ngày 2026-11-29, Luna đưa lên GitHub.
- Đây là **KHUNG NỀN** (đất, đường, sông, vách) — bố cục **MỚI**, khác map hiện tại trong game. Nhà cửa/cây cối do Codex đang vẽ riêng thành vật thể tách lớp, không nằm trong các khung này.

## Danh sách khung

| File | Nội dung |
|---|---|
| `frame_lang_khoi_dau.jpg` | Khung Làng: quảng trường đá trung tâm, 6 nền đất trống để đặt nhà, cổng ở cạnh dưới, sông + thác + cầu gỗ bên phải |
| `frame_thao_nguyen_song.jpg` | Thảo nguyên: sông uốn khúc + chỗ cạn lội qua ở giữa |
| `frame_thao_nguyen_ho.jpg` | Thảo nguyên: đường mòn + hồ nhỏ + sông ở góc phải dưới |
| `frame_bang.jpg` | Vùng băng: tuyết, sông/hồ băng xanh ngọc, vách băng |
| `frame_hang.jpg` | Hang: nền đất nâu cam, vách đá, hồ nước phát sáng |
| `frame_hang_ho_trung_tam.jpg` | Hang hồ trung tâm: nền đất vàng nâu, hồ xanh ngọc lớn ở giữa-trên có đảo nhỏ, vách đá xám |
| `frame_hang_lua.jpg` | Hang lửa/dung nham: nền đá xám tím, sông và hồ dung nham cam rực, thác dung nham |
| `frame_hang_thac_nuoc.jpg` | Hang thác nước: nền đất vàng nâu, sông + thác nước xanh ở cạnh trái, nhiều hồ nhỏ |
| `frame_hang_bang.jpg` | Hang băng: nền đá xanh xám lạnh, tinh thể băng trên vách, hồ băng xanh ngọc |
| `frame_hang_vach_cao.jpg` | Hang vách cao: nền đất nâu, vách đá cao, hồ xanh ngọc ở các góc |

## Cách đặt file vào repo (cho Claude)

- Gói này được chuyển qua file zip (GitHub connector không đẩy được file nhị phân).
- Giải nén zip vào thư mục gốc của repo game sao cho đường dẫn cuối cùng là `art-tests/maps/frames-v1/` (bên trong có đủ 10 file `.jpg` + `README.md` này), rồi commit như thường lệ.

## Việc của Claude khi lắp ghép

- Chờ bộ vật thể của Codex, đặt lên khung theo bố cục hợp lý.
- Dựng lưới va chạm từ sông/vách/tường hang của khung.
- Đề xuất zones (an toàn/cổng/dịch chuyển) trong REPORT.
- Tán cây/mái nhà/cổng là lớp tiền cảnh có hiệu ứng mờ khi nhân vật đi dưới (kỹ thuật giống gói tách lớp cổng làng).

Luna QC và gắn vào game sau cùng.
