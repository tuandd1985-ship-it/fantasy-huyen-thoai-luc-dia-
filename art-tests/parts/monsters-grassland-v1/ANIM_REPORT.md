# Hoạt hình 4 quái Thảo Nguyên — Claude

Nguồn: rig Codex 47150b2 (`monsters-grassland-v1`). Mỗi khung chỉ xoay mảnh PNG quanh pivot của parts.json, truyền biến đổi cha → con, ghép theo đúng z. Không vẽ thêm, không AI vẽ lại.
Đầu ra: `<quái>/anim/` — dải PNG từng action, `preview_<action>.gif`, `contact.jpg` (viền đỏ = hit/event), `animations.json`, `keyframes_<quái>.json` (khung khóa), `overlay_check.png`. Script: `gen_grassland_motions.py`.

**Lưu ý:** README rig ghi "PENDING Luna review". Em ráp theo lệnh anh Do chuyển; nếu Luna đổi composite/tạo hình thì em ráp lại.

## Quy ước
- Ô 768×640, chân trụ y=620, `fit_scale` 0.95 (chừa chỗ cho động tác lớn). Dải ngang, khung đánh số **từ 0**.
- `durations_ms[i]` = thời lượng khung i; `loop` true với idle/move. `hit_frame` = khung gây sát thương; `event_frame` (cung thủ/shaman) = khung phóng tên/phép — trùng hit_frame.
- Mỗi khung = đúng 1 khung khóa → loop khép nhịp (khung cuối nối khung 0), không khựng do nội suy.

## Bảng action
| Quái | idle | move | attack (hit/event) | hurt |
|---|---|---|---|---|
| goblin | 4f×260 | 8f×95 lạch bạch 2 chân, tay/khăn theo nhịp | 7f: giơ kiếm (1–2) → **chém chéo xuống (3)** → theo đà (4) → thu (5–6) | 4f |
| wolf | 4f×240 thở, đầu/đuôi | 8f×75 chạy 4 chân cặp chéo, thân nhún 2 lần/vòng | 7f: thu người (1) → bật (2) → **vồ, cúi đầu (3)** → tiếp đất (4) → về | 4f |
| goblinArcher | 4f×260 | 8f×95 bước giữ cung | 7f: nâng cung (1) → đặt tên (2) → kéo/ngắm giữ 160ms (3) → **nhả tên, tên ẩn (4)** → hạ cung | 4f |
| goblinShaman | 4f×300 | 8f×120 bước chậm | 7f: tay trái tụ phép (1–3) → **đâm trượng ra (4)** → thu | 4f |

## Kiểm tra (cả 4 quái)
- Tư thế nghỉ so với assembled.png: **0 px lệch, RGB lệch 0** (alpha IoU 1.0).
- Mép ô alpha = 0% mọi khung; 1 khối chính (Sói có 3 chấm 1 px có sẵn trong ảnh gốc; Shaman attack có vài chấm < 30 px ở đầu lá).
- Chân: dải đứng/move chạm 620; khung nhấc chân/nhún cao hơn có chủ đích (move 614–617, Sói vồ 588–595, hurt bật lùi 616).
- Không tịnh tiến cả sprite để giả bước; chỉ hurt (bật lùi 14 px) và Sói vồ (lao tới) có dịch gốc.

## Giới hạn (để Luna quyết)
1. **Chân nguyên chi, không gối:** bước của 3 goblin là kiểu lạch bạch (nghiêng hông nhấc chân), không co gối.
2. **Cung thủ:** dây cung tĩnh → không có dáng kéo dây căng; "kéo" thể hiện bằng tay trái đưa tên ngang ngực tới cung. Cung có sẵn đầu dưới thòng qua y=620 (628) trong ảnh gốc ở dáng nghỉ.
3. **Sói:** không có hàm riêng → vồ bằng cúi đầu/lao người, không há miệng.
4. **Shaman:** trượng ở dáng nghỉ khuất sau đầu/sừng; chỉ lộ rõ khi đâm ra (khung 4–5). `skill_heal` chưa làm — chờ Luna chốt.
5. Hiệu ứng tên/phép/heal do Luna gắn theo `event_frame`.
