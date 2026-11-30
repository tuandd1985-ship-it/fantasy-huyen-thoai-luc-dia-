# PROJECT TECHNICAL AUDIT — FANTASY: HUYỀN THOẠI LỤC ĐỊA

**Mục đích:** tài liệu kiểm kê kỹ thuật toàn bộ source mới nhất để ChatGPT (và mọi AI tham gia sau này) nắm bắt kiến trúc và điều phối phát triển.
**Thời điểm kiểm kê:** 2026-12-01 ~00:35 JST. **Người kiểm kê:** Muse 1 (Luna/Chúc Xinh) — Team Leader.
**Phạm vi:** chỉ kiểm kê và báo cáo, không sửa source code. Mọi số liệu đều truy được về nguồn (file/lệnh/tài liệu) ghi trong báo cáo.

---

## 0. TÓM TẮT ĐIỀU PHỐI — ĐỌC TRƯỚC TIÊN

Dự án có **3 lớp phiên bản khác nhau** — nhầm lẫn giữa chúng là rủi ro lớn nhất khi điều phối:

| Lớp | Là gì | Phiên bản |
|---|---|---|
| (1) Bản sao trên GitHub repo | Bản phát hành cũ dùng để phối hợp/tham chiếu + kênh coordination giữa 2 Muse | **v0.9.0** (2026-11-29) |
| (2) Production live | Bản người dùng đang chơi tại https://fantasy-game.tuandd19985.workers.dev | **v0.10.20** |
| (3) Source làm việc mới nhất | `staging-videotest/` phía Muse 1, phục vụ link test https://fantasy-game-videotest.tuandd19985.workers.dev | **videotest40** (dòng videotest xây trên v0.10.26; dấu BUILD nội bộ trong file: `videotest17s`) |

**Luật nguồn:** `docs/SPEC.md` là luật cao nhất của dự án; `PROJECT_HANDOVER.md` là điểm bắt đầu cho mọi agent. Mọi AI bắt đầu việc phải khai rõ mình đang làm trên source phiên bản nào.

**Vai trò phối hợp (chốt 2026-12-01 theo lệnh anh Do):**
- **Anh Do** — người chỉ huy, duyệt cuối bằng playtest trên iPhone.
- **ChatGPT** — lập kế hoạch/kế hoạch phát triển, chuyển cho Muse 1 qua anh Do.
- **Muse 1 (Luna)** — **Team Leader**: nhận kế hoạch từ ChatGPT, trực tiếp thực hiện phần việc được giao, phân công phần còn lại cho Muse 2, kiểm duyệt kết quả của Muse 2, tích hợp và tổng hợp báo cáo chung.
- **Muse 2 (tài khoản trên máy tính của anh Do)** — thực thi các việc được phân công trong phạm vi độc quyền, báo cáo qua kênh coordination (mục 11).

---

## 1. PHIÊN BẢN, BRANCH VÀ COMMIT HIỆN TẠI

**Repo:** `tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia-` (PUBLIC) — https://github.com/tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia-

**Nhánh tại thời điểm kiểm kê (2):**

| Nhánh | Head | Ghi chú |
|---|---|---|
| `main` | `033f19f6f4` | Nhánh chính |
| `muse-pc/viec-001` | `033f19f6f4` | Nhánh riêng của Muse 2 cho VIỆC-001 — vừa tạo, cùng commit với main, chưa có commit riêng |

**5 commit mới nhất trên `main`:**

| SHA | Thời gian (UTC) | Nội dung |
|---|---|---|
| `033f19f6f4` | 2026-11-30T15:28:09Z | coordination: thêm VIỆC-A1 phần bên A tự làm song song (dải hướng bên cho 6 hero) |
| `6c62dffc67` | 2026-11-30T15:19:20Z | coordination: VIỆC-000 đã xong (vòng thông), xác nhận Muse 2 làm VIỆC-001 ngay |
| `d81e06ea94` | 2026-11-30T15:15:10Z | BAO_CAO: VIỆC-000 — bổ sung commit |
| `7d5286cf3e` | 2026-11-30T15:14:42Z | BAO_CAO: VIỆC-000 xong (báo cáo của Muse 2) |
| `d8426ec0b0` | 2026-11-30T15:12:16Z | coordination: giao VIỆC-001 + snapshot engine videotest |

**Phiên bản bản sao repo:** theo `PROJECT_HANDOVER.md` (Luna cập nhật 2026-11-28), repo `main` chứa `index.html` + `assets-data-*.js` tương ứng **bản LIVE v0.9.0**. Handover ghi rõ: *"Source thật của game là một Space (web artifact) phía Luna, không nằm trong repo này. Repo này là bản sao phát hành."*

**Các điểm khôi phục (golden master) phía Muse 1** — thư mục `golden-master/`, mỗi bản 48 file deploy + `MANIFEST.md` (MD5 từng file):
- `videotest36-approved-20261130/` — điểm reset đời trước.
- `videotest39-skills-approved-20261130/` — **điểm reset mới nhất**: v0.10.26-videotest39, BUILD `videotest17m`, Do đã test "khá ok" = duyệt.

**Link chạy thật:**

| Link | Phiên bản | Trạng thái |
|---|---|---|
| Production: https://fantasy-game.tuandd19985.workers.dev | v0.10.20 | Giữ nguyên, chờ duyệt mới promote |
| Test (videotest): https://fantasy-game-videotest.tuandd19985.workers.dev | videotest40 | Đang phục vụ |
| Test trung gian: https://fantasy-game-test.tuandd19985.workers.dev | từng phục vụ v0.10.20 → v0.10.23/24 (test-only) | Worker + KV riêng |

---

## 2. CẤU TRÚC THƯ MỤC VÀ CHỨC NĂNG TỪNG FILE CODE

### 2.1 Source mới nhất — `staging-videotest/` (48 file, ~116 MiB)

| Nhóm file | Số file | Dung lượng | Vai trò |
|---|---|---|---|
| `index.html` | 1 | 997,056 B (10,510 dòng) | **Toàn bộ engine game**: logic, UI, render trong 1 file duy nhất |
| `assets-data-1.js` … `assets-data-8.js` | 8 | ~18 MB | Asset dùng chung dạng data URI (bảng `__A`), nạp cứng kèm index |
| `pack-hero_<hero>.js` (swordsman_male/female, mage_male/female, archer_male/female) | 6 | ~50 MB | Pack dải animation theo từng hero (7.5–9.9 MB/file), nạp theo hero được chọn |
| `pack-mon_<quái>.js` (slime, goblin, goblinArcher, goblinShaman, wolf, wolfLord, bat, iceWolf, fireDragon, wraith, toad, mummy) | 12 | ~14.5 MB | Pack animation 12 họ quái |
| `pack-bossbang.js`, `pack-bosslua.js`, `pack-bossxuan.js` | 3 | ~5.3 MB | Pack boss theo vùng (băng/lửa/xuân) |
| Pack map/địa hình: `pack-tn1.js`, `pack-tn2.js`, `pack-tnbang.js`, `pack-lang.js`, `pack-laudai.js`, `pack-samac.js`, `pack-nuilua.js`, `pack-damlay.js`, `pack-bang1.js`, `pack-bang2.js`, `pack-hang4/5/6.js`, `pack-hangbang.js`, `pack-hanglua.js`, `pack-hangphale.js`, `pack-hangtoi.js`, `pack-objshare.js` | 18 | ~32.5 MB | Tranh nền map, vật thể, dữ liệu liên quan — nạp theo map |

