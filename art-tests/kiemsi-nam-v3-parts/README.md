# Kiếm Sĩ Nam: bộ mảnh mới (2 tấm anh Do gửi 2026-11-30), cắt và làm sạch

GAME-ART-CORE (Claude). Không vẽ mới, không sửa code game.

- `sources/sheet1.png`, `sources/sheet2.png`: tấm gốc.
- `raw/s1_00..63.png` (64 mảnh), `raw/s2_00..47.png` (48 mảnh):
  - chỉ giữ pixel đặc, bỏ lớp mờ của ảnh sinh (viền đỏ/vàng quanh mảnh);
  - mép mềm 1 px; màu dưới mép kéo từ trong ra nên không còn quầng.
- `contact_s1.jpg`, `contact_s2.jpg`: số hiệu từng mảnh. `catalog.json`: vị trí và cỡ trên tấm gốc.
- `test_proportion.jpg`: ghép thử dáng đứng (bản hiện tại / bộ mới nhìn trước / bộ mới nhìn nghiêng).

## Phát hiện khi ghép thử
1. **Tỉ lệ khác hẳn bản chibi hiện tại:**
   - bản hiện tại: đầu chiếm khoảng 60 % chiều cao;
   - bộ mới: đầu khoảng 25–28 %, chân khoảng 35 % (khoảng 37 px thế giới, gấp 2,6 lần chân chibi).
   - Chân dài nên chạy ngang đạt quét ≥ 35 px được. Nhưng nhân vật thành dáng "người lớn", **không còn chibi** như anh Do chốt ở v0.3. Cần anh Do quyết.
2. **Thiếu đầu nhìn nghiêng:**
   - Tấm 1 chỉ có mặt nhìn thẳng (s1_04) và các mảnh tóc. Không có mặt nghiêng, mũ nghiêng chỉ có ở dạng nhìn thẳng.
   - Muốn có rig nghiêng hoàn chỉnh thì cần vẽ thêm **mặt và mũ nhìn nghiêng**.
3. Rig nhìn trước (tấm 2) ghép đủ được: mũ, mặt, thân, vai, tay 3 đoạn, quần, ống giáp, giày, áo choàng, kiếm.
