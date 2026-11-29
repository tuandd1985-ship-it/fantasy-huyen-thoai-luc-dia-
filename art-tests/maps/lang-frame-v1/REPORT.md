# Làng Khởi Đầu: ghép thí điểm trên khung mới (lang-frame-v1, khổ ×1,3)

GAME-ART-CORE (Claude), 2026-11-29. Bản này làm theo **chốt của Luna**: bố cục v1 (2800) nhân ×1,3.
- Nền: `art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg`.
- Vật thể: thư viện Codex `art-tests/map-asset-core-v1/`, dùng nguyên file.
- Không sửa code game.

## 1. Khổ thế giới: 3640 × 2436
- Lưới **130 × 87 ô**, mỗi ô 28 px.
- Mọi thứ nhân cùng hệ số so với bản 2800 × 1876: ngang × 1,3, dọc × 2436/1876 = 1,2985. Gồm:
  - tọa độ neo, cỡ hiển thị vật thể;
  - đa giác va chạm và vùng che (chiếu lại từ metadata Codex theo cỡ mới);
  - tọa độ zone.
- **Vị trí mọi vật giữ đúng bố cục bản 2800**, để Luna đang QC bản 2800 đối chiếu thẳng được. Danh sách 2800 gốc lưu ở `tools/v1_objects_2800.json`.
- Hero hiển thị 105 px.
- **Nền:** thu từ bản phóng ×4 (5160 px) về 3640, đúng như Luna dặn. Em dùng bản phóng bằng model **`ultramix-balanced-4x`**, không dùng bản `digital-art-4x` của lần đầu: model đó làm phẳng vân, anh Do đã chê xấu. Bản ultramix giữ nét cọ của cỏ và đá như ảnh gốc.

## 2. Nhà (Luna duyệt cỡ 416 ở khổ gốc, ×1,3 thành khoảng 541)
| Nền | Nhà | Neo chân (x, y) | Cỡ hiển thị |
|---|---|---|---|
| P1 trên trái | orange_inn | (1176, 647) | 541 |
| P2 trên phải | red_timber_house | (2119, 660) | 541 |
| P3 giữa trái | wood_hut | (650, 1192) | 499 |
| P4 giữa phải | thatch_cottage | (2620, 1192) | 499 |
| P5 dưới trái | blue_stone_house | (1001, 1685) | 541 |
| P6 dưới phải | orange_inn (lặp, chéo góc P1) | (2256, 1698) | 541 |

Còn lại: 34 cây (sồi, thông, bạch dương, cỡ ×1,3 = 316–346) và 9 đá ở mép vách, bờ sông, giữ nguyên vị trí của bản 2800.

## 3. Cổng
**Chỉ cổng nam hoạt động.**

| Cổng | Trạng thái | Cách chặn |
|---|---|---|
| **Cổng nam** (`portal_south_gate`, 1625, 2337) | **hoạt động**, sang `thao_nguyen_1` | hành lang giữa 2 cột cổng thông ra mép dưới (cột 53–63) |
| Đường mòn phía bắc | **lối dự trữ** | 2 cây thông + 1 đá ở cuối đường, lưới chặn khung (1500, 0)–(1760, 380) |
| Đường sau cầu phía đông | **lối dự trữ** | 1 đá + 1 cây thông ở cuối đường, lưới chặn khung (3556, 1110)–(3640, 1330) |
| **Đường mòn phía tây** (Luna chưa nhắc, em phát hiện khi soát) | **lối dự trữ** | 1 đá + 1 cây thông, lưới chặn khung (0, 840)–(230, 1050) |

- Lối dự trữ là lối sẽ mở thành cổng sang map kề theo sơ đồ thế giới, khi ghép xong các khung thảo nguyên. Trong `objects.json` → `zones.reserve_exits`, mỗi lối có `active: false`.
- Khung chặn phía đông chỉ phủ đúng đoạn cuối đường sát mép phải. Bờ đông từ cầu xuống bãi cỏ đông nam vẫn đi được.
- Đã soát: **không còn đường mòn nào chạm viền map ngoài cổng nam**.

