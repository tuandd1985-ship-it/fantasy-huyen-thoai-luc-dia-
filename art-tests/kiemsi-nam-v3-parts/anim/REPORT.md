# Kiếm Sĩ Nam: run_side v4 trên rig nghiêng mới (chân dài)

GAME-ART-CORE (Claude), 2026-11-30. Không vẽ mới, không sửa code game. **Chờ Luna audit.**

## Rig nghiêng mới: `../rig_side/`
- Cùng định dạng rig Codex: 19 lớp 768×640, `parts.json` (pivot theo canvas, parent, z), `assembled.png`; ảnh kiểm khớp `../rig_side_check.jpg`.
- Nguồn mảnh:
  - tấm 3 giữ nguyên cỡ: mặt, 2 lớp tóc, mũ, hông + vạt, chân;
  - tấm 1 phóng ×1,8: thân, tay, áo choàng, chùm lông, kiếm. Sau khi thu cả nhân vật về ô (×0,576) thì mảnh tấm 1 gần như giữ nguyên cỡ (×1,04), không mờ.
- **Chân liền một khối (s3_04) em tự cắt thành 3 đoạn**:
  - đùi tới hết giáp gối, đầu gối cắt tròn;
  - ống chân từ giáp gối tới vòng cổ chân;
  - giày từ vòng cổ chân trở xuống.
  - Giáp gối và cổ giày nằm đè lên, che mối nối.
- Cả bộ nhìn sang phải; game lật ngang khi chạy sang trái.

## Strip
- `kiemsi_nam_v4_run_side_8f.png`: 8 khung × 70 ms, ô 768×640, chân y 620, thu 0,95. Dùng đúng engine chạy của v3 (`../../parts/kiemsi-nam/run-v3/tools/run_cycle.py`), chỉ đổi tư thế.
- `preview_v4_run_side.gif`, `contact_v4_run_side.jpg`, `animations_run_v4.json` (số đo + tư thế từng khung), `../tools/run_side_v4.py`.

## Số đo (hero 105 px thế giới = 575,7 px ô)
| Chỉ số | Mục tiêu | v4 | v3 (rig chibi cũ) |
|---|---|---|---|
| Chân phải quét ngược khi chạm đất | ≥ 35 | **35,3** ✓ | 23,1 |
| Chân rời đất | ≥ 3 | **10,0** ✓ | 3,6 |
| Thân nhấp | 3–5 % | **4,62 %** ✓ | 4,92 % |
| Mép ô / số khối | 0 % / 1 | 0 % / 1 khối ở 8/8 khung | |

## Lưu ý
- Mũi kiếm ở khung 7 chạm sát vạch đất (vung tay theo nhịp chạy). Nếu Luna thấy vướng thì giảm biên độ tay kiếm.
- Tay xa (bên trái) dùng chung mảnh với tay gần, vẽ sau thân.
- Đây là **bộ mặt mới** của Kiếm Sĩ Nam: mũ hở mặt, tỉ lệ đầu khoảng 40 %, khác bộ chibi cũ (đầu khoảng 60 %). Anh Do và Luna duyệt nhận diện trước khi thay trong game.
- Chưa làm: chạy hướng ra trước (rig trước từ tấm 2), đánh, idle.
