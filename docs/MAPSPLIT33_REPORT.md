# VIỆC 33 — KIỂM KÊ MAP TRANH CŨ + THÍ ĐIỂM LẮP GHÉP BĂNG NGUYÊN 1

- **Bản build:** `videotest68mapsplit` — ĐÃ LÊN LINK TEST https://fantasy-game-videotest.tuandd19985.workers.dev (deploy 384/384 key, index nạp cuối; live == local, md5 chuẩn hoá `d501914a21d3703640aa78f4426b58d3`).
- **Trạng thái:** XONG — CHỜ DO NGHIỆM THU trên iPhone. Chưa chốt bản gốc, không production, không GitHub.
- **Backup trước sửa:** `staging-videotest.bak-pre-mapsplit-20261205/` (= nguyên trạng videotest67phase3).
- **Vật liệu:** `mapsplit-20261205/` (kiểm kê + pipeline), `probe-mapsplit/` (probe + ảnh).

---

## PHẦN A — KIỂM KÊ 20 MAP (toàn văn: `mapsplit-20261205/INVENTORY.md`)

| Loại | Số map | Map |
|---|---|---|
| (i) Tranh nướng nguyên tấm + lưới collision riêng, KHÔNG props | **12** | bang1, bang2, samac, nuilua, damlay, bossxuan, bossbang, bosslua, laudai, hang4, hang5, hang6 |
| (ii) Tranh nền + props dựng theo lớp Y-sort | **8** | lang (41 vật), tn1 (57), tn2 (60), tnbang (17), hangtoi (18), hangphale (18), hanglua (18), hangbang (18) |
| (iii) Dạng khác / không có mapImg | **0** | — (20/20 map đều có tranh nền) |

**3 map nghẽn nhất (số liệu từ lưới collision thật):**
1. **bang1 (Băng Nguyên 1)** — nghẽn kiểu "chặn thừa": 68 cụm chặn nhỏ lẻ / 275 ô (cao nhất), 36,9% ô đi được có khoảng trống ≤1 ô, 46 ô cổ chai → ứng viên tách props số 1 (chính là map thí điểm này).
2. **nuilua** — nghẽn kiểu "mật độ": 84,2% ô bị chặn, 78% ô đi được nằm sát vật chặn, 61 ô cổ chai (cao nhất); tách props KHÔNG chữa được (phải nới lưới/vẽ lại); cũng là map duy nhất có một vùng đi được phụ bị cô lập (19 ô).
3. **hang4/hang5/hang6** — 84,6% bị chặn, 63,8% ô đi được có khoảng trống ≤1; **cả 3 dùng CHUNG một lưới collision y hệt nhau (cùng MD5 grid_rle)** dù khác biome/bậc Lv — phát hiện cần kiểm chứng riêng.

- Cầu qua sông: KHÔNG tự động phát hiện được "sông + cầu" trong lưới của bất kỳ map nào trong 20 map — các khe hẹp tìm thấy đều là cửa hang/lối mòn. Riêng bang1 (đo tiết diện bản cũ): cầu B4/B5/B6 **không có đoạn đi được nào thẳng hàng với cầu vẽ** ở hầu hết tiết diện (B6: 0/7 tiết diện), hành lang qua cầu B1/B3 chỉ ~56px và đi zigzag lệch khỏi mặt cầu vẽ.
- bang2 là ứng viên tiếp theo (20 cụm / 201 ô, khoảng trống ≤1 = 29,1%).

## PHẦN B — THÍ ĐIỂM BĂNG NGUYÊN 1 (phương án LẮP GHÉP TỪ ẢNH DO GỬI, theo lệnh đổi phương án 22:50)

Hướng bóc props từ tranh cũ đã BỎ (bản nháp đó chưa từng lên link test). Phương án đã làm:

