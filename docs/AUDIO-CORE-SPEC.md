# FANTASY — AUDIO CORE & AUDIO LAB V1 (đặc tả Do dán 2026-12-05 00:20 JST — bản rút gọn có cấu trúc; yêu cầu gốc đầy đủ 20 mục nằm trong tin nhắn của Do cùng thời điểm)

## Mục tiêu
Hệ thống âm thanh hoàn chỉnh chuẩn MMORPG mobile: chiến đấu có lực, kỹ năng uy lực, quái/Boss nguy hiểm, môi trường sống động, nhặt đồ/lên cấp thỏa mãn, chơi lâu không khó chịu. KIỂM KÊ âm thanh + tài nguyên hiện có trước khi triển khai; tận dụng phần đang tốt, không tạo trùng lặp.

## BGM (mục tiêu đầy đủ)
BGM01 Đăng nhập (giao hưởng hùng tráng) · BGM02 Tạo nhân vật (huyền bí) · BGM03 Làng (nhẹ nhàng) · BGM04 Thảo nguyên (tươi sáng) · BGM05 Rừng (bí ẩn) · BGM06 Hang động (trầm) · BGM07 Núi lửa (căng thẳng) · BGM08 Băng giá (lạnh lẽo) · BGM09 Boss (giao hưởng trống dồn) · BGM10 Boss cuồng nộ (cao trào).
Yêu cầu: không lời; thống nhất phong cách fantasy; mỗi bản 2–4 phút; seamless loop không khoảng lặng; crossfade 1,5–3s; mở menu/túi không khởi động lại nhạc; chỉ tích hợp cho khu vực/trạng thái ĐÃ tồn tại trong game.

## Âm thanh chiến đấu cơ bản (theo nghề + dùng chung)
Kiếm Sĩ: vung nhẹ, vung mạnh, trúng, va kim loại, chí mạng, chấn động đất. Pháp Sư: tích năng lượng, tung phép, đạn bay, đạn trúng, nổ năng lượng, chí mạng phép. Cung Thủ: kéo dây, thả dây, tên bay, tên trúng, chí mạng, gió xoáy. Dùng chung: bị đánh, né, chặn đòn (nếu game hỗ trợ), hồi HP, hồi MP, tử vong, hồi sinh.
Âm lặp lại cần 3–5 biến thể hoặc random pitch nhẹ. KHÔNG phát tiếng trúng khi đòn không trúng thật.

## 12 kỹ năng (W01–W04, M01–M04, A01–A04)
Lớp âm thanh theo cơ chế thật: CAST / RELEASE / PROJECTILE / IMPACT / RESIDUAL (không bắt buộc đủ 5 nếu cơ chế không cần). Đồng bộ sự kiện animation/VFX/kết quả thật — KHÔNG phát toàn bộ ngay khi bấm nút. Không đổi thuộc tính/bản chất kỹ năng.

## Quái + Boss
Mỗi họ quái: phát hiện, di chuyển, tấn công, bị thương, tử vong, kỹ năng đặc biệt (nếu có). Tinh anh mạnh/rõ hơn thường. Tái sử dụng cùng họ bằng pitch/gain nhưng không để mọi quái giống nhau; không gầm liên tục gây nhiễu.
Boss: xuất hiện, gầm, bước chân nặng, đánh thường, chuẩn bị kỹ năng nguy hiểm, kỹ năng diện rộng, va chạm đất, chuyển giai đoạn, cuồng nộ, tử vong, chiến thắng. Cảnh báo Boss phải nổi bật giữa hỗn chiến. Vào Boss: chuyển BGM Boss + giảm ambient + ưu tiên cảnh báo; cuồng nộ thật → nhạc cao trào. Không tự thêm cơ chế Boss/gameplay.

## Môi trường + bước chân
Gió nhẹ, chim hót, lá xào xạc, sông chảy, nước nhỏ giọt hang, rèn trong làng, sinh hoạt làng, gió lạnh, dung nham, cổng dịch chuyển. Bước chân theo bề mặt: cỏ/đất/đá/gỗ/tuyết — chỉ khi hệ thống xác định được địa hình; thay đổi theo khu vực + khoảng cách; đứng yên không phát bước chân.

