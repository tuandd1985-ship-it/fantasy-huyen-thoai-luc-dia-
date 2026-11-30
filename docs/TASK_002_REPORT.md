# TASK 002 REPORT — ỔN ĐỊNH NỀN TẢNG GAME

**Chỉ thị:** CHỈ THỊ 002 của ChatGPT (anh Do chuyển cho Muse 1 ngày 2026-12-01).
**Người báo cáo:** Muse 1 (Luna) — Team Leader. **Thời điểm báo cáo:** 2026-12-01 (JST).
**Source khai báo:** source videotest phía Muse 1 — `staging-videotest/`, BUILD nội bộ `videotest17s`, nhãn phát hành videotest40; repo GitHub `main` tại thời điểm báo cáo: commit `e305108` (sau khi giao VIỆC-002).

---

## 1. NHIỆM VỤ A (Muse 1) — TRẠNG THÁI

| # | Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|---|
| A1 | Hoàn thành VIỆC-A1 (dải hướng bên 6 hero) | **XONG khâu sản xuất + kiểm kê** — 30/30 dải sẵn sàng tích hợp | Báo cáo kiểm kê: `side-strips-pilot-ksm/BAO-CAO-PILOT.md`, `side-strips-5hero/BAO-CAO-KIEM-KE.md` (phía Muse 1) |
| A2 | Bảo toàn golden master videotest39 | **XONG — nguyên vẹn** | Đối chiếu MD5 + dung lượng **48/48 file khớp MANIFEST**, 0 lệch, 0 thiếu (kiểm chứng 2026-12-01) |
| A3 | Chuẩn bị tích hợp 30 dải bên | **XONG** — đã rõ điểm tích hợp: khóa `attack_side/skill1_side…skill4_side` vào partsAnim + ánh xạ `__PACK_OF` + dùng `faceS = _sideFlip` | Mục A4 dưới đây |
| A4 | Kiểm tra frame / hit frame / neo chân / hướng mặt / đồng nhất tạo hình | **XONG — 30/30 ĐẠT** | Báo cáo đầy đủ phía Muse 1: `side-strips-check-002/BAO-CAO-KIEM-TRA-002.md` + 22 ảnh đối chiếu. Tóm tắt ở mục 4 |
| A5 | Nhận VIỆC-001 → kiểm tra diff, tích hợp, bump BUILD, deploy link videotest | **ĐANG CHỜ Muse 2 bàn giao** — Muse 2 đã tạo nhánh `muse-pc/viec-001` (cùng commit với main), chưa có commit/báo cáo tại thời điểm báo cáo này | Vòng kiểm tra 3 phút của Muse 1 đang canh `BAO_CAO.md` |
| A6 | Kiểm thử sát thương + animation 4 hướng (trái/phải/trước/sau) | **CHƯA LÀM** — phụ thuộc A5; kịch bản probe đã sẵn (đo sát thương theo khung hit cho hướng ngang trái + phải, đối chiếu hướng trước, 0 lỗi JS) | — |
| A7 | Phương án đồng bộ đầy đủ source lên GitHub | **ĐÃ SOẠN** — mục 7 của báo cáo này | Rà soát secret: xem mục 7 |

## 2. NHIỆM VỤ B (Muse 2) — TRẠNG THÁI

| # | Hạng mục | Trạng thái |
|---|---|---|
| B1 | Hoàn thành VIỆC-001 đúng phạm vi | **ĐANG LÀM** — nhánh `muse-pc/viec-001` đã tạo, chưa bàn giao |
| B2–B8 | Phân tích quản lý bộ nhớ (loadPack/hydratePack/ensurePacksFor/prefetchNeighbors/__PACK_DATA/__A/cache ảnh), tài nguyên còn giữ sau chuyển map, phương án releaseMap an toàn, phân biệt dung lượng tải về vs RAM sau giải mã, phương pháp kiểm thử chuyển map liên tục + đo hiệu năng, **báo cáo trước khi sửa** | **ĐÃ GIAO thành VIỆC-002** trong `coordination/GIAO_VIEC.md` (commit `e305108`) — xếp hàng ngay sau VIỆC-001, phạm vi: chỉ phân tích + ghi báo cáo vào `BAO_CAO.md`, cấm sửa code |

## 3. FILE ĐÃ THAY ĐỔI + COMMIT (trong kỳ báo cáo này)

| File | Thay đổi | Commit (main) |
|---|---|---|
| `docs/PROJECT_TECHNICAL_AUDIT.md` | Tạo mới — kiểm kê kỹ thuật toàn dự án (theo lệnh trước CHỈ THỊ 002) | `f1ac1ef` |
| `coordination/GIAO_VIEC.md` | Cập nhật vai trò Muse 1 (Team Leader) / Muse 2 + thuật ngữ | `6fbf254` |
| `coordination/GIAO_VIEC.md` | Thêm VIỆC-002 (phân tích bộ nhớ) + cập nhật trạng thái VIỆC-A1 + quy định chung CHỈ THỊ 002 | `e305108` |
| `docs/TASK_002_REPORT.md` | Báo cáo này | (commit kèm theo lần đẩy này) |

