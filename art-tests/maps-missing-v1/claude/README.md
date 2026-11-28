# Claude: nâng nét + chỉnh màu + vật cản cho lô map của Codex

GAME-ART-CORE (Claude), 2026-11-29. Không sửa source game.

- **Nét**: dùng **ảnh nguồn ImageGen** (`../sources/`) + Upscayl `digital-art-4x` (4×) rồi hạ về kích thước game. Nét hơn bản Lanczos của Codex. Chỉnh màu theo ART_DIRECTION (nền trầm hơn hero, giữ sáng nước độc/ánh trăng).
- **Vật cản**: `maps_collision.json`, **cùng định dạng `FOREST_GRID_RLE`** (mỗi dòng = các khoảng cột bị chặn), kèm `zones` (safe dưới, boss trên, elite trái, portal phải; đã đặt vào chỗ đi được). Kiểm tra bằng mắt: `debug/<id>_collision.jpg` (đỏ = chặn).
- Mọi chỗ đi được nối thành 1 vùng (`walkable_regions = 1`).

| id | Map | Ảnh game | Lưới | Đi được | Vùng |
|---|---|---|---|---:|---:|
| `dam_lay_doc` | Đầm Lầy Độc | `game/dam_lay_doc_2800x2800.webp` 2800×2800 | 100×100 | 74.6 % | 1 |
| `lau_dai_bong_dem` | Lâu Đài Bóng Đêm | `game/lau_dai_bong_dem_2800x2800.webp` 2800×2800 | 100×100 | 67.5 % | 1 |

## Lưu ý cho Muse
- **Lâu Đài**: một mảng sàn tối ở góc trên trái bị tính là chặn (dính liền tường). Nếu muốn đi vào, mở các ô đó trong RLE (hàng 8–18, cột 3–22).
- **Đầm Lầy**: chặn cây khô, rễ, ao độc ở rìa; giữa map thoáng hoàn toàn.
