# Claude: nâng nét + chỉnh màu + vật cản cho lô map của Codex

GAME-ART-CORE (Claude), 2026-11-29. Không sửa source game.

- **Nét**: dùng **ảnh nguồn ImageGen** (`../sources/`) + Upscayl `digital-art-4x` (4×) rồi hạ về kích thước game. Nét hơn bản Lanczos của Codex. Chỉnh màu theo ART_DIRECTION (nền trầm hơn hero, giữ sáng nước độc/ánh trăng).
- **Vật cản**: `maps_collision.json`, **cùng định dạng `FOREST_GRID_RLE`** (mỗi dòng = các khoảng cột bị chặn), kèm `zones` (safe dưới, boss trên, elite trái, portal phải; đã đặt vào chỗ đi được). Kiểm tra bằng mắt: `debug/<id>_collision.jpg` (đỏ = chặn).
- Mọi chỗ đi được nối thành 1 vùng (`walkable_regions = 1`).

| id | Map | Ảnh game | Lưới | Đi được | Vùng |
|---|---|---|---|---:|---:|
| `thao_nguyen_2_faithful` | Thảo Nguyên 2 (bám bố cục) | `game/thao_nguyen_2_faithful_2804x2244.webp` 2804×2244 | 100×80 | 54.0 % | 1 |
| `thao_nguyen_2_clean80` | Thảo Nguyên 2 (thoáng 80%) | `game/thao_nguyen_2_clean80_2804x2244.webp` 2804×2244 | 100×80 | 76.3 % | 1 |

## So với lưới cũ `FOREST_GRID` (Thảo Nguyên 2 hiện tại, 72,4 % đi được)
| Bản | Ô trùng | Ô cũ chặn → nay đi được | Ô cũ đi được → nay chặn |
|---|---:|---:|---:|
| faithful | 67.9 % | 548 | 2019 |
| clean80 | 68.8 % | 1405 | 1093 |

**Kết luận: cả hai bản đều KHÔNG dùng được lưới cũ** (chỉ trùng khoảng 68 % ô; bản faithful dời cây/đá/sông nên hơn 2 000 ô cũ đi được nay vướng vật). Muse dùng lưới mới trong `maps_collision.json` cho bản nào Luna chọn.
- **clean80**: 76 % đi được, đúng mục tiêu 75–85 %, giữa map thoáng, 2 sông ở rìa có cầu. **Em đề xuất dùng bản này.**
- **faithful**: chỉ 54 % đi được. Bản này ImageGen vẽ dày cây/đá/pha lê hơn bản gốc nên còn chật hơn map hiện tại; không đạt mục tiêu "sạch".

## Lưu ý cho Muse
- Cây/đá vẽ liền tranh nên nhân vật luôn hiện đè lên; muốn đi khuất sau cần tách lớp như pilot `maps-anh-do/layers/`.