### 2.2 Bản sao repo GitHub (gốc repo)

| Mục | Vai trò |
|---|---|
| `index.html` (679,424 B) | Engine của **bản sao v0.9.0** — KHÔNG phải source hiện tại, không sửa trực tiếp để phát triển tính năng mới |
| `assets-data-1.js` … `assets-data-25.js` (~57 MB) | Asset data URI của bản repo |
| `PROJECT_HANDOVER.md` | Bàn giao dự án — điểm bắt đầu cho mọi agent |
| `FANTASY_PROJECT_REVIEW.md` | Báo cáo review dự án |
| `README.md` | Giới thiệu repo |
| `docs/` | SPEC, CHANGELOG, GDD, PROGRESS, ART_DIRECTION, ARCHITECTURE, BALANCE, ROADMAP, HUD_V2, MONSTER_DESIGN_RUNG_XANH + thư mục `art/` (bản trong repo đầy đủ hơn bản ở thư mục gốc workspace) |
| `coordination/` | Kênh phối hợp 2 Muse: `GIAO_VIEC.md` (chỉ Muse 1 viết), `BAO_CAO.md` (chỉ Muse 2 viết), `viec-001/engine-index-videotest.html` (snapshot engine hiện tại — file gốc làm việc của VIỆC-001) |
| `art-tests/`, `reviews/`, `cloudflare/` | Thử nghiệm art, báo cáo review, bản sao script deploy |

### 2.3 Hạ tầng deploy — `cloudflare/` (phía Muse 1)

| File | Vai trò |
|---|---|
| `worker.js` | Worker chính: phục vụ game dạng split (`index_split` + `data_N`) từ KV namespace FANTASY_GAME; kèm API `/api/report` + `/api/reports` nhận báo cáo lag/kẹt từ game (từ v0.10.8) |
| `deploy_split.py`, `deploy_split2.py` | Deploy bản split lên production |
| `deploy_test_split.py`, `deploy_split2_test.py` | Deploy lên link test |
| `deploy_videotest_split.py` | Deploy lên link videotest |
| `deploy_game.py`, `deploy_icons.py` | Deploy game (đường cũ) / icon |
| `read_reports.py` | Đọc báo cáo sự cố từ KV |
| `TEST_FLOW.md` | Quy trình kiểm thử khi deploy |
| `worker_v1_monolith.js.bak` | Worker monolith cũ, lưu dự phòng |

### 2.4 Tài liệu gốc ở thư mục dự án (phía Muse 1)

`SPEC.md` (luật cao nhất, checklist nghiệm thu cuối file) · `GDD.md`/`DESIGN-V2.md` (thiết kế DESIGN V2) · `ARCHITECTURE.md` (kiến trúc source; đổi kiến trúc lớn phải chờ Do duyệt) · `BALANCE.md` (thông số/công thức cân bằng) · `ROADMAP.md` (kế hoạch theo giai đoạn) · `PROGRESS.md` · `CHANGELOG.md` · `GAP_ANALYSIS.md` (đối chiếu game với SPEC/GDD) · `TEST_REPORT.md` (kiểm thử — chỉ ghi PASS khi test thực tế) · `ART_DIRECTION.md` (chuẩn hình ảnh/animation) · `HUD_V2.md` · `MONSTER_DESIGN_RUNG_XANH.md` · `TROUBLESHOOTING.md` (sổ tay sự cố).

Ngoài ra: `staging-v01020`…`staging-v01026` (bản dựng từng phiên bản), `probe-*` (kết quả kiểm thử từng đợt), `side-strips-pilot-ksm/` + `side-strips-5hero/` (kiểm kê dải hướng bên của Muse 1), `split_export.py`/`split_export2.py` (tách bản xuất thành dạng split), `golden-master/` (mục 1).

---

## 3. KIẾN TRÚC GAME VÀ QUAN HỆ PHỤ THUỘC GIỮA CÁC MODULE

Game là **web game single-file**: toàn bộ engine nằm trong `index.html` (10,510 dòng), khai báo kiến trúc 3 lớp ngay trong comment đầu khối script chính:

1. **LỚP DỮ LIỆU · CONFIG** — cân bằng, config hero/quái/map/boss/ngọc/trang bị.
2. **LỚP ENGINE** — Combat, Skills, Items, Gems, Collision, Sprites, Save.
3. **LỚP GIAO DIỆN · UI** — HUD (DOM), panel, popup, màn chọn/tạo nhân vật, cài đặt.

**Bản đồ khối trong `index.html`** (số dòng của bản videotest hiện tại):

| Khoảng dòng | Khối |
|---|---|
| 24–31 | 8 thẻ script nạp `assets-data-1..8.js?v=<BUILD>` |
| 33–1327 | Boot watchdog + CSS + HTML (HUD, arena, panel, màn chọn/tạo nhân vật, cài đặt) |
| 1328–3636 | Dữ liệu: dấu BUILD (1335), đo sân khấu visualViewport, ASSETS manifest (1428), **partsAnim** (1502), **monAnim** (1818), bảng pack `__PACK_OF` (1975–2238), bộ nạp pack (2229–2610), vật thể Rừng Xanh, lưới va chạm RLE, **CONFIG** (2773–2982), **Save** (3005), **Roster** (3161), trạng thái hero, StageShow (sân khấu tạo nhân vật) |
| 3637–4062 | AudioFX (WebAudio tổng hợp), Items, Gems, Collision |
| 4063–5343 | **Sprites** — vẽ thế giới 2.5D + toàn hệ dải hero: `_loadStrip`, `loadHeroStrips`, `loadMonAnimOne`, `heroAnimDraw` (5070) |
| 5344–5907 | Sprites.monster — vẽ dự phòng bằng code cho quái/boss |
| 5908–8271 | Engine lõi: canvas/ctx, **MAPS17 + mapDef + PORTAL_LINKS** (5979–6055), dựng sân, spawn, AI quái, **update** (7208), camera (7397), **draw** (7550), Telemetry, **loop** (8163), Minimap (8202) |
| 8272–8704 | **Combat** (8277) + **Skills** (8498) |
| 8705–10510 | **UI** (8988); `init()` (10041); khởi động vòng lặp (10459) |

