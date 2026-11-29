# Làng Khởi Đầu: ghép thí điểm trên khung mới (lang-frame-v1)

GAME-ART-CORE (Claude), 2026-11-29.
- Nền: `art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg`.
- Vật thể: thư viện Codex `art-tests/map-asset-core-v1/` (dùng nguyên file, không vẽ lại).
- Không sửa code game. **Thí điểm: chờ Luna QC và anh Do duyệt** trước khi ghép các khung còn lại.

## 1. Khổ thế giới: 2800 × 1876 (không phải 2800 × 2800)
- Khung gốc 1290 × 860, tỉ lệ 3:2.
- Nếu kéo thành 2800 × 2800 thì hình giãn dọc 1,5 lần: quảng trường thành bầu dục, cầu, vách, sông méo hết.
- Em giữ tỉ lệ:
  - phóng Upscayl `digital-art-4x` rồi thu về **2800 × 1876**;
  - 1876 = 67 × 28, nên lưới là **100 × 67 ô 28 px**;
  - chênh tỉ lệ dọc/ngang còn 0,5 %, không nhìn ra.
- Nếu engine bắt buộc map vuông, cách đúng là thêm viền địa hình (vách, rừng) trên và dưới, không kéo giãn. Cần Luna quyết.

## 2. File
| File | Nội dung |
|---|---|
| `ground_2800x1876.webp` | nền hoàn chỉnh (WebP q92), chỉ có đất, đường, sông, vách, chưa có vật thể |
| `objects.json` | toàn bộ vật thể, bóng, vùng che, quy tắc vẽ và zone (mục 4) |
| `collision.json` | lưới 100 × 67 RLE, cùng định dạng `maps_collision.json`: hàng 0 ở trên, liệt kê cột bị chặn |
| `shadows/*.png` | bóng đổ cho nhà và đá do em tạo; cây dùng `shadow.png` có sẵn của Codex |
| `composite_2800x1876.jpg` | ảnh ghép hoàn chỉnh, đúng khổ thế giới |
| `preview.jpg` | ảnh ghép thu nhỏ, kèm hero sau tán cây và sau mái nhà (không mờ / mờ 0,35) |
| `hero_under_canopy.jpg`, `hero_behind_roof.jpg` | hai cảnh thử, cỡ thật |
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), zone |
| `tools/` | script dựng lại: `step1_ground.py` → `step2_build.py` → `step3_preview.py`; `step3` cũng là bản vẽ mẫu cho Muse |

## 3. Bố cục
- **6 nhà trên 6 nền đất**:
  - mỗi nhà đặt giữa nền, chân tường cách mép dưới nền 22 px, cửa quay xuống đường;
  - cỡ hiển thị 416 px (nền nhỏ P3, P4 dùng 384 px). Cỡ mặc định 320 của Codex quá nhỏ so với hero, như báo cáo QC đã nêu.

| Nền | Nhà | Neo chân (x, y) |
|---|---|---|
| P1 trên trái | orange_inn | (905, 498) |
| P2 trên phải | red_timber_house | (1630, 508) |
| P3 giữa trái | wood_hut | (500, 918) |
| P4 giữa phải | thatch_cottage | (2015, 918) |
| P5 dưới trái | blue_stone_house | (770, 1298) |
| P6 dưới phải | orange_inn (lặp, chéo góc với P1) | (1735, 1308) |

- Có 5 mẫu nhà cho 6 nền nên phải lặp 1 nhà. Em không lật ngang vì sẽ sai hướng sáng (trên-trái).
- **34 cây** (12 sồi, 8 thông, 14 bạch dương), cỡ ngẫu nhiên 0,9–1,15. Luật rải:
  - gốc trên cỏ;
  - tán không đè nhà, quảng trường, hành lang cổng dưới, cầu;
  - tán không nằm trên đường quá 12 %;
  - các gốc cách nhau ≥ 175 px.
- **9 đá**: rải ở mép vách và bờ sông.
- Cổng, đường chính và quảng trường để trống hoàn toàn.

