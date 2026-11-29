# Trạng thái bộ map mới (lưu 2026-11-29)

GAME-ART-CORE (Claude). Tổng hợp những gì đã làm và việc còn mở, để làm tiếp sau. Không sửa code game.

## Đã xong (trên main)
| Map | Thư mục | Kiểu | Ghi chú |
|---|---|---|---|
| Làng Khởi Đầu | `lang-frame-v2/` | nhìn từ trên xuống | **Luna chốt.** 3864×2576, nhà theo nền (P1/P2 460, P5 440, P6 350, P3/P4 320), 32 cây bộ v2. Bố cục cố định: `tools/v2_layout_frozen.json` |
| Thảo Nguyên 1 | `tn1-v1/` | nhìn từ trên xuống | cổng: bắc lang, đông tn2, nam hangtoi, tây dự trữ |
| Thảo Nguyên 2 | `tn2-v1/` | nhìn từ trên xuống | cổng: tây tn1, bắc tnbang, nam bossxuan |
| Thảo Nguyên Băng | `tnbang-v1/` | nhìn từ trên xuống | 3864×2912; cầu gỗ mở bờ đông; cổng: nam tn2, tây bang1 (cần nối lại) |
| Hang Tối | `hangtoi-v1/` | nhìn từ trên xuống | khung kín: 2 cổng trong ngách cụt (tn1, hangphale) |
| Hang Pha Lê | `hangphale-v1/` | nhìn từ trên xuống | nam damlay (cần nối lại), ngách cụt hangtoi |
| Hang Lửa | `hanglua-v1/` | nhìn từ trên xuống | bắc nuilua, nam laudai (cả hai cần nối lại) |
| Hang Băng | `hangbang-v1/` | nhìn từ trên xuống | khung kín: ngách cụt bang1 (cần nối lại) |
| Hang 4 / 5 / 6 | `hang4-v1/`, `hang5-v1/`, `hang6-v1/` | **đi ngang** | tranh cũ giữ nguyên; `sideview.json` + lưới dải; cổng mới chỉ là đề xuất |

- Bản cũ để dự phòng, không dùng: `lang-frame-v1/`, `lang-layers-v1/`, `lang-gate-fg-v1/`, `maps-anh-do/layers/` (thử nghiệm map_1).
- Thư viện vật thể: `map-asset-core-v1/` (Codex), `map-asset-trees-v2/` (5 cây Codex do Claude tách lớp; bóng đã sửa).
- Rương đào: 24 rương trên 7 map nhìn từ trên xuống + 3 rương mỗi hang đi ngang.
- Khung dự trữ chưa ghép: `frames-v1/frame_hang_thac_nuoc.jpg`, `frames-v1/frame_hang_vach_cao.jpg`.

## Anh Do chốt về map cũ
- **Chỉ giữ map boss cũ** (bossxuan, boss_bang, bosslua) và **hang 4-5-6** (chơi đi ngang).
- Bỏ các map săn quái cũ: bang1, bang2, samac, nuilua, damlay, laudai.

## Việc còn mở (làm sau)
1. **Nối lại các cổng đang trỏ sang map cũ đã bỏ.** Đề xuất của Claude, chờ anh Do và Luna chốt:
   - hangphale nam (đang trỏ damlay) → hang4;
   - hangbang (bang1) → hang5;
   - hanglua bắc (nuilua) → hang6, hanglua nam (laudai) → dự trữ;
   - tnbang tây (bang1) → hangbang hoặc dự trữ;
   - cửa 2 của hang5 → boss_bang, cửa 2 của hang6 → bosslua, cửa 2 của hang4 → dự trữ.
2. Luna QC các đợt: tn1/tn2, tnbang (kèm cầu), 4 hang nhìn từ trên xuống, hang 4-5-6 đi ngang, rương.
3. Luna quyết: giữ cổng đặt trong ngách cụt ở hangtoi, hangphale, hangbang hay không; hang 4-5-6 chạy bằng lưới dải hay làm kiểu đi cảnh có trọng lực.
4. Engine (Muse/Luna) cần thêm phần đọc dữ liệu cho:
   - Y-sort theo nhóm, tán và mái mờ 0,35;
   - cầu: mặt cầu đi được đè lên nước, lan can tách lớp;
   - trạng thái rương;
   - dữ liệu đi ngang `sideview.json`.
5. Có thể ghép thêm 2 khung hang dự trữ nếu cần thêm map săn quái.