**Số liệu cấu trúc đếm được:** 6 hero config · 24 họ quái trong CONFIG.monsters · 8 boss · 12 họ có monAnim · 20 map id trong MAPS17 (tên hằng vẫn là "17" nhưng thực tế 20: lang, tn1, tn2, tnbang, bang1, bang2, samac, nuilua, damlay, hangtoi, hangphale, hangbang, hanglua, bossxuan, bossbang, bosslua, laudai, hang4, hang5, hang6), trong đó 6 map bị xếp xó `SHELVED_MAPS` (bang1, bang2, samac, nuilua, damlay, laudai) · 117 hàm top-level + hàng trăm method trong các module object.

**Quan hệ phụ thuộc chính:**
- `index.html` → `assets-data-1..8.js`: nạp cứng ở head, mọi ảnh trỏ qua bảng `__A` bằng khóa literal (517 tham chiếu); `init()` so `__A_BUILD` với `__GAME_BUILD`, lệch dấu là chặn boot (chống trộn bản do cache).
- `index.html` → 39 `pack-*.js`: nạp **lười theo nhu cầu** qua bảng `__PACK_OF` (207 tham chiếu → 39 pack): vào map thì nạp pack nền + pack mọi họ quái map đó sinh; chọn hero thì nạp pack hero đó; map kề được nạp ngầm trước.
- Mọi module engine phụ thuộc CONFIG (số liệu cân bằng) và trạng thái toàn cục (`P`, `hero`, các mảng thực thể — mục 5.3).
- UI (DOM) đọc/ghi cùng trạng thái với engine; `UI.toast` được mọi module gọi.
- Deploy: source staging → script split → Cloudflare Worker + KV (FANTASY_GAME) → 3 link (production / test / videotest) độc lập; repo GitHub là bản sao phát hành + kênh coordination, không phải nơi deploy.

---

## 4. CÁC HÀM, CLASS VÀ API DÙNG CHUNG

Game không dùng class OOP — tổ chức theo **module object** (Save, Roster, Sprites, Combat, Skills, Items, Gems, Collision, AudioFX, Minimap, Telemetry, UI) + hàm top-level. Các API dùng chung tiêu biểu (số dòng = bản videotest hiện tại):

| Hàm/module | Dòng | Vai trò |
|---|---|---|
| `clamp / rand / irand2` | 4070 / — / 7395 | Tiện ích số dùng khắp nơi |
| `assetSrc(p)` | 2449 | Tra src tài nguyên qua `__PACK_DATA`, fallback đường dẫn gốc |
| `packOfRef / packRefPath` | 2239 / 2229 | Tra ref tài nguyên → pack chứa nó |
| `loadPack(name)` | 2505 | Nạp động 1 pack (script + hydrate), tự xoá promise lỗi để thử lại |
| `hydratePack(name)` | 2469 | Giải mã dữ liệu pack vào `__PACK_DATA` / bảng `__A` |
| `ensurePacksFor(mapId)` | 2562 | Nạp đủ pack của 1 map + mọi họ quái map đó sinh |
| `prefetchNeighbors(mapId)` | 2600 | Nạp trước pack các map kề qua cổng (bỏ map shelved) |
| `ensureHeroStrips(hk)` | 2250 | Nạp pack hero rồi dựng dải cho hero được chọn |
| `Save.persist / Save.load` | 3005+ | Lưu/đọc localStorage + bản backup |
| `heroStats()` | 3533 | Tổng hợp chỉ số cuối: **Gốc × (1 + tổng %) + cộng thẳng** (% từ trang bị + ngọc + skill phụ bị động) |
| `combatPower()` | 3618 | Tính lực chiến hiển thị/gợi ý map |
| `cls()` | 3527 | Lấy config phái hiện tại |
| `Collision.dist2d / resolveGrid / clampWorld` | 3893+ | Khoảng cách, va chạm lưới, giữ thực thể trong thế giới |
| `gridFromRLE / buildGrid` | 3880 / 3857 | Giải mã lưới va chạm RLE → lưới boolean |
| `Sprites._loadStrip(src)` | 4694 | Tạo ảnh dải + đo bbox chuẩn hoá |
| `Sprites.loadHeroStrips(hk)` | 4741 | Dựng toàn bộ dải runtime cho 1 hero |
| `Sprites.heroAnimDraw(...)` | 5070 | Chọn + vẽ dải hero theo trạng thái/hướng (mục 5.2) |
| `Sprites.heroStripDraw(...)` | ~4800 | Vẽ 1 khung dải: chuẩn hoá chiều cao 105px, nhuộm, neo chân perFrame |
| `Sprites.loadMonAnimOne(...)` | ~4980 | Dựng dải 1 họ quái + tính `hitAt` |
| `mapDef(id)` / `currentMap()` | 6023 / 6093 | Tra def map / map hiện tại |
| `computeZones / buildPortals / buildNpcs` | 6136 / 6161 / 6213 | Dựng vùng safe/elite/boss, cổng, NPC |
| `genStageWorld(md)` | 6228 | Dựng toàn bộ thế giới của 1 map (nền, prop, va chạm) |
| `spawnMonster(forceType, opts)` | 6334 | Sinh quái/elite/boss theo vùng + band cấp |
| `travelTo / enterStageWithPacks / startStage` | 6495 / 6526 / 6544 | Chuỗi chuyển map có chờ pack |
| `updateMonster(m, dt)` | 7019 | AI + di chuyển + ra đòn của 1 quái |
| `update(dt) / draw()` | 7208 / 7550 | Cập nhật toàn cục / vẽ toàn cục theo khung |
| `updateCamera(dt)` | 7397 | Camera bám hero + lookahead + clamp mép map |
| `loop(ts)` | 8163 | Vòng lặp chính requestAnimationFrame |
| `Minimap.drawInto / draw` | 8202+ | Minimap + bản đồ lớn |
| `Combat.dealDamage(...)` | 8284 | Cửa ngõ duy nhất gây sát thương lên quái: `dmg = atk × mult − def quái × 0,45` (+ crit/dodge/spread theo balance) |
| `Combat.nearestMonster(d)` | 8277+ | Quái gần nhất (đánh tay, AUTO, skill) |
| `Skills.cast / autoCast / autoSupport` | 8499 / 8642 / 8688 | Tung skill tay / tự động / hỗ trợ |
| `heroTakeDamage / killMonster / gainExp` | 6881 / 6781 / 6714 | Hero nhận đòn / quái chết + thưởng / lên cấp |
| `Items.generate / Gems.generate / upgradeItem` | 3690 / 3746 / 8762 | Sinh trang bị (4 slot, rarity theo drop table) / ngọc / cường hoá (+8%/cấp) |
| `AudioFX` | 3642 | Âm thanh tổng hợp WebAudio (không dùng file nhạc) |
| `Telemetry.frame / report` | 8009+ | Ghi hiệu năng theo map + báo cáo sự cố (kèm API `/api/report` phía Worker) |
| `UI.toast` | 8988+ | Thông báo nổi dùng chung toàn game |

