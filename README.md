# FANTASY — Huyền Thoại Lục Địa

Game nhập vai hành động 2.5D chibi (top-down, màn hình ngang) chạy ngay trên trình duyệt điện thoại — không cần cài đặt. Người chơi chọn 1 trong 3 lớp nhân vật (Kiếm Sĩ / Pháp Sư / Cung Thủ, nam hoặc nữ), khám phá 20 bản đồ, đánh quái và boss, nhặt trang bị theo độ hiếm, cường hóa, khảm ngọc, làm nhiệm vụ và nâng Lực Chiến.

- **Bản đang đăng:** `videotest68mapsplit` (chụp từ bản test ngày 2026-12-05)
- **Bản gốc ổn định gần nhất:** `videotest60rarityaura`
- **Chơi thử bản test:** https://fantasy-game-videotest.tuandd19985.workers.dev
- **Bản chính thức:** https://fantasy-game.tuandd19985.workers.dev

## Cấu trúc mã nguồn

Game là web tĩnh, không có bước build — mở `index.html` là chạy.

| Thành phần | Vai trò |
|---|---|
| `index.html` | **Toàn bộ logic game** trong một file: vòng lặp game, render canvas, chiến đấu, kỹ năng, quái/boss, trang bị, nhiệm vụ, HUD, lưu trữ (localStorage). Bắt đầu đọc code từ đây. |
| `assets-data-1.js` … `assets-data-8.js` | Dữ liệu hình ảnh nhúng dạng base64, nạp vào bảng `window.__A` theo khóa `__A.k0`, `__A.k1`, … `index.html` tra khóa để lấy từng ảnh. |
| `pack-<map>.js` | Gói dữ liệu riêng từng map (tranh nền map, lưới va chạm…), nạp lười khi người chơi vào map. Ví dụ: `pack-bang1.js` = Băng Nguyên 1, `pack-lang.js` = Làng. |
| `pack-hero_*.js` | Gói hình/hoạt ảnh của 6 nhân vật (3 lớp × nam/nữ). |
| `pack-mon_*.js` | Gói hình/hoạt ảnh quái và boss. |
| `fx/` | Sprite hiệu ứng kỹ năng (WebP). |
| `audio/` | 65 file âm thanh tự tổng hợp (MP3) + `audio-manifest` mô tả từng file. |

## Tài liệu (thư mục `docs/`)

- `SPEC.md` — đặc tả gốc của game, ưu tiên cao nhất.
- `BAN-GOC.md` — bản ghi nhớ chuẩn: bản gốc hiện hành + các quy tắc đang hiệu lực (chỉ giữ thông tin đúng hiện tại).
- `DANH-SACH-SUA.md` — danh sách việc sửa/nâng cấp theo số thứ tự và trạng thái.
- `MAPSPLIT33_REPORT.md` — báo cáo việc 33: bóc tách map tranh cũ thành nền + vật thể riêng, thí điểm Băng Nguyên 1.
- Các file `*_SPEC.md` còn lại — đặc tả từng hạng mục (HUD, âm thanh, Lực Chiến…).

## Ảnh kiểm tra (thư mục `review-images/`)

- `review-images/mapsplit-shots/` — ảnh chụp trong game khi kiểm chứng việc 33: 4 cảnh trên cầu (giữa cầu / mép xa / mép gần / có quái), nhân vật đi sau cây/đá, cảnh hang boss.
- `review-images/map-paintings/` — đủ 20 tranh nền map gốc (bản thu nhỏ JPG).
- `review-images/minimap_full.webp` — toàn cảnh Băng Nguyên 1 sau khi lắp ghép lại từ nền + vật thể riêng.

## Phạm vi của bản đăng GitHub này (đọc trước khi kết luận thiếu file)

Bản đăng này gồm **toàn bộ code dạng văn bản + tài liệu**: `index.html`, `docs/`, và các file `assets-data-*.js` / `pack-*.js` — trừ 6 file dưới đây. Các thành phần sau **chưa có trên GitHub** vì công cụ đăng chỉ nhận file văn bản UTF-8 và giới hạn dung lượng mỗi lần đăng; chúng vẫn có đầy đủ trong bản test đang chạy ở link phía trên:

- 6 file dữ liệu quá lớn cho một lần đăng nên **chưa được cập nhật trong bản đăng này** (bản trên repo của chúng là bản cũ từ lần đăng trước — đừng dùng để đối chiếu build hiện tại): `pack-hero_mage_female.js`, `pack-hero_mage_male.js`, `pack-hero_archer_female.js`, `pack-hero_swordsman_male.js`, `pack-hero_archer_male.js`, `pack-tn1.js`.
- Toàn bộ file nhị phân: thư mục `fx/` (sprite hiệu ứng WebP), `audio/` (65 file MP3), và các thư mục ảnh kiểm tra `review-images/` (ảnh cầu/vật thể, 20 tranh map, toàn cảnh Băng Nguyên 1) cùng `mapsplit-20261205/source-assets/` (6 ảnh gốc chủ dự án cung cấp để lắp map: 3 sheet vật thể + 3 tranh nền).

## Ghi chú cho người đọc code

- Cơ chế chiến đấu (sát thương, hệ số, tầm đánh, mana, hồi chiêu, chỉ số quái, công thức Lực Chiến `combatPower()`) là phần **đông cứng** — chỉ thay đổi khi chủ dự án ra lệnh đích danh.
- Tiến trình người chơi lưu ở localStorage của trình duyệt; đổi tên miền/icon màn hình chính có thể làm mất ngữ cảnh lưu.
- Giới hạn kỹ thuật đã biết: Safari trên iPhone không giải mã được tranh map có cạnh dài quá 2800px.
