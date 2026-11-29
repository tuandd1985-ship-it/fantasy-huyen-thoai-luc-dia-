# Hang Tối (`hangtoi`): ghép trên khung mới (hangtoi-v1)

GAME-ART-CORE (Claude), 2026-11-29. Công thức của bản Làng `lang-frame-v2` (anh Do và Luna đã duyệt). Không sửa code game.
- Khung: `art-tests/maps/frames-v1/frame_hang.jpg`.
- Vật thể: `art-tests/map-asset-trees-v2/` (cây) và `art-tests/map-asset-core-v1/` (đá).
- **Chờ Luna QC.**

## Khổ và nền
- Thế giới **3864 × 2576**, lưới **138 × 92** ô 28 px (khoảng 3 lần khung).
- Nền `ground_3864x2576.webp`: phóng Upscayl `ultramix-balanced-4x` rồi thu về khổ thế giới, giống làng.

## Vật thể
- **0 cây**: .
- **18 đá**: `rock_01` 6, `rock_02` 6, `rock_03` 6, đặt ở mép vách và bờ nước.
- Map săn quái nên **không có nhà**. Hang không có cây: chỉ đá thư viện, cộng các khối đá và vách vẽ sẵn trong khung.
- Luật đặt vật:
  - gốc cây trên nền trống, cách đường ≥ 60 px;
  - tán đè đường ≤ 3 %, đè nước ≤ 10 %;
  - các gốc cách nhau ≥ 240 px;
  - chừa trống quanh cổng (230 px) và điểm hạ cánh (260 px), chỗ cạn hoặc cầu.
- Mỗi cây có bóng (`shadow.png` đã sửa), thân là `entity`, tán là `fg` mờ 0,35. Mỗi đá có bóng do Claude tạo trong `shadows/`.

## Lưới vật cản (`collision.json`)
- **Chặn:** nước (sông, hồ), mặt vách đá, chân cây và chân đá, viền map 1 ô.
- Vùng sau vách không tới được thì khoá: **63 ô**. Cây trên các cao nguyên đó chỉ để trang trí.
- Sàn hang đi được; vách đá, vực tối và hồ nước bị chặn.
- Kết quả: **69.4 % ô chặn, 1 vùng đi được**.

## Zone (`objects.json` → `zones`)
- `safe`: tâm (630, 630), r = 238, gần điểm hạ cánh của cổng `tn1`; ô đi được: có.
- `portals`: mỗi cổng có `x`, `y` (điểm kích hoạt gần cuối đường mòn), `landing` (chỗ người chơi xuất hiện khi tới từ map kia), `no_spawn` (r = 120 quanh điểm hạ cánh) và `active`.

| Cổng | Hướng | Sang | Điểm cổng | Hạ cánh | Đường mòn chạm mép | Ghi chú |
|---|---|---|---|---|---|---|
| I0 | NW | **tn1** | (450, 420) | (640, 620) | **không**: cổng đặt trong ngách hang (khung không có lối chạm mép), Luna duyệt | đầu ngách tây bắc trong hang |
| I1 | SE | **hangphale** | (3420, 1900) | (3150, 1850) | **không**: cổng đặt trong ngách hang (khung không có lối chạm mép), Luna duyệt | đầu ngách đông nam trong hang |

**Ghi chú cổng:** khung hang này **kín bốn phía, không có ngách nào chạm mép map**. Cổng sang tn1 và hangphale đặt **trong ngách cụt** của hang (cổng hang kiểu dịch chuyển). Không vẽ thêm lối đi. Luna quyết có giữ cách này không.
- Hang không đặt cây. Đá thư viện (18 tảng) dựa sát vách, cách nhau ≥ 260 px, không chắn ngách.

## File
| File | Nội dung |
|---|---|
| `ground_3864x2576.webp` | nền |
| `objects.json` | vật thể (`parts`: shadow / entity / fg, `sortY` = `anchor.y`, `fade` 0,35 cho tán), `collision`/`occlusion` theo tọa độ thế giới, `zones` |
| `collision.json` | lưới RLE, cùng định dạng `maps_collision.json` |
| `preview.jpg` | ảnh ghép thu nhỏ + hero sau tán 2 cây (không mờ / mờ 0,35) |
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), safe (xanh lá), cổng (xanh dương = hoạt động, xám = dự trữ), vùng cấm sinh quái (cam) |
| `composite_3864x2576.jpg` | ảnh ghép đúng khổ |
| `tools/` | `build_map.py` + `configs.json` (chạy `python build_map.py hangtoi`), `preview_map.py`, `classes_debug.jpg` (phân loại nền), `build_stats.json` |

**Quy tắc vẽ và mờ:** giống làng. Vẽ nền → mọi lớp `shadow` → Y-sort lớp `entity` cùng nhân vật; lớp `fg` vẽ ngay sau `entity` của chính vật đó, mờ khi chân nhân vật < `anchor.y` và thân nằm trong `occlusion`.

## Rương đào (`objects.json` → `chests`, `zones.chests`)
- Dùng `map-asset-core-v1/decorations/dig_chest` (cỡ 128). Mặc định `default_state: "hidden"` (chôn, người chơi đào lên).
- Chỗ đặt: ô đi được có khoảng trống ≥ 2,5 ô, ưu tiên ngách cụt, góc kẹt vách/cây; cách cổng và điểm hạ cánh ≥ 520 px, cách vùng safe ≥ 350 px ngoài bán kính, các rương cách nhau ≥ 900 px; không đè gốc cây/đá.
- Mỗi rương có `states` (hidden / dug / buried / closed / open → danh sách lớp), `parts` (dig_decal, body, lid_closed, lid_open), `collision` chỉ bật ở trạng thái `closed`/`open` nên **không** ghi vào `collision.json`, `interaction` r = 48.
- Phần thưởng, thời gian đào, lưu trạng thái: chưa làm (việc của Luna).
- Ảnh: `chests.jpg` (rương vẽ ở trạng thái đóng, vòng vàng).

| Rương | Tọa độ |
|---|---|
| chest_00 | (1666, 2058) |
| chest_01 | (294, 1946) |
| chest_02 | (2562, 938) |