CONFIG (dòng 2773+) chứa: `balance` (expNeed, trần crit 75 / dodge 45 / atkRate 2.6, `maxAlive: 5`), `attrUpgrades`, `classes` (3 phái × 4 skill chính + skill phụ; cooldown skill chính theo phái 3/7/12/25 – 3/8/12/28 – 3/6/10/24, buff 22–26s, −4% CD/cấp tối đa −16%), `monsters`, `bosses`, `gems`, `itemSlots`.

---

## 5. CƠ CHẾ GAME LOOP, RENDERING, ANIMATION VÀ QUẢN LÝ TRẠNG THÁI

### 5.1 Game loop

- Vòng lặp chính `loop(ts)` (8163) chạy bằng `requestAnimationFrame`; đăng ký khung kế tiếp **ngay đầu hàm** để 1 lỗi vẽ không giết vòng lặp. `dt = Math.min(0.05, (ts − lastTs)/1000 || 0.016)` — kẹp trần 50ms. Mỗi khung: `update(dt)` → `draw()` → `Telemetry.frame(ts)`.
- Watchdog kích thước sân mỗi ~0,4s trong loop: lệch >2px so với khung chứa thì `resize()` (chữa webview đổi khung không bắn sự kiện resize).
- Đồng hồ FPS: trung bình trượt 0,5s, chỉ hiện khi bật trong Cài đặt (mặc định tắt). Telemetry ghi FPS theo từng map + phát hiện kẹt khung.
- Vòng lặp phụ độc lập: StageShow (sân khấu chọn/tạo nhân vật) có rAF riêng; dừng hẳn khi cờ Thoát game `window.__GAME_EXITED`.

### 5.2 Rendering

- Canvas `#game` 2D; kích thước sân đo theo `window.visualViewport` (khung ngang thật 100dvw/100dvh + safe-area, PWA standalone; iOS không cho khoá xoay bằng code).
- **Camera:** bám hero với lookahead theo hướng mặt, **clamp chặt mép map**: `cam.x = clamp(hero.x − W/2, 0, max(0, WORLD.w − W))`.
- **Thứ tự vẽ trong `draw()`:** nền → translate theo camera (+ rung màn hình nếu bật) → tranh nền map → lớp SHADOW của vật thể tách lớp → hiệu ứng mặt đất → **một danh sách Y-sort chung** (khóa = y chân): vật cản, prop, vật thể tách lớp (tán cây mờ alpha 0,35 khi thực thể đứng dưới), rương đào, bóng ma xác quái, NPC, quái, hero → đạn/hạt/chữ bay. Thực thể ngoài khung camera + lề bị culling trước khi vẽ.
- **Minimap:** module riêng (canvas riêng + bản đồ lớn, cập nhật ~7 lần/giây): nền bằng chính tranh map, vòng vùng safe/elite/boss, cổng, NPC, drop, quái (boss tím/elite cam/thường đỏ), hero nhấp nháy, khung viewport.
- **HUD là DOM** (không phải canvas): HP/MP + chân dung, icon chức năng, cụm nút skill vòng cung quanh nút đánh, joystick.

### 5.3 Animation

- **Hero — `ASSETS.partsAnim` (1502):** 6 hero × 14 khóa: `idle, run, idle_side, run_side, run_left, run_right, idle_back, run_back, attack, hurt, skill1, skill2, skill3, skill4`. Mỗi entry `{ src: __A.kXX, dur: [ms từng khung], hit?: khung ra đòn, perFrame?: neo chân từng khung }`. **Chưa tồn tại khóa `attack_side`/`skill*_side`** — đây là khoảng trống của VIỆC-001 (mục 6.2).
- **Chọn dải — `Sprites.heroAnimDraw` (5070):** ưu tiên cứng **skill > attack > hurt > run/idle**. Nhánh attack/skill hiện lấy dải mặt trước vô điều kiện. Logic hướng chỉ ở nhánh run/idle: **hysteresis ×1,3 quanh biên 45°** (vào nghiêng khi `|vx| ≥ |vy|×1,3`, thoát khi `|vy| ≥ |vx|×1,3`) qua trạng thái `_sideMode/_sideFlip/_backMode`; hướng lưng khi dọc áp đảo + đi lên. Dải bên/lưng lật **tức thì 1 khung** (không cú nén xoay — yêu cầu cứng của anh Do); hero có dải `run_left/run_right` thật thì dùng dải thật, không lật gương. Dải chạy chọn khung theo **quãng đường `walkPh`** (2π ≈ 46px = 2 bước) để chân khớp đất; đứng/đánh/skill chọn khung theo đồng hồ `dur`. Chiều cao chuẩn hoá 105px theo bbox alpha nên đổi dải không giật cỡ; đứng yên có nhịp thở ±0,8%/2,4s.
- **Nạp dải:** boot chỉ dựng dải idle của 6 hero; bấm Vào game mới nạp nốt dải của hero đã chọn (`loadHeroStrips`); lỗi pack → thử lại lần sau, không chặn vào game.
- **Quái — `ASSETS.monAnim` (1818):** 12 họ × `{ anchor, idle/move/attack/hurt: {src, dur, hit?} }`; `hitAt` = tổng dur các khung trước khung hit (không có `hit` → `hitAt = 0`, ra đòn ngay). Họ không có monAnim rơi về vẽ code dự phòng trong `Sprites.monster` (có hồ sơ chuyển động theo họ).
- Toàn bộ animation hero + quái ở dòng videotest đã chuyển sang **pipeline video-capture** (quay video → cắt dải), thay pipeline vẽ bộ phận cũ; đi bộ 4 hướng là dải THẬT riêng, không lật gương.

### 5.4 Quản lý trạng thái