## 4. Lưới vật cản (`collision.json`)
- **Chặn:**
  - sông, thác;
  - vách đá: chỉ khối lớn, nên viền tối của đường mòn không bị tính nhầm;
  - 2 cột cổng;
  - chân tường nhà, gốc cây, chân đá: đa giác chân phủ ≥ 25 % ô, cộng ô ngay điểm chạm đất;
  - 3 lối dự trữ;
  - viền map 1 ô.
- **Khoá thêm:**
  - dải đất phía ngoài vách nam (từ hàng 82 trở xuống, trừ hành lang cổng), để hero ra cổng không đi men ra ngoài;
  - cao nguyên sau vách không tới được.
- **Đi được:**
  - mặt cầu (lan can chặn);
  - dưới tán cây, sau nhà;
  - bờ đông và bãi cỏ đông nam qua cầu.
- Kết quả: **25,0 % ô bị chặn, 1 vùng đi được**.

## 5. Zone
Tất cả đều đã kiểm là nằm trên ô đi được.

| Zone | Tọa độ thế giới |
|---|---|
| `start` | (1625, 2026), trong cổng nam |
| `safe` | tâm (1625, 1065), r = 338 (quảng trường) |
| `portal_south_gate` | (1625, 2337), sang `thao_nguyen_1`, `active: true` |
| `npc` × 4 | (1443, 961), (1807, 961), (1443, 1175), (1807, 1175), quanh hoa văn quảng trường |
| `reserve_exits` | bắc, đông, tây (mục 3), `active: false` |

## 6. File
| File | Nội dung |
|---|---|
| `ground_3640x2436.webp` | nền hoàn chỉnh |
| `objects.json` | 56 vật (49 vật bố cục + 7 vật chặn lối dự trữ), zone, quy tắc vẽ và mờ |
| `collision.json` | lưới 130 × 87 RLE (cùng định dạng `maps_collision.json`) |
| `shadows/*.png` | bóng nhà và đá (Claude tạo, sáng trên-trái, alpha 0,33); cây dùng `shadow.png` của Codex |
| `composite_3640x2436.jpg` | ảnh ghép đúng khổ |
| `preview.jpg` | ảnh ghép thu nhỏ + hero sau tán cây và sau mái nhà, không mờ / mờ 0,35 |
| `hero_under_canopy.jpg`, `hero_behind_roof.jpg` | cảnh thử cỡ thật, hero 105 px |
| `collision_debug.jpg` | ô chặn (đỏ), chân đế (vàng), zone |
| `tools/` | `step1_ground.py` → `step2_build.py` → `step3_preview.py`; `v1_objects_2800.json` là bố cục gốc |

### `objects.json`: cách đọc
Mỗi vật có:
- `anchor`: điểm chạm đất;
- `display`;
- `parts`: mỗi lớp có `file` (từ gốc repo), `x`, `y`, `w`, `h` (thế giới), `layer`, `sortY`, `fade`:
  - `shadow`: vẽ ngay sau nền;
  - `entity`: Y-sort theo `sortY` = `anchor.y`;
  - `fg` (tán, mái): vẽ ngay sau `entity` của chính vật đó, `fade` 0,35;
- `collision`, `occlusion`: đa giác theo tọa độ thế giới.

**Quy tắc mờ:** `fg` mờ khi nhân vật có y chân < `anchor.y` và thân nằm trong `occlusion`. `tools/step3_preview.py` là bản vẽ mẫu đúng quy tắc này.

## 7. Ghi chú
- **Bản 2 (`../lang-frame-v2/`)** làm theo brief bổ sung trước đó của anh Do: vật thể giữ cỡ gốc 320/256, map 3864 × 2576. Bản đó đi hướng khác bản này (nhà 541). Anh Do và Luna chọn một trong hai. Em giữ cả hai trên repo, chưa xoá.
- Luna đang QC độc lập bản 2800. Nếu có danh sách sửa vị trí, em sửa thẳng trên bản này: vị trí trong bản này = vị trí bản 2800 × 1,3.

> **PHƯƠNG ÁN DỰ PHÒNG — KHÔNG DÙNG.** Luna chốt 2026-11-29: làng mới dùng `../lang-frame-v2/` (map 3864×2576, nhà/cây cỡ gốc). Bản này giữ trên repo để dự phòng.
