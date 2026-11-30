# SKILL & UI AUDIT — FANTASY: HUYỀN THOẠI LỤC ĐỊA

**Mục đích:** báo cáo bổ sung cho ChatGPT đánh giá chuyên sâu hệ thống kỹ năng và thiết kế giao diện hiện tại.
**Source kiểm kê:** `staging-videotest/index.html` phía Muse 1 — 10.510 dòng, BUILD `videotest17s` (nhãn phát hành videotest40), link test https://fantasy-game-videotest.tuandd19985.workers.dev
**Thời điểm:** 2026-12-01. **Người kiểm kê:** Muse 1 (Team Leader). Chỉ kiểm kê — không sửa game.
**Ảnh chụp:** thư mục `docs/ui-review/` (chụp tại khung ngang 932×430 CSS px trên link videotest; xem `CHUP-ANH.md` trong thư mục đó để biết viewport thật và ảnh nào chưa chụp được).

---

# PHẦN I — HỆ THỐNG KỸ NĂNG

# BẢNG KỸ NĂNG + CÔNG THỨC (trích xuất 2026-12-01 từ staging-videotest/index.html, BUILD videotest17s)

## 1. KỸ NĂNG CHÍNH — 3 PHÁI × 4 SKILL

Chỉ số gốc mỗi phái (CONFIG.classes: KS 2799–2812, PS 2815–2827, CT 2830–2842):

| Phái | Tầm thường | Đạn | HP/MP gốc | ATK/DEF gốc | Crit/CritDmg/Né/Chạy/Tốc đánh | Tăng trưởng/cấp (HP/MP/ATK/DEF) |
|---|---|---|---|---|---|---|
| Kiếm Sĩ | 80 | không | 350/100 | 35/25 | 5%/×1,6/3%/172/1,0 | +28/+6/+4,5/+2,2 |
| Pháp Sư | 300 | magic | 200/220 | 48/10 | 7%/×1,7/5%/160/0,8 | +16/+12/+6,0/+0,9 |
| Cung Thủ | 300 | arrow | 260/150 | 40/15 | 12%/×1,8/10%/196/1,3 | +20/+8/+5,2/+1,3 |

Quy tắc chung (Skills.cast 8499–8527): chặn khi chết/choáng/không fighting; mana KHÔNG tăng theo cấp skill; tầm theo loại: single = quái gần nhất trong range+70; projectile/volley ≤ 640px; line ≤ len+40; aoe không chặn tầm; all không chặn lúc tung, áp sát thương trong 620px. Hoàn trả: aoe hụt hoàn toàn (0 mục tiêu) + không AUTO → hoàn mana + xoá CD (8585); all hụt → hoàn cả khi AUTO (8613). Không skill chính nào loại heal.
Hệ số cấp skill (3528–3530, 2795): mult thực tế = mult × (1 + 0,12×(cấp−1)) → cấp 5 = ×1,48. CD thực tế = cd × (1 − 0,04×(cấp−1)) → cấp 5 = ×0,84.

### Kiếm Sĩ
| Skill (id) | Mở | Loại | Mult c1→c5 | MP | CD gốc→c5 | Tầm/mục tiêu | Hiệu ứng | Mô tả |
|---|---|---|---|---|---|---|---|---|---|
| Trảm Kiếm (slash) | Lv1 | single | 1,8→2,664 | 10 | 3s→2,52s | 1 quái gần nhất, tầm đánh+70 | — | "Chém mạnh phía trước: 180% sát thương." |
| Kiếm Vũ (whirl) | Lv8 | aoe | 2,5→3,70 | 20 | 7s→5,88s | Bán kính 140 quanh hero | — | "Xoay kiếm gây 250% sát thương diện rộng quanh người." |
| Địa Chấn (quake) | Lv15 | aoe | 3,5→5,18 | 35 | 12s→10,08s | Bán kính 155 | Choáng 2s (stunDur 2) — không tác dụng boss (8300) | "Đập đất 350% sát thương, làm choáng quái thường 2 giây." |
| Thiên Kiếm (ult) | Lv25 | all | 6,5→9,62 | 60 | 25s→21,0s | Mọi quái trong 620px | fx bolt | "Triệu hồi đại kiếm diện rộng: 650% sát thương." |