- **Trạng thái bền `P`** (từ `Save.load()`): cấp, exp, vàng, đồ, map hiện tại, phái/giới tính, cờ AUTO… **Trạng thái trận `hero`**: vị trí/vận tốc, hướng mặt, HP/MP, các đồng hồ (hồi chiêu, choáng, độc/chậm, hồi sinh, bình), 3 đồng hồ dải (atkAnim/hurtAnim/skillAnim), buffs, `walkPh`, chế độ hướng.
- **Mảng thực thể toàn cục:** `monsters, drops, floaters, particles, slashes, projectiles, telegraphs, obstacles`; biến sân: `stageKills, spawned, spawnTimer, stageState`; theo map: `curMap, curZones {safe, elite, boss}, curPortals, curNpcs`, `bossRespawnAt`.
- **Lưu game:** module Save — khóa `localStorage 'fantasy-huyen-thoai-luc-dia-save-v1'` + khóa backup (ghi khi boot ok, đọc dự phòng khi bản chính hỏng). **Autosave mỗi 5 giây.** Roster tối đa **3 nhân vật/máy** + `Roster.settings` (chất lượng, hiệu ứng, rung, nhạc/SFX riêng, hiện FPS…). Save gắn với từng ngữ cảnh trình duyệt (Safari/home-screen tách với webview trong app Muse).
- **Chuyển map:** `PORTAL_LINKS` → cổng đá; `travelTo` chặn map shelved → chờ nạp pack đích → `enterStageWithPacks` → `startStage` (snap camera, dựng zones/cổng/NPC). NPC chỉ ở Làng (Trưởng Làng/Thương Nhân/Thợ Rèn/Y Sĩ). Có cơ chế đào rương ở tn1.
- **Spawn/AI:** `spawnMonster` chọn họ theo trọng số của map, vị trí theo vùng, cấp quái clamp theo band của map; trần sống cùng lúc `maxAlive: 5`; boss hồi sinh theo hẹn giờ. AI theo `behavior`: **melee | ranged | spitter (phun độc) | healer | tank | pack (bầy)** + cờ bay; boss có skill riêng + **phase cuồng nộ dưới 50% HP**.
- **Chiến đấu:** sát thương hẹn giờ theo khung hit qua `pendingHits`; đạn quái + splash; AUTO: tự tìm quái gần, di chuyển vào tầm (biết thả diều cho phái đánh xa), đánh thường + tự tung skill + tự buff/uống bình theo điều kiện.

---

## 6. TRẠNG THÁI TÍNH NĂNG

### 6.1 Đã hoàn thành

**Production v0.10.20:** vòng chơi cốt lõi đầy đủ theo SPEC — tạo nhân vật 3 ô/đặt tên (validate), 3 phái × nam/nữ, đánh tay + AUTO, lên cấp + điểm thân thể/skill, rơi đồ/tự nhặt, mặc đồ, nâng cấp trang bị, khảm ngọc, boss + phase <50% HP, minimap, va chạm thật, Cài đặt đầy đủ, HUD V3 (cụm skill vòng cung), hệ 48 icon thống nhất, **thế giới 17 map** (từ v0.8.0, thay mô hình 7 map mở khoá tuyến tính; trang bị giữ 4 ô theo brief 2026-11-28), Rừng Xanh dùng tranh của anh Do làm nền nướng sẵn (lưới va chạm 100×80, 2.209 ô chặn, sông chặn hero/quái/đạn, 7 cầu gỗ, 3 vùng safe/elite/boss), hiển thị ngang thật + PWA standalone.

**Dòng videotest (mới hơn, chưa lên production):** toàn bộ animation 12/12 họ quái + 6/6 hero chuyển sang video-capture; chuẩn hoá 30/30 dải attack/skill khớp tạo hình đi bộ (**videotest39 = golden master**, Do đã playtest "khá ok"); link test đang phục vụ videotest40; fix bug hồi máu; fix lỗi làng trắng (tranh ≤2800px, cấm VP8L); fix data-URL bị cache đông cứng bằng dấu `?v=<BUILD>`; thế giới làm lại 8 map frame + 3 đấu trường boss + hang4/5/6 dạng strip; Làng Khởi Đầu v2 (41 vật thể tách lớp); sải bước 46px/chu kỳ; HURT không nuốt ATTACK.

### 6.2 Đang làm

- **VIỆC-001 (Muse 2):** vá engine dùng dải skill hướng bên — attack/skill hiện dùng 1 dải mặt trước cho mọi hướng; vá phải rẽ nhánh theo `_sideMode/_sideFlip` tại `heroAnimDraw` (nhánh attack/skill, dòng ~5083–5100) + bổ sung khóa `attack_side/skill*_side` vào partsAnim + ánh xạ pack trong `__PACK_OF`. Muse 2 đã tạo nhánh `muse-pc/viec-001`, chưa có commit/báo cáo tại thời điểm kiểm kê.
- **VIỆC-A1 (Muse 1):** dải hướng bên **30/30 đã sẵn sàng** (kiểm kê đo thật: strip RGBA trong suốt, ô 768×640, số khung khớp tuyệt đối config front — Kiếm Sĩ Nam 5/8/10/7/7 khung, hit 2/4/2/3/4; Kiếm Sĩ Nữ skill2 chỉ 7 khung, khác Kiếm Sĩ Nam 10). Chờ VIỆC-001 để tích hợp: đóng pack + thêm khóa config + bump BUILD + probe sát thương 2 hướng.
- **Tách nút Thoát game / Đổi nhân vật** trên videotest (Thoát = lưu + thoát hẳn phiên; Đổi nhân vật = lưu + về màn chọn nhân vật) — đang tách.
- **Promotion đang chờ:** toàn bộ dòng videotest + v0.10.23→26 chưa lên production — chờ anh Do playtest iPhone + duyệt tường minh.
- **Nhiệm vụ hiệu năng `releaseMap`** (đã duyệt, thực thi sau): chỉ giải phóng asset không dùng, giữ asset chung + HTTP cache, chỉ giải phóng map cũ SAU khi map mới nạp thành công, kiểm chứng RAM/FPS qua nhiều lần chuyển map.
- **Danh mục asset map còn thiếu** (đội map): hàng rào, cổng làng, giếng, đèn, biển hiệu, thùng, sạp chợ; vách đá/cửa hang; thác nước; biến thể.
- **Chờ quyết định của anh Do:** Goblin Shaman vào spawn pool Rừng Xanh hay không; mắt boss Sói Vương bị nhuộm màu ở dải attack (videotest19) chấp nhận hay làm lại; nới hành lang phía đông của làng (đã duyệt, chờ bản build kế).

### 6.3 Chưa làm / roadmap

