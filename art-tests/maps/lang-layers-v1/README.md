# Làng Khởi Đầu: tách lớp vật cản và vật trên cao cho toàn map (v1)

GAME-ART-CORE (Claude), 2026-11-29. Chỉ làm art và dữ liệu bản đồ, không sửa code game.
Nối tiếp `../lang-gate-fg-v1/`: cổng làng giữ nguyên như bản đó.

## Nguyên tắc (anh Do)
| Phần | Ví dụ | Xử lý |
|---|---|---|
| **Gốc / chân chạm đất** | thân cây, chân tường nhà, chân đá, chân cột cờ, bụi thấp, hàng rào | vẫn vẽ trên nền; **chặn** trong lưới |
| **Phần trên cao** | tán lá, mái nhà, phần trên tường, lá cờ, ngọn đá | sprite riêng, vẽ đè lên hero khi hero đứng sau; **đi được** |
| **Địa hình** | sông, thác, vách đá, lâu đài trên dốc, rừng sát mép map, bờ sông | giữ lưới cũ |

## File
- `lang_khoi_dau_2800_ground.webp`:
  - 2800×2800, WebP lossless, thay cho `maps-desktop-v2/game/lang_khoi_dau_2800.webp`.
  - Đã gỡ phần trên cao của 268 vật thể và lấp bằng vân cỏ, đường đất, đá lát lấy từ chính map này. Lấp không dùng AI.
  - Vùng cổng lấy từ `lang-gate-fg-v1`.
  - Ngoài vùng gỡ và vùng cổng, pixel trùng tranh gốc (script `assert`).
- `objects/obj_*.webp` (268 file): sprite RGBA lossless, pixel lấy nguyên từ tranh gốc. Mỗi sprite chứa cả vật thể, kể cả chân đế.
- `layers.json`:
  - Mỗi vật có `file`, `kind` (`canopy` / `structure` / `gate`), `x`, `y`, `w`, `h` (tọa độ thế giới, vẽ 1:1) và `baseY`.
  - `baseY` là điểm chạm đất, dùng để sắp Y. Với tán cây, `baseY` là chân thân cây bên dưới tán.
  - Danh sách đã sắp theo `baseY`. Cổng làng nằm trong danh sách với `baseY` 2546.
- **Kiểm chứng**: vẽ nền rồi chồng toàn bộ sprite theo `baseY` thì **khớp tranh gốc 100 %** (sai số 0), ngoài viền 1 px của cổng như ghi trong bản v1.
- `collision_patch.json`: hàng RLE cũ và mới.
  - Đã ghi thẳng vào `maps-desktop-v2/maps_collision.json` (key `lang_khoi_dau`).
  - Ô bị chặn giảm **69,9 % → 55,5 %**; vẫn **1 vùng đi được**.
- `collision_before_after.jpg`: lưới cũ (trái) và lưới mới (phải).
- `comparison.jpg`: hero đứng sau tán cây, sau mái nhà và sau lá cờ quảng trường, mỗi chỗ có 3 khung: gốc, 100 %, mờ 35 %.

## Lưới vật cản mới: cách tính
1. Tách vật thể khỏi nền (cỏ, đường, đá lát, nước), rồi chia vật thể thành **lá** và **không phải lá**.
2. **Không phải lá** (tường, thân cây, đá, cột, rào):
   - Chỉ dải đáy chạm đất mới chặn.
   - Dải đo từ điểm thấp nhất trong khoảng ±40 px, nên lá cờ treo không bị tính là chân.
   - Dày tối đa nửa chiều cao vật, hoặc 0,35 × bề rộng + 10 px.
3. **Lá**:
   - Tán lớn không chặn.
   - Bụi nhỏ (dưới 3 500 px, thấp dưới 75 px) chặn ở chân.
   - Tán không dò được thân thì đặt một thân hình elip ở giữa đáy tán.
4. Quy tắc theo ô:
   - Ô cũ đang chặn chỉ giữ chặn khi có ≥ 25 % chân đế, ≥ 35 % địa hình hoặc ≥ 35 % nước, hoặc khi nằm trên đường chạm đất của một chân đế (thân cây, cột mảnh).
   - **Không có ô nào trước đi được mà nay bị chặn**, nên cầu và lối cũ vẫn thông.
   - Ô mới mở nhưng bị kẹt kín (túi dưới tán, không tới được) thì để chặn.
5. Vùng cổng (hàng 80–92, cột 42–57) giữ đúng bản `lang-gate-fg-v1`.

## Quy tắc vẽ cho engine
- Vẽ `ground`.
- Gom sprite trong `layers.json`, hero, quái và NPC vào **một danh sách Y-sort**: sprite dùng `baseY`, nhân vật dùng y chân.
- Chỉ vẽ sprite có khung giao camera.
- Làm mờ 0,35 (lerp khoảng 0,2 s) cho sprite có `baseY` > chân hero và khung giao khung hero.
- **Bắt buộc đổi lưới cùng lúc với lớp sprite.** Nếu chỉ đổi lưới mà vẫn vẽ map một lớp, hero sẽ đi đè lên mái nhà và tán cây.

## Hạn chế (v1, tách tự động theo màu)
- Vài mái nhà có mép mái chạm cỏ nên một phần mái bị tính là chân và ở lại trên nền. Khi mờ, mái chỉ mờ một phần.
- Nền lấp dưới mái nhà lớn nhìn loang (khung giữa ở `comparison.jpg`). Chỉ lộ khi mờ 35 %.
- Watershed cắt vài cụm cây sát vùng địa hình theo đường thẳng. Ở 100 % không thấy; khi mờ thấy vệt cắt.
- Lưới dựa trên màu nên có thể còn vài ô chưa khít. Luna/Muse thấy ô nào sai thì sửa thẳng dòng RLE.
- File nền 11 MB vì lossless. Tổng sprite 4,1 MB.

## Tái lập
Trong thư mục chứa `src.png` (bản PNG của tranh gốc), chạy `tools/1_objects.py` → `2_footprints.py` → `3_build_layers.py` → `4_collision.py` → `5_preview.py`.
