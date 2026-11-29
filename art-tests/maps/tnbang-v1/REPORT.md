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
- Vùng sau vách không tới được thì khoá: **3325 ô**. Cây trên các cao nguyên đó chỉ để trang trí.
- Khung 1290×968 → thế giới **3864×2912** (lưới 138×104).
- **Bờ đông bên kia sông băng không có cầu hay chỗ cạn** trong khung, nên toàn bộ dải đông (khoảng 3 300 ô) không tới được và bị khoá. Map chơi được là nửa tây (đường tuyết + các bãi tuyết). Muốn mở bờ đông thì cần vẽ thêm cầu: Luna quyết.
- Kết quả: **54.6 % ô chặn, 1 vùng đi được**.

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
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), safe (xanh lá), cổng (xanh dương = hoạt động, xám = dự trữ), vùng cấm sinh quái (cam) |
| `composite_3864x2912.jpg` | ảnh ghép đúng khổ |
| `tools/` | `build_map.py` + `configs.json` (chạy `python build_map.py tnbang`), `preview_map.py`, `classes_debug.jpg` (phân loại nền), `build_stats.json` |

**Quy tắc vẽ và mờ:** giống làng. Vẽ nền → mọi lớp `shadow` → Y-sort lớp `entity` cùng nhân vật; lớp `fg` vẽ ngay sau `entity` của chính vật đó, mờ khi chân nhân vật < `anchor.y` và thân nằm trong `occlusion`.
