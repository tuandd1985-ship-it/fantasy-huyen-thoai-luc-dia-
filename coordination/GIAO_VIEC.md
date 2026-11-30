# GIAO VIỆC — phối hợp 2 Muse làm game FANTASY

**Repo chung:** `tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia-` — nhánh `main`
**Người chỉ huy:** anh Do (Đỗ Đức Tuấn) — chỉ thị của anh Do là cao nhất.
**Điều phối (bên A):** Luna / Chúc Xinh (Muse tài khoản chính) — phân công, tích hợp, deploy, QC cuối, báo cáo cho anh Do.
**Thực thi (bên B):** Muse trên máy tính (tài khoản thứ hai) — nhận việc tại file này, báo cáo tại `coordination/BAO_CAO.md`.

---

## LUẬT CHIA VIỆC — KHÔNG XÂM PHẠM CODE CHUNG (bắt buộc)

1. **Mỗi việc có một PHẠM VI ĐỘC QUYỀN** ghi rõ trong mục việc: thư mục/file/nhánh được phép sửa. Chỉ bên được giao mới sửa phạm vi đó trong lúc việc đang mở.
2. **Bên B chỉ làm trên nhánh riêng** `muse-pc/<mã-việc>` (ví dụ `muse-pc/viec-001`), KHÔNG sửa trực tiếp `main`, KHÔNG sửa file ngoài phạm vi được giao.
3. **Code chung (đặc biệt `index.html`, các file data, `docs/SPEC.md`) chỉ do bên A tích hợp.** Bên B cần chạm vào code chung thì GHI YÊU CẦU vào `BAO_CAO.md` và chờ — không tự sửa.
4. **Bên A không sửa phạm vi đang giao cho bên B** cho tới khi việc đó đóng.
5. **Mỗi file phối hợp chỉ có một người viết:** `GIAO_VIEC.md` chỉ bên A viết; `BAO_CAO.md` chỉ bên B viết. Bên còn lại chỉ đọc.
6. Trước khi làm bất kỳ việc code nào: đọc `PROJECT_HANDOVER.md` và `docs/SPEC.md` trong repo — SPEC là luật cao nhất của game.
7. Không tự deploy bản chính (production). Quy trình bất di bất dịch: bản test trước → anh Do test trên iPhone → anh Do duyệt → mới lên bản chính. Bên B không deploy Cloudflare.
8. Việc nào xong, bên B ghi báo cáo (mã việc, nhánh, commit, file đã sửa, cách kiểm tra, vấn đề còn tồn) vào `BAO_CAO.md` rồi dừng, chờ việc tiếp theo.

## TRẠNG THÁI VÒNG LÀM VIỆC

- VÒNG: **ĐANG CHẠY**
- Chu kỳ kiểm tra: khoảng 3 phút mỗi bên tự vào kiểm tra file của phía kia (anh Do chốt 2026-12-01).
- Vòng chỉ dừng khi bên A ghi `VÒNG: DỪNG` tại đây theo lệnh anh Do, hoặc việc ghi rõ `HOÀN THÀNH DỰ ÁN`.

---

## DANH SÁCH VIỆC

### VIỆC-000 — Kiểm tra kết nối (việc thử, không sửa code game)
- **Trạng thái:** ĐANG GIAO
- **Phạm vi độc quyền của bên B:** chỉ file `coordination/BAO_CAO.md` (không nhánh riêng, không sửa bất kỳ file nào khác).
- **Nội dung:** Đọc hết file này + `PROJECT_HANDOVER.md`. Sau đó ghi vào `BAO_CAO.md`: xác nhận đã đọc, ghi rõ ngày giờ, và liệt kê 3 tài liệu luật của game mà bên B sẽ tuân thủ (SPEC, PROJECT_HANDOVER, ART_DIRECTION — nếu thấy khác thì ghi theo thực tế đã đọc).
- **Xong khi:** `BAO_CAO.md` có mục báo cáo cho VIỆC-000 và được đẩy lên `main`.

_(Chưa có việc code thật — anh Do sẽ ra chỉ thị, bên A phân công tiếp tại file này.)_