## UI + phần thưởng
Bấm nút, mở/đóng menu, mở túi, trang bị, tháo trang bị, nhặt vàng, nhặt đồ thường/hiếm/sử thi/huyền thoại, mở rương, lên cấp, cộng điểm, mở khóa kỹ năng, nhận nhiệm vụ, hoàn thành nhiệm vụ, nhận thưởng, cường hóa thành công/thất bại, mua bán, báo lỗi. Đồ càng hiếm tiếng càng đặc biệt. Thao tác thường xuyên: tiếng ngắn, không quá lớn.

## Giọng nhân vật
6 nhân vật (3 nghề × nam/nữ), âm ngắn: ra đòn, tung kỹ năng mạnh, bị thương, kiệt sức, tử vong, chiến thắng. Chưa lồng tiếng hội thoại NPC ở V1. Không dùng giọng sao chép từ game khác/người thật chưa có quyền.

## Audio Engine (Web Audio API)
Module: AudioManager, AudioAssetLoader, AudioMixer, MusicController, CombatAudio, SkillAudio, MonsterAudio, BossAudio, AmbientAudio, UIAudio, VoiceAudio, SpatialAudio, AudioSettings.
Kỹ thuật: preload âm chiến đấu thiết yếu; lazy load nhạc/âm theo map; buffer cache; quản lý số nguồn đồng thời; audio priority (1 Cảnh báo Boss → 2 Kỹ năng người chơi → 3 Sát thương/nguy hiểm → 4 Phần thưởng quan trọng → 5 Quái xung quanh → 6 Môi trường); distance attenuation; stereo panning; random pitch/gain nhẹ; crossfade; seamless loop; limiter chống clipping; giải phóng tài nguyên. Không chặn game loop, không tăng input latency; không để hàng chục quái phát đồng thời gây rè.

## Tương thích iPhone/Android/PC
AudioContext chỉ kích hoạt sau tương tác hợp lệ; không phụ thuộc autoplay; xử lý suspended/interrupted; khôi phục khi quay lại game nếu OS cho phép; không phát trùng nhạc sau chuyển app; xử lý cuộc gọi đến, khóa màn hình, mất focus; không tạo nhiều AudioContext; kiểm tra tai nghe Bluetooth; Safari/PWA/Android Chrome/PC.

## Cài đặt âm thanh (panel fantasy navy/viền vàng)
Mặc định: Tổng 80% · Nhạc 35% · Chiến đấu 85% · Kỹ năng 90% · Quái & Boss 75% · Môi trường 30% · Giao diện 55% · Giọng 65%.
Slider 0–100% từng nhóm; tắt toàn bộ; bật/tắt nhạc; nghe thử khi chỉnh; khôi phục mặc định; lưu trên thiết bị; áp dụng ngay, không cần khởi động lại.

## AUDIO LAB (môi trường test riêng như VFX LAB)
Tab: BGM, Combat, Skills, Monsters, Boss, Environment, UI, Voice, Stress Test.
Chức năng: nghe từng file, Play/Pause/Stop, Loop ON/OFF, chỉnh volume/pitch, waveform, so sánh phiên bản, chọn 6 nhân vật, chọn 12 kỹ năng, phát animation+VFX+audio đồng thời, timeline đồng bộ từng lớp, chỉnh thời điểm phát theo ms, mô phỏng nhiều quái chiến đấu, hiển thị số nguồn âm đang hoạt động, theo dõi FPS/tài nguyên, xuất cấu hình JSON tích hợp game. Không dùng dữ liệu giả để báo hiệu năng.

## Quản lý tài nguyên
Cấu trúc assets/audio/{bgm, combat/{warrior,mage,archer}, skills/{W01-W04,M01-M04,A01-A04}, monsters, bosses, ambient, footsteps, ui, voice} + manifest.json. Metadata mỗi asset: ID, đường dẫn, nhóm, thời lượng, dung lượng, gain mặc định, loop, priority, nguồn, giấy phép thương mại. Giữ file nguồn WAV riêng; runtime AAC/MP3/Opus theo tương thích. Không tải toàn bộ thư viện khi mở game.

