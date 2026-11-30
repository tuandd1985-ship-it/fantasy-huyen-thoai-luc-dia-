# CHỤP ẢNH KIỂM KÊ UI — FANTASY (link TEST videotest)

- **Ngày chụp:** 2026-12-01 (JST) · **Link:** https://fantasy-game-videotest.tuandd19985.workers.dev
- **Build trên link:** `__GAME_BUILD = videotest17s` · `GAME_VERSION = v0.10.26-videotest44`
- **Công cụ:** Chrome headless local qua CDP (tái dùng hạ tầng probe của workspace game) — KHÔNG dùng browser cloud. Script: `~/workspace/game-danh-quai-fantasy/probe-ui-shots-20261201/shots.mjs` (+ `fix-ks1.mjs`, `fix-ps2.mjs`, `fix-create.mjs`, `relay.mjs`); dữ liệu thô: `result.json` trong thư mục này.
- **Kết quả: 27/27 ảnh yêu cầu đã lưu.** 0 lỗi JS (exception) trong toàn bộ phiên chụp.

## 1. Viewport

- Đặt bằng `Emulation.setDeviceMetricsOverride`: **932 × 430 CSS px, deviceScaleFactor = 1**.
- Kiểm chứng sau khi đặt bằng JS: `visualViewport = 932×430`, `innerWidth/innerHeight = 932×430`, `devicePixelRatio = 1`. → Đúng chuẩn yêu cầu (ngang, đúng CSS px, scale 1).

## 2. Cách thực hiện (chỉ trên link test, hồ sơ trình duyệt mới tinh)

- Seed `localStorage` bằng nhân vật Lv30 (mở đủ 4 skill chính) — kèm gọi `Save.restore()` ngay trong cùng eval để autosave của game không ghi đè seed bằng roster rỗng trước khi reload (đây là lỗi đã gặp và đã xử lý ở lượt chạy đầu).
- Panel Cửa hàng (12) và Cường hoá (13): mở bằng JS eval `PanelManager.open('shop'/'forge')` — đúng đường PanelManager của game, giao diện panel thật 100%. Các panel còn lại mở qua cùng PanelManager sau khi vào game bằng thao tác bấm nút VÀO GAME thật.
- Bản đồ lớn (10): chạy đúng đoạn code của sự kiện click minimap (`bigMapBack.classList.add('show'); UI.renderTpList(); Minimap.draw()`). Ảnh 11 là danh sách dịch chuyển `#tpList` (14 mục) trong bản đồ lớn, cuộn đưa vào khung.
- Popup trang bị (14) + bộ chọn ngọc (15): eval thêm 1 trang bị thật của game (`Items.generate(30)` — "Kiếm Thép Lạnh", Hiếm, 2 lỗ khảm) vào `P.bag` và 1 viên ngọc (`Gems.generate(3)`) vào `P.gems` của nhân vật test, rồi mở bằng `UI.openItem(item,'bag')` và `UI.showGemPicker(item, 0)` — toàn bộ là giao diện/modal thật của game, chỉ dữ liệu là của hồ sơ test.
- Ảnh skill: đứng cạnh slime đóng băng (HP 100000), quay mặt phải, gọi `Skills.cast(i)` bằng eval rồi chụp 3 ứng viên ở +130/+330/+560ms, chọn khung rõ nhất. **Cast được kiểm chứng bằng số đo**: hồi chiêu kích hoạt đúng theo config (KS 7/12/25s; PS 3/8/12/28s; CT 3/6/10/24s) và/hoặc MP bị trừ + `hero.skillAnim` đang chạy.

## 3. Danh sách file đã lưu

| File | Kích thước (byte) | Nội dung / trạng thái |
|---|---|---|
| 01-boot.png | 61.670 | Màn tải: logo FANTASY, thanh tiến trình "Đang tải dữ liệu…" (bắt lúc intro đang hiện, 0%) |
| 02-character-select.png | 194.687 | Chọn nhân vật: thẻ CHUPANH Kiếm Sĩ Lv30, 2 ô trống, panel chỉ số + nút Vào game |
| 03-character-create.png | 230.160 | Tạo nhân vật: sân khấu 3 phái + panel Kiếm Sĩ·Nam (radar, giới tính) — đã đóng bàn phím tên trước khi chụp |
| 04-ingame-village.png | 551.785 | Trong game ở Làng Khởi Đầu, HUD đầy đủ (HP/MP, chip nhiệm vụ, minimap, joystick, cụm skill) |
| 05-ingame-field.png | 604.370 | Map Thảo Nguyên 1 (tn1): hero + goblin + slime trên màn hình, toast đến map |
| 06-panel-inventory.png | 133.575 | Panel Túi đồ (PanelManager 'bag') |
| 07-panel-skills.png | 165.905 | Panel Kỹ năng: 4 skill chính + chi tiết Trảm Kiếm, rail điều hướng trái |
| 08-panel-stats.png | 187.354 | Panel Nhân vật/chỉ số (PanelManager 'char') |
| 09-panel-settings.png | 165.211 | Panel Cài đặt (settingsBack hiện, PanelManager 'settings') |
| 10-panel-map.png | 593.248 | Bản đồ lớn Thảo Nguyên 1 (toàn cảnh map, điểm cổng/Làng) |
| 11-panel-teleport.png | 277.337 | Danh sách dịch chuyển trong bản đồ lớn (Hang Tối/Pha Lê/Băng/Lửa, Đấu Trường… nút "Đi ngay") |
| 12-panel-shop.png | 307.457 | Panel Cửa hàng — mở bằng eval `PanelManager.open('shop')` |
| 13-panel-forge.png | 409.252 | Panel Cường hoá — mở bằng eval `PanelManager.open('forge')` |
| 14-popup-item.png | 336.990 | Modal chi tiết trang bị "Kiếm Thép Lạnh" (chỉ số, lỗ khảm, nâng cấp) |
| 15-popup-gem.png | 334.649 | Cùng modal, bộ chọn ngọc đang mở: "Chọn ngọc để khảm vào lỗ 1: Ngọc Lam cấp 1 (+phòng thủ 2%)" |
| 20-ks-skill1.png | 594.473 | Kiếm Sĩ — Trảm Kiếm: chụp lại có kiểm chứng (cd=3s, MP 274→264, số sát thương hiện trên slime) |
| 20-ks-skill2.png | 594.958 | Kiếm Sĩ — Kiếm Vũ (cd 7s), tư thế dải bên, slime cạnh bên |
| 20-ks-skill3.png | 595.443 | Kiếm Sĩ — Địa Chấn (cd 12s) |
| 20-ks-skill4.png | 591.658 | Kiếm Sĩ — Thiên Kiếm (cd 25s) |
| 21-ps-skill1.png | 597.620 | Pháp Sư — Hỏa Cầu (cd ~3s) |
| 21-ps-skill2.png | 598.762 | Pháp Sư — Băng Phong: tư thế cast, vòng băng mờ dưới chân, nút skill đang CD (MP −25 khi cast) |
| 21-ps-skill3.png | 594.602 | Pháp Sư — Lôi Đình (cd 12s) |
| 21-ps-skill4.png | 593.972 | Pháp Sư — Thiên Thạch: vòng ngắm đỏ trên slime + số sát thương 2043 |
| 22-ct-skill1.png | 595.715 | Cung Thủ — Xuyên Tiễn (cd 3s) |
| 22-ct-skill2.png | 593.497 | Cung Thủ — Liên Tiễn (cd 6s) |
| 22-ct-skill3.png | 596.935 | Cung Thủ — Độc Tiễn (cd 10s) |
| 22-ct-skill4.png | 590.137 | Cung Thủ — Vạn Tiễn: hiệu ứng xoáy xanh + số sát thương 1349, nút skill hiện CD 24 |

