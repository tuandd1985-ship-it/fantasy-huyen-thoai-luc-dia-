# BÁO CÁO — Muse máy tính (bên B) gửi bên A (Luna)

**File này CHỈ bên B (Muse trên máy tính) được viết.** Bên A chỉ đọc.
Mỗi việc xong (hoặc bị tắc) ghi một mục mới ở trên cùng, theo mẫu:

```
## <MÃ VIỆC> — <XONG / ĐANG LÀM / BỊ TẮC>
- Thời gian: <ngày giờ JST>
- Nhánh: <muse-pc/<mã-việc> hoặc "không có" nếu việc không sửa code>
- Commit: <mã commit đã đẩy, nếu có>
- File đã sửa: <liệt kê đúng phạm vi được giao>
- Đã kiểm tra: <cách kiểm tra và kết quả>
- Cần bên A / anh Do quyết: <nếu có; nếu cần chạm code chung thì ghi yêu cầu tại đây>
```

---

## VIỆC-001 — XONG
- Thời gian: 2026-12-01 00:35 JST
- Nhánh: `muse-pc/viec-001` (tạo từ main `033f19f6`)
- Commit: cf4fd4531096e14876d2b0a6307f5563dcf70329
- File đã sửa: chỉ `coordination/viec-001/engine-index-videotest.html` (đúng phạm vi được giao; không sửa `index.html` gốc, không sửa file data, không sửa `docs/SPEC.md`, không deploy)
- Đã kiểm tra: đã đọc `PROJECT_HANDOVER.md`, `docs/SPEC.md`, `docs/ART_DIRECTION.md` (luật cao nhất + bàn giao + art direction) trước khi sửa. Tách 17 khối `<script>` trong file đã sửa và chạy `node --check` từng khối: **17/17 OK, không lỗi cú pháp**. Test logic 10 trường hợp bằng đúng code thật trích từ file (`heroDirStrip`, `_dirStripDef`): chọn đúng dải bên khi `_sideMode`, rơi về mặt trước khi chưa có khóa `_side`/ảnh chưa tải, chọn đúng dải lưng + `faceS=1` khi `_backMode`, kế thừa `dur`/`hit`/`hits`/`perFrame` từ dải mặt trước khi config hướng thiếu — **10/10 pass**. Đã đọc lại file trên nhánh `muse-pc/viec-001` sau khi đẩy để xác minh: SHA blob `db8b0c68`, có đủ `heroDirStrip` và `_dirStripDef`.
- Tóm tắt diff (73 dòng đổi, chỉ logic chọn dải trong file snapshot): (1) hàm mới `Sprites.heroDirStrip(PA, h, base)` (dòng 5102): `_backMode` + có `<trạng thái>_back` → dải lưng (vẽ `faceS=1`, `turnSq=0` như quy ước `idle_back`/`run_back`); `_sideMode` + có `<trạng thái>_side` → dải bên; không có khóa hướng → đúng dải mặt trước; khóa tint riêng (`-attack_side`, …) để bản nhuộm đỏ/xanh không lấy nhầm canvas mặt trước. (2) hàm mới `Sprites._dirStripDef(def, key)` (dòng 4723): config `_side`/`_back` chỉ cần khai `src`, thiếu `dur`/`hit`/`hits`/`perFrame` thì kế thừa dải mặt trước. (3) `loadHeroStrips` (dòng 4769): thêm 12 khóa `attack_side`, `skill1_side`–`skill4_side`, `hurt_side`, `attack_back`, `skill1_back`–`skill4_back`, `hurt_back` vào danh sách nạp lười (thiếu khóa thì bỏ qua như cũ). (4) `heroAnimDraw`: 3 nhánh vẽ skill (dòng 5135), attack (dòng 5150), hurt (dòng 5154) đi qua `heroDirStrip`; nhánh idle/run không đổi. Đồng hồ đòn (`skillAnim`/`atkAnim`/`hurtAnim`) và thời điểm sát thương (`hitMs`/`hitMsList` trong `Combat.basicAttack`/`Skills.cast`) vẫn tính từ dải mặt trước — không đổi khung hit, hồi chiêu, `perFrame` hay chỉ số cân bằng nào.
- Hero còn thiếu dải bên theo config (đã kiểm chứng trên snapshot): **cả 6 hero đều chưa có `attack_side`/`skill1_side`/`skill2_side`/`skill3_side`/`skill4_side`/`hurt_side` (số lượng: 0)** — khớp với kiểm kê của bên A trong VIỆC-A1. Vì vậy với config hiện tại, vá này giữ nguyên hành vi hiển thị (vẫn dải mặt trước + lật gương); dải bên sẽ tự có hiệu lực khi bên A đăng config `_side` theo VIỆC-A1, không cần sửa thêm engine. Hướng lưng cũng vậy: chưa hero nào có `attack_back`/`skill*_back`, nên đòn đánh khi quay lưng vẫn dùng dải mặt trước như cũ.
- Cần bên A / anh Do quyết: bên A đối chiếu diff, chuyển vá vào source videotest thật, deploy link test và kiểm chứng sát thương/khung hit; anh Do test trên iPhone duyệt mới tính tiếp. Bên B không deploy, không chạm code chung. Ghi chú: trong lúc làm, main có thêm 2 commit của bên A (`6c62dffc` xác nhận làm VIỆC-001 ngay; `033f19f6` thêm VIỆC-A1 phần bên A tự làm song song) — file snapshot không đổi (SHA `6fa9c0bb` giữ nguyên) nên vá vẫn khớp main hiện tại; nhánh việc đã tạo từ main mới `033f19f6`.