## 4. `objects.json`: cách đọc
Mỗi vật có:
- `id`, `asset`;
- `anchor` [x, y]: điểm chạm đất, tọa độ thế giới;
- `display` [w, h];
- `parts`: các lớp, mỗi lớp có:
  - `file`: đường dẫn từ gốc repo;
  - `x`, `y`, `w`, `h`: vị trí và cỡ vẽ trên thế giới (thu phóng ảnh về đúng `w × h`);
  - `layer`:
    - `shadow`: vẽ ngay sau nền, không sắp lớp;
    - `entity`: thân cây, thân nhà, đá; Y-sort theo `sortY`, là y của `anchor`;
    - `fg`: tán, mái; vẽ ngay sau lớp `entity` của chính vật đó, cùng `sortY`;
  - `fade`: 0,35 với tán và mái, `null` với lớp còn lại;
- `collision`: đa giác chân đế (thế giới), đã quy từ metadata Codex;
- `occlusion`: đa giác vùng che (thế giới), dùng để quyết định khi nào làm mờ.

**Quy tắc mờ:** lớp `fg` mờ về `fade` khi nhân vật có y chân < `anchor.y` của vật và thân nhân vật (chân − 40 % chiều cao) nằm trong `occlusion`. `step3_preview.py` làm đúng quy tắc này, Muse có thể đối chiếu.

## 5. Lưới vật cản (`collision.json`)
- **Chặn:**
  - sông, hồ, thác (nước ≥ 35 % ô);
  - vách đá và cột cổng (≥ 35 % ô);
  - chân tường nhà, gốc cây, chân đá (đa giác chân đế ≥ 25 % ô, cộng ô ngay điểm chạm đất);
  - viền map 1 ô.
- **Đi được:**
  - cầu gỗ có sẵn trong khung (mặt cầu thông, 2 hàng lan can chặn);
  - **đi dưới tán cây và ra sau nhà được**, vì tán và mái không chặn.
- Cao nguyên phía sau vách và dải đất ngoài vách không tới được từ làng nên khoá luôn, để quái hay NPC không sinh ra ở đó.
- Kết quả: **25,8 % ô bị chặn, 1 vùng đi được**.

## 6. Zone đề xuất
| Zone | Tọa độ thế giới | Ghi chú |
|---|---|---|
| `start` | (1250, 1560) | trong cổng dưới, trên đường chính |
| `safe` | tâm (1250, 820), r = 260 | quảng trường |
| `portal_south_gate` | (1250, 1800) | ngay cổng dưới, ra khỏi làng |
| `npc` × 4 | (1110, 740), (1390, 740), (1110, 905), (1390, 905) | 4 góc trong quảng trường, cạnh hoa văn trung tâm |

Tất cả đều đã kiểm là ô đi được.

## 7. Còn mở / cần Luna quyết
1. Khổ 2800 × 1876 thay vì 2800 × 2800 (mục 1).
2. Cỡ nhà 416: cửa khoảng 52 px so với hero 135 px. Muốn nhà to hơn nữa thì nâng `display`, nhưng nền P3/P4 hẹp chỉ chứa tối đa khoảng 400.
3. Đường mòn phía trên và phía phải (sau cầu) chạy ra mép map. Hiện mép bị chặn 1 ô; nếu muốn làm lối sang map khác thì thêm portal ở đó.
4. Bóng nhà và đá do em tạo bằng cách chiếu bóng theo hướng sáng trên-trái, alpha 0,33, làm mềm. Cây dùng bóng có sẵn của Codex.
5. Nền phóng từ ảnh 1290 px nên nét nền hơi mềm hơn nhà và cây (vẽ ở 512 px). Nhìn ở cỡ game vẫn ổn, nhưng nếu soi kỹ thì cần khung gốc độ phân giải cao hơn.

> **ĐÃ THAY bằng `../lang-frame-v2/`** (nền đẹp hơn, map 3864×2576, vật thể giữ cỡ gốc, luật đặt vật chặt hơn). Thư mục này giữ để so sánh.