### Nền mới
- Dùng **ảnh (4)** — phong cảnh tuyết hoàn chỉnh (sông băng uốn khúc + hồ băng + vách + núi viền) làm nền Băng Nguyên 1. Ảnh (3) chỉ dùng tham chiếu/dự phòng.
- Xử lý: scale Lanczos về 2804×2804 rồi crop dải y ∈ [90, 2334] → đúng **2804×2244** (kích thước thế giới + hệ tọa độ KHÔNG đổi; giữ trọn sông + hồ, cắt bớt chóp núi trên/dưới).
- Phân đoạn địa hình từ chính ảnh nền: nước mở = (S > 0,55) & (V > 0,75) → 11,5% diện tích; đá/vách = cụm ≥2500px của ((S > 0,32) | (V < 0,86)) trừ nước, lấp lỗ → 17,0%. Ô lưới bị chặn khi ≥35% pixel của ô là nước|đá. (Một luật "băng nhạt" thử nghiệm ban đầu bị loại vì báo nhầm các bãi tuyết sáng — không dùng.)

### Props cắt từ 2 sheet của Do
- Phương pháp: foreground = phần KHÔNG phải trắng-nối-mép (trắng = min(R,G,B) > 0,905 & S < 0,11), đóng khe + lấp lỗ; mỗi cụm liên thông ≥350px² = 1 prop; mảnh <350px² gán vào cụm gần nhất trong 45px.
- **Kết quả: 141 prop cắt sạch, 0 prop lỗi trong bản cắt cuối** — kiểm QC từng prop trên nền tối (mép gọn, giữ nguyên bóng đổ mềm nướng sẵn dưới chân, không viền trắng, tuyết không bị ăn). Lần cắt đầu (gộp cụm theo hộp bao 12px) từng nuốt nhiều prop vào nhau (tồi tệ nhất: 1 cụm nuốt thông nhỏ + biển + HANG LỚN + cụm đá + hang nhỏ; 3 cây khô bị gộp; cầu+vách+thác bị gộp) → đã cắt lại theo từng cụm liên thông và QC đạt toàn bộ.
- Danh mục chính: thông tuyết 11 mẫu, cây khô 7, bụi/cây tuyết 9, cỏ băng 5, biển chỉ đường 3 + rương 1, đá 12, **hang đá lớn 1 (184×130) + hang nhỏ 1 + cụm đá 1**, tinh thể 13, vách/cao nguyên ~27 (hầu hết không dùng — địa hình đã có trong nền), **cầu gỗ 4 (3 cầu cong lớn + 1 cầu phẳng nhỏ)**, hàng rào 5, thác/bờ sông/tảng băng ~20 (chỉ dùng 3 tảng băng trang trí trên hồ).

### Bố cục trong game (102 vật thể)
- 93 vị trí đặt prop theo cụm tự nhiên (rừng thông, bãi đá, góc tinh thể) + điểm nhấn: **hang đá lớn ở vùng boss** (lưng tựa vách băng sẵn có), hang nhỏ ở vùng elite, cụm đá bên hồ, rương + biển chỉ đường cạnh cầu giữa. 3 tảng băng nổi lớp 0 trên hồ (không collision). Lối đi chính theo trục spawn → elite → boss → portal được giữ trống ≥70px quanh tuyến; vùng chức năng giữ trống ≥105px.
- Render: prop cao ≥115px thuộc nhóm lá (thông/cây khô/bụi) tách 2 lớp `_lo` (nửa dưới, lớp 1) + `_hi` (62% trên, lớp 2, mép dưới vuốt alpha) + đa giác che khuất từ toàn bộ alpha → hero đi sau tán cây thì tán mờ 0,35 đúng cơ chế map props sẵn có. **Vật thể đặc (đá/hang/tinh thể) để NGUYÊN 1 lớp** — thử tách lớp cho đá thấy vệt ngang ở đường cắt khi mờ (đá đặc khác tán lá), nên giữ liền khối: hero sau đá = đá che hẳn, tự nhiên, không vệt.
- Tổng asset mới: nền 650 KB (tranh cũ 1,42 MB), 136 part props 732 KB, minimap tổng hợp 280 KB; `pack-bang1.js` = 2,23 MB. Props chỉ nạp/vẽ trong khung hình theo cơ chế sẵn có.