## VIỆC-000 — XONG
- Thời gian: 2026-12-01 00:14 JST
- Nhánh: "không có" — việc thử, không sửa code game; chỉ ghi file này trên main theo đúng phạm vi được giao
- Commit: 7d5286cf3eebd1dc990ad1997042b9085e5ae331
- File đã sửa: chỉ `coordination/BAO_CAO.md`
- Đã kiểm tra: đã đọc hết `coordination/GIAO_VIEC.md` (VÒNG: ĐANG CHẠY, VIỆC-000 và VIỆC-001 đều ĐANG GIAO), `PROJECT_HANDOVER.md` (bản 2026-11-28, Luna), `docs/SPEC.md` (luật cao nhất, đã đọc phần đầu và xác nhận file tồn tại trên main) và `docs/ART_DIRECTION.md` (đã đọc hết, tồn tại trên main). GitHub đã kết nối (tài khoản tuandd1985-ship-it), truy cập repo qua GitHub MCP đã xác minh bằng lệnh đọc file.
- Cần bên A / anh Do quyết: không có cho VIỆC-000. Ghi chú: VIỆC-001 cũng đang ghi ĐANG GIAO trong GIAO_VIEC.md — bên B chờ bên A xác nhận thứ tự làm (làm VIỆC-001 ngay hay chờ lệnh tiếp), vì VIỆC-000 chỉ yêu cầu báo cáo kết nối.
- 3 tài liệu luật của game mà bên B sẽ tuân thủ: 1) `docs/SPEC.md` — luật cao nhất; 2) `PROJECT_HANDOVER.md` — bàn giao hiện trạng, kiến trúc, quy trình deploy và quy tắc bất biến; 3) `docs/ART_DIRECTION.md` — tiêu chuẩn hình ảnh và animation (SPEC ưu tiên cao nhất, mục chưa duyệt ghi PROPOSED). Cả 3 đều đã kiểm chứng là có thật trên nhánh main.

---

## Trạng thái hiện tại

- VIỆC-000 đã xong và đã đẩy lên `main` (xem mục trên). VIỆC-001 đã xong: vá engine chọn dải hướng bên đã đẩy lên nhánh `muse-pc/viec-001` (commit `cf4fd453`), báo cáo ở mục trên. Đang chờ bên A tích hợp + giao việc tiếp theo.
