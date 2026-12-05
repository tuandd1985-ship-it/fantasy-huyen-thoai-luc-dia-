# THỨ TỰ LỚP VẼ + RIG — FANTASY (trích từ build videotest69defringe)

## 1. Chuẩn ô sprite (mọi strip hero)
- Ô (cell): **768 × 640 px**, strip ngang, số frame = width / 768.
- **Điểm neo chân: y = 620** trong ô (chân chạm y≈613–620 theo nhịp bước ở dải chạy).
- Tỉ lệ vẽ: chiều cao hiển thị trong game × (640/476); khung chạy chọn theo **quãng đường đã đi (walkPh)** — sải 96 px/vòng chạy — KHÔNG theo đồng hồ (trừ idle/attack/skill/hurt phát theo dur).

## 2. Chọn hướng (heroAnimDraw)
- Mặc định: dải **trước** (front).
- **Bên phải**: khi thành phần ngang của hướng di chuyển chiếm ưu thế (kèm trễ hysteresis ×1,3).
- **Bên trái**: lật ngang dải bên phải (`faceS = -1`) — NGOẠI TRỪ `run_left`/`run_right` là strip thật quay từ video.
- **Sau lưng**: khi đi lên (vy < 0) và thành phần dọc chiếm ưu thế → `idle_back` / `run_back`. Không có strip attack/hurt/skill cho hướng sau.

## 3. Thứ tự lớp vẽ IN-WORLD (trong Sprites.hero / heroAnimDraw)
1. Bóng tiếp xúc + hào quang phẩm đồ ở chân (aura theo rarity cao nhất đang mặc — việc 25).
2. **Thân nhân vật**: 1 frame của strip theo trạng thái/hướng (đã nướng sẵn toàn thân — đây là lý do trang bị không tách lớp được in-world).
3. **MŨ đang mặc** (lớp trang bị in-world DUY NHẤT): ảnh `/fx/hat-<phái>-r<phẩm>.webp`, neo bằng `PD_HAT_ANCHOR[hero][trạng thái] = [cx, top, w]` (toạ độ trong ô 768×640; bề rộng vẽ kẹp 170–320, hw = clamp(w × 1,05)). Chỉ vẽ cho hero của người chơi (`_pdSelf`).
4. Lớp nhuộm trạng thái: độc (xanh lá, alpha 0,30) / trúng đòn (đỏ) — bản sao nhuộm màu của chính strip (cơ chế stripTint).

→ Áo giáp / giày / vũ khí / găng / nhẫn / dây chuyền / bùa: **không có lớp in-world**.

## 4. Thứ tự lớp vẽ PANEL (Nhân Vật / Trang Bị — paperdoll "worn2", videotest44uiv2)
1. Figure nền: `/fx/fig-<phái>-<giới>.webp` = frame idle in-game của đúng hero (không đồ).
2. Các lớp `<img class="pd-ov">` phủ đúng kích thước figure, xếp chồng theo thứ tự cộng vào DOM = `PD_SLOTS = [armor, boots, hat, weapon]` (sau = trên): `/fx/figov-<hero>__<slot>-r<phẩm>.webp`.
- Chỉ 4 slot có lớp mặc; 4 slot còn lại (gloves, ring, necklace, talisman) chỉ có icon.

## 5. Dữ liệu rig kèm gói này
- `rig-data/partsAnim-swordsman-male.json` — dur từng frame, hit frame, perFrame, key nguồn của 19 strip Kiếm Sĩ Nam + ghi chú hướng còn thiếu.
- `rig-data/PD_HAT_ANCHOR.json` — neo mũ của cả 6 hero × mọi trạng thái (bản JSON trong index.html).
- `final-pack-20261203/paperdoll/hat-anchors.json` — bản nguồn lúc đo neo (có thêm số frame từng trạng thái).
- `code-excerpts-from-index.html/` — đoạn code gốc: cấu hình partsAnim, khối vẽ mũ in-world, khối paperdoll worn2.
