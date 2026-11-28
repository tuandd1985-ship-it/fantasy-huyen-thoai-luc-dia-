# Kiếm Sĩ Nam — tích hợp bộ nhìn từ sau (Claude)

Nguồn: bộ Codex `art-tests/kiemsi-nam-back-v1` (bea41f2) + bộ trước/nghiêng (`parts/kiemsi-nam`, `kiemsi-nam-side-sword-v1`).
Mọi khung = mảnh Codex xoay/dịch quanh pivot trong parts.json. Không vẽ thêm, không AI vẽ lại.
Kiểm tra lắp: back rest so với assembled.png lệch **0 px**; side lệch 0 px.

Chuẩn: ô 768×640, chân y=620, edge alpha 0% mọi ô, 1 khối chính. Thông số: `animations_v2.json` (durations_ms, hit_frame, loop, rig theo từng khung).

## Mới / thay đổi
| Hành động | Khung | Ghi chú |
|---|---|---|
| `kiem_vu` | 10 | Vòng xoay ĐẦY ĐỦ ×2: trước → lùi kiếm → nghiêng phải → **lưng** → nghiêng trái (lật gương) → trước (quét ngang) → nghiêng phải → lưng → nghiêng trái → thu kiếm. Hit = khung 2. Thay bản 8 khung cũ (không có lưng). |
| `idle_back` | 2 | Đứng thở, nhìn từ sau (loop, 600 ms). |
| `run_back` | 4 | Chạy lên (hướng lên màn hình), loop 100 ms: chân lệch ±18°, tay trái đánh, áo choàng lắc, nhún 6 px. |
| Các action khác | — | Giữ nguyên như bản v2 (idle_side, run_side, attack, tram_kiem, dia_chan, thien_kiem), xuất lại cùng bộ để đồng bộ. |

## Hạn chế (để Luna quyết)
- **run_back**: áo choàng che gần hết chân → bước chân nhìn khá nhẹ; chuyển động chủ yếu nhờ nhún + lắc áo/tay. Nếu cần rõ hơn, Codex cắt áo choàng ngắn hơn hoặc tách áo thành 2 vạt.
- Khung lưng trong `kiem_vu`: kiếm chĩa ngang sang phải-xuống nhẹ (giới hạn góc để chuôi không thấp hơn chân).
- Hướng chạy xuống (nhìn trước) dùng `run` của bộ trước hiện có.

## File
`kiemsi_nam_v2_<action>_<n>f.png` (dải ngang), `preview_v2_<action>.gif`, `animations_v2.json`, `contact_kiemvu_back.jpg`, script `kiemsi_mixed.py`.