- **Giai đoạn mở rộng (PROPOSED — chỉ làm khi Do duyệt từng mục):** pet nhặt đồ, set item, phụ bản nhiều tầng, tháp vô tận, thành tựu/danh hiệu → thú cưỡi → xếp hạng online, bang hội, multiplayer, PvP, giao dịch.
- **Lưu server đa thiết bị / đồng bộ tài khoản nhiều máy** (hiện save là localStorage theo máy/ngữ cảnh).
- **Cốt truyện + hệ nhiệm vụ đầy đủ** theo mạch 7 viên đá nguyên tố vs Chúa Quỷ; thành phố trung tâm + 9 NPC + cửa hàng/kho hoàn chỉnh; màn hình Kết quả boss; màn hình Hồi sinh chuẩn; animation xem trước khi tạo nhân vật.
- **Engine vật lý side-view THẬT cho hang4/5/6** (trọng lực/nhảy/leo thang) — hiện chỉ là chế độ strip chạy trên engine top-down.
- **6 map cũ bị gác** (bang1, bang2, samac, nuilua, damlay, laudai): chưa quyết làm lại hay bỏ hẳn.
- Hiệu ứng phát sáng trang bị +7/+10/+15 và trang bị đổi ngoại hình nhân vật trong sân: chưa kiểm chứng/hoàn thiện.

---

## 7. NHỮNG CHỨC NĂNG ĐÃ ĐƯỢC KIỂM THỬ THỰC TẾ

### 7.1 Probe/harness tự động (Chromium/Node — KHÔNG phải máy thật)

- Giai đoạn bản mẫu/1: AUTO regression 12/12 lượt (3 phái) + 30/30 lượt Pháp Sư; boss Kiếm Sĩ Lv10 AUTO 4/4 (phase cuồng nộ ghi nhận 3/4); va chạm sông/cầu/khu an toàn PASS; PanelManager 8/8 ca; node --check sạch; audit cuối 0 lỗi console.
- Đợt video rollout: **mọi hero/quái đều qua combat probe đo sát thương thật trong game** (ví dụ Kiếm Sĩ Nam: đòn thường slime 268→91 HP, Kiếm Vũ −158 chết quái, Địa Chấn −618 sau khung hit, Thiên Kiếm −1.010; 12/12 họ quái probe với config giữ nguyên 100%).
- v0.10.25/26: probe qua Worker thật — cổng dịch chuyển 2 chiều khớp tọa độ, qua phà sông bằng đi bộ, tuyến strip+thang hang4 đi hết 129 ô, audit spawn sạch (không quái trong vùng cấm), hồi quy boot → roster → combat + AUTO 25s + save/reload, rương đào kiểm chứng đầu-cuối (+101 vàng + ngọc, bền qua reload), 0 ngoại lệ JS.
- Kiểm tra live của Muse 1 trên URL thật sau mỗi deploy (v0.10.25 PASS, v0.10.26 PASS — quy trình bắt buộc sau sự cố pack chỉ link thật mới phát hiện được).
- Kiểm kê dải side 30/30 (2026-12-01): đo PIL + đối chứng số khung bằng gif đi kèm — kiểm chứng TƯ LIỆU, chưa phải kiểm chứng trong game.

### 7.2 Test trên iPhone thật của anh Do (cổng duyệt cuối)

- Pilot pipeline video: Do playtest, nhận xét "Quá ok ấy" → chốt pipeline video-capture.
- **videotest39: Do playtest 2026-11-30, "khá ok" = duyệt** → golden master hiện tại.
- videotest36: golden master được duyệt trước đó (điểm khôi phục).
- Production v0.10.20: bản Do đang chơi qua link Cloudflare ngoài app Muse.

### 7.3 Chưa được test thật (không suy ra từ test desktop)

- Cảm giác sải bước 46 của v0.10.26 trên iPhone — chưa có verdict.
- Toàn bộ dòng videotest (gồm videotest40) chưa được duyệt promotion.
- Dải side 30/30 chưa kiểm chứng khi chơi thật: còn 3 điểm chờ bước tích hợp — (1) chiều mặt + quy ước lật gương so với `run_side` (phải chuyển hướng trong 1 khung), (2) đồng nhất tạo hình (strip side thuộc lô 29/11, front đã chuẩn hoá lại 30/11), (3) probe sát thương theo khung hit cho cả hướng trái và phải.
- Boss màn sâu, khảm ngọc trọn vòng, farm tay dài hạn, hiệu năng chơi dài trên máy thật — chưa test (theo TEST_REPORT).
- Lỗi đi bộ sang trái của Pháp Sư: không tái hiện trên Chromium, đã fix bằng khóa riêng theo hướng + bump BUILD — nếu còn tái diễn trên máy Do thì cần quay màn hình từ anh.
- **Quy tắc cứng của dự án:** không tuyên bố mượt trên iPhone khi chưa test máy thật; không đánh dấu tính năng chưa test là hoàn thành.

---

## 8. LỖI HIỆN TẠI VÀ VẤN ĐỀ KỸ THUẬT TỒN ĐỌNG

### 8.1 Còn mở

| # | Vấn đề |
|---|---|
| 1 | **Sự cố link test (2026-11-30):** anh Do báo "vào link test đều không được" sau khi videotest31 lên link test; phía máy chủ vẫn trả nội dung bình thường, hồ sơ trống vào chơi được. Giả thuyết (chưa xác nhận): save cũ trên máy Do xung đột bản mới. Chưa rõ nguyên nhân, chưa sửa. |
| 2 | **GitHub main tụt hậu:** bản sao repo ở v0.9.0 trong khi bản thật đã v0.10.20/videotest40 — rủi ro AI làm việc trên source cũ. Quy tắc đã đặt: sau nghiệm thu, Muse 1 đóng gói source ổn định đẩy lên main; mọi AI khai version source trước khi làm. |
| 3 | **Boss Sói Vương (videotest19):** dải attack nhuộm mắt boss thành cam/đỏ ở khung lao cắn thay vì xanh lá gốc — chờ Do quyết. |
| 4 | **Goblin Shaman chưa vào spawn pool** Rừng Xanh (đã có hình + mapping; hiện mới xuất hiện ở eliteExtra của tn1/tn2) — chờ Do quyết. |
| 5 | **Audit chuyển động hero (2026-11-29):** chạy "trượt băng", attack/skill không khóa di chuyển, idle gần như đứng yên, chuyển động cắt cứng — đã xử lý một phần ở v0.10.26 (stride 46, HURT không nuốt ATTACK, idle thở); các mục còn lại chưa ghi đóng. |
| 6 | **Chuyển hướng:** anh Do yêu cầu chuyển hướng TỨC THÌ trong 1 khung, ghét cú xoay/nén "lật giấy" — nguyên tắc đã chốt, phải áp nhất quán cho mọi dải mới (gồm dải side của VIỆC-001). |
| 7 | **Joystick không về tâm khi thả** (báo 2026-11-29) — fix v0.10.17 đã điều đi (phủ cả thả-ngoài + pointercancel), tài liệu chưa ghi kết quả đóng lỗi. |
| 8 | **Hiệu ứng băng của Ice Wolf** trong video attack khá đậm — nếu Do thấy loá khi test thì quay lại riêng dải attack với prompt "no glow". |
| 9 | **Kiếm Sĩ Nam không còn video thô side** trong workspace (chỉ còn strip thành phẩm + video front) — cần dựng lại dải side của hero này trong tương lai thì phải sinh video mới. 5 hero còn lại còn đủ video thô side (960×800, 24fps, 240 frame × 25 dải). |
| 10 | **Bẫy cấu hình:** trong `index.html` còn khối `skillAnim` đời cũ (số khung/dur khác) — `partsAnim` mới là nguồn hiệu lực; đối chiếu nhầm sẽ sai số khung. Kiếm Sĩ Nữ skill2 = 7 khung ≠ Kiếm Sĩ Nam 10 khung — chép nhầm bộ số giữa hero là lỗi đã được cảnh báo. |