### Cầu — 3 chiếc, đúng trục đường, tách 3 lớp chiều sâu
| Cầu | Vị trí (tâm) | Nhịp sông | Sprite | Bề rộng hiển thị |
|---|---|---|---|---|
| Thượng | (1438, 566) — dưới thác, nối portal → boss | 90px | s1_q48 | 250px |
| Giữa | (1400, 1000) — nối bờ tây/safe → portal | 172px | s1_q47 | 332px |
| Hạ | (1860, 1224) — điểm hẹp nhất của sông ngay trên hồ, nối giữa → bờ đông/SE | 209px | s1_q49 | 369px |

- Cách tách lớp: chia sprite cầu theo **dải hàng theo từng cột** của alpha (mỗi cột: lan can xa = 36% trên, mặt cầu = 20–84%, lan can gần = 64% dưới; vùng chồng lắp lại khớp ảnh gốc) → mỗi cầu = 2 vật thể: A {mặt cầu lớp 0 + lan can xa lớp 1, neo ở mép trên mặt cầu}, B {lan can gần lớp 1, neo ở chân lan can gần}. Mặt cầu dưới chân, lan can xa sau lưng, lan can gần Y-sort theo chân — chỉ che chân/giày khi hero áp sát mép gần.
- Collision: hành lang **84px** (3 ô, ≈ 2 thân nhân vật) khoét thẳng theo trục cầu + **miệng cầu loe 140px** ở hai đầu bờ (bài học từ lần đo đầu: miệng vuông 84px làm đường đi chéo kẹt góc ô ở cầu Hạ).
- **Số đo trước/sau (chạy thật trong game, đi thẳng 2 chiều + chéo 2 chiều mỗi cầu):**
  - BẢN CŨ (tranh nướng): 7 cầu vẽ sẵn — qua cầu thành công **9/28 lượt** (B1 0/4, B2 3/4, B3 4/4, B4 0/4, B5 2/4, B6 0/4, B7 0/4). Phần lớn cầu vẽ chỉ để ngắm — đường đi thật zigzag lệch hẳn khỏi cầu.
  - BẢN MỚI: **12/12 lượt** (3 cầu × 4 lượt). (Lượt chéo cầu Hạ ban đầu trỏ đích vào 1 ô bờ bị chặn cạnh miệng cầu — đổi đích sang ô bờ đi được gần nhất thì qua sạch, maxStuck 50ms; cầu không liên quan.)

### Giữ nguyên 100%
- Kích thước map 2804×2244, lưới 100×80; toạ độ chức năng safe/elite/boss/portal + 4 neo portal KHÔNG đổi (phần trăm gốc trong dữ liệu collision giữ nguyên; chỉ grid_rle/blocked_pct/walkable_regions của map_4 thay). Sau dựng: lưới **1 vùng đi được duy nhất**, chặn 38,7% (bản cũ 42,0%); mọi điểm chức năng đều nằm trong vùng chính (snap: safe 0, portal 0, SE 0, boss 1,4 ô, south 1,0, west 2,2, elite 7,6 — xem "chưa đạt", NE 6,0).
- Tour đi bộ có dẫn đường BFS trong game thật: safe → portal → boss → SE → elite → safe đều tới nơi (12–33 chặng mỗi hành trình); cổng NE snap ra thềm tuyết (2594, 631), cổng tây snap (40, 1080) — đúng cơ chế regionSnap sẵn có.
- **Bất biến:** CONFIG md5 `dac6ca1d0f8e66cd2241224cf9dcd05d` (trích từ `{`) / chuẩn hiện hành `ff6a1711…`, `combatPower()` `df9aa141…`, `heroStats()` `0e3e6456…` — khớp byte trước = sau. Diff phạm vi: CHỈ `index.html` + `pack-bang1.js`. Save không đổi. Map khác không đổi (hồi quy boot tnbang 17 vật + lang 41 vật, 0 lỗi).
- Minimap: tái tạo từ bản dựng mới (nền + toàn bộ props + 3 cầu ép phẳng, 1402×1122) và game ưu tiên dùng cho bang1 qua `Sprites.mapImgsFull` (nạp lười, fallback tranh thường) — khớp thế giới thật, đã kiểm ảnh.