## 4. Ảnh không chụp được

**Không có.** 27/27 ảnh yêu cầu đều chụp được và đã kiểm chứng bằng mắt (toàn bộ ảnh panel/popup/màn hình chính; các ảnh skill được đối chiếu số đo cast).

Hai trường hợp phải chụp lại trong quá trình làm (đã xử lý xong, ghi lại để minh bạch):
- **20-ks-skill1 (lượt đầu):** cast trượt — tại thời điểm gọi cast, slime ở ngoài tầm đánh (cd không kích hoạt, MP không giảm). Đã chụp lại với quy trình chặt hơn (quay mặt → dừng → đặt quái ở 95px → cast → chỉ chụp khi cd/MP xác nhận cast đã vào). Nguyên nhân thuộc về kịch bản chụp, không phải lỗi game.
- **03-character-create (lượt đầu):** bàn phím nhập tên trong game tự mở phủ gần hết sân khấu. Đã chụp lại sau khi đóng bàn phím (`NamePad.close()`).

## 5. Lỗi hiển thị quan sát được

### Thấy rõ trong ảnh chụp thật
1. **Thẻ tên phái chồng nhau ở màn tạo nhân vật (03):** chip "Kiếm Sĩ" và "Pháp Sư" đè lên nhau phía trên đầu 2 hero bên trái, chữ đọc thành "Kie Pháp Sư" lẫn lộn, icon 2 phái cũng chồng. Đây là ảnh chụp thật tại đúng 932×430 — cần kiểm chứng thêm trên iPhone thật trước khi kết luận là lỗi layout cố định.
2. **Hiệu ứng một số skill rất ngắn/khó bắt khung:** Băng Phong (21-ps-skill2) chỉ để lại vòng băng mờ dưới chân ở ~260ms; Trảm Kiếm (20-ks-skill1) chủ yếu thấy qua số sát thương. Đây là đặc tính nhịp hiệu ứng hiện tại, ghi nhận để ChatGPT đánh giá — không phải lỗi render (số sát thương và CD đều đúng).

### Nghi ngờ do môi trường headless (KHÔNG kết luận là lỗi game)
3. **Ảnh nền màn tải chưa kịp hiện (01):** góc trên trái hiện icon ảnh gãy + alt text "Ba anh hùng chibi đối đầu quái vật trên thảo nguyên" trong lúc thanh tải ở 0% — khả năng cao do ảnh nền tải chậm qua đường mạng của môi trường chụp; trên máy thật cần kiểm chứng riêng.
4. **2 request stylesheet lỗi `ERR_CERT_AUTHORITY_INVALID`** trong log console của Chrome headless (tổng 9 log error, gồm cả 1 request 404) — đặc trưng của proxy trung gian trong môi trường máy ảo này (chứng thư không khớp với Chrome headless), không xuất hiện trong các phiên test trên thiết bị thật trước đây. Toàn phiên **0 lỗi JavaScript** của game.

## 6. Ghi chú hạ tầng (để lần sau không mất công lại)

- Chrome headless trên máy này **không CONNECT trực tiếp được qua egress proxy** (`ERR_TUNNEL_CONNECTION_FAILED` dù curl/Node raw CONNECT qua proxy vẫn 200). Đã xử lý bằng relay proxy local `127.0.0.1:8899` nối tiếp CONNECT lên egress proxy (`relay.mjs`) + cờ `--proxy-server=http://127.0.0.1:8899` — chạy ổn định cho mọi lượt chụp.
- Không sửa source game, không deploy, không đụng production. Mọi can thiệp chỉ nằm trong hồ sơ trình duyệt test (localStorage + eval trong phiên).
