# QC: MAP ASSET CORE V1.0 (commit ba1cfbe)

GAME-ART-CORE (Claude), 2026-11-29. Lượt này chỉ kiểm tra: không sửa và không vẽ lại asset, không đụng engine hay gameplay.

## Cách kiểm tra
- Chạy `tools/validate_pack.py` của Codex: 49 asset, 177 tham chiếu ảnh, 8 bộ ghép lớp, 1 152 cặp mép. **Không báo lỗi.**
- Script riêng của em, trong `tools/` của thư mục này:
  - `qc_core.py`: so ghép lớp với `assembled.png`, đo viền alpha và RGB dưới alpha 0, tìm mảnh lạc, so polygon vật cản và vùng che với alpha thật, dò mép tile và frame nước.
  - `qc_sheet.py`: vẽ ảnh soi.
  - Số đo đầy đủ: `qc_numbers.json`.
- Ảnh soi:
  - `qc_houses.jpg`: 4 khung mỗi nhà (đủ lớp + vật cản đỏ + vùng che xanh + neo vàng / mái mờ 35 % / chỉ thân / chỉ mái).
  - `qc_trees.jpg`: cùng kiểu cho 3 cây.
  - `qc_rocks_bridge.jpg`: đá, cầu và rương kèm vật cản và vùng đi được.

## ĐẠT
| Hạng mục | Kết quả |
|---|---|
| 5 nhà: ghép thân + mái so với `assembled.png` | lệch tối đa 0,5/255 (làm tròn), **0 pixel lệch > 8** |
| 5 nhà: mái phủ thân | mái chồng xuống thân 35–140 px ở mọi cột, không có khe hở |
| 5 nhà: mái mờ 35 % | lộ phần thân cắt ngang (sàn, tường trong) gọn gàng, đúng ý "cutaway" |
| 5 nhà: vùng che | chỉ 206–326 px mái nằm ngoài polygon che (viền anti-alias) |
| 3 cây: ghép bóng → thân → tán so với `assembled.png` | **0 pixel lệch > 8** |
| 3 cây: thân giấu dưới tán | phần thân khuất dưới tán 94 px (sồi), 112 px (bạch dương), 151 px (thông); tán mờ không thấy đầu thân cụt |
| 3 cây: neo / vật cản | neo (256, 464) đúng tâm gốc (tâm thân đo được 254,5–255,5); vật cản elip ở gốc, tán không chặn |
| Bóng cây | màu đen, alpha ≤ 51, lớp riêng, nằm dưới gốc |
| Viền alpha toàn bộ PNG | viền tối (sáng 20–60 so với 65–155 bên trong); **không viền trắng** (≤ 7 px/ảnh); RGB dưới alpha 0 là (0, 0, 0) nên lọc bilinear không ra quầng sáng |
| Mép tile cỏ/đất | 128/128 cặp hợp lệ khớp tuyệt đối; 4 tile nền tự lặp khớp hai mép; không có pixel trong suốt |
| Nước sông | 16 trường hợp × 8 frame, 100 ms/frame; **1 024/1 024 cặp mép khớp** ở mọi pha; frame 7 → 0 nối liền như các frame khác (độ lệch 6,9 đều nhau); phần cỏ bờ đứng yên, chỉ nước chạy |
| Cầu gỗ | ghép theo thứ tự `deck → rail_back → rail_front` khớp `assembled` (lệch 0); vật cản là 2 dải lan can, vùng đi được nằm giữa |
| Rương | 4 lớp cùng canvas 256²; 4 trạng thái tĩnh xem ổn |

## CẦN SỬA (theo file)
### A. Vật cản / metadata
1. **`buildings/*/metadata.json` → `collision.polygons`: cả 5 nhà dùng chung một hình thang** `[[120,346],[392,346],[414,454],[98,454]]`, không theo thân thật của từng nhà:
   - `buildings/wood_hut/metadata.json`: 6 468 px vật cản nằm ngoài thân (thân lều hẹp).
   - `buildings/thatch_cottage/metadata.json`: 4 526 px ngoài thân. Thân tròn nhưng chân là hình thang, góc dưới thò ra ngoài (thấy rõ trong `previews/village-debug.png`).
   - `buildings/orange_inn/metadata.json`: 4 704 px.
   - `red_timber_house`, `blue_stone_house`: khoảng 2 400 px.
   - **Đề xuất:** đo hình thang theo đáy tường thật của từng nhà. Nhà tròn dùng elip hoặc đa giác 8 cạnh.
2. **`rocks/rock_0{1,2,3}/metadata.json`:**
   - Vật cản là elip dẹt cao khoảng 20 px ảnh (10 px thế giới), tràn xuống dưới đáy hình (neo y 216, đáy hình 223, elip tới 228).
   - Khoảng 1/3 diện tích vật cản nằm ngoài hình: 846–1 079 / 2 629–3 649 px.
   - **Đề xuất:** đặt elip lên phần chân đá trong hình, sâu khoảng 35–45 % chiều cao chân. `rock_01` là tảng tròn to, nên sâu hơn.
3. **Neo nhà `anchorPx` (256, 448), nhưng đáy thân và polygon vật cản tới y 454–455.** Lệch khoảng 4 px thế giới, nên `baseY` sắp lớp cao hơn chân tường thật. Chỉnh neo về 454, hoặc ghi rõ đây là dụng ý.