### 4 ảnh kiểm chứng cầu bắt buộc (cầu Giữa) — `probe-mapsplit/shots/`
- `new_bridge_mid.png` — hero giữa cầu: đứng TRÊN mặt cầu, lan can xa sau lưng, lan can gần dưới chân — KHÔNG bị nhốt. ✅
- `new_bridge_far_edge.png` — hero sát mép xa: lan can xa nằm sau lưng, người đè lên trước lan can. ✅
- `new_bridge_near_edge.png` — hero sát mép gần: lan can gần chỉ che tới chân/ống chân, thân + mặt thoáng. ✅
- `new_bridge_with_monster.png` — hero + sói cùng trên cầu: cả hai tự nhiên, không cảnh nào "sau song". ✅
- Thêm: `fix_rock_behind.png` (sau cụm đá — liền khối, không vệt), `new_pine_behind.png` (sau cây — Y-sort + mờ tán), `new_scene_boss_cave.png`, `new_scene_safe.png`, toàn cảnh trước `mapsplit-20261205/work/bang1_orig.png` / sau `mapsplit-20261205/work2/out3/minimap_full.webp`.

### Hiệu năng (headless SwiftShader — số tương đối, máy thật là cổng cuối)
| | Đứng yên | Đông quái (AUTO, 34 quái sống) |
|---|---|---|
| Bản cũ 67 | 39 fps | 31 fps |
| Bản mới 68 | 34 fps | 23 fps |

## CHƯA ĐẠT / NÓI THẬT
1. **FPS headless thấp hơn bản cũ** (đông quái 31 → 23): 102 vật thể vẽ theo khung hình tốn hơn 1 tranh nướng trong môi trường render phần mềm. Trên iPhone (GPU) chênh lệch thường nhỏ hơn nhiều, nhưng PHẢI chờ Do test máy thật; nếu máy thật đuối, phương án giảm tải là gộp các prop tĩnh ở xa thành ảnh phẳng theo cụm.
2. **Vùng elite**: tâm vùng (phần trăm gốc) rơi vào khung núi NW của nền mới → điểm snap thực tế lệch 7,6 ô xuống thung lũng NW. Toạ độ chức năng không đổi, quái vẫn spawn trong vùng chính — nhưng "vùng elite" nhìn trên bản đồ sẽ nằm ở thung lũng chứ không phải góc NW cực biên.
3. **Cổng NE** (sang bang2 phía bắc): neo gốc nằm trong vách hang băng của nền mới → cổng hiện ở thềm tuyết (2594, 631), cách góc ~200px. Vào/ra bình thường, chỉ là vị trí hiển thị không sát góc như bản cũ.
4. **Đỉnh các khối cao nguyên** trong nền là ô đi được (chỉ mặt đứng của khối mới chặn): hero leo lên đỉnh khối được và bước xuống phía bắc; phía nam là mặt đứng nên không bước thẳng xuống được — hệ quả của lưới ô, không phải lỗi, nhưng cảm giác địa hình khác map cũ.
5. Hàng rào đã cắt nhưng CHƯA đặt trong bản thí điểm này (để mật độ vừa phải); video qua cầu: môi trường headless không quay được — chỉ có ảnh tĩnh (bù lại có số đo 12/12 lượt qua cầu chạy thật).

## SAU DUYỆT
- **sau khi Do duyệt: xoá tranh bang1 cũ khỏi gói + dọn tham chiếu** (tranh cũ hiện vẫn giữ trong repo vật liệu `mapsplit-20261205/work/bang1_orig.png` để đối chiếu; key `__A.k158` trong gói đã trỏ sang nền mới — khi duyệt sẽ dọn nốt các dấu vết còn lại theo quy tắc xoá file cũ).
- Nhân rộng sang bang2 / các map tranh còn lại = việc riêng, chờ Do quyết sau thí điểm này.