### Pháp Sư
| Skill (id) | Mở | Loại | Mult c1→c5 | MP | CD gốc→c5 | Tầm/mục tiêu | Hiệu ứng | Mô tả |
|---|---|---|---|---|---|---|---|---|---|
| Hỏa Cầu (fireball) | Lv1 | projectile | 2,0→2,96 | 15 | 3s→2,52s | Đạn đuổi tốc độ 620; quái gần nhất ≤640 | Nổ lan splash 55: quái khác trong 55px chịu mult×0,6 (6954) | "Bắn cầu lửa 200% sát thương, nổ lan quanh mục tiêu." |
| Băng Phong (frost) | Lv8 | aoe | 2,6→3,848 | 25 | 8s→6,72s | Bán kính 145 | Chậm 40% trong 3s (slowPct 0,4, slowDur 3) | "Băng phong diện rộng 260% sát thương, làm chậm quái 40% trong 3 giây." |
| Lôi Đình (thunder) | Lv15 | all | 3,8→5,624 | 40 | 12s→10,08s | Mọi quái trong 620px | — | "Sét đánh nhiều mục tiêu: 380% sát thương." |
| Thiên Thạch (meteor) | Lv25 | all | 7,5→11,10 | 70 | 28s→23,52s | Mọi quái trong 620px | — | "Thiên thạch diện rộng: 750% sát thương." |

### Cung Thủ
| Skill (id) | Mở | Loại | Mult c1→c5 | MP | CD gốc→c5 | Tầm/mục tiêu | Hiệu ứng | Mô tả |
|---|---|---|---|---|---|---|---|---|---|
| Xuyên Tiễn (pierce) | Lv1 | line | 1,7→2,516 | 10 | 3s→2,52s | Đường thẳng len 360 theo hướng quái gần nhất; trúng khi hình chiếu dọc 0–360, lệch ngang <46px (8640–8646) | Xuyên mọi quái trên đường | "Bắn tên xuyên mục tiêu: 170% sát thương mọi quái trên đường bay." |
| Liên Tiễn (volley) | Lv8 | volley | 3,0 tổng→4,44 | 20 | 6s→5,04s | 3 mũi, mỗi mũi mult/3=1,0; mục tiêu xếp theo khoảng cách lặp vòng; đạn tốc độ 640 | — | "Bắn liên tiếp 3 mũi tên, tổng sát thương tối đa 300%." |
| Độc Tiễn (poisonarrow) | Lv15 | projectile | 2,0→2,96 | 30 | 10s→8,40s | Đạn đuổi tốc độ 620; ≤640 | Độc: 0,35×ATK/giây, 3s (poisonDur 3; 8301: m.poisonDps = st.atk × poisonPct) | "200% sát thương trực tiếp + độc theo thời gian (35% tấn công/giây, 3 giây)." |
| Vạn Tiễn (storm) | Lv25 | all | 6,5→9,62 | 55 | 24s→20,16s | Mọi quái trong 620px | — | "Mưa tên diện rộng, tổng sát thương tối đa 650%." |

### Khung hit theo dải animation
Cơ chế (4710–4718 _mkStrip): hitMs = giữa khung hit = tổng dur các khung trước + dur[khung hit]/2. Skills.cast (8523–8525): skill1 luôn rơi tức thì (hitDelay=0); skill 2–4 hitDelay = hitMs/1000; loại all cộng thêm 0,2s (8623). Đánh thường rơi tại hitMs của dải attack (8363; chưa nạp dải thì 0,07s). Nam/Nữ chung bộ số trừ Kiếm Sĩ skill2.

| Hero | attack | skill1 | skill2 | skill3 | skill4 |
|---|---|---|---|---|---|
| Kiếm Sĩ Nam | 2/5 — 180ms | 4/8 — 345ms (không dùng) | 2/10 — 175ms | 3/7 — 320ms, perFrame | 4/7 — 590ms, perFrame |
| Kiếm Sĩ Nữ | 2/5 — 180ms | 4/8 — 345ms (không dùng) | 2/7 — 185ms | 3/7 — 320ms, perFrame | 4/7 — 590ms, perFrame |
| Pháp Sư Nam/Nữ | 2/5 — 190ms | KHÔNG có hit trong code | 2/7 — 215ms | 3/6 — 430ms | 3/7 — 450ms, perFrame |
| Cung Thủ Nam/Nữ | 2/5 — 180ms | KHÔNG có hit trong code | hits [2,4,6]/8 — 165/385/585ms (8555, hitMsList) | 3/6 — 420ms | 3/6 — 390ms |

## 2. KỸ NĂNG PHỤ + BỊ ĐỘNG (4/phái; comment dòng 2797 ghi "3" nhưng dữ liệu có 4)
Cơ chế: skill phụ chủ động KHÔNG tốn mana (castSupport 8659–8686); CD phụ = cd × (1 − 0,04×(cấp phụ−1)); hiệu lực × supLvMult = 1 + 0,15×(cấp phụ−1) → cấp 5 = ×1,6 (3530). Bị động áp trong heroStats 3569–3580.

