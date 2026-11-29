# Kiếm Sĩ Nam: run cycle v3 (run + run_side)

GAME-ART-CORE (Claude), 2026-11-30. Lắp lại từ rig parts có sẵn: chỉ xoay quanh pivot và dịch nhẹ chuỗi chân dưới vạt giáp. **Không vẽ mới**, không sửa code game. **Chờ Luna đo lại bằng script audit.**

- Rig chạy trước: `parts/kiemsi-nam/` (14 bộ phận chính diện).
- Rig chạy ngang: `kiemsi-nam-side-sword-v1/side/` (14 bộ phận nhìn nghiêng, mặt quay phải; game lật ngang để chạy sang trái).
- Giữ đúng chuẩn cũ:
  - ô 768×640, chân y = 620;
  - **8 khung × 70 ms** (một chu kỳ 560 ms, 2 bước);
  - thu tỉ lệ 0,95 quanh điểm chân, cùng mọi strip Kiếm Sĩ khác.

## File
| File | Nội dung |
|---|---|
| `kiemsi_nam_run_8f.png` | chạy trước (bản gốc), đã chép sang `../anim/kiemsi_nam_run_v3_8f.png` |
| `kiemsi_nam_run_side_8f.png` | chạy ngang (bản gốc), đã chép sang `../../../kiemsi-nam-side-sword-v1/anim/kiemsi_nam_v3_run_side_8f.png` |
| `preview_run.gif`, `preview_run_side.gif` | xem trước đúng 70 ms; vạch vàng = mặt đất, vạch đỏ = tâm bàn chân phải |
| `contact_run.jpg`, `contact_run_side.jpg` | 8 khung, ghi chân trụ từng khung |
| `animations_run_v3.json` | số đo + tư thế áp dụng từng khung (`per_frame.pose`) |
| `tools/run_cycle.py` | dựng lại: `python tools/run_cycle.py <repo> <out>` |

**animations.json đã cập nhật:**
- `parts/kiemsi-nam/anim/animations.json`: `run` trỏ bản v3; bản cũ giữ là `run_v1_6f`.
- `kiemsi-nam-side-sword-v1/anim/animations_v2.json`: `run_side` trỏ bản v3; bản cũ giữ là `run_side_v2_6f`.
- Mỗi mục có `metrics_world_px`.

## Cách dựng
- Chu kỳ chạy thật: **tiếp đất → nén → lướt qua → đạp đi**, nửa sau đổi chân.
- Mỗi khung, **bàn chân trụ đặt đúng y 620**, không trượt lên xuống. Chân kia lăng qua.
- **Chân lăng tự gập gối** cho tới khi bàn chân cách đất ≥ 3,5 px thế giới, nên không còn chân lún xuống đất.
- **Tay đánh ngược nhịp chân.** Tay cầm kiếm chỉ lắc nhẹ để kiếm không quét loạn.
- Thân ngả trước 6° (chạy ngang), áo choàng bay ra sau. Đầu bù nghiêng để mắt nhìn thẳng.

## Số đo (cùng định nghĩa Luna yêu cầu; nhân vật cao 105 px thế giới = 579,5 px trong ô, 1 px thế giới = 5,52 px ô)
| Chỉ số | Mục tiêu | run_side | run (trước) |
|---|---|---|---|
| Chân phải quét ngược khi chạm đất (theo hướng chạy) | ≥ 35 | **23,1** ✗ | 0,1 theo y ✗ (xem giới hạn 2) |
| Tầm di chuyển bàn chân phải cả chu kỳ | | 23,1 (x) | 6,3 (y), 1,7 (x) |
| Chân rời đất (pha nhấc) | ≥ 3 | **3,6** ✓ | **6,2** ✓ |
| Thân nhấp lên xuống | 3–5 % | **4,92 %** ✓ | **4,28 %** ✓ |
| Mép ô / số khối | alpha 0, 1 khối | 0 %, 1 khối ở cả 8 khung | 0 %, 1 khối ở cả 8 khung |

So với bản cũ: chân quét trước đây chỉ 1–3 px, nay chạy ngang quét **23,1 px**, gấp khoảng 8–20 lần.

## Tư thế rig KHÔNG tới được (không gượng, Luna quyết)
1. **Chân quét ≥ 35 px ở chạy ngang: không đạt.**
   - Chân chibi từ hông tới gót chỉ khoảng 14 px thế giới. Quét 35 px nghĩa là bàn chân đi qua khoảng 2,5 lần chiều dài cả chân.
   - Mức tối đa đo được:
     - đùi ±60°, cộng trượt cả chuỗi chân ±16 px dưới vạt giáp: **23,1 px**, thân nhấp 4,9 %;
     - đẩy tiếp tới ±64° và ±18 px: 24,4 px, nhưng thân nhấp 5,9 %, vượt mức 5 %, nên em không dùng.
   - Muốn hơn nữa thì cần **bộ phận chân dài hơn hoặc vẽ thêm bàn chân bước dài**: phải vẽ mới.
   - **Đề xuất cách hết trượt mà không vẽ mới:** khớp tốc độ chạy với độ quét chân.
     - Chân trụ quét 23,1 px trong 4 khung × 70 ms = 280 ms, nên không trượt khi tốc độ khoảng **83 px/s** (thế giới).
     - Nếu tốc độ game là v px/s thì đặt thời lượng khung bằng **23,1 / v / 4 × 1000 ms**. Ví dụ v = 125 thì khoảng 46 ms/khung.
     - Mục tiêu 35 px của Luna ứng với tốc độ khoảng 125 px/s ở 70 ms/khung.
2. **Chạy hướng ra trước (về phía người xem): không có độ quét ngang.**
   - Bước chân đi theo chiều sâu nên trên màn hình chỉ thấy gối nhấc lên và bàn chân lên xuống (6,3 px theo y).
   - Muốn bàn chân trụ "trôi" lên màn hình đúng tốc độ thì chân trụ phải rời vạch y 620 trong lúc chạm đất, trái chuẩn chân y = 620 nên em không làm.
   - Đề xuất: audit cho strip chạy trước chỉ đo **nhấc chân + nhấp thân**; cảm giác hết trượt lo bằng tốc độ di chuyển dọc như mục 1.
3. **Chạy trước:**
   - Đùi và gối bị vạt giáp và áo choàng che gần hết. Bước chân đọc được chủ yếu ở ống chân, bàn chân và độ nhún thân.
   - Bộ chính diện không có góc gối co về phía người xem, nên "nhấc gối" được dựng bằng cách dịch cả chuỗi chân lên (24–26 px) và gập ống chân nhẹ.
4. **Chạy ngang:** kiếm giữ thẳng đứng trước mặt như dáng gốc của rig nghiêng. Hạ kiếm xuống tư thế cầm khi chạy cần hình bàn tay cầm kiếm ở góc khác, tức phải vẽ mới.

## Nhân rộng sang 5 hero còn lại
- `tools/run_cycle.py` dùng tên bộ phận chuẩn (`leg_*_thigh/shin/foot`, `arm_*`, `torso`, `head`, `cape`), chạy lại được cho hero có cùng tên.
- Trước khi nhân rộng, chờ Luna đo lại và chốt:
  - chấp nhận 23 px + khớp tốc độ;
  - hay chờ chân vẽ dài hơn.