### B. Ảnh
4. **`buildings/wood_hut/body.png`:** có một mảnh lạc 5 px ở (104, 311), nằm ngoài thân. Xoá đi.
5. **`water/frames/*` (cả 120 frame):**
   - Nước chỉ trượt thẳng xuống, 8 px/frame, chu kỳ 64 px. Mọi ô sông chảy cùng một hướng.
   - Đoạn sông nằm ngang hoặc khúc cua sẽ thấy nước chảy **ngang qua lòng sông**, sai hướng.
   - **Đề xuất:** thêm bộ frame chảy ngang (hoặc theo hướng), hoặc ghi trong metadata hướng chảy để engine xoay UV.
6. **`ground/*.png`, `ground/transitions/*.png`, khúc sông `water/frames/bank_*` (thẩm mỹ, không phải lỗi kỹ thuật):**
   - Nền cỏ rất phẳng: độ chênh giữa hai cột liền kề chỉ 1,1/255. Trên diện rộng thấy rõ ô 64 px lặp lại.
   - Mép đường đất và bờ sông đi theo bậc thang vuông 64 px (`previews/tile-seams.png`, `forest.png`, `meadow_river.png`). Lệch hẳn với chất vẽ tay của nhà và cây.
   - **Đề xuất:**
     - thêm biến thể nền như chính DELIVERY_REPORT đã liệt kê;
     - thêm decal phủ mép (cỏ lấn, sỏi, hoa) để phá bậc thang;
     - nếu được thì vẽ thêm tile chéo hoặc góc tròn.

### C. Tỉ lệ (chờ anh Do / Luna quyết)
7. **Nhà quá nhỏ so với hero:**
   - Nhà hiển thị 320×320. Cửa ra vào cao khoảng 40 px thế giới, trong khi hero tham chiếu cao 135 px (gấp khoảng 3 lần cửa).
   - Trong `previews/village.png`, hero cao gần nửa căn nhà.
   - **Đề xuất:** đặt `displaySizeWorld` của nhà khoảng 448–512, hoặc chấp nhận nhà "mô hình" kiểu chibi. Cần chốt trước khi sản xuất hàng loạt.
   - Cây (256) và đá (128) thì hợp với hero.

### D. Bố trí mẫu (`samples/*.json`, không phải asset)
8. **`samples/meadow_river.json`:** `rock_01_13` đặt ở (1210, 850), **nằm gọn dưới tán `tree_oak_09`** (1200, 970). Đá bị tán che kín nên thành vật cản tàng hình: hero đi dưới tán sẽ bị chặn không rõ lý do (vệt đỏ trên tán trong `previews/meadow_river-debug.png`). Dời đá ra ngoài tán.
9. **`samples/village.json`:**
   - `tree_oak_05` (90, 380) có tán đè lên `thatch_cottage_00`.
   - `tree_birch_06` (1450, 390) có tán đè lên `blue_stone_house_02`.
   - Không sai vật cản, nhưng nhìn chật. Nên dời cây ra khoảng 60–80 px.
10. **`samples/forest.json` và `samples/meadow_river.json` có `reservedSpawns` giống hệt nhau** (npc 440,690; monster 450,520 / 1100,680 / 950,480). Có vẻ chép sang; `sample-checks.json` cũng báo trùng. Kiểm tra lại cho forest.

## Đề xuất tích hợp (chưa làm, chờ giao)
Engine hiện **chưa** đọc manifest, polygon vật cản, mái mờ theo nhóm hay cầu đè nước. Đúng như Codex ghi, không giả định là đã có.

Thứ tự em đề xuất cho Muse/Luna:
1. **Adapter đọc metadata → `PROP_DEFS` hiện có.** Đổi neo và polygon từ pixel ảnh sang pixel thế giới theo công thức trong `MAP_ASSET_SPEC.md`. Giai đoạn đầu quy polygon về **elip tương đương** (engine đã có va chạm elip), nên chạy được ngay mà chưa cần polygon.
2. **Vật thể nhiều lớp:**
   - Nhà = thân + mái. Cây = bóng + thân + tán.
   - Sắp chung theo `baseY` của gốc.
   - Mái và tán mờ 0,35 khi khung nhân vật ở sau nằm trong polygon che. Cơ chế làm mờ tán đã có, chỉ cần mở rộng theo nhóm.
3. **Nền tile 64 px + nước 8 pha dùng chung một đồng hồ.** Khi chưa có tile hướng chảy, nên để sông dọc như mẫu `meadow_river`.
4. **Cầu:**
   - Vùng đi được của cầu đè lên vật cản nước, rồi mới tới lan can.
   - `rail_back` sắp ở rootY − 34, `rail_front` ở rootY + 46.
5. **Lưới va chạm 100×100 của các map vẽ sẵn giữ riêng.** Map dựng từ tile thì xuất lưới bằng `art-tests/map-props/tools/assemble_map.py`; phải thêm bước đọc định dạng metadata này. Việc đó em làm khi được giao.
6. **Sau khi tích hợp, QA trên máy thật:**
   - điện thoại, chế độ AUTO tìm đường;
   - đạn bay qua tán và mái;
   - hero đi sau nhà và cây ở cả 4 hướng.

## Kết luận
- **Phần kỹ thuật lớp ảnh ĐẠT:** nhà và cây tách khớp tuyệt đối, viền sạch, tile và nước nối liền.
- **Trước khi sản xuất hàng loạt, cần sửa:**
  - vật cản riêng cho từng nhà;
  - vật cản của đá;
  - mảnh lạc ở `wood_hut`;
  - hướng nước chảy;
  - chốt tỉ lệ nhà so với hero;
  - 3 lỗi bố trí trong `samples/`.