### Kiếm Sĩ
| Skill (id) | Loại | TG | CD gốc→c5 | Hiệu lực c1→c5 | Mô tả |
|---|---|---|---|---|---|
| Lá Chắn Thép (shield) | Chủ động | 6s | 22s→18,48s | Giảm sát thương nhận 25%→40% (kẹp trần 0,8 — 8666) | "Giảm 25% sát thương nhận vào trong 6 giây." |
| Cuồng Nộ (rage) | Chủ động | 8s | 26s→21,84s | Tốc đánh +30%→+48% (3590) | "+30% tốc đánh trong 8 giây." |
| Hút Máu (lifesteal) | Bị động | — | — | Hồi HP = 5%→8% sát thương gây ra (8321–8326) | "Hồi HP bằng 5% sát thương gây ra." |
| Thể Chất Thép (bodysteel) | Bị động | — | — | +10%→+16% HP tối đa (3574) | "+10% HP tối đa." |

### Pháp Sư
| Skill (id) | Loại | TG | CD gốc→c5 | Hiệu lực c1→c5 | Mô tả |
|---|---|---|---|---|---|
| Lá Chắn Mana (manashield) | Chủ động | 6s | 24s→20,16s | Hấp thụ 60% sát thương bằng mana — tỉ lệ GHI CỨNG 0,6 (6899), KHÔNG tăng theo cấp; 1 sát thương hấp thụ = 0,5 MP | "Dùng mana hấp thụ 60% sát thương trong 6 giây." |
| Hồi Mana Nhanh (manaregen) | Chủ động | Tức thì | 26s→21,84s | Hồi ngay 25%→40% mana tối đa (8673) | "Hồi ngay 25% mana tối đa." |
| Khuếch Đại Phép (amplify) | Bị động | — | — | +12%→+19,2% sát thương skill chính (3572; áp 8289) | "+12% sát thương phép (skill chính)." |
| Ma Lực Vô Tận (endless) | Bị động | — | — | +15%→+24% mana tối đa (3575) | "+15% mana tối đa." |

### Cung Thủ
| Skill (id) | Loại | TG | CD gốc→c5 | Hiệu lực c1→c5 | Mô tả |
|---|---|---|---|---|---|
| Né Tránh (dodgepassive) | Bị động | — | — | +8%→+12,8% né (3576; trần tổng 45%) | "+8% né tránh (bị động)." |
| Bước Chân Gió (windstep) | Chủ động | 6s | 24s→20,16s | +30%→+48% tốc chạy VÀ tốc đánh (3589–3590) | "+30% tốc chạy và tốc đánh trong 6 giây." |
| Dấu Ấn Yếu Điểm (weakmark) | Chủ động | 8s | 22s→18,48s | +20%→+32% crit (3588; trần 75%) | "+20% tỉ lệ chí mạng trong 8 giây." |
| Mắt Đại Bàng (eagle) | Bị động | — | — | +10%→+16% tầm đánh (3577) | "+10% tầm đánh (bị động)." |

Mã chết: castSupport có nhánh id 'dodge' (8669) + điều kiện trong autoSupport, nhưng không phái nào có skill phụ id 'dodge' → không bao giờ chạy.

