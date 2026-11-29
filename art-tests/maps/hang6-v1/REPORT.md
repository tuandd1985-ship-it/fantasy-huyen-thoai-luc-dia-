# Hang Lửa Sâu (`hang6`): hang đi ngang (side-view) — hang6-v1

GAME-ART-CORE (Claude), 2026-11-29. Anh Do giữ hang 4-5-6 cũ, chơi **đi ngang**. Không vẽ lại, không sửa code game. **Chờ Luna QC.**
- Nguồn: `Desktop/map/hang6.png` (1536×1024), chủ đề dung nham. Phóng Upscayl ultramix ×4 rồi thu về **3864×2576** (×2.516, lưới 138×92 ô 28 px).
- Hang 4, 5, 6 **cùng một bố cục** (chỉ khác chủ đề), nên dùng chung một bộ đánh dấu (`tools/layout_hang4.json`, tọa độ khung). Đã chồng lên cả ba tranh để kiểm: khớp.

## Bố cục
- **5 tầng**: tầng đỉnh phải (P0), tầng 1 (P1, P1b), tầng 2 (P2, P2b), tầng 3 (P3, P3b, P3c), tầng đáy (P4).
- **4 cầu dây** (B1–B4) là sàn đi được.
- **4 thang**: L1 (tầng 1 ↔ 2, giữa trái), L2 (tầng 3 ↔ đáy, giữa trái), L3 (đỉnh ↔ tầng 1, phải), L4 (tầng 2 ↔ 3, giữa phải).
- **2 cửa hầm mỏ**: D1 (tầng 1, trái trên), D2 (tầng 3, phải).
- Mọi tầng nối với nhau: **1 vùng đi được**.
- Dung nham dưới đáy và các thác dung nham là trang trí, không có sàn ở đó. Ở chế độ dải, nhân vật không thể rơi xuống.
- Thang L2 (giữa trái, xuống tầng đáy) có vẽ trong tranh nhưng tối màu, nằm sát thác dung nham.

## `sideview.json` (dữ liệu đi ngang)
- `platforms`: đường mặt sàn (polyline, tọa độ thế giới); chân nhân vật đặt ở y của đường tại x đó. `kind`: `ledge` hoặc `bridge`.
- `ladders`: `x`, `top`, `bottom`, `w` 70. Chỉ leo lên xuống ở đây.
- `portals`: cửa hầm, có `door_box`, điểm kích hoạt, `landing`, `no_spawn` r 120.
- `spawn_slots`: **32 chỗ sinh quái** trên mặt sàn (không trên cầu), cách cửa ≥ 420 px, cách thang ≥ 140 px.
- `chests`: **3 rương đào** (`dig_chest`, mặc định ẩn), ở đầu tầng yên tĩnh: P3 trái, P0, P4 phải.
- `safe`: ngay điểm hạ cánh của D1, r 200.

## `collision.json` (dùng ngay với engine hiện tại)
- Engine đang là góc nhìn từ trên xuống, nên em xuất thêm **lưới dạng dải**: chỉ một dải cao 2 ô đứng trên mỗi mặt sàn và cột thang là đi được, còn lại chặn.
- Nhân vật đi trái phải dọc tầng, lên xuống bằng thang, giống đi ngang mà không cần trọng lực.
- 84.6 % ô chặn, 1 vùng đi được.
- Nếu Luna làm kiểu đi cảnh có trọng lực thì dùng `sideview.json`, bỏ lưới này.

## Cổng (ĐỀ XUẤT, Luna chốt)
Anh Do bỏ map săn quái cũ nên các cổng đang trỏ sang map cũ cần nối lại. Em đề xuất:

| Cửa | Sang | Ghi chú |
|---|---|---|
| D1 | **hanglua** | nối ngược từ hang nhìn từ trên xuống cùng chủ đề |
| D2 | **bosslua** | đấu trường boss cùng chủ đề |

## File
`ground_3864x2576.webp`, `sideview.json`, `collision.json`, `preview.jpg` (rương vẽ trạng thái đóng + hero đứng 3 chỗ để xem tỉ lệ), `hero_scale.jpg`, `collision_debug.jpg` (xanh lá = ô đi được, vàng = sàn, xanh lơ = cầu, xanh dương = thang, tím = cửa, đỏ = chỗ sinh quái, vàng tròn = rương), `tools/`.
