NHIỆM VỤ CLAUDE — RÁP HOẠT HÌNH 4 QUÁI THẢO NGUYÊN TỪ RIG CODEX

Repo: https://github.com/tuandd1985-ship-it/fantasy-huyen-thoai-luc-dia-
Nhánh main. Nguồn mới duy nhất: art-tests/parts/monsters-grassland-v1/
Đọc README.md, ROLE_AND_BALANCE.md và parts.json của từng quái. Chỉ bắt đầu ráp sau khi Luna duyệt composite/nhận diện. Không làm lại các bộ hero/boss/map đã xong.

PHẠM VI:
- Bạn chỉ ráp hoạt hình từ PNG đã giao. Không sửa index.html, asset đang nạp, AI, chỉ số, drop table hoặc deploy. Luna phụ trách code/tích hợp/QC.
- Giữ tạo hình/màu, không vẽ lại quái hoặc vũ khí. Phần thiếu hình báo Luna/anh Do.
- Goblin đã được anh Do duyệt đổi vũ khí từ gậy sang KIẾM NGẮN.

NGUỒN:
1. goblin/: 10 mảnh, weapon.png là kiếm ngắn, scarf.png riêng.
2. wolf/: 7 mảnh; front_l/front_r/rear_l/rear_r là bốn chân, head/body/tail riêng.
3. goblinArcher/: 13 mảnh; bow.png, arrow.png, quiver.png, hood.png, cape.png riêng.
4. goblinShaman/: 12 mảnh; staff.png, hat.png (bộ sừng), collar.png (cổ lá cam), cape.png riêng.

CÁCH LẮP:
- Canvas của mỗi mảnh 768×640. Dáng nghỉ đặt các ảnh tại (0,0), source-over z tăng dần.
- Pivot trong parts.json là tọa độ canvas. Truyền biến đổi cha xuống con; vũ khí/phụ kiện đi theo đúng parent. Đọc quy ước trái/phải trong rig, không tự đoán qua ảnh.
- Hai chân các quái hình người và cả bốn chân Sói ở y=620 khi đứng/tiếp đất.
- Chân là nguyên chi, không có khớp gối riêng; đầu Sói không có hàm riêng. Cung có dây tĩnh trong cùng PNG. Ráp trong giới hạn này; cần thêm mảnh thì báo, không tự đổi tranh.
- Collar Shaman giữ cổ lá cam rõ ở trước thân, head phủ trên collar; tôn trọng z khi tay/trượng đi ngang người.

ĐỘNG TÁC:
- Mỗi quái: idle (2–4 khung), move (6–8 khung), attack (6–8 khung có lấy đà/chạm đòn/thu lực), hurt (3–4 khung).
- Goblin: bước hai chân, tay/scarf đi theo nhịp; chém kiếm ngắn bằng tay phải, weapon đi theo cổ tay/forearm.
- Sói: chân bước xen kẽ hai cặp chéo, có pha chân trụ và chuyển trọng lượng; đầu/đuôi theo thân. Attack thu người rồi vồ, cúi đầu; giữ nguyên ảnh đầu, không tự vẽ há miệng.
- Cung thủ: tư thế nhẹ, bước giữ cung; attack nâng cung/ngắm/chuyển tay theo động tác bắn, arrow có thể ẩn ở khung nhả tên. Lưu ý dây cung tĩnh; nếu cần dáng kéo dây mới, báo Luna thay vì giả định đã có rig dây.
- Shaman: bước chậm, trượng và tay trái tụ phép; attack đưa trượng ra; thêm skill_heal 6–8 khung nếu Luna chốt, kèm event_frame. Hiệu ứng phép/đạn/heal do Luna tích hợp sau.
- Các nhóm có vũ khí/vai trò khác nhau; phần chỉ số do Luna quyết, tham khảo ROLE_AND_BALANCE.md.

ĐẦU RA:
- Đặt trong từng <quái>/anim/; giữ nguyên rig gốc.
- Dải PNG từng action, preview GIF, contact.jpg, animations.json, dữ liệu khung khóa và REPORT.md.
- Dùng cùng schema metadata các bộ monsters-biomes-v1 / monsters-map-wave2 đã có: số khung, durations_ms từng khung, loop, hit_frame/event_frame; ghi rõ quy ước đánh số khung.
- Chỉ chốt số hit/event để Luna gắn projectile/damage/heal; không tự thêm logic game.

KIỂM TRA TRƯỚC PUSH:
- Ghép tư thế gốc so với assembled.png: 0 pixel sai lệch và RGBA trùng tuyệt đối.
- Không hở khớp, mất mảnh, cắt mép ô hoặc lộn thứ tự che khuất ở toàn bộ khung.
- Chân trụ bám đất, không trượt; chân nhấc có chủ đích được rời mốc. Không tịnh tiến cả sprite để giả bước.
- Loop khép nhịp, không giật ở điểm nối; attack đọc rõ lấy đà/chạm/thu lực.
- Hit/event trùng động tác, mép mỗi ô alpha=0.
- Push riêng phần anim/ lên main, gửi link commit và báo rõ đã kiểm tra gì / giới hạn gì để Luna QC rồi tích hợp.

