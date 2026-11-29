# Lắp map từ khối vẽ riêng (cây, bụi, đá, nhà, cờ...)

GAME-ART-CORE (Claude), 2026-11-29. Công cụ: `tools/assemble_map.py`. Không sửa code game.

Codex vẽ từng khối riêng, nền trong suốt. Công cụ này đặt khối lên nền, sắp thứ tự vẽ theo chiều sâu và tính vật cản:
**chỉ chân chạm đất chặn** (gốc cây, chân tường, chân đá, chân cột). Tán lá, mái, cờ, ngọn đá thì hero đi ra sau được.

## Codex giao: `art-tests/map-props/<ten-map>/`
- Mỗi khối 1 PNG RGBA, cắt sát, không viền trắng.
- `props.json`:
```json
{"props": [
  {"id": "cay_soi", "file": "cay_soi.png", "kind": "cay", "world_h": 250,
   "foot": [441, 1000], "base_w": 120, "footprint": [[380,980],[500,980],[500,1010],[380,1010]]}
]}
```
| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `id`, `file`, `kind` | có | `kind`: `cay`, `bui`, `da`, `nha`, `co`, `cot`, `hang-rao`, `hoa` (đi xuyên được), `khac` |
| `world_h` hoặc `scale` | nên có | chiều cao khi đặt vào map (px thế giới; hero cao khoảng 96 px) |
| `foot` | không | điểm chạm đất trong ảnh. Không có thì tự dò ở đáy khối |
| `base_w` | không | bề rộng chân chạm đất (px ảnh) |
| `footprint` | không | đa giác chân đế (px ảnh). Có thì dùng đúng đa giác này, chuẩn nhất cho nhà và cổng |

- Nếu có nền sạch (cỏ, đường, sông, không vật thể) thì để `ground.png` cùng thư mục.

## Đặt khối: `layout.json`
```json
{"map": "lang_khoi_dau", "world": [2800, 2800], "cell": 28, "ground": "ground.png",
 "terrain_block": "terrain.png",
 "place": [{"prop": "cay_soi", "x": 1040, "y": 2220, "flip": false, "scale": 1.0}],
 "hero_test": {"file": "hero.png", "h": 96, "feet": [[1040, 2150]]}}
```
- `x`, `y`: vị trí điểm chạm đất trên map.
- `terrain_block` (mask trắng = nước, vách) hoặc `terrain_from` (lấy lưới cũ): phần địa hình chặn sẵn.
- Có `flip` (lật ngang) và `scale` riêng cho từng chỗ đặt, để rừng đỡ lặp.

## Chạy
```
python tools/assemble_map.py <thư mục props> <layout.json> <thư mục ra>
```
Thư mục ra có:
- `props_game/*.webp`: khối đã thu về đúng cỡ thế giới, lossless.
- `layers.json`: nền và danh sách vật thể, mỗi vật có `file`, `kind`, `x`, `y`, `w`, `h`, `baseY`, `footprint`. Đã sắp theo `baseY`.
- `collision.json`: lưới RLE cùng định dạng `maps_collision.json`, kèm % ô chặn và số vùng đi được.
- `composite.jpg`: map đã ghép.
- `preview.jpg`: map ghép kèm chân đế (vàng), ô chặn (đỏ) và vạch `baseY` (xanh).
- `hero_test.jpg`: hero đứng sau các vị trí trong `hero_test`, mỗi vị trí 2 khung: 100 % và mờ 35 %.
- `checks.json`: cảnh báo khối ra ngoài map, chân đè nhau, chân đè nước/vách, lưới bị chia cắt.

## Luật chân đế mặc định
Dùng khi khối không có `footprint`. Chân là elip có đáy chạm `foot`; riêng nhà và hàng rào là hình chữ nhật.

| kind | Rộng chân (khi không có `base_w`) | Sâu |
|---|---|---|
| `cay` | 20 % bề rộng khối, tức thân cây | 0,45 × rộng chân |
| `bui` | 80 % | 0,40 × |
| `da` | 85 % | 0,45 × |
| `nha` | 90 % (hình chữ nhật) | 0,45 × |
| `co` | 25 % | 0,60 × |
| `cot` | 40 % | 0,60 × |
| `hang-rao` | 100 % (hình chữ nhật) | 0,08 × |
| `hoa` | không chặn | |
| `khac` | 60 % | 0,40 × |

Ô lưới bị chặn khi:
- chân đế phủ ≥ 25 % ô; hoặc
- là ô ngay tại điểm chạm đất, để thân mảnh và cột vẫn chặn; hoặc
- địa hình phủ ≥ 35 % ô.

## Quy tắc vẽ cho engine
Giống `lang-layers-v1`:
- Vẽ nền.
- Y-sort chung: khối dùng `baseY`, nhân vật dùng y chân.
- Làm mờ 0,35 khi khối có `baseY` lớn hơn y chân hero và khung khối chạm khung hero.

## Demo: `_demo/`
- Lấy 6 khối thử cũ của Rừng Xanh (`rung-xanh-map-sample/props_clean`) và nền cỏ `tile-v2`, đặt 19 khối lên map 1400×1008.
- Xem `_demo/out/preview.jpg` và `_demo/out/hero_test.jpg`.
- Chạy lại: `python ../tools/assemble_map.py . layout_demo.json out` trong `_demo/`.
