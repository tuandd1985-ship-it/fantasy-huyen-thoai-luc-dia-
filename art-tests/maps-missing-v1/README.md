# Hai nền map còn thiếu — Đầm Lầy Độc / Lâu Đài Bóng Đêm

Bàn giao ảnh cho Luna QC và Claude tách lớp / dựng va chạm / tích hợp. Chỉ thêm tài nguyên trong `art-tests/`; không mở map, không đổi code game và không triển khai.

## File dùng chính

- `dam-lay-doc-2800.png`: nền Đầm Lầy Độc 2800×2800, RGB một lớp phẳng; cây khô, đá và ao nước độc xanh gom ở mép, đất giữa thoáng.
- `lau-dai-bong-dem-2800.png`: sân Lâu Đài Bóng Đêm 2800×2800, RGB một lớp phẳng; thành đá/tàn tích ở rìa, mặt sân xám tím dưới ánh trăng.
- Bản `.webp` chất lượng 94 cùng kích thước để tham khảo khi tối ưu tải.
- `preview-both.jpg` và các ảnh `*-preview.jpg` phục vụ xem nhanh, không dùng thay nền chính.

## Nguồn và kiểm tra

Tạo bằng ImageGen tích hợp, tham chiếu phong cách map đang có trong game. Ảnh sinh gốc 1254×1254 giữ nguyên ở `sources/`; xuất lại bằng Lanczos thành đúng 2800×2800. Đây là chuẩn hóa kích thước, không phải ảnh sinh native 2800 hoặc upscale AI. Prompt đầy đủ, kích thước nguồn/đích và kiểm tra nằm trong `generation-and-qc.json`.

Đã xem bố cục: giữa map không có cây/đá/kiến trúc chắn trận; chi tiết gom thành cụm ở rìa; không có nhân vật, HUD, chữ, cổng dịch chuyển. Nền giữa vẫn có sắc độ để đọc chuyển động (luma trung bình vùng giữa: Đầm Lầy ~112.5; Lâu Đài ~104.4 trên thang 0–255).

Luna duyệt mức tối/sáng, độ nét khi zoom thật và tỷ lệ trống trước khi tích hợp. Claude phụ trách tách lớp và xác lập vùng đi được; chưa có lưới va chạm hoặc cam kết tỷ lệ diện tích đi được đo bằng collision. Hai ảnh chỉ là tranh nền phẳng theo yêu cầu.
