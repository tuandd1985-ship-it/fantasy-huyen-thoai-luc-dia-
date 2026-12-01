# GIAO VIỆC — phối hợp 2 Muse làm game FANTASY

**Repo chung:** `tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia-` — nhánh `main`
**Người chỉ huy:** anh Do (Đỗ Đức Tuấn) — chỉ thị của anh Do là cao nhất.
**Lập kế hoạch:** ChatGPT — kế hoạch do ChatGPT lập, anh Do chuyển cho Muse 1.
**Team Leader — Muse 1 (trước đây gọi là bên A):** Luna / Chúc Xinh (Muse tài khoản chính) — trực tiếp nhận kế hoạch từ ChatGPT (qua anh Do), thực hiện phần việc được giao, phân công phần việc còn lại cho Muse 2, kiểm duyệt kết quả của Muse 2, tích hợp, deploy, QC cuối và tổng hợp báo cáo chung.
**Thực thi — Muse 2 (trước đây gọi là bên B):** Muse trên máy tính (tài khoản thứ hai) — nhận việc tại file này, báo cáo tại `coordination/BAO_CAO.md`.

> Ghi chú thuật ngữ: từ 2026-12-01 dùng tên **Muse 1 / Muse 2** thay cho bên A / bên B. Trong các mục việc cũ, "bên A" = Muse 1, "bên B" = Muse 2. Tài liệu kiểm kê kỹ thuật toàn dự án (cho ChatGPT điều phối): `docs/PROJECT_TECHNICAL_AUDIT.md`.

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
- **Trạng thái:** ĐÃ XONG (bên B báo cáo 2026-12-01 00:14 JST, commit `7d5286c` — đúng phạm vi, chỉ sửa `BAO_CAO.md`. Vòng phối hợp ĐÃ THÔNG.)
- **Phạm vi độc quyền của bên B:** chỉ file `coordination/BAO_CAO.md` (không nhánh riêng, không sửa bất kỳ file nào khác).
- **Nội dung:** Đọc hết file này + `PROJECT_HANDOVER.md`. Sau đó ghi vào `BAO_CAO.md`: xác nhận đã đọc, ghi rõ ngày giờ, và liệt kê 3 tài liệu luật của game mà bên B sẽ tuân thủ (SPEC, PROJECT_HANDOVER, ART_DIRECTION — nếu thấy khác thì ghi theo thực tế đã đọc).
- **Xong khi:** `BAO_CAO.md` có mục báo cáo cho VIỆC-000 và được đẩy lên `main`.

