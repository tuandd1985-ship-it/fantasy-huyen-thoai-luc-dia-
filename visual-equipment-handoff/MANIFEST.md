# MANIFEST — BÀN GIAO TÀI NGUYÊN VISUAL EQUIPMENT CORE (Việc 41)

- **Ngày bàn giao:** 2026-12-06 (JST)
- **Build nguồn (bản game hiện hành):** `videotest69defringe` — trích từ `staging-videotest/` (index.html BUILD = `videotest69defringe`; md5 `pack-hero_swordsman_male.js` = `3e6c0db023c87b914ac48c2b9028c71c`). KHÔNG lấy pack cũ 30/11.
- **Repo:** https://github.com/tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia- — branch bàn giao: `handoff/visual-equipment` (thư mục `visual-equipment-handoff/`). Branch của ChatGPT `feature/visual-equipment-core` (commit `e748c58`, có `labs/visual-equipment/index.html`) đã được Muse kiểm chứng tồn tại — không đụng vào.
- **Phạm vi:** chỉ kiểm kê + đóng gói tài nguyên HIỆN CÓ của **Kiếm Sĩ Nam**. Không tạo ảnh mới, không sửa game, không triển khai hệ thống.
- **Cách đóng gói:** 5 ZIP giữ nguyên độ phân giải + alpha gốc (ZIP stored/deflate lossless, không transcode ảnh), giữ nguyên cấu trúc thư mục + tên file gốc. Mỗi ZIP có file `.sha256` riêng + contact sheet để kiểm kê bằng mắt.

## SỰ THẬT NỀN — ĐỌC TRƯỚC KHI THIẾT KẾ HỆ THỐNG

1. **In-world, trang bị hiện CHỈ có MŨ là lớp phủ thật.** Thân nhân vật là strip nướng sẵn toàn thân (ô 768×640) nên áo giáp/giày/vũ khí **không tồn tại dạng overlay in-world** ở bất kỳ hướng/trạng thái nào. Đây chính là lý do cần xây Visual Equipment Core.
2. **Bộ "worn2" là lớp mặc cho FIGURE TĨNH ở panel** (màn Nhân Vật + Trang Bị), phủ lên frame idle — không phải in-world, không có animation.
3. **Không tồn tại thư viện bộ phận cơ thể tách rời** (đầu/thân/tay/chân/choàng dạng file riêng) trong workspace. Các strip hiện hành do Claude/Codex lắp từ bộ phận trong các phiên làm việc trước, nhưng nguồn bộ phận rời **không được lưu lại thành thư viện**; file `animations.json` gốc cũng không còn — thông số dur/hit frame chỉ còn nằm trong `ASSETS.partsAnim` của index.html (đã trích xuất nguyên vẹn vào gói 04). Muốn mặc đồ động theo bộ phận sẽ phải **cắt lại bộ phận từ chính các strip** trong gói 02.
4. **Game không có ảnh riêng theo từng item ID** — mọi item dùng chung ảnh theo (slot × phẩm chất). Tên item chỉ là chữ (bảng tên ở gói 03).
5. Strip `run_right` (key `k47`) dùng CHUNG cho Kiếm Sĩ Nam và Kiếm Sĩ Nữ (file pack vật lý nằm trong `pack-hero_swordsman_female.js`) — sự thật dữ liệu hiện hành, không phải lỗi trích xuất.

## GÓI 01 — HERO-BASE (15 file, ~4,2 MB) ⭐ ưu tiên

Nhân vật gốc + tư liệu hình gốc của Kiếm Sĩ Nam:

| File | Công dụng | Kích thước | Trạng thái |
|---|---|---|---|
| `staging-videotest/fx/fig-swordsman-male.webp` | Figure nhân vật KHÔNG mặc đồ (frame idle in-game) — nền của paperdoll | 768×640 RGBA | ĐANG DÙNG THẬT |
| `charlayout-20261203/poses/pose-swordsman-male.png` | Ảnh pose gốc của nhân vật (bản vẽ tham chiếu) | — | Có |
| `charlayout-20261203/raw/media-generation-hero-poses-grid-*.webp` | Ảnh lưới pose nguồn lúc tạo hình 6 hero | — | Có |
| `final-pack-20261203/paperdoll/hero-static/k34.webp` | Bản tĩnh idle dùng trong pipeline paperdoll | 1536×640 RGBA (2 frame) | Có (pipeline) |
| `hero-check-20261204/faces/swordsman-male__idle__k34__f0/f1.png` | Từng frame idle cắt rời (trước) | 768×640 | Có |
| `hero-check-20261204/faces/swordsman-male__idle_side__k36__*` / `__idle_back__k38__*` | Frame idle cắt rời (nghiêng / sau) | 768×640 | Có |
| `hero-check-20261204/sheets/swordsman-male-{states,faces,faces2,ingame}.jpg` | Bảng QC trạng thái/khuôn mặt/in-game (2026-12-04) | — | Có (tham chiếu) |
| `side-strips-check-002/identity-swordsman-male.png` | Ảnh kiểm tra nhận diện nhân vật | — | Có (tham chiếu) |