## Bản quyền & chi phí (CỨNG)
Chỉ dùng tài nguyên tự tạo, AI-generated, hoặc thư viện có giấy phép phù hợp (ưu tiên miễn phí cho thương mại). Kiểm tra + lưu license từng nguồn. Không lấy âm thanh từ game thương mại khác. Không dùng tài nguyên chưa xác minh bản quyền. Không tự đăng ký dịch vụ trả phí. Không phát sinh chi phí khi chưa được duyệt. Thiếu tài nguyên phù hợp → báo BLOCKED + đề xuất thay thế.

## Lộ trình
- **Phase 1 — Audio Core MVP (LÀM TRƯỚC, nghiệm thu rồi mới mở Phase 2):** ~40–60 file thiết yếu: nhạc làng, nhạc thảo nguyên, nhạc Boss, đánh thường 3 nghề, âm chính 12 kỹ năng, quái thường, Boss cơ bản, nhặt vàng, lên cấp, nhận thưởng, giao diện, bước chân. Xây Audio Engine + Audio Settings + Audio Lab V1.
- Phase 2 — Expansion: hoàn thiện lớp kỹ năng, mở rộng họ quái, Boss riêng, môi trường, giọng 6 nhân vật, nhạc từng map.
- Phase 3 — Final Polish: đồng bộ animation/VFX/audio chính xác, cân bằng âm lượng, tối ưu hiệu năng, kiểm thử nhiều thiết bị, kiểm tra bản quyền, Online-Ready.
Mục tiêu dài hạn 200–250 file chất lượng cao — không chạy theo số lượng.

## Online-Ready
Âm thanh theo gameplay event (attack_started, skill_cast, projectile_spawned, damage_applied, monster_dead, boss_phase_changed, item_received, level_up...). Engine chỉ nhận sự kiện → phát âm phù hợp. Không truyền file âm thanh qua WebSocket mỗi lần chiến đấu. Chưa triển khai multiplayer.

## Kiểm thử bắt buộc TC01–TC20
TC01 mở game lần đầu iPhone · TC02 chuyển map crossfade BGM · TC03 mở/đóng menu không phát lại nhạc · TC04 đánh thường 3 nghề · TC05 đủ 12 kỹ năng · TC06 đánh trượt · TC07 chí mạng · TC08 quái chết · TC09 cảnh báo Boss · TC10 nhặt đồ + lên cấp · TC11 cài đặt âm lượng · TC12 đóng/mở game lưu cấu hình · TC13 chuyển app quay lại · TC14 cuộc gọi đến · TC15 10 quái · TC16 25 quái · TC17 50 quái · TC18 không clipping · TC19 FPS trước/sau · TC20 không phát trùng/rò rỉ tài nguyên.

## Bảo toàn
Không đổi: nhân vật, bản đồ, HUD đang hoàn thiện, animation, VFX, công thức sát thương, tốc đánh, cooldown, AI quái, dữ liệu nhân vật, hệ trang bị, gameplay hiện có. Chỉ bổ sung + tối ưu âm thanh.

## Bàn giao
Kiểm kê âm thanh hiện có; kiến trúc Engine; danh sách asset; nguồn + license; tổng dung lượng; link AUDIO LAB; link game TEST; video chiến đấu có âm thanh thật; video 12 kỹ năng; video Boss; báo cáo FPS trước/sau; PASS/FAIL/BLOCKED từng TC; danh sách file đã sửa; chi phí phát sinh (phải = 0 nếu chưa duyệt). Chỉ TEST, không production khi chưa nghiệm thu.

## Ghi chú của Luna
- Hàng đợi trên cùng staging/index: việc 21 (chân CT nam) → việc 22 (HUD Final Polish) → việc 23 = Phase 1 của đặc tả này. Phase 2/3 chờ Do nghiệm thu Phase 1.
- Game hiện đã có Cài đặt âm lượng nhạc/SFX cơ bản (theo SPEC) — kiểm kê sẽ xác định chính xác còn thiếu gì; Audio Settings mới thay thế/mở rộng trên nền đó, giữ key lưu tương thích nếu an toàn.