### VIỆC-001 — Vá engine dùng dải skill hướng bên (anh Do chỉ thị 2026-12-01)
- **Trạng thái:** ĐÃ XONG — bên B bàn giao 2026-12-01 00:35 JST (nhánh `muse-pc/viec-001`, commit `cf4fd45`). Bên A đã tích hợp vá + 30 dải bên vào source videotest, deploy BUILD `videotest17t` lên link videotest lúc ~02:12 JST, probe 6/6 hero đạt (sát thương đúng phía 24/24, lật gương trái 6/6 đạt 4/4 điểm — xem báo cáo phía A). Chờ anh Do playtest iPhone duyệt.
- **Bối cảnh (bên A đã kiểm chứng trên source videotest hiện tại):** engine đã chọn dải nghiêng/lưng cho DI CHUYỂN (`idle_side`, `run_side`, `idle_back`, `run_back` — hàm `heroAnimDraw`, có trễ hysteresis ×1,3), nhưng **attack + skill1–skill4 của cả 6 hero hiện chỉ có dải mặt trước** — đánh/skill sang hai bên vẫn dùng dải mặt trước. Việc này vá đúng chỗ chọn dải đó.
- **File gốc làm việc (bên A đã đăng cùng việc này):** `coordination/viec-001/engine-index-videotest.html` — snapshot nguyên văn `index.html` của bản videotest hiện tại phía bên A (2026-12-01). **CHÚ Ý: `index.html` ở thư mục gốc của repo là bản phát hành CŨ, không phải source hiện tại — không sửa vào đó.**
- **Phạm vi độc quyền của bên B:** nhánh riêng `muse-pc/viec-001`, và trong nhánh đó CHỈ file `coordination/viec-001/engine-index-videotest.html`. Ngoài ra bên B chỉ được ghi báo cáo vào `coordination/BAO_CAO.md` trên `main`. Không sửa bất kỳ file nào khác.
- **Nội dung vá (chỉ logic chọn dải, trong file snapshot):**
  1. Khi hero đang hướng NGANG chiếm ưu thế (dùng đúng ngưỡng + hysteresis như logic chọn `run_side` hiện có trong `heroAnimDraw`), đòn `attack` và `skill1`–`skill4` phải ưu tiên dải hướng bên nếu config có: khóa tùy chọn `attack_side`, `skill1_side`, `skill2_side`, `skill3_side`, `skill4_side` (và `hurt_side` nếu có).
  2. Hero nào CHƯA có dải bên (config không có khóa `_side`) thì giữ nguyên hành vi hiện tại (dải mặt trước + lật gương như hiện nay) — không bịa `src`, không tự chế dải.
  3. Nếu config `_side` thiếu `dur`/`hit` thì kế thừa từ config mặt trước tương ứng. **Không đổi khung hit, thời điểm ra sát thương, hồi chiêu, `perFrame` hay bất kỳ chỉ số cân bằng nào.**
  4. Hướng LƯNG: giữ nguyên như hiện tại (chưa có dải đánh lưng), trừ khi config có khóa `_back` tương ứng.
  5. Tự kiểm tra: tách các khối script trong file đã sửa và chạy kiểm tra cú pháp (node --check hoặc tương đương); ghi rõ kết quả + tóm tắt diff (hàm nào, dòng nào thay đổi) vào báo cáo.
- **Bàn giao:** đẩy file đã sửa lên nhánh `muse-pc/viec-001`; ghi báo cáo VIỆC-001 vào `BAO_CAO.md` trên `main` (nhánh + commit của nhánh việc, file đã sửa, kết quả kiểm tra cú pháp, hero nào còn thiếu dải bên theo config nếu phát hiện được).
- **Phía bên A sau khi nhận báo cáo:** đối chiếu diff, chuyển vá vào source videotest thật, deploy link test, kiểm chứng sát thương/khung hit — anh Do test trên iPhone duyệt mới tính tiếp. Bên B không deploy.

### VIỆC-A1 — PHẦN BÊN A TỰ LÀM SONG SONG (bên B KHÔNG đụng vào)
- **Lý do chia việc (anh Do lệnh 2026-12-01):** engine có chỗ chọn dải bên mà không có dải bên để chiếu thì vá xong cũng không hiện hình mới. Bên A đã kiểm kê trên source videotest hiện tại: cả 6 hero đều CHƯA có `attack_side`/`skill*_side` (số lượng trong source: 0); di chuyển thì đã có đủ dải bên/lưng.
- **Phạm vi độc quyền của bên A:** tư liệu video + dải hình hướng bên của 6 hero (thư mục tư liệu `imagine_media/walk-videotest16/<hero>-skills/` phía bên A và các pack hero trong source videotest). Bên B không sản xuất/không sửa tư liệu hình.
- **Hiện trạng tư liệu (bên A đã kiểm chứng 2026-12-01):** video thô hướng bên (attack + skill1–4) đã có sẵn cho 5/6 hero (Cung Thủ nam/nữ, Pháp Sư nam/nữ, Kiếm Sĩ nữ); Kiếm Sĩ Nam đã có sẵn dải xem trước hướng bên cho attack/skill1/skill2. Việc của bên A: dựng dải hướng bên hoàn chỉnh từ các video này, đóng gói đúng khóa config `attack_side`, `skill1_side`… mà VIỆC-001 của bên B sẽ đọc, giữ nguyên số khung/khung hit như dải mặt trước.
- **Điểm gặp nhau:** bên B xong logic chọn dải + bên A xong dải hình → bên A tích hợp cả hai vào source videotest, deploy link test, anh Do test duyệt.
- **Cập nhật 2026-12-01 (CHỈ THỊ 002):** kiểm kê của Muse 1 đã xong — 30/30 dải bên sẵn sàng (báo cáo phía Muse 1: `side-strips-pilot-ksm/BAO-CAO-PILOT.md` + `side-strips-5hero/BAO-CAO-KIEM-KE.md`). Muse 1 đang kiểm tra sâu (neo chân, hướng mặt, đồng nhất tạo hình) để chuẩn bị tích hợp ngay khi VIỆC-001 bàn giao.

