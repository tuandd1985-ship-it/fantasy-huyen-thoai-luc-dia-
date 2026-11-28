# Kiếm Sĩ Nam v2: lắp lại với bộ nghiêng + hai tay kiếm mới của Codex

GAME-ART-CORE (Claude), 2026-11-29. Nguồn: `../side/`, `../front-variants/overhead/`, `../front-variants/backswing/` (commit 459af5d) và bộ chính diện `../../parts/kiemsi-nam/`. **Chỉ xoay/dịch bộ phận quanh trục; không vẽ thêm.** Không sửa source game.

- Mỗi khung chọn 1 trong 5 cách ghép: chính diện, chính diện + tay overhead, chính diện + tay backswing, nghiêng (phải), nghiêng lật (trái). Ghi ở `rigs_per_frame`.
- Tay mới dùng **3 mảnh khớp** (không dùng ảnh nguyên cụm), thay đúng 3 lớp tay phải cũ, z 14–16 nên vẽ trên đầu.
- Kiểm tra bộ nghiêng: ghép dáng gốc so `side/assembled.png`: **0 px lệch**.
- Chuẩn: ô 768×640, chân y = 620, thu 0,95 quanh chân như các dải trước. File `animations_v2.json`.

| Hành động | File | Khung | durations_ms | hit | Thay đổi so với bản trước |
|---|---|---:|---|---:|---|
| Đứng nghiêng | `kiemsi_nam_v2_idle_side_2f.png` | 2 | 600, 600 | – | **Mới**: dùng khi đi ngang |
| Chạy nghiêng | `kiemsi_nam_v2_run_side_6f.png` | 6 | 6×90 | – | **Mới**: chạy ngang thật, đùi ±34–38°, gập gối, thân ngả trước 8°, áo choàng bay sau, nhún 8 px. Đi sang trái thì game lật ngang. |
| Đánh thường | `kiemsi_nam_v2_attack_5f.png` | 5 | 70,80,60,100,90 | 2 | Khung lấy đà dùng **tay backswing** (kiếm kéo về sau) |
| Trảm Kiếm | `kiemsi_nam_v2_tram_kiem_8f.png` | 8 | 60,90,90,50,110,120,90,90 | 4 | 2 khung lấy đà dùng **tay overhead**: kiếm giơ cao, **không còn bị đầu che** |
| Kiếm Vũ | `kiemsi_nam_v2_kiem_vu_8f.png` | 8 | 60,80,70,70,70,70,70,100 | 2 | **Xoay người thật**: chính diện → kéo kiếm (backswing) → nghiêng phải → nghiêng trái → chính diện → nghiêng phải → nghiêng trái → về; kiếm nằm ngang suốt vòng |
| Địa Chấn | `kiemsi_nam_v2_dia_chan_7f.png` | 7 | 80,120,90,60,160,110,100 | 3 | Lấy đà + bật lên dùng **tay overhead** |
| Thiên Kiếm | `kiemsi_nam_v2_thien_kiem_7f.png` | 7 | 90,100,160,200,80,140,110 | 4 | 3 khung giơ kiếm / bay / giữ dùng **tay overhead**: kiếm giơ cao rõ |

QC: **mép ô alpha 0 %** ở mọi khung, mỗi ô 1 khối chính. Chân y 612–622; khung nhún khi chạy và bật nhảy là cố ý; Địa Chấn/Thiên Kiếm có mũi kiếm chạm thấp hơn đường chân 6–9 px ở khung chém (cố ý).

## Giới hạn (Luna quyết)
1. **Chưa có bộ nhìn sau**: vòng xoay Kiếm Vũ dùng nghiêng phải → nghiêng trái (lật) thay cho khung quay lưng. Ở 70 ms/khung đọc được là xoay; muốn hoàn hảo cần bộ phận nhìn sau.
2. Bộ nghiêng dùng một thanh kiếm hơi khác tỉ lệ bộ chính diện (Codex đã ghi). Khi xoay nhanh khó thấy; Luna duyệt thẩm mỹ.
3. Ở bộ nghiêng, chân bị váy giáp che một phần, nên bước chạy rõ ở cẳng chân và bàn chân.
4. Các file v2 **không ghi đè** dải cũ trong `art-tests/parts/kiemsi-nam/anim/`. Luna chọn bản nào vào game.
