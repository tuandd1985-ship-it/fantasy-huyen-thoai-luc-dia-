# Tách lớp cổng làng: Làng Khởi Đầu (v1)

GAME-ART-CORE (Claude), 2026-11-29. Chỉ làm art và dữ liệu bản đồ, không sửa code game.
Nguồn: `art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp` (2800×2800).

## Chia 3 lớp
| Lớp | Gồm | File |
|---|---|---|
| **Nền đi được** | đường đá, cỏ, kể cả chỗ sau lá cờ, sau thân trụ, dưới vòm | `lang_khoi_dau_2800_ground.webp` |
| **Vật cản chạm đất** | 4 chân đế: 2 bệ cột cờ và 2 chân trụ vòm | vẫn vẽ trên nền; chặn trong lưới vật cản |
| **Vật trên cao** | toàn bộ cổng: vòm, đá đỉnh, 2 trụ, 2 cán cờ và lá cờ, cả phần chân đế | `lang_gate_fg.webp`, vẽ đè lên nhân vật |

Khi cổng mờ 35 %, người chơi thấy cỏ và đường đá phía sau. Chân đế vẫn đặc vì nằm trên nền, đúng là vật cản thật.

## File
- `lang_khoi_dau_2800_ground.webp`:
  - 2800×2800, **WebP lossless**.
  - **Ngoài vùng cổng, pixel trùng từng giá trị với tranh gốc**: script `assert` 0 pixel lệch.
  - Vùng vẽ lại là 60 422 px, nằm trong khung x 1164, y 2268, w 474, h 319.
  - Nặng 10,8 MB vì lossless (bản gốc lossy 2,5 MB). Nén lossy lại sẽ làm lệch pixel toàn tranh.
- `lang_gate_fg.webp`:
  - RGBA lossless, 470×315, đặt tại **x 1166, y 2270** (tọa độ thế giới, tỉ lệ 1:1).
  - Mép cổng có viền trong suốt 1 px. Dưới viền đó, màu được kéo dài từ màu viền tối của cổng, nên lọc bilinear không ra viền trắng hay viền xanh cỏ.
  - Ghép cổng ở 100 % lên nền mới thì khớp tranh gốc: sai số 0 trong toàn bộ thân cổng.
- `meta.json`: khung cắt, tọa độ chân đế, quy tắc vẽ và làm mờ, bản sửa lưới vật cản (hàng cũ và mới).
- `comparison.jpg`: 6 khung.
  1. Tranh gốc.
  2. Nền mới, kèm ô vật cản mới (đỏ) và chân đế (vàng).
  3. Hero dưới vòm, cổng 100 %.
  4. Hero dưới vòm, cổng 35 %.
  5. Hero đứng sau lá cờ trái, cổng 100 %.
  6. Hero đứng sau lá cờ trái, cổng 35 %.
- `tools/`: script tái lập, chạy theo thứ tự 1→4.

## Sửa lưới vật cản (`art-tests/maps-desktop-v2/maps_collision.json`, map `lang_khoi_dau`)
- Lưới tự động cũ chặn cả vùng lá cờ và đầu trụ (hàng 82–85), nên nhân vật không đi ra sau cờ được. **Sai.**
- Đã viết lại hàng 82–92, chỉ trong phạm vi cột 42–57. Giờ **chỉ ô có chân đế mới bị chặn** (phủ ≥ 30 % ô).
- Lối qua vòm thông ở cột 48–51.
- Sau khi sửa: `walkable_regions = 1`, `blocked_pct` từ 70,6 % xuống 69,9 %.
- Từng hàng cũ và mới ghi trong `meta.json` → `collision_fix.rows`. Muse/Luna chỉ cần thay các dòng RLE này trong bảng của game.

## Quy tắc vẽ đề xuất
- Sắp xếp theo Y: `gate_fg` coi như một sprite có **baseY = 2546** (chân trụ vòm).
  - Hero có `feetY < 2546` (đứng sau cổng hoặc dưới vòm): vẽ cổng đè lên hero.
  - Hero ở phía nam cổng: vẽ hero sau cổng.
- Làm mờ (cơ chế Luna đã có): độ đậm 0,35 khi `hero.feetY < 2546` và khung sprite hero chạm khung `gate_fg`.

## Cách lấp nền
- Không dùng AI vẽ lại.
- Bố cục đường và cỏ trong vùng lấp:
  - Nối theo mép đường thật ở phía trên cổng và mép trong hai chân trụ ở phía dưới.
  - Sát mép vùng lấp thì theo đúng loại đất liền kề, nên dải đường ngang phía trên được nối liền.
- Vân đường đá và vân cỏ lấy từ các mảng sạch gần cổng trong chính tranh làng (mỗi loại 80 ô mẫu), ghép mảnh 72 px, chồng mép 14 px.
- Chỉnh tông theo vòng đất xung quanh, có loại trừ chân đế và cây hoa.
- Vệt bóng ngang dưới vòm là bóng của cổng nên giữ nguyên.