**THIẾU (ghi rõ):** bộ phận cơ thể tách rời theo hướng (đầu/mặt/tóc, thân trên, hông, tay/cẳng tay/bàn tay, đùi/ống chân/bàn chân, áo choàng, vũ khí rời theo từng trạng thái) — **không tồn tại** trong workspace (xem Sự thật nền #3). Ảnh nhân vật "trần" nhiều hướng ngoài 3 frame idle trên: không có — phải cắt từ strip gói 02.

## GÓI 02 — HERO-ANIMATION (20 file, ~6,8 MB)

Toàn bộ strip Kiếm Sĩ Nam trích NGUYÊN BYTES WebP từ pack của build hiện hành (không re-encode), thư mục `extracted-current-build-videotest69defringe/`. Ô chuẩn 768×640, neo chân y=620. Đã kiểm chứng: **số frame đo từ ảnh khớp 19/19 với mảng dur trong code**.

| Strip | Key | Kích thước | Frame | Dur (ms/frame) | Hit frame | Byte |
|---|---|---|---|---|---|---|
| idle | k34 | 1536×640 | 2 | 600,600 | — | 93.728 |
| run | k35 | 12288×640 | 16 | 35 ×16 (chọn theo walkPh) | — | 757.522 |
| idle_side | k36 | 1536×640 | 2 | 600,600 | — | 85.034 |
| run_side | k37 | 6144×640 | 8 | 70 ×8 | — | 609.284 |
| run_left | k970 | 12288×640 | 16 | 35 ×16 | — | 682.892 |
| run_right | k47 | 12288×640 | 16 | 35 ×16 | — | 719.838 |
| idle_back | k38 | 1536×640 | 2 | 600,600 | — | 64.392 |
| run_back | k39 | 12288×640 | 16 | 25 ×16 | — | 528.078 |
| attack | k40 | 3840×640 | 5 | 70,80,60,100,90 | **2** | 189.708 |
| hurt | k41 | 2304×640 | 3 | 80,110,110 | — | 245.726 |
| skill1 (Trảm Kiếm) | k42 | 6144×640 | 8 | 60,90,90,50,110,120,90,90 | **4** | 456.500 |
| skill2 (Kiếm Vũ) | k43 | 7680×640 | 10 | 60,80,…,100 | **2** | 358.330 |
| skill3 (Địa Chấn) | k44 | 5376×640 | 7 | 80,120,90,60,160,110,100 | **3** (perFrame) | 345.952 |
| skill4 (Thiên Kiếm) | k45 | 5376×640 | 7 | 90,100,160,200,80,140,110 | **4** (perFrame) | 438.212 |
| attack_side | k940 | 3840×640 | 5 | như attack | **2** | 197.036 |
| skill1_side | k941 | 6144×640 | 8 | như skill1 | **4** | 345.866 |
| skill2_side | k942 | 7680×640 | 10 | như skill2 | **2** | 307.870 |
| skill3_side | k943 | 5376×640 | 7 | như skill3 | **3** (perFrame) | 295.426 |
| skill4_side | k944 | 5376×640 | 7 | như skill4 | **4** (perFrame) | 263.222 |

Kèm `animation-data.json` (bản máy đọc của bảng này + chuẩn ô/neo).
**THIẾU:** attack/hurt/skill cho hướng SAU (chỉ có idle_back + run_back); hurt_side; idle hướng trái riêng (hướng trái = lật ngang dải phải, trừ run_left/run_right là strip thật).

## GÓI 03 — EQUIPMENT (123 file, ~3,1 MB)

| Nhóm | Nội dung | Trạng thái |
|---|---|---|
| `staging-videotest/fx/figov-swordsman-male__{armor,boots,hat,weapon}-r{0..3}.webp` | Bộ **worn2**: 16 lớp mặc panel theo 4 phẩm (r0 Thường → r3 Huyền thoại) | ĐANG DÙNG THẬT (panel) |
| `staging-videotest/fx/hat-swordsman-r{0..3}.webp` | Mũ IN-WORLD theo phái × phẩm (ảnh crop nhỏ, vd r0 = 220×97 RGBA) — lớp trang bị in-world duy nhất | ĐANG DÙNG THẬT (in-world) |
| `staging-videotest/fx/icon-item-<slot>[-r<phẩm>].webp` | Icon 8 slot × (mặc định + 4 phẩm) = 40 file, 192×192 RGB (tranh vẽ kín, không alpha) | ĐANG DÙNG THẬT |
| `final-pack-20261203/paperdoll/overlays/swordsman-male__*.webp` | Bản nguồn của 16 lớp worn2 trong pipeline final-pack | Có (nguồn pipeline) |
| `final-pack-20261203/paperdoll/items-raw/*swordsman*` | Ảnh thế hệ gốc (AI) của giáp/mũ/vũ khí Kiếm Sĩ (common/epic) trước khi cắt lớp | Có (nguồn thô) |
| `final-pack-20261203/icons-rarity/manifest.json` + `out/` | Manifest + bản xuất của bộ icon phẩm chất | Có |
| `item-visual-mapping.json` | Ánh xạ slot/phẩm → asset (3 đường: worn2 panel, mũ in-world, icon) + bảng tên item 8 slot × 4 phẩm + hệ số phẩm (×1,0/1,35/1,85/2,7) trích từ CONFIG | ĐANG DÙNG THẬT |

**THIẾU:** lớp mặc cho gloves/ring/necklace/talisman (chỉ có icon); overlay in-world cho armor/boots/weapon (mọi hướng/mọi trạng thái); ảnh trang bị theo từng item ID riêng (không tồn tại — xem Sự thật nền #4). Găng tay: **không có ảnh rời nào ngoài icon**.

## GÓI 04 — RIG-PIPELINE (57 file, ~336 KB) ⭐ ưu tiên

| Nhóm | Nội dung |
|---|---|
| `rig-data/partsAnim-swordsman-male.json` | Toàn bộ thông số frame: dur từng frame, hit frame, perFrame, key nguồn, chuẩn ô 768×640, neo chân y=620, tỉ lệ vẽ 640/476, quy tắc chọn hướng + danh sách hướng thiếu |
| `rig-data/PD_HAT_ANCHOR.json` | Neo mũ `[cx, top, w]` của cả 6 hero × mọi trạng thái anim (trích nguyên vẹn từ index.html) |
| `final-pack-20261203/paperdoll/hat-anchors.json` | Bản nguồn đo neo (kèm số frame từng trạng thái) |
| `LAYER-ORDER.md` | Thứ tự lớp vẽ in-world + panel, quy tắc chọn hướng/lật, cơ chế walkPh + stripTint |
| `code-excerpts-from-index.html/` | Code gốc trích từ build hiện hành: `partsAnim-swordsman-male.js` (cấu hình), `inworld-hat-draw.js` (vẽ mũ in-world), `paperdoll-worn2.js` (mặc đồ panel) |
| `final-pack-20261203/tools/*.py` (16 script) | Pipeline đang dùng thật: `anchors.py` (đo neo), `extract_pack.py` / `repack.py` (trích/đóng pack), `composite.py`, `clean_white.py`, `key_items.py`, `derive_tiers.py`, `process_rarity_icons.py`, `scan_white.py`, `scan_components.py`, `adjudicate*.py`, `produce_cleaned.py`, `finish_cleaned.py`, `effective_map.py`, `integrate_index.py` |
| `sideback-20261204/extract_pack.py` | Script trích strip từ pack (bản dùng cho dải bên/sau) |
| `defringe-20261205/work/*.py`, `mapsplit-20261205/work*/*.py` | Pipeline tách nền/defringe/cắt props của các vòng map (tham chiếu xử lý alpha) |
| `visual-equipment-handoff/build_handoff*.py` | Chính script trích xuất + đóng gói của đợt bàn giao này (tái lập được toàn bộ gói 02) |

**THIẾU:** file rig dạng xương (bone/skeleton) — game không dùng rig xương, animation là strip frame-by-frame nên **không có dữ liệu rig xương để bàn giao**; "rig" của dự án = chuẩn ô + neo chân + PD_HAT_ANCHOR + thứ tự lớp (đã gồm đủ ở trên). Script tạo strip từ video của các vòng cũ nằm rải rác theo thư mục vòng (đã gom các bản chính); script lắp bộ phận của Claude/Codex ở các phiên cũ **không còn file** — chỉ còn sản phẩm (strip) + script hậu kỳ ở trên.

## GÓI 05 — SOURCE-VIDEO (185 file, ~12 MB)

| File | Nội dung |
|---|---|
| `hero-check-20261204/video-swordsman-male.mp4` (1,8 MB) | Video nguồn/quay kiểm tra Kiếm Sĩ Nam (vòng hero-check 2026-12-04) |
| `hero-check-20261204/vframes/swordsman-male/*.jpg` (182 frame) | Frame trích từ video trên — tư liệu đối chiếu chuyển động |
| `skill-showcase-20261130/kiem-si-nam.mp4` + `kiem-si-nam-v2.mp4` | Video quay in-game trình diễn kỹ năng Kiếm Sĩ Nam (2026-11-30, build cũ — chỉ tham chiếu diễn xuất skill) |

**THIẾU:** video nguồn tạo strip chạy bên/sau của riêng Kiếm Sĩ Nam — **không có** (run V3 được lắp từ rig/bộ phận; video chạy bên/sau chỉ còn của Cung Thủ Nam + Kiếm Sĩ Nữ ở `sideback-20261204/videos/`, ngoài phạm vi gói này). Video nguồn tạo các strip đời đầu (trước 2026-12-03) không còn trong workspace.

## ĐƯỜNG LÊN GITHUB
- File TEXT (MANIFEST này, JSON/MD dữ liệu, script .py, trích đoạn .js) → branch `handoff/visual-equipment`, thư mục `visual-equipment-handoff/`.
- File NHỊ PHÂN (ảnh/video/ZIP) connector không đẩy được → đi đường **release assets** (tag `visual-equipment-handoff-v1`); ZIP + SHA256 để sẵn trong thư mục `visual-equipment-handoff/` ở workspace chờ upload.
