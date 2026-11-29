# Làng Khởi Đầu: ghép thí điểm trên khung mới, bản 2 (lang-frame-v2)

GAME-ART-CORE (Claude), 2026-11-29. Làm theo brief bổ sung của anh Do: đặt vật hợp lý, map to hơn, vật thể giữ nguyên cỡ.
- Nền: `art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg`.
- Vật thể: `art-tests/map-asset-core-v1/` của Codex, dùng nguyên file.
- Không sửa code game. **Thay cho `lang-frame-v1`**: thư mục v1 vẫn giữ để so sánh, không dùng nữa.

## Khác bản 1
1. **Nền đẹp lại như ảnh gốc.**
   - Bản 1 phóng bằng model Upscayl `digital-art-4x`. Model này làm phẳng vân: cỏ mất nét cọ, đá lát mất đậm nhạt. Anh Do thấy "xấu" là đúng.
   - Em thử 5 model trên cùng một đoạn và chọn **`ultramix-balanced-4x`**, giữ nét cọ, vân cỏ và đá gần ảnh gốc nhất.
2. **Map to hơn: 3864 × 2576.**
   - Khung thật là **3:2** (1290 × 860), không phải 4:3. Đặt 3840 × 2880 sẽ kéo giãn dọc.
   - Em giữ đúng 3:2 ở mức rộng khoảng 3840: 3864 × 2576, tức gấp 3 lần khung. Chia vừa **lưới 138 × 92 ô 28 px**.
3. **Vật thể giữ cỡ gốc của Codex**:
   - nhà 320, cây 256, đá 128;
   - hero tham chiếu 135.
4. **Luật đặt vật** (script kiểm khi rải):
   - Nhà **chỉ trên 6 nền đất trống**, giữa nền, chân tường cách mép dưới 30 px, cửa quay xuống đường. Không nhà nào ở dọc đường.
   - Cây và đá **chỉ trên cỏ**:
     - gốc cây cách đường, nền đất, quảng trường ≥ 60 px; gốc đá ≥ 50 px;
     - tán cây đè đường hay nền đất tối đa 3 %;
     - không đè nước quá 10 %;
     - các gốc cách nhau ≥ 240 px nên tán không chồng nhau;
     - tán không đè nhà.
   - **Chừa trống**:
     - hành lang cổng dưới;
     - cả khối quảng trường;
     - cầu;
     - vòng bán kính 200 px quanh điểm xuất phát, cổng dịch chuyển và 4 NPC.
   - Đường mòn hẹp nhất rộng khoảng 120 px, tức hơn 2 lần bề ngang nhân vật. Không có vật cản nào nằm trên đường.

## File
| File | Nội dung |
|---|---|
| `ground_3864x2576.webp` | nền hoàn chỉnh (WebP q92), chỉ có đất, đường, sông, vách |
| `objects.json` | 41 vật: 6 nhà, 32 cây (trộn bộ core và bộ cây v2, mục "Cây"), 3 đá. Định dạng ở mục cuối |
| `collision.json` | lưới 138 × 92 RLE, cùng định dạng `maps_collision.json` |
| `shadows/*.png` | bóng đổ nhà và đá (Claude tạo); cây dùng `shadow.png` của Codex |
| `composite_3864x2576.jpg` | ảnh ghép hoàn chỉnh, đúng khổ |
| `preview.jpg` | ảnh ghép thu nhỏ + hero sau tán cây và sau mái nhà, không mờ / mờ 0,35 |
| `hero_under_canopy.jpg`, `hero_behind_roof.jpg` | hai cảnh thử, cỡ thật |
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), zone |
| `tools/` | `step1_ground.py` → `step2_build.py` → `step3_preview.py` (step3 là bản vẽ mẫu đúng quy tắc engine) |

## Nhà: cỡ theo từng nền (Luna QC 2026-11-29, ĐẠT, chốt dùng gói này)
Neo giữ nguyên, chỉ đổi cỡ hiển thị. Đa giác va chạm và vùng che được tính lại theo cỡ mới. Cây, đá và khổ map giữ nguyên: vị trí đọc lại từ `tools/v2_layout_frozen.json`.

| Nền | Nhà | Neo chân (x, y) | Cỡ hiển thị | Chân tường / rộng nền |
|---|---|---|---|---|
| P1 trên trái | orange_inn | (1249, 684) | **460** | 284 / 566 |
| P2 trên phải | red_timber_house | (2250, 698) | **460** | 284 / 579 |
| P3 giữa trái | wood_hut | (690, 1261) | 320 | 198 / 398 |
| P4 giữa phải | thatch_cottage | (2780, 1261) | 320 | 198 / 373 |
| P5 dưới trái | blue_stone_house | (1063, 1782) | **440** | 272 / 552 |
| P6 dưới phải | orange_inn (lặp, chéo góc P1; không lật vì sai hướng sáng) | (2394, 1796) | **350** | 216 / 538 |

- Chân tường cả 6 nhà đều nằm trọn trong nền đất.
- Mái chiếm 61–81 % bề rộng nền.
- Không nhà nào đè cây hay đá. Khung ước lượng của P2 chạm `tree_05`, nhưng soi ảnh thì cây đứng phía trên bên phải, cách mái rõ ràng.

