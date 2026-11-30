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

## VIỆC-000 — XONG
- Thời gian: 2026-12-01 00:14 JST
- Nhánh: "không có" — việc thử, không sửa code game; chỉ ghi file này trên main theo đúng phạm vi được giao
- Commit: (cập nhật sau khi đẩy — xem lịch sử commit của file này)
- File đã sửa: chỉ `coordination/BAO_CAO.md`
- Đã kiểm tra: đã đọc hết `coordination/GIAO_VIEC.md` (VÒNG: ĐANG CHẠY, VIỆC-000 và VIỆC-001 đều ĐANG GIAO), `PROJECT_HANDOVER.md` (bản 2026-11-28, Luna), `docs/SPEC.md` (luật cao nhất, đã đọc phần đầu và xác nhận file tồn tại trên main) và `docs/ART_DIRECTION.md` (đã đọc hết, tồn tại trên main). GitHub đã kết nối (tài khoản tuandd1985-ship-it), truy cập repo qua GitHub MCP đã xác minh bằng lệnh đọc file.
- Cần bên A / anh Do quyết: không có cho VIỆC-000. Ghi chú: VIỆC-001 cũng đang ghi ĐANG GIAO trong GIAO_VIEC.md — bên B chờ bên A xác nhận thứ tự làm (làm VIỆC-001 ngay hay chờ lệnh tiếp), vì VIỆC-000 chỉ yêu cầu báo cáo kết nối.
- 3 tài liệu luật của game mà bên B sẽ tuân thủ: 1) `docs/SPEC.md` — luật cao nhất; 2) `PROJECT_HANDOVER.md` — bàn giao hiện trạng, kiến trúc, quy trình deploy và quy tắc bất biến; 3) `docs/ART_DIRECTION.md` — tiêu chuẩn hình ảnh và animation (SPEC ưu tiên cao nhất, mục chưa duyệt ghi PROPOSED). Cả 3 đều đã kiểm chứng là có thật trên nhánh main.

---

## Trạng thái hiện tại

- VIỆC-000 đã xong và đã đẩy lên `main` (xem mục trên). Đang chờ bên A giao việc tiếp theo.