## 3. CÔNG THỨC
### 3.1 Hero → quái — dealDamage (8284–8340)
crit = random < crit%/100; dmg = atk × mult × (0,9 + random×0,2) [spread 0.9–1.1, 2780]; skill: dmg ×= skillLvMult × (1 + skillDmgPct) (8289); dmg −= def_quái × 0,45 (8290); dmg = max(1, round(dmg × (crit ? critDmg : 1))) (8291).
Hiệu ứng kèm (8299–8301): chậm (max), choáng (bỏ qua boss), độc (poisonDps = atk × poisonPct, max). Đẩy lùi (8331–8333): boss 1,5px; tank 3px; thường 7px; bay không đẩy. Hút máu: hồi dmg × lifesteal (8321–8326). Boss ≤50% HP: cuồng nộ ATK ×1,3, tốc ×1,3 (8335–8339; bossEnrage.cdMult 0,6 trong config KHÔNG được áp).
### 3.2 Quái → hero — heroTakeDamage (6881–6912)
Né (buff né tạm hoặc dodgePct) → 0 sát thương. dmg = rawAtk × (0,9 + random×0,2) − def_hero × 0,55; Lá Chắn Thép: ×= (1 − shieldVal); max(0); Lá Chắn Mana: hấp thụ 60%, tốn 0,5 MP/1 sát thương; dmg = max(1, round). Nhịp quái đánh: monsterAtkInterval 1,25s (2781). Độc lên hero (6914–6918): poisonDps/poisonT lấy max + chậm nếu đạn có slowPct.
### 3.3 heroStats (3533–3595)
Chỉ số cuối = (Gốc + cộng thẳng) × (1 + tổng %); gốc = base + growth×(cấp−1) + điểm thân thể; % từ 3 nguồn Đồ/Ngọc/Skill phụ. Trần cứng (2783): crit ≤75%, né ≤45%, tốc đánh ≤2,6/s. Né tổng = baseDodge + dodgeSkill (điểm %) + %tốc(spd)×50. HP làm tròn Math.round (3586).
### 3.4 Hồi theo thời gian (7252–7253)
HP += maxHp × 1% × dt; MP += maxMp × 5% × dt. Bình thuốc (6857–6880): hồi 40% HP hoặc 40% MP tối đa; CD chung 1s; tối đa 9 bình/loại, khởi đầu 3 máu/2 mana (3025).
### 3.5 EXP / lên cấp / điểm
expNeed(lv) = floor(55 × lv^1,5) (2778): Lv1→2 = 55; Lv10→11 = 1.739; Lv25→26 = 6.875. gainExp (6714–6731): lên cấp hồi đầy HP+MP, +5 điểm thân thể, +2 điểm skill/cấp (2782), mở skill đúng cấp unlock, lưu ngay. Nâng skill (9240–9280): 1 điểm skill/cấp, trần cấp 5 (2795); skill chính khóa nâng khi chưa đủ cấp nhân vật mở khóa; skill phụ không khóa. Hiệu quả/cấp: chính +12% sát thương, −4% CD; phụ +15% hiệu lực, −4% CD.
### 3.6 Điểm thân thể — attrUpgrades (2786–2793; áp 3557–3558)
atk +2 ATK/điểm; hp +20 HP/điểm; def +1 DEF/điểm; spd +4 tốc chạy +0,03 tốc đánh/điểm; crit +1%/điểm. Không trần riêng từng dòng (chỉ trần chung chỉ số cuối).

## 4. AUTO (Combat.control 8400–8456; autoCast 8642–8657; autoSupport 8688–8703; AUTO tắt khi hero chết 6905)
- Mục tiêu: quái gần nhất (nearestMonster(1e9), 8402). Nhặt đồ ưu tiên hơn đánh khi đồ gần nhất tồn tại và (không quái hoặc quái gần nhất >175px) → tới đồ, dừng 16px (8405–8407). Đánh: tiến tới quái, dừng ở tầm đánh ×0,8 (8408); quái trong tầm+8px → basicAttack() + autoCast mỗi khung (8453).
- Thả diều (đánh xa): quái cận chiến áp sát <85px → chạy ngược hướng tốc độ tối đa (8448–8452); 85px ghi cứng, không tham số config.
- Chống kẹt: 1s di chuyển <7px mà mục tiêu còn xa → bỏ món đồ 5s (nếu nhặt) hoặc xoay vector 90°×0,9 (8435–8446).
- autoCast duyệt skill 1→4, đủ điều kiện thì tung ngay: heal chỉ khi HP<55% (không skill nào thuộc loại này); aoe khi ≥2 quái trong bán kính hoặc ≥1 boss; all khi ≥2 quái trong 620px hoặc quái gần nhất là boss; còn lại tung ngay khi sẵn sàng (qua cổng tầm trong cast).
- autoSupport (mỗi khung, buff chưa bật + hết CD): Lá Chắn Thép/Mana khi HP<72%; Cuồng Nộ khi boss trong 460px; Dấu Ấn Yếu Điểm khi boss trong 460px; Bước Chân Gió luôn bật; Hồi Mana Nhanh khi MP<30%; (nhánh dodge HP<50% — không áp dụng được).
- AUTO KHÔNG tự uống bình (không lời gọi usePotion nào trong AUTO).
- Giới hạn: chỉ nhắm quái gần nhất; không chọn mục tiêu theo HP/nguy hiểm; không né skill boss; không tự về làng/hồi sinh; skill diện rộng không tung khi chỉ 1 quái thường; đường đi thẳng + chống kẹt (nhánh rẽ qua cầu chỉ còn cho bố cục sông thẳng cũ, 8410–8421).

## 5. KHÔNG CÓ TRONG CODE
Không skill chính loại heal; không hệ số riêng từng cấp ngoài skillLvMult chung; không tăng mana/tầm theo cấp skill; bossEnrage.cdMult 0,6 không được áp; skill phụ chủ động không tốn mana; tỉ lệ Lá Chắn Mana không tăng theo cấp; AUTO không tự uống bình; khoảng cách thả diều ghi cứng 85px; điểm thân thể không trần riêng.

---

# PHẦN II — GIAO DIỆN

# CẤU TRÚC HTML/CSS + VẤN ĐỀ UI/UX (kiểm kê 2026-12-01 từ staging-videotest/index.html)