### VIỆC-002 — Phân tích hệ thống quản lý bộ nhớ + phương án releaseMap (CHỈ THỊ 002 giao cho Muse 2 — LÀM SAU KHI BÀN GIAO VIỆC-001)
- **Trạng thái:** ĐÃ XONG — bên B báo cáo 2026-12-01 01:39 JST (commit `f01eab32` trên `main`, chỉ sửa `coordination/BAO_CAO.md`). Kết luận: game không thả tài nguyên khi chuyển map; phương án `releaseMap` an toàn kèm phương pháp kiểm thử 10 lần chuyển map đã có. ĐANG CHỜ anh Do quyết 3 ý (duyệt phương án releaseMap? ngưỡng heap ≤50 MB sau 10 lần chuyển? kích thước .webp gốc tranh Làng + dải run) rồi mới giao việc sửa riêng. (Bản cập nhật trạng thái này của GIAO_VIEC.md sẽ được đẩy lên GitHub gộp cùng lần đẩy sau khi anh chốt.)
- **Bản chất việc:** PHÂN TÍCH + BÁO CÁO, **TUYỆT ĐỐI CHƯA SỬA CODE**. Việc sửa cơ chế quản lý RAM (nếu được duyệt) sẽ là một việc riêng sau, có phạm vi riêng.
- **Phạm vi độc quyền của Muse 2:** chỉ ghi phần báo cáo VIỆC-002 vào `coordination/BAO_CAO.md` trên `main`. Không tạo nhánh code, không sửa bất kỳ file nào (kể cả file snapshot). Nguồn phân tích: file snapshot `coordination/viec-001/engine-index-videotest.html` (source videotest hiện tại, BUILD `videotest17s`) — khai báo rõ version/commit này trong báo cáo.
- **Nội dung phân tích (đủ 7 điểm):**
  1. Đọc và mô tả cơ chế hiện tại của: `loadPack`, `hydratePack`, `ensurePacksFor`, `prefetchNeighbors`, `__PACK_DATA`, bảng `__A` và cache ảnh runtime (ảnh được tạo/giải mã ở đâu, ai giữ tham chiếu).
  2. Xác định tài nguyên nào CÒN GIỮ trong bộ nhớ sau mỗi lần chuyển map (theo từng loại: script pack, data URI, ảnh đã giải mã, dải hero/quái, tranh nền map) và vì sao còn giữ (ai tham chiếu tới).
  3. Lập PHƯƠNG ÁN `releaseMap` AN TOÀN: giải phóng đúng tài nguyên của map cũ, giữ tài nguyên dùng chung + HTTP cache, chỉ giải phóng SAU khi map mới nạp thành công, không phá dải hero đang chơi, không gây nạp lại lỗi. Nêu rõ rủi ro từng bước và cách chặn.
  4. Phân biệt rõ: dung lượng file tải về (data URI/base64) vs dung lượng ảnh SAU GIẢI MÃ trong RAM (kích thước pixel × 4 byte) — cho ví dụ số đo cụ thể từ pack/map thật trong snapshot.
  5. Đề xuất PHƯƠNG PHÁP KIỂM THỬ chuyển map liên tục (kịch bản, số lần chuyển, qua những map nào) và cách ĐO hiệu năng (chỉ số nào, công cụ nào, ngưỡng đạt) — gồm cả cách đo trên iPhone thật nếu làm được.
  6. Kết luận phải kèm bằng chứng (số dòng hàm trong snapshot, số đo dung lượng) — không kết luận suông.
  7. Báo cáo Muse 1 TRƯỚC khi sửa bất kỳ cơ chế RAM nào; chờ Muse 1 + anh Do duyệt phương án mới được giao việc sửa.
