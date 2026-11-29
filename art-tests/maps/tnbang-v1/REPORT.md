# Thảo Nguyên Băng (`tnbang`): ghép trên khung mới (tnbang-v1)

GAME-ART-CORE (Claude), 2026-11-29. Công thức của bản Làng `lang-frame-v2` (anh Do và Luna đã duyệt). Không sửa code game.
- Khung: `art-tests/maps/frames-v1/frame_bang.jpg`.
- Vật thể: `art-tests/map-asset-trees-v2/` (cây) và `art-tests/map-asset-core-v1/` (đá).
- **Chờ Luna QC.**

## Khổ và nền
- Thế giới **3864 × 2912**, lưới **138 × 104** ô 28 px (khoảng 3 lần khung).
- Nền `ground_3864x2912.webp`: phóng Upscayl `ultramix-balanced-4x` rồi thu về khổ thế giới, giống làng.

## Vật thể
- **16 cây**: `tree_pine` 3, `tree_pine_snow` 13.
- **0 đá**: , đặt ở mép vách và bờ nước.
- Map săn quái nên **không có nhà**.
- Luật đặt vật:
  - gốc cây trên nền trống, cách đường ≥ 60 px;
  - tán đè đường ≤ 3 %, đè nước ≤ 10 %;
  - các gốc cách nhau ≥ 190 px;
  - chừa trống quanh cổng (230 px) và điểm hạ cánh (260 px), chỗ cạn hoặc cầu.
- Mỗi cây có bóng (`shadow.png` đã sửa), thân là `entity`, tán là `fg` mờ 0,35. Mỗi đá có bóng do Claude tạo trong `shadows/`.

## Lưới vật cản (`collision.json`)
- **Chặn:** nước (sông, hồ), mặt vách đá, chân cây và chân đá, viền map 1 ô.
- Vùng sau vách không tới được thì khoá: **886 ô**. Cây trên các cao nguyên đó chỉ để trang trí.
- Khung 1290×968 → thế giới **3864×2912** (lưới 138×104).
- **Cầu gỗ** (`map-asset-core-v1/water/wood_bridge`, cỡ gốc 384×192) bắc qua khúc sông băng hẹp nhất nối bãi tuyết tây với bờ đông, neo (2646, 1582).
  - Mặt cầu (`deck`, layer `ground`) là vùng đi được đè lên nước; 2 lan can chặn.
  - `rail_back` sortY = neo − 34, `rail_front` sortY = neo + 46 (theo metadata Codex), nên hero trên cầu bị lan can trước che chân (`bridge_test.jpg`).
  - Nhờ cầu, **bờ đông đã đi được**: ô chặn 54,5 % → 37,6 %. Phần còn khoá (886 ô) là các mỏm sau vách băng.
  - Lưu ý engine: chưa đọc được `walkable` override và lan can tách lớp; cần adapter như MAP_ASSET_SPEC.
- Kết quả: **37.6 % ô chặn, 1 vùng đi được**.

## Zone (`objects.json` → `zones`)
- `safe`: tâm (1162, 2562), r = 239, gần điểm hạ cánh của cổng `tn2`; ô đi được: có.
- `portals`: mỗi cổng có `x`, `y` (điểm kích hoạt gần cuối đường mòn), `landing` (chỗ người chơi xuất hiện khi tới từ map kia), `no_spawn` (r = 120 quanh điểm hạ cánh) và `active`.

| Cổng | Hướng | Sang | Điểm cổng | Hạ cánh | Đường mòn chạm mép | Ghi chú |
|---|---|---|---|---|---|---|
| I0 | nam | **tn2** | (1185, 2790) | (1190, 2620) | **không**: cổng đặt trong ngách hang (khung không có lối chạm mép), Luna duyệt | cuối đường tuyết vẽ sẵn chạm mép nam (đường tuyết gần trùng màu tuyết nên đặt theo mắt, không tự dò) |
| I1 | tây | **bang1** | (100, 1590) | (330, 1560) | **không**: cổng đặt trong ngách hang (khung không có lối chạm mép), Luna duyệt | cuối đường tuyết vẽ sẵn chạm mép tây (đặt theo mắt) |

**Ghi chú:**
- Đường tuyết vẽ trong khung gần trùng màu với tuyết, nên bộ tự dò lối ra không bắt được. **2 cổng đặt theo mắt** đúng chỗ đường tuyết chạm mép nam và mép tây.
- Cây: `tree_pine_snow` chính, xen ít thông core (đúng lệnh). Cây đặt trên các bãi tuyết phẳng, không đè đường tuyết, không đặt trên mép vách.
- Không đặt đá (thư viện chỉ có đá xám ấm, lệch tông tuyết).

## File
| File | Nội dung |
|---|---|
| `ground_3864x2912.webp` | nền |
| `objects.json` | vật thể (`parts`: shadow / entity / fg, `sortY` = `anchor.y`, `fade` 0,35 cho tán), `collision`/`occlusion` theo tọa độ thế giới, `zones` |
| `collision.json` | lưới RLE, cùng định dạng `maps_collision.json` |
| `preview.jpg` | ảnh ghép thu nhỏ + hero sau tán 2 cây (không mờ / mờ 0,35) |
| `bridge_test.jpg` | hero đi trên cầu (lan can trước che chân) |
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), safe (xanh lá), cổng (xanh dương = hoạt động, xám = dự trữ), vùng cấm sinh quái (cam) |
| `composite_3864x2912.jpg` | ảnh ghép đúng khổ |
| `tools/` | `build_map.py` + `configs.json` (chạy `python build_map.py tnbang`), `preview_map.py`, `classes_debug.jpg` (phân loại nền), `build_stats.json` |

**Quy tắc vẽ và mờ:** giống làng. Vẽ nền → mọi lớp `shadow` → Y-sort lớp `entity` cùng nhân vật; lớp `fg` vẽ ngay sau `entity` của chính vật đó, mờ khi chân nhân vật < `anchor.y` và thân nằm trong `occlusion`.

## Rương đào (`objects.json` → `chests`, `zones.chests`)
- Dùng `map-asset-core-v1/decorations/dig_chest` (cỡ 128). Mặc định `default_state: "hidden"` (chôn, người chơi đào lên).
- Chỗ đặt: ô đi được có khoảng trống ≥ 2,5 ô, ưu tiên ngách cụt, góc kẹt vách/cây; cách cổng và điểm hạ cánh ≥ 520 px, cách vùng safe ≥ 350 px ngoài bán kính, các rương cách nhau ≥ 900 px; không đè gốc cây/đá.
- Mỗi rương có `states` (hidden / dug / buried / closed / open → danh sách lớp), `parts` (dig_decal, body, lid_closed, lid_open), `collision` chỉ bật ở trạng thái `closed`/`open` nên **không** ghi vào `collision.json`, `interaction` r = 48.
- Phần thưởng, thời gian đào, lưu trạng thái: chưa làm (việc của Luna).
- Ảnh: `chests.jpg` (rương vẽ ở trạng thái đóng, vòng vàng).

| Rương | Tọa độ |
|---|---|
| chest_00 | (3094, 1218) |
| chest_01 | (1750, 210) |
| chest_02 | (2590, 1974) |
| chest_03 | (3738, 2786) |