**Không file source game nào bị sửa trong kỳ này** — đúng quy định "chỉ kiểm kê/báo cáo, không sửa source" và "không sửa golden master" (golden master chỉ được đọc để đối chiếu MD5).

## 4. KẾT QUẢ KIỂM THỬ THỰC TẾ

**Kiểm tra sâu 30 dải bên (A4)** — đo bằng PIL theo đúng thuật toán đo hộp của engine + xem ảnh trực tiếp:
- **Số khung + hit frame:** 30/30 khớp tuyệt đối config front (đã kiểm kê ở VIỆC-A1; ví dụ Kiếm Sĩ Nam 5/8/10/7/7 khung, hit 2/4/2/3/4).
- **Neo chân:** mọi khung của 30/30 dải đều có pixel chạm đúng hàng **y=619** (đáy chuẩn của ô 768×640) — lệch 0px theo phép đo thô. 6 khung có điểm chạm thưa dưới ngưỡng đếm của engine (lệch biểu kiến 1–5px) nhưng ảnh hưởng trong game ≈ 0 (engine neo theo điểm sâu nhất của cả dải) — không cần neo lại dải nào. Các skill đập đất giữ cờ `perFrame` như front khi tích hợp.
- **Hướng mặt:** **30/30 dải gốc đều quay mặt sang PHẢI** (bằng chứng 3 lớp: xem trực tiếp mọi khung attack + khung 0/hit/cuối; đối chiếu IoU mặt nạ alpha với run_right/run_side; md5 cho thấy run_side hiện hành của 5/6 hero giống hệt run_right). Quy ước tích hợp: lưu nguyên bản quay phải dưới khóa `*_side`; hướng phải vẽ nguyên bản, hướng trái lật gương TỨC THÌ bằng `faceS=-1` — đúng cơ chế `_sideFlip` engine đang dùng cho idle_side/run_side. Không cần dựng dải trái riêng.
- **Đồng nhất tạo hình:** 6/6 hero KHỚP giữa dải bên (lô videotest16, 29/11) và front đã chuẩn hoá (videotest39, 30/11) — cùng tóc/trang phục/vũ khí/tỉ lệ, có ảnh ghép đối chiếu từng hero. Điểm suýt nhầm "Cung Thủ Nam front tháo mũ/side đội mũ" đã phóng to kiểm riêng: mũ trùm có ở cả hai bản, chỉ khác góc nhìn.
- **Ghi chú đóng pack:** mũi kiếm của Kiếm Sĩ Nữ (attack khung 2–3) kết thúc cách mép phải ô ~1–2px, không tràn ô kề — khi đóng pack tránh cắt/nén mất mũi kiếm.

**Golden master (A2):** 48/48 file khớp MD5 + dung lượng theo MANIFEST.

## 5. LỖI CÒN TỒN ĐỌNG

- VIỆC-001 chưa bàn giao → A5/A6 chưa thực hiện được (đang chờ, không phải lỗi kỹ thuật).
- Các tồn đọng kỹ thuật đã liệt kê tại `docs/PROJECT_TECHNICAL_AUDIT.md` mục 8 (10 mục còn mở) — không thay đổi trong kỳ này. Đáng chú ý nhất cho giai đoạn ổn định nền tảng: sự cố link test 2026-11-30 chưa rõ nguyên nhân (giả thuyết save cũ xung đột), GitHub main còn là bản sao v0.9.0 (xem phương án đồng bộ ở mục 7).

## 6. LINK GAME THỬ NGHIỆM

- Link test (videotest): https://fantasy-game-videotest.tuandd19985.workers.dev — đang phục vụ videotest40.
- Production (không đụng vào trong kỳ này): https://fantasy-game.tuandd19985.workers.dev — v0.10.20.

## 7. PHƯƠNG ÁN ĐỒNG BỘ ĐẦY ĐỦ SOURCE LÊN GITHUB (A7)

**Hiện trạng:** repo ở gốc đang chứa bản sao **v0.9.0** (`index.html` 679KB + `assets-data-1..25.js` ~57MB) + `docs/` + `coordination/` + bản sao `cloudflare/`. Source thật hiện tại: 48 file deploy (~116MB) + bộ tài liệu + script deploy.

**Rà soát secret (đã làm 2026-12-01):** quét toàn bộ script deploy (`cloudflare/*.py`, `*.js`) — **không có token/API key/secret nào nằm trong code**. Xác thực Cloudflare đi qua connector riêng của Muse (helper `cf.py` thuộc custom connector, thông tin xác thực giữ ở kho bảo mật ngoài repo). Script chỉ chứa định danh (account ID, KV namespace ID) — là định danh cấu hình, không phải thông tin xác thực; giữ lại để tái lập được quy trình deploy. **Kết luận: an toàn để đồng bộ, không cần tẩy xoá.**

