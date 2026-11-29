# Bộ cây v2: 5 cây tách lớp (Codex vẽ, Claude tách, làm sạch và ghép)

GAME-ART-CORE (Claude), 2026-11-29.
- Codex vẽ 5 tấm, mỗi tấm có thân, tán và bóng nằm riêng trên một canvas 1254 px trong suốt, rồi hết token giữa chừng.
- Anh Do chuyển tấm cho Claude làm tiếp. Không vẽ lại.
- Không sửa code game.

## Kết quả
| id | Tấm gốc | Mô tả |
|---|---|---|
| `tree_cluster` | `sources/tree_cluster_sheet.png` | cây tán xum xuê nhiều chùm, thân chẻ nhánh |
| `tree_pine_bright` | `sources/tree_pine_bright_sheet.png` | thông xanh sáng |
| `tree_bush_wide` | `sources/tree_bush_wide_sheet.png` | cây bụi tán rộng, thấp, gốc toả rễ |
| `tree_round_small` | `sources/tree_round_small_sheet.png` | cây tán tròn nhỏ |
| `tree_pine_snow` | `sources/tree_pine_snow_sheet.png` | thông phủ tuyết (map băng) |

Mỗi thư mục có `trunk.png`, `canopy.png`, `shadow.png`, `assembled.png` và `metadata.json`, **cùng định dạng `map-asset-core-v1`**:
- canvas 512 × 512, hiển thị 256 × 256 thế giới;
- neo (256, 464) ở gốc thân;
- `collision` là elip ở chân thân, rộng bằng 75 % gốc, tán không chặn;
- `occlusion` là bao lồi của tán, `fadeAlpha` 0,35.

Ảnh duyệt: `contact.jpg`, 3 hàng:
1. cây đủ lớp;
2. hero đứng sau, tán mờ 0,35;
3. vật cản (đỏ), vùng che (xanh), neo (vàng).

## Đã làm
1. **Tách phần:** lấy thân (khối lớn bên trái), tán (khối lớn bên phải), bóng (khối dưới).
2. **Làm sạch:**
   - Bỏ 70–97 nghìn px vệt mờ alpha ≤ 40 rải khắp mỗi tấm. Trên nền tối các vệt này hiện thành bụi mờ.
   - **Tấm `tree_round_small` bị phủ một lớp sương trắng bán trong suốt** (527 nghìn px, alpha khoảng 100) bọc cả thân và tán. Em chỉ giữ các pixel đặc có màu, rồi làm lại mép mềm 1 px. Không còn sương, không viền trắng.
   - Màu dưới vùng trong suốt được kéo dài từ mép vật, nên khi engine lọc ảnh không bị quầng sáng.
3. **Bóng:** 5 tấm có bóng khác màu nhau (tím, đen, xám viền cứng). Em làm lại thành **một kiểu chung**: đốm đen mềm, alpha tối đa 0,26, theo đúng hình bóng gốc.
   - **Sửa sau QC Luna:** bản đầu bị cắt phẳng ở cạnh dưới canvas, hàng cuối vẫn còn alpha tối đa.
   - Giờ đốm bóng được dựng ngay trên canvas 512: cao 66 px, tâm ở gốc − 6 px, lệch phải 8 % bề rộng tán, làm mờ σ 6.
   - Bóng mờ về 0 ở mọi phía, kể cả đáy. Đã kiểm: 4 hàng cuối, 4 cột đầu và 4 cột cuối đều có alpha = 0 ở cả 5 cây.
4. **Ghép thân với tán:**
   - Tấm của Codex không có điểm khớp giữa thân và tán, nên em tự đặt: tán đè lên **55 % chiều cao thân** (thông: 45 %), căn giữa theo thân, đáy thân tại neo.
   - Cả cây thu về cao khoảng 430 px trên canvas 512, như cây sồi của bộ core.
5. **Kiểm tra:**
   - Mỗi phần chỉ còn 1 mảnh (không mảnh lạc).
   - Mép trắng ≤ 30 px mỗi phần. Riêng tán `tree_pine_snow` có 476 px mép trắng, nhưng đó là chính lớp tuyết.
   - Đỉnh thân giấu dưới tán, nên tán mờ vẫn không lộ thân cụt.

## Cần Luna / anh Do xem
- **Vị trí tán so với thân là em tự chọn.** Muốn tán cao hoặc thấp hơn thì sửa `trunk_hidden_share` trong `tools/build_trees.py` rồi chạy lại.
- Thân `tree_bush_wide` rất thấp nên gần như bị tán che hết, nhìn như bụi lớn. Vật cản chỉ ở gốc nên hero đi sát và đi sau được.
- Bóng em đặt lệch phải 8 % bề rộng tán, theo hướng sáng trên-trái của bộ core.
- **Đã dùng làm bộ cây chính của làng** (`../maps/lang-frame-v2/`), gồm 4 cây ôn đới. `tree_pine_snow` để dành cho map băng.

## Tái lập
`tools/build_trees.py`: đặt 5 tấm `sheet1..5.png` cạnh script rồi chạy. Tấm gốc đã lưu trong `sources/`.