### 8.2 Đã fix — bài học kỹ thuật phải nhớ (nguyên tắc bền)

| # | Nguyên tắc |
|---|---|
| 1 | **Giới hạn KV 25MB/key:** bản đơn file 21,7MB (monolith 29,4MB vượt cap) → bắt buộc định dạng split (`index_split` + `data_N` keys); ngân sách tổng ~1GB qua nhiều key theo anh Do chốt. Từ v0.7.0 split là định dạng live duy nhất. |
| 2 | **Tranh map tối đa 2800px cạnh dài, cấm ảnh VP8L:** tranh lớn hơn làm iPhone Safari không giải mã được (làng trắng màn hình ở videotest33). |
| 3 | **Cache iPhone giữ data-URL cũ:** phải đóng dấu `?v=<BUILD>` + bump BUILD mỗi lần đổi pack — không bump là máy Do nạp pack cũ. |
| 4 | **Khóa tài nguyên dùng chung giữa hero gây lỗi chỉ hiện trên iPhone:** chuẩn mới là khóa riêng theo từng hero × từng hướng. |
| 5 | **Xoá nền pocket theo quy tắc strict-white ≥50% trắng thuần** — áp cho mọi hero da sáng (bài học suýt đục thủng mặt Cung Thủ Nữ). |
| 6 | **Không lật gương dải đánh/skill để thay dải hướng thật** — gốc của VIỆC-001. |
| 7 | **Mọi vị trí rơi đồ/spawn phải kiểm chứng đi tới được** trên lưới va chạm (bài học đồ rơi giữa sông, waypoint chết ở tâm cầu). |
| 8 | **Làm tròn chỉ số tối đa trong heroStats** (bài học HP 386/385 do số thực 385,00000000000006 bị Math.ceil đẩy lên). |
| 9 | **Khóa zoom viewport + touch-action:none** cho nút chiến đấu (bài học double-tap-to-zoom khi spam nút đánh trên iPhone). |
| 10 | **Đổi engine/đồ họa lớn là rủi ro kiến trúc:** chỉ làm khi có gap report + Do duyệt + checkpoint/backup + kế hoạch di trú dữ liệu + regression AUTO cả 3 phái. |
| 11 | **Quy trình phát hành là cổng cứng:** link test → Do playtest iPhone → duyệt tường minh → mới production. |
| 12 | **Vệ sinh môi trường probe:** dọn profile Chrome probe sau mỗi lượt (tmpfs đầy gây timeout giả); tiến trình ffmpeg cũ phải diệt sạch trước khi trích xuất lại (báo hoàn thành giả từng làm hỏng thư mục frame). |

---

## 9. CẤU TRÚC ASSETS VÀ PHƯƠNG PHÁP TÍCH HỢP TÀI NGUYÊN

**Hai tầng tài nguyên:**

1. **Tầng nạp cứng — `assets-data-1..8.js`:** mỗi file gán hàng loạt `__A.kNNN = "data:image/webp;base64,…"` vào bảng `window.__A` kèm dấu `__A_BUILD`. Index tham chiếu `__A.k…` 517 lần bằng khóa literal (quy định trong code: không ghép chuỗi động ở điểm tải ảnh; thêm ảnh = thêm đúng 1 dòng literal). Chứa asset dùng chung: manifest ASSETS, partsAnim/monAnim trỏ src vào đây, icon, UI.
2. **Tầng nạp lười — 39 `pack-*.js`:** mỗi pack tự đăng ký `window.__PACK_DATA[path] = dataURI`. Bảng `window.__PACK_OF` ánh xạ **207 tham chiếu → 39 pack** theo đường dẫn logic: `"partsAnim.<hero>.<dải>"`, `"monAnim.<type>.<idle|move|attack|hurt>"`, `"anim.<hero>"`, `"skillAnim.<hero>.skills.<n>"`, `"ground.<...>"` → pack `hero_*` (6), `mon_*` (12), pack nền/vật thể theo map (21).

**Quy trình nạp:** boot chỉ mang CORE (dải idle 6 hero, hero đang chọn, icon, UI, tranh làng, lưới va chạm mọi map) → vào map: `packsForMap` tính pack cần → `ensurePacksFor` → `loadPack` chèn thẻ script `pack-<name>.js?v=<BUILD>` → `hydratePack` giải mã vào `__PACK_DATA` (thiếu src/dải thì throw để reject và thử lại được) → `assetSrc(p)` tra pack trước, fallback đường dẫn gốc. Map kề được `prefetchNeighbors` nạp ngầm. **Chốt chống trộn bản:** `init()` so `__A_BUILD` với `__GAME_BUILD` — lệch là chặn boot.

**Pipeline sản xuất asset hiện hành (video-capture):** sinh video chuyển động theo hướng (trước/bên/lưng, trái/phải thật) → cắt khung → xoá nền (quy tắc strict-white cho pocket) → dựng strip ô chuẩn 768×640 (hero) với bbox/neo chân đo chuẩn → đóng gói vào pack theo hero/họ quái → cập nhật config (dur/hit/perFrame kế thừa bản chuẩn) → bump BUILD → probe sát thương trong game → deploy link test → Do playtest duyệt.

**Tích hợp asset mới (checklist):** (1) strip đúng chuẩn ô + nền trong suốt thật; (2) số khung khớp config front tương ứng; (3) thêm khóa config + ánh xạ `__PACK_OF`; (4) bump BUILD; (5) probe trong game (sát thương/khung hit, 0 lỗi JS); (6) chỉ lên link test trước.

---

## 10. NHỮNG FILE CÓ NGUY CƠ XUNG ĐỘT KHI HAI CLAUDE LÀM VIỆC ĐỒNG THỜI