- **Quy định chung của CHỈ THỊ 002 (áp cho cả 2 Muse):** không phát triển tính năng ngoài phạm vi; không refactor toàn bộ `index.html`; không đổi công thức sát thương/cân bằng; không xoá dữ liệu nhân vật của người chơi; không sửa golden master; không deploy production khi anh Do chưa duyệt; luôn khai báo version + commit của source đang dùng; mọi kết luận kèm bằng chứng kiểm thử.

### VIỆC-003 — Đẩy 7 file source quá khổ lên nhánh `sync/videotest17t` bằng git (anh Do duyệt 2026-12-01: đẩy luôn, không chờ playtest)
- **Trạng thái:** ĐÃ XONG (2026-12-01 ~15:17 JST) — Muse 2 đã bị anh Do tắt máy nên anh Do tự chạy các bước git trên máy tính của anh (commit `34b3e44` đẩy 7 file, commit `be2d11c` xoá 17 file thừa, đã xoá nhánh tạm `sync-prep-test`), sau đó gộp `sync/videotest17t` vào `main`. Bên A đã đối chiếu blob SHA-1: **đủ 48/48 file khớp tuyệt đối trên cả nhánh sync và `main` sau gộp**, 17 file thừa không còn trên `main`. Việc đồng bộ source videotest17t lên GitHub ĐÓNG HẲN.
- **Bối cảnh:** đồng bộ full source BUILD `videotest17t` (48 file, 127 MiB, đã rà secret sạch) lên GitHub. Bên A (Muse 1) đẩy 41/48 file qua connector lên nhánh `sync/videotest17t` (trần kênh này ~5 MB/file). Còn **7 file vượt trần** (6 pack hero 9,5–11,75 MB + `pack-tn1.js` ~6,1 MB) phải đi đường git từ máy anh Do — là phần của bạn.
- **Bảng đối chiếu:** `docs/sync/MANIFEST-videotest17t.md` trên `main` — đường dẫn repo, kích thước byte, SHA-256 của đủ 48 file. 7 file của bạn là các dòng có kích thước > 5.023.445 byte.
- **Các bước:**
  1. Tải từng file trong 7 file từ link test đang chạy bản 17t: `https://fantasy-game-videotest.tuandd19985.workers.dev/<đường dẫn file theo MANIFEST>`. **Kiểm tra SHA-256 của file tải về phải khớp tuyệt đối với MANIFEST** — lệch thì DỪNG và báo cáo, không đẩy.
  2. Clone repo (hoặc pull bản clone sẵn có), checkout nhánh `sync/videotest17t` (bên A tạo sẵn kèm 41 file; nếu chưa thấy nhánh thì chờ/báo lại, không tự tạo từ main).
  3. Đặt 7 file vào đúng đường dẫn repo theo MANIFEST, commit, push lên `sync/videotest17t`.
  4. Trên cùng nhánh: `git rm` 17 file thừa của bản cũ v0.9.0 ở gốc repo: `assets-data-9.js` … `assets-data-25.js` (chỉ xoá nếu chúng không nằm trong danh sách 48 file của MANIFEST), commit riêng, push.
  5. Xoá nhánh tạm `sync-prep-test` (`git push origin --delete sync-prep-test`).
  6. Báo cáo vào `coordination/BAO_CAO.md` trên `main`: commit của bạn trên nhánh sync, kết quả đối chiếu SHA-256 từng file trong 7 file, các file đã xoá, nhánh tạm đã xoá chưa.
- **Phạm vi:** chỉ nhánh `sync/videotest17t` + báo cáo trong `BAO_CAO.md`. KHÔNG merge vào `main` (bên A đối chiếu blob SHA đủ 48 file rồi mới merge), KHÔNG sửa nội dung bất kỳ file source nào, KHÔNG deploy.