## Lưới vật cản (`collision.json`)
- **Chặn:**
  - sông, hồ, thác;
  - vách đá: chỉ khối đá lớn, nên viền tối của đường mòn không bị tính nhầm là đá;
  - 2 cột cổng;
  - chân tường nhà, gốc cây, chân đá: đa giác chân của Codex, ô bị chặn khi chân phủ ≥ 25 %, cộng ô ngay điểm chạm đất;
  - viền map 1 ô.
- **Đi được:**
  - mặt cầu (lan can chặn);
  - dưới tán cây, sau nhà.
- Cao nguyên sau vách không tới được nên khoá.
- Kết quả: **20,0 % ô bị chặn, 1 vùng đi được**.

## Zone đề xuất (đều nằm trên ô đi được, chừa trống bán kính 200 px)
| Zone | Tọa độ | Ghi chú |
|---|---|---|
| `start` | (1725, 2140) | trong cổng dưới, trên đường chính |
| `safe` | tâm (1725, 1126), r = 360 | quảng trường |
| `portal_south_gate` | (1725, 2470) | cổng dưới |
| `npc` × 4 | (1532, 1016), (1918, 1016), (1532, 1243), (1918, 1243) | 4 góc quanh hoa văn quảng trường |

## Cần anh Do / Luna quyết
1. ~~Nhà nhỏ so với nền đất~~: **đã xử lý** bằng cỡ nhà theo nền (Luna chốt). Nền vẽ trong khung rộng khoảng 570 px ở khổ mới, nhà 320 chỉ chiếm hơn nửa, quanh nhà còn nhiều sân đất (xem `preview.jpg`). Do khung vẽ nền cho nhà to. Cách xử lý:
   - (a) giữ nguyên, sân đất là sân nhà;
   - (b) mỗi nền đặt thêm đồ trang trí (giếng, thùng, hàng rào, sạp chợ) khi Codex vẽ xong. Các món này đã có trong danh sách việc còn lại của Codex;
   - (c) cho riêng nhà to lên khoảng 420.
2. Khổ 3864 × 2576 (3:2) thay vì 3840 × 2880 (4:3).
3. Đường mòn phía trên và sau cầu chạy ra mép map. Có cần thêm cổng sang map khác ở đó không?
4. Nền phóng gấp 3 từ ảnh 1290 px nên vẫn mềm hơn nhà và cây. Muốn nét hơn nữa thì cần khung gốc độ phân giải cao hơn.

## `objects.json`: cách đọc (giống v1)
Mỗi vật có:
- `anchor` [x, y]: điểm chạm đất;
- `display`;
- `parts`: mỗi lớp có `file` (đường dẫn từ gốc repo), `x`, `y`, `w`, `h` (thế giới; thu phóng ảnh về `w × h`), `layer`, `sortY`, `fade`;
  - `layer = shadow`: vẽ ngay sau nền;
  - `layer = entity`: Y-sort theo `sortY` = `anchor.y`;
  - `layer = fg` (tán, mái): vẽ ngay sau `entity` của chính vật đó;
- `collision`: đa giác chân, thế giới;
- `occlusion`: đa giác vùng che, thế giới.

**Quy tắc mờ:** `fg` mờ 0,35 khi nhân vật có y chân < `anchor.y` và thân nằm trong `occlusion`.

## Cổng (Luna chốt khi gắn link test)
- **Cổng nam** (`portal_south_gate`) → Thảo Nguyên 1, hoạt động.
- Hai lối **bắc** và **đông** (sau cầu) giữ khoá bằng viền map. Sẽ mở thành cổng sau khi ghép xong các khung thảo nguyên.
- Đường mòn phía tây cũng chạm mép trái và cũng đang khoá bằng viền.

## Cây: trộn bộ cây v2 (Luna chốt 2026-11-29)
- 18/32 chỗ cây được thay 1-1 bằng 4 cây ôn đới của `art-tests/map-asset-trees-v2/`.
- Giữ nguyên vị trí và neo. Cỡ hiển thị vẫn 256, chân thân cùng chuẩn.
- Lưới vật cản dựng lại theo elip chân thân của cây mới: 20,0 % → 19,9 % ô chặn, vẫn 1 vùng đi được.
- Không dùng `tree_pine_snow` (để dành cho map băng).
- Cách thay:
  - khoảng một nửa số chỗ, rải đều khắp map;
  - chỗ thông thay bằng `tree_pine_bright`;
  - chỗ cây lá rộng xoay vòng `tree_cluster`, `tree_round_small`, `tree_bush_wide`.

| Loại | Số cây |
|---|---|
| `tree_birch` | 6 |
| `tree_bush_wide` | 4 |
| `tree_cluster` | 5 |
| `tree_oak` | 3 |
| `tree_pine` | 5 |
| `tree_pine_bright` | 4 |
| `tree_round_small` | 5 |

- Lưu ý thẩm mỹ cho Luna: cây v2 sáng và xanh chanh hơn, tán tròn hơn cây core. Đứng cạnh nhau hơi khác nét (xem `preview.jpg`). Có thể:
  - (a) để vậy cho đa dạng;
  - (b) chỉ dùng cây v2 cho một khu (ví dụ bờ đông);
  - (c) hạ độ rực cây v2 khoảng 10–15 % cho gần tông core.
- Ảnh hero dưới tán (`hero_under_canopy.jpg`) giờ chụp ở một cây `tree_round_small` của bộ v2.