## 1. CẤU TRÚC HTML
- Khung gốc: meta viewport (dòng 5) khóa zoom + viewport-fit=cover; boot watchdog __showBootError (33–58); SVG sprite ~34 symbol icon dùng chung (948–981); #stageRoot > .wrap > section#arenaWrap (982–986) chứa canvas #game + toàn bộ HUD/panel/popup.
- Boot/Loading: #introBack + #introFill + #introPct; chốt an toàn armIntroSafety() tự gỡ overlay sau 4,5s (10020–10030); bootFail() đưa về roster/tạo nhân vật.
- Roster: #rosterBack > .roster-scene; #rosterList (tối đa 3 NV); sân khấu #rosterStage + #rosterHeroImg + canvas #rosterHeroCv 620×700; #rosterInfo; #btnSettings2; #btnRosterClose (chỉ hiện khi vào từ trong game). Padding cộng đủ 4 safe-area inset (806).
- Tạo nhân vật (StageShow): #createBack; canvas #stageCanvas 1280×720 vẽ cảnh thảo nguyên + 3 NV (rAF riêng, 3249+); #sceneTags thẻ phái; panel phải .scene-panel (width min(302px,33vw), max-height calc(100dvh−185px), cuộn trong panel, backdrop blur; ≤640px chuyển xuống dưới max-height 31dvh): #radarTitle/#radarSub/#radarBox biểu đồ sao/#cornerStats/#createSkills/#gMale/#gFemale; .scene-bottom: ô tên giả #charName (mở bàn phím trong game #nameKb: #kbNameText/#kbRows/#kbClose/"✓ Xác nhận"), #nameHint, #createErr (role=alert); nút #createStart disabled tới khi tên hợp lệ; #createCancel nút nhân vật đã lưu (kèm #savedCount).
- HUD trong game: .hud-overlay hồ sơ (#hudPortrait 44×44, #hudName, #hudLv, #barHp/#barMp + text, #buffRow) trên–trái + safe-area; .hud-side (#hudGold, #hudStage, #btnFs, #btnSound) phải trên; .map-chip (#mapName, #killInfo) top calc(120px + inset), pointer-events none; #bossBar (#bossName/#bossFill, icon enrage); #questChip (#questTxt) top:104px CỐ ĐỊNH (112); #hudIcons 5 icon có nhãn chữ (char #charBadge, bag #bagBadge, equip, skill, settings) tại right calc(166px + inset) chừa minimap; canvas #minimap 296×200 hiển thị 148×100, chạm mở bản đồ lớn (10267); #joy 136×136 + #joyThumb 60×60 dưới–trái + safe-area, nhãn "Di chuyển"; .fight-pad dưới–phải; .exp-edge > #barExp sát mép dưới; #fpsMeter (display none, bật ở Cài đặt); #toasts; #arenaScrim + #arenaMsg (#msgTitle/#msgText/#msgBtn/#msgClose) dùng cho hoàn thành màn/tương tác NPC-cổng-rương/hồi sinh (showMsg 'Bạn đã gục ngã…' 6908) — không popup hồi sinh riêng.
- Cụm chiến đấu .fight-pad (188–230, tọa độ px tuyệt đối): #btnAtk 84×84 tâm (238,238); 4 .skill-btn 58×58 vòng cung tại (124,238),(139,181),(181,139),(238,124) + lớp phủ CD .cd/.cd-num + .lv-chip + .key-hint + trạng thái .locked/.no-mp/.ready; 2 .sup-btn 48×48 tại (183,80),(264,72) + .active-buff; #btnPotHp/#btnPotMp 46×46 tại (62,183),(62,238) + số lượng, vùng chạm nới ::after −7px → ~60px; #btnAuto tại (196,28) + #autoState, bật = nền xanh #1E9E74.
- Panel (.panel, PanelManager mở): #panel-char (hero toàn thân #charHeroImg + #charPortrait, #charTitle, #attrPts, #btnRecreate, #cpValue, #statGrid, #allocRows); #panel-skill (#skillPts/#attrPts2, 2 cột: #mainSkillRows + #supSkillRows | #skillDetail 252px sticky); #panel-equip (2 tab: #eqTabGear hero giữa + #equipColL/#equipColR tổng 4 ô | #eqTabPct #pctTable + công thức); #panel-bag (#bagCount/#bagGold, tab lọc Tất cả/Trang bị/Ngọc, #invGrid lưới 8 cột (8×5=40 ô), #bagDetail cột phải, #bagEmpty); #panel-map (#mapList — xem vấn đề); #panel-quest (#questList, mở qua rail/NPC Trưởng Làng 6458); #panel-shop (#shopGold/#shopList, NPC Thương Nhân/Y Sĩ); #panel-forge (#forgeGold/#forgeList, chú thích +8%/cấp thất bại chỉ mất vàng, NPC Thợ Rèn); #panel-road (#roadmapList — không đường mở); Cài đặt = #settingsBack > .settings-card (không phải .panel): 4 nhóm Hình ảnh (#setQuality segmented, #setFx, #setShake, #setDmg, #setFps) / Âm thanh (#setBgmOn+#setBgmVol, #setSfxOn+#setSfxVol, #setMute) / Khác (#setVib, #btnSendReport) / Nhân vật (#btnSwitchChar + #btnQuitGame 2 hàng riêng ~1280), #btnTestSkill (chỉ bản test), #gameVersion; đóng bằng ✕/chạm ngoài/Escape.
- Popup độc lập: modal chi tiết trang bị #modalBack > .modal (role=dialog, z-index 120) mở bằng UI.openItem (9414): #mIcon/#mName/#mSub/#mStats/#mSockets + #mGemPicker/#mUpInfo, 3 nút #mEquipBtn/#mUpBtn/#mSellBtn; bản đồ lớn #bigMapBack > .bigmap-card (canvas #bigMap 1200×908 hiển thị ≤600px, chú giải 6 loại điểm, #tpList "chạm để đi ngay", mở từ minimap 10267); #exitBack (role=alertdialog, #btnPlayAgain); #sheetBack nền mờ panel (chạm đóng); #arenaMsg/#arenaScrim.
- KHÔNG tồn tại: popup xác nhận bán/nâng cấp (grep confirm chỉ trúng phím ✓ của bàn phím tên), popup hồi sinh riêng, màn Kết quả boss riêng (GAP_ANALYSIS mục C).

## 2. CẤU TRÚC CSS
- 3 lớp màu chồng nhau, lớp sau thắng: (1) :root gốc (59–74) theme sáng giấy da (--panel #f7f2df, --ink #2c2417, --gold #a4761b) + biến thể prefers-color-scheme tối; (2) lớp phủ tối HUD/panel (85–343) tự khai báo biến tối (--ink #f5edd2, --gold #eec26a, nền rgba(16,20,14,.93)); (3) DESIGN SYSTEM v0.9.0 CHIBI FANTASY (655–724, cuối stylesheet) áp cho .panel/.modal/.bigmap-card/.settings-card/.roster-card — khớp brief: --panel #14263D (nền gradient #182C47→#14263D 30%), --panel2 rgba(41,76,112,.5) = #294C70 mờ (rail #0E1E33, nút ✕ #294C70), --gold #D5AC60 + --gold2 #E8C87E (viền 1.5px rgba(213,172,96,.85)), --ink #F5E8CA + --ink-soft #C7B489, bổ sung --btn #1E9E74 (xanh ngọc xác nhận), --bad #FF7A6B. HUD cũng mặc áo navy cùng khối (rgba(16,32,54,.78–.85)).
- Font: "Be Vietnam Pro", system-ui, sans-serif (79–80); FPS tabular-nums.
- Panel nổi: lớp cũ (301) width min(700px,86%), max-height 84% → v0.9.0 GHI ĐÈ (670): width min(880px,94%), max-height 92%, fixed căn giữa z 95, hiệu ứng winIn .2s; panel có rail cuộn trong .panel-body. → Chuẩn HUD V3 "≤86%×84%" KHÔNG còn đúng với code.
- Safe-area: env(safe-area-inset-*) cộng vào cụm hồ sơ, hàng icon+minimap, joystick, fight-pad, FPS, roster 4 phía, create panel/bàn phím; sân khấu 100dvw/100dvh viewport-fit=cover; bỏ lớp phủ nhắc xoay máy ở v0.10.16 (324).
- PanelManager (9954–10010): registry names [char,bag,equip,skill,settings,quest,shop,forge,map], tối đa 1 panel; open() gọi render tương ứng, hiện #sheetBack (settings dùng #settingsBack), uiPause=true (dừng chiến đấu + AUTO, cờ P.auto giữ nguyên), reset joystick đầy đủ qua __resetJoystick(); close() chỉ unpause khi roster + create đều không hiện; toggle chuyển thẳng giữa panel. Mở qua: 5 icon HUD, #sheetBack, nút ✕ tự gắn (10054), rail, NPC (6458–6468), Escape (10339). Rail dọc v0.9.0 (10060–10083): NAV_DEFS = Nhân Vật/Trang Bị/Túi Đồ/Kỹ Năng/Nhiệm Vụ/Cài Đặt; rail 88px (66px ≤640px), nút ≥58px, đang chọn nền #1E9E74 + viền vàng; áp cho char/equip/bag/skill/quest + settings.
- Joystick: Pointer Events + setPointerCapture (10273–10297); resetJoystick() phủ mọi đường thả (nhả tay/kéo ngoài/pointercancel/mất capture/mở panel/mất focus/ẩn trang/xoay máy) → núm về tâm.
- Khóa zoom: viewport maximum-scale=1 user-scalable=no (5); body touch-action none (79); canvas touch-action none (110); khối chống zoom (253–256): button touch-action manipulation, riêng nút chiến đấu touch-action none.

## 3. VẤN ĐỀ UI/UX
### 3.1 ĐÃ FIX (có bằng chứng)
1. Spam nút đánh bị double-tap-to-zoom → viewport khóa zoom + khối chống zoom 253–256 (CHANGELOG v0.3.7).
2. Modal trang bị bị panel che (z cũ 60 < 95) → z-index 120.
3. Mở panel giữa lúc kéo joystick làm núm "sống" sau lưng panel → PanelManager.open gọi __resetJoystick() đầy đủ (v0.10.17, 9981–9984).
4. Arena/HUD chạy trước sau roster trong suốt → state cổng body.in-gate (TEST_REPORT).
5. Sân không phủ kín (max-width 1060px) → bỏ max-width, flex 100dvh, resize() chiều cao thật (TEST_REPORT).
6. PanelManager pause/resume + AUTO khôi phục đúng → harness 8/8 PASS (TEST_REPORT vòng HUD V2).
7. Lớp phủ nhắc xoay máy → bỏ hẳn v0.10.16 (324).
8. Dock icon chồng cụm đánh → HUD V2 chuyển 5 icon lên trên–phải → HUD V3 thêm nhãn chữ + minimap góc (GAP A, MEMORY).
### 3.2 ĐANG MỞ
1. Joystick không về tâm khi thả (Do báo 2026-11-29): code đã có resetJoystick phủ mọi đường thả (v0.10.17) nhưng CHƯA có verdict iPhone của Do → chưa đóng lỗi chính thức.
2. Tách nút Thoát game/Đổi nhân vật: staging đã có 2 hàng riêng + #exitBack, đang ở dòng videotest, chưa playtest duyệt/chưa production.
3. Cảm giác chuyển động hero ("trượt băng", cắt cứng — audit 2026-11-29): xử lý một phần ở v0.10.26 (stride 46, HURT không nuốt ATTACK, idle thở); chưa verdict iPhone.
4. Toàn màn hình iPhone: iOS không cho khóa xoay/fullscreen bằng code (giới hạn nền tảng; GAP B, MEMORY).
5. Màn Kết quả boss + Hồi sinh chuẩn chưa có (GAP C; hồi sinh dùng #arenaMsg chung).
6. Phát sáng trang bị +7/+10/+15 + trang bị đổi ngoại hình trong sân chưa kiểm chứng (GAP B).
### 3.3 SUY RA TỪ CODE — CHƯA KIỂM CHỨNG
1. Hai panel "chết": #panel-road và #panel-map không tới được từ giao diện — PanelManager.names (9963) không có 'road'; NAV_DEFS (10067) không có map/road; open('map') gọi UI.renderTpList() điền vào #tpList của BẢN ĐỒ LỚN chứ không phải #mapList của panel-map (9973, 9507) → panel-map mở được cũng không có dữ liệu đúng.
2. Chuẩn kích thước panel bị trôi: tài liệu ≤86%×84% vs code hiệu lực 94%×92% (301 vs 670) — cần chủ dự án xác nhận chuẩn hiệu lực.
3. HUD_V2.md/SPEC 6d-bis chưa cập nhật theo HUD V3: tài liệu ghi icon 36–40px không chữ; code có nhãn chữ + .hud-ico 48px ở màn ≤760px (1010–1014, 115–123) — nguy cơ đối chiếu nhầm chuẩn.
4. Nút đóng panel .sheet-x 34×34px (~686) và .icon-btn 36×36px (105) < chuẩn vùng chạm 44×44 của HUD_V2.md — dễ bấm trượt trên iPhone.
5. #questChip top:104px cố định, không cộng safe-area-inset-top (112) trong khi cụm hồ sơ/icon đều cộng — máy có dynamic island ngang có thể lệch/che.
6. .fight-pad định vị cứng theo px (188–230), không media query riêng — màn ngang hẹp/bất thường có nguy cơ tràn/sát mép.
7. Không bước xác nhận khi Bán/Nâng cấp đồ từ modal — bấm là thực thi, nguy cơ bấm nhầm bán đồ hiếm.
8. Nhãn phiên bản tĩnh trong HTML Cài đặt ghi v0.10.25 trong khi staging mới hơn; init() ghi đè bằng GAME_VERSION (10044) nên chỉ sai nếu JS lỗi trước init.
9. Hai cơ chế bản đồ chồng nhau: panel-map (di sản) và bản đồ lớn #bigMapBack (đường dùng thật) cùng chứa dịch chuyển — dễ nhầm khi bảo trì.

## 4. CHECKLIST CHỤP ẢNH KIỂM CHỨNG (932×430)
Khởi động: introBack đang tải; overlay lỗi boot (nếu tái hiện); roster có NV; roster trống; roster mở từ trong game (có ✕). Tạo NV: toàn cảnh 3 phái; PS/CT đang chọn; đổi giới tính; bàn phím tên mở; lỗi tên; nút Vào game khóa/mở. HUD: đầy đủ vừa vào map; gặp boss (+enrage); skill đang CD/khóa/thiếu mana; AUTO bật/tắt; FPS bật; toast; hộp thoại 4 NPC; cổng; rương; hoàn thành màn; chết→hồi sinh. Panel: char (có điểm chưa cộng); skill (chính/phụ/khóa); equip tab đồ + tab %; bag 3 tab + trống + chi tiết; quest; shop; forge; settings đủ 4 nhóm (rõ 2 nút Đổi NV/Thoát); màn Đã thoát game. Popup: modal từ bag; modal từ equip; gem picker + lỗ đã khảm; mUpInfo; bản đồ lớn + tpList. Đối chiếu chuẩn: panel đo tỉ lệ phủ ở 932×430; dynamic island vs questChip; joystick sau thả tay + sau mở/đóng panel; bằng chứng panel-map/road không có đường mở.

---

# PHẦN III — QUAN SÁT TỪ ẢNH CHỤP THẬT (932×430)

Ảnh chụp bằng Chrome headless local qua CDP trên link videotest (BUILD `videotest17s`, GAME_VERSION `v0.10.26-videotest44`), viewport đúng **932×430 CSS px, scale 1** (kiểm chứng bằng `visualViewport`/`innerWidth` sau khi đặt). Toàn phiên **0 lỗi JavaScript**. Chi tiết kỹ thuật và từng ảnh: `docs/ui-review/CHUP-ANH.md`. Mọi lần thi triển skill trong ảnh đều được kiểm chứng bằng số đo (hồi chiêu kích hoạt đúng cấu hình, mana bị trừ, animation skill chạy) — không chỉ nhìn ảnh.

**Thấy rõ trong ảnh thật (đáng để ChatGPT xem xét):**
1. **Thẻ tên phái Kiếm Sĩ / Pháp Sư chồng chữ lên nhau** ở màn tạo nhân vật tại 932×430 (`03-character-create.png`).
2. Hiệu ứng **Băng Phong (Pháp Sư skill 2) và Trảm Kiếm (Kiếm Sĩ skill 1) rất ngắn và mờ**, khó bắt đúng khung hình — đặc tính nhịp hiệu ứng hiện tại; sát thương và hồi chiêu vẫn đúng cấu hình (`21-ps-skill2.png`, `20-ks-skill1.png`).

**Nghi do môi trường chụp, KHÔNG kết luận là lỗi game:** ảnh nền màn tải hiện chữ thay thế (alt text) tại khoảnh khắc chụp do tải chậm qua proxy của máy ảo (`01-boot.png`); 2 stylesheet báo lỗi chứng thư của proxy máy ảo. Các quan sát khác trong một phiên chụp bằng trình duyệt đám mây trước đó (icon HUD báo lỗi giải mã, lệch hiển thị cấp sau nút Test skill, nhân vật đi lên mái nhà) **chưa tái hiện được** trong bộ ảnh chuẩn này và không đưa vào kết luận — cần anh Do xác nhận trên iPhone nếu gặp.

**Mục lục ảnh (`docs/ui-review/`):**
- Màn hình: `01-boot.png`, `02-character-select.png`, `03-character-create.png`, `04-ingame-village.png`, `05-ingame-field.png`
- Panel: `06-panel-inventory.png`, `07-panel-skills.png`, `08-panel-stats.png`, `09-panel-settings.png`, `10-panel-map.png`, `11-panel-teleport.png` (danh sách dịch chuyển 14 mục), `12-panel-shop.png`, `13-panel-forge.png`
- Popup: `14-popup-item.png` (modal chi tiết trang bị), `15-popup-gem.png` (bộ chọn ngọc đang mở)
- Skill Kiếm Sĩ: `20-ks-skill1..4.png` — Pháp Sư: `21-ps-skill1..4.png` — Cung Thủ: `22-ct-skill1..4.png`
- Ghi chú chụp: `CHUP-ANH.md`

*Hết báo cáo. Các mục cần sửa thuộc BACKLOG (`docs/BACKLOG.md`) chờ quyết định riêng; quy chuẩn kích thước panel chờ ChatGPT thiết kế sau khi xem bộ ảnh này (quyết định 8, CHỈ THỊ 002-B).*