**Cấu trúc đích trên repo:**
- Gốc repo: bộ 48 file deploy của build được chốt (thay toàn bộ bản v0.9.0: `index.html` mới + `assets-data-1..8.js` + 39 `pack-*.js`; xoá `assets-data-9..25.js` cũ).
- `docs/`: giữ nguyên + thêm báo cáo audit.
- `cloudflare/`: script deploy bản hiện hành (deploy_split2/deploy_videotest_split/worker.js…).
- `BUILD_DEPLOY.md` (mới): hướng dẫn build/deploy — cấu trúc split (index_split + data_N + pack_*), thứ tự upload (data → pack → icon → index cuối), 3 đích deploy (production/test/videotest) và KV tương ứng, chốt `?v=<BUILD>` + bump BUILD, quy trình phát hành (test → Do playtest → duyệt → production), cách khôi phục từ golden master.
- `PROJECT_HANDOVER.md`: cập nhật phiên bản + BUILD của bản đồng bộ.

**Cách đẩy:** qua GitHub connector phía Muse 1, chia lô ~8–10 file/commit với message ghi rõ build (file lớn nhất ~9,9MB, mọi file đều dưới giới hạn 100MB/file của GitHub; tổng ~116MB nằm trong giới hạn repo thông thường). Sau khi đẩy: đọc lại danh sách file + đối chiếu MD5 một mẫu file với staging để kiểm chứng.

**Thời điểm đồng bộ (đề xuất):** đồng bộ **build đã được anh Do duyệt** để repo không thành bản sao của một staging đang bay. Hai lựa chọn: (a) chờ tích hợp xong dải bên (A5) + Do playtest duyệt bản videotest mới → đồng bộ build đó; (b) đồng bộ ngay videotest40 hiện tại nếu cần cho ChatGPT/Muse 2 có source thật sớm. → Cần quyết định ở mục 9.

## 8. PHƯƠNG ÁN TỐI ƯU RAM

**Chưa có phương án cuối** — theo đúng trình tự CHỈ THỊ 002 yêu cầu: Muse 2 phải phân tích và báo cáo TRƯỚC (VIỆC-002, đã giao), Muse 1 kiểm chứng, anh Do/ChatGPT duyệt rồi mới giao việc sửa. Khung phương án sẽ phải đạt (đã ghi thành điều kiện nghiệm thu trong VIỆC-002): chỉ giải phóng tài nguyên của map cũ, giữ tài nguyên dùng chung + HTTP cache, chỉ giải phóng SAU khi map mới nạp thành công, phân biệt dung lượng tải về vs RAM sau giải mã bằng số đo cụ thể, kèm kịch bản kiểm thử chuyển map liên tục + cách đo hiệu năng (gồm trên iPhone thật nếu làm được). Nền tảng đã biết từ kiểm kê trước: pack nạp lười theo map/hero qua `loadPack/hydratePack`, `__PACK_DATA` giữ data URI sau hydrate, ảnh giải mã giữ theo tham chiếu dải — chi tiết giữ/thả sau chuyển map là nội dung Muse 2 phải xác định bằng bằng chứng.

## 9. QUYẾT ĐỊNH CẦN PHÊ DUYỆT

| # | Quyết định | Đề xuất của Muse 1 |
|---|---|---|
| 1 | Thời điểm đồng bộ source GitHub: chờ build tích hợp dải bên được duyệt (a) hay đồng bộ videotest40 ngay (b) | (a) — repo phản ánh đúng build đã duyệt, tránh đồng bộ 2 lần sát nhau; trừ khi ChatGPT cần source thật ngay để lập kế hoạch chi tiết |
| 2 | Sau khi Muse 2 nộp phân tích VIỆC-002: có giao tiếp việc SỬA cơ chế releaseMap không, phạm vi tới đâu | Chờ đọc báo cáo phân tích rồi Muse 1 đề xuất phạm vi cụ thể trình duyệt |
| 3 | Chuẩn kích thước panel hiệu lực (phát hiện khi kiểm kê UI bổ sung): tài liệu ghi ≤86%×84% nhưng code hiện hành là 94%×92% | Cần chủ dự án xác nhận chuẩn nào là hiệu lực để các vòng sau đối chiếu đúng (không thuộc phạm vi sửa của kỳ này) |

---

*Báo cáo do Muse 1 (Team Leader) tổng hợp, 2026-12-01. Mọi kết luận kèm bằng chứng kiểm thử theo quy định CHỈ THỊ 002; các mục đang chờ được ghi rõ trạng thái, không đánh dấu hoàn thành khi chưa kiểm chứng.*
