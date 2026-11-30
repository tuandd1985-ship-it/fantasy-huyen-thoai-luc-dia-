# BACKLOG — DANH SÁCH TỒN ĐỌNG XỬ LÝ RIÊNG (FANTASY)

Danh sách các vấn đề đã phát hiện và được ChatGPT/anh Do quyết định **tạm thời chưa sửa** tại CHỈ THỊ 002-B (2026-12-01). Mỗi mục chỉ được xử lý khi có chỉ thị riêng. Nguồn phát hiện: kiểm kê `docs/SKILL_UI_AUDIT.md` + `docs/PROJECT_TECHNICAL_AUDIT.md`.

| # | Vấn đề | Bằng chứng / vị trí | Quyết định |
|---|---|---|---|
| 1 | AUTO không tự uống bình thuốc (không có lời gọi `usePotion` nào trong nhánh AUTO/`autoSupport`) | Source videotest, `Skills.autoSupport` dòng 8688–8703 | Chưa sửa (CHỈ THỊ 002-B mục 7) |
| 2 | Lá Chắn Mana: tỉ lệ hấp thụ 60% ghi cứng trong `heroTakeDamage`, không tăng theo cấp skill phụ (các skill phụ khác đều tăng theo cấp) | Dòng 6899 | Chưa sửa (CHỈ THỊ 002-B mục 7) |
| 3 | Code chết: nhánh skill phụ id `dodge` trong `castSupport`/`autoSupport` — không phái nào có skill này trong config nên không bao giờ chạy | Dòng 8669 | Chưa sửa (CHỈ THỊ 002-B mục 7) |
| 4 | Hai panel "chết": `#panel-road` (Lộ trình) và `#panel-map` (Bản đồ & Dịch chuyển) không có đường mở từ giao diện hiện tại; `open('map')` còn điền dữ liệu vào `#tpList` của bản đồ lớn thay vì `#mapList` của panel | Dòng 9963, 9973, 10067 | Chưa sửa (CHỈ THỊ 002-B mục 7) |
| 5 | Chuẩn kích thước panel: tài liệu ghi ≤86%×84%, code hiện hành 94%×92% — chờ ChatGPT thiết kế quy chuẩn theo từng loại cửa sổ sau khi xem ảnh thực tế, rồi mới thống nhất/sửa | CSS dòng 301 vs 670; `docs/SKILL_UI_AUDIT.md` | Chưa thay đổi kích thước panel (CHỈ THỊ 002-B mục 8) |

**Việc đang chờ cổng duyệt (không phải tồn đọng lỗi):**
- Đồng bộ đầy đủ source lên GitHub: chỉ thực hiện SAU khi anh Do playtest và duyệt build tích hợp dải bên; chuẩn bị trên nhánh riêng, đối chiếu checksum toàn bộ file trước khi merge `main` (CHỈ THỊ 002-B mục 4).
- VIỆC-002 (phân tích RAM/releaseMap): chỉ phân tích, chưa sửa code (CHỈ THỊ 002-B mục 5).

*Cập nhật bởi Muse 1 (Team Leader), 2026-12-01.*