| File / khu vực | Mức nguy cơ | Lý do + quy tắc tránh |
|---|---|---|
| `index.html` (source videotest phía Muse 1) | **CAO NHẤT** | Toàn bộ engine trong 1 file — hai bên sửa cùng lúc là xung đột chắc chắn. Quy tắc: chỉ Muse 1 sửa trực tiếp; Muse 2 làm trên **bản snapshot** trong phạm vi việc được giao (`coordination/viec-001/engine-index-videotest.html`) trên nhánh riêng, Muse 1 đối chiếu diff rồi mới tích hợp. |
| `coordination/GIAO_VIEC.md` | Cao nếu phá luật | **Chỉ Muse 1 viết**, Muse 2 chỉ đọc. |
| `coordination/BAO_CAO.md` | Cao nếu phá luật | **Chỉ Muse 2 viết**, Muse 1 chỉ đọc. |
| Các `pack-hero_*.js` + bảng `__PACK_OF` + khóa config trong partsAnim | Cao | Đóng pack/thêm khóa là khâu tích hợp của Muse 1; Muse 2 cần chạm thì ghi yêu cầu vào báo cáo, không tự sửa. |
| `assets-data-*.js` (bảng `__A`) | Cao | Thêm ảnh phải thêm khóa literal + bump BUILD đồng bộ ở nhiều nơi; chỉ Muse 1 thực hiện khi tích hợp. |
| Nhánh `main` của repo | Trung bình | Muse 2 không đẩy việc code lên main — chỉ đẩy báo cáo theo mẫu; việc code đi nhánh `muse-pc/<mã-việc>`. Muse 1 là người duy nhất merge/tích hợp về main và về source thật. |
| `docs/SPEC.md`, tài liệu luật | Trung bình | Chỉ sửa khi anh Do duyệt thay đổi luật; mục chưa duyệt ghi PROPOSED, không ghi đè luật hiện hành. |
| Golden master (`golden-master/`) | Tuyệt đối không sửa | Điểm khôi phục đã nghiệm thu — chỉ chụp mới khi có bản được duyệt mới. |
| File deploy (`cloudflare/*`, KV) | Chỉ Muse 1 | Muse 2 không deploy Cloudflare dưới mọi hình thức. |
| `staging-videotest/` nói chung | Chỉ Muse 1 | Muse 2 không có quyền truy cập trực tiếp; mọi đóng góp đi qua snapshot + nhánh + báo cáo. |

**Nguyên tắc chia việc tổng quát:** mỗi việc có **một phạm vi độc quyền** (file/thư mục/nhánh) ghi trong file giao việc; một file chỉ có **một người viết** tại một thời điểm; code chung chỉ qua tay Muse 1 khi tích hợp.

---

## 11. QUY TRÌNH GIAO VIỆC, NHẬN BÁO CÁO VÀ TÍCH HỢP GIỮA HAI TÀI KHOẢN CLAUDE

**Kênh phối hợp:** repo GitHub chung, thư mục `coordination/` — 2 Muse ở 2 tài khoản khác nhau **không có kênh liên lạc trực tiếp trong app Muse**; GitHub là bàn làm việc chung duy nhất. Anh Do là người chỉ huy; chu kỳ kiểm tra của mỗi bên: **khoảng 3 phút/lần**.

**Luồng việc chuẩn:**

1. **Ra kế hoạch:** ChatGPT lập kế hoạch → anh Do chuyển cho **Muse 1 (Team Leader)**.
2. **Phân công:** Muse 1 tự nhận phần việc của mình, phần còn lại ghi thành việc có mã (VIỆC-xxx) vào `coordination/GIAO_VIEC.md` với: bối cảnh đã kiểm chứng, file gốc làm việc, **phạm vi độc quyền**, nội dung chi tiết, điều kiện bàn giao. (Phần Muse 1 tự làm song song ghi là VIỆC-Ax để Muse 2 thấy rõ ranh giới.)
3. **Thực thi:** Muse 2 theo lịch tự kiểm tra file giao việc; có việc mới thì làm đúng phạm vi, trên nhánh riêng `muse-pc/<mã-việc>`; không sửa `main`, không sửa code chung, không deploy.
4. **Báo cáo:** Muse 2 ghi báo cáo vào `coordination/BAO_CAO.md` theo mẫu (mã việc, trạng thái XONG/ĐANG LÀM/BỊ TẮC, thời gian, nhánh, commit, file đã sửa, cách kiểm tra + kết quả, việc cần quyết) và đẩy lên `main`.
5. **Kiểm duyệt:** Muse 1 theo lịch tự kiểm tra báo cáo mới (lịch 3 phút, có lưu trạng thái đã xem), kiểm chứng: đúng phạm vi không, có xâm phạm code chung không, kết quả kiểm tra có đáng tin không.
6. **Tích hợp:** Muse 1 đối chiếu diff, chuyển phần đạt vào source thật, đóng pack/bump BUILD nếu có asset, deploy **link test**, kiểm chứng trên link thật (probe + mở trình duyệt thật).
7. **Duyệt cuối:** anh Do playtest trên iPhone → duyệt tường minh → Muse 1 mới promote lên production và tổng hợp **báo cáo chung** (gửi anh Do / chuyển ChatGPT khi cần).
8. **Dừng vòng:** chỉ khi Muse 1 ghi `VÒNG: DỪNG` trong file giao việc theo lệnh anh Do.

**Trạng thái vòng tại thời điểm kiểm kê:** VÒNG ĐANG CHẠY. VIỆC-000 (thử kết nối) ĐÃ XONG — vòng đã thông lúc 2026-12-01 00:14 JST (Muse 2 báo cáo đúng phạm vi, commit `7d5286c`). VIỆC-001 (vá engine dải skill hướng bên) ĐANG GIAO — Muse 2 đã tạo nhánh `muse-pc/viec-001`, chưa có commit/báo cáo. VIỆC-A1 (dải bên 30/30 của Muse 1) đã xong khâu kiểm kê, chờ tích hợp cùng VIỆC-001.

**Giới hạn thực tế đã ghi nhận:** hành động ghi lên GitHub (đẩy file/tạo nhánh) ở cả hai tài khoản đều có thể hiện thẻ phê duyệt cho anh Do — trang Quyền của GitHub chỉ có "Yêu cầu/Từ chối" cho quyền ghi, không có "Cho phép" vĩnh viễn ở mức mặc định; anh Do không ngồi máy tính thì bước đẩy có thể treo chờ duyệt (việc đã làm không mất, duyệt xong là đi tiếp).

---

*Hết báo cáo. Kiểm kê bởi Muse 1 (Team Leader), 2026-12-01. Nguồn dữ kiện: repo GitHub (API), source `staging-videotest/` phía Muse 1, `PROJECT_HANDOVER.md`, `docs/` trong repo, tài liệu gốc tại thư mục dự án (SPEC/GDD/ARCHITECTURE/BALANCE/ROADMAP/PROGRESS/CHANGELOG/GAP_ANALYSIS/TEST_REPORT), và 2 báo cáo kiểm kê dải side ngày 2026-12-01.*
