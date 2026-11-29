# Vai trò khác nhau — để Luna cân bằng

Theo yêu cầu của anh Do: bốn loại dùng vũ khí và có thế mạnh khác nhau. Bảng dưới mô tả vai trò, không phải thay đổi dữ liệu game.

| Quái | Vũ khí/hình ảnh | Thế mạnh đề xuất cho Luna | Điểm yếu cần giữ |
|---|---|---|---|
| goblin | Kiếm ngắn sắt thô, khăn cam, da nâu | Cận chiến cơ bản, đòn chém rõ nhịp | Phải áp sát |
| wolf | Nanh/vuốt, bốn chân, lông xanh xám trắng | Nhanh, truy đuổi, phối hợp bầy | HP/giáp thấp hơn nhóm đỡ đòn |
| goblinArcher | Cung, tên, bao tên, áo xanh nhẹ | Đánh xa, giữ khoảng cách | Mong manh khi bị áp sát |
| goblinShaman | Trượng nhánh cây, mặt nạ sọ, tóc tím, sừng, cổ lá cam | Hỗ trợ/hồi máu; nguy hiểm khi đứng trong nhóm | Chậm, sát thương trực tiếp thấp |

## Chỉ số gốc đã có trong code (chỉ đọc, không chỉnh)

Main đối chiếu tại d780433, CONFIG.monsters trong index.html:

| ID | HP | ATK | DEF | Speed | Range | Behavior |
|---|---:|---:|---:|---:|---:|---|
| goblin | 44 | 8 | 1 | 62 | 40 | melee |
| wolf | 34 | 8 | 0 | 98 | 38 | pack |
| goblinArcher | 36 | 9 | 0 | 58 | 235 | ranged |
| goblinShaman | 38 | 6 | 0 | 50 | 160 | healer (healPct 0.12) |

Đây là chỉ số gốc trước hệ số map/tinh anh. Như vậy dữ liệu hiện tại đã có khác biệt; Luna quyết việc cân bằng thêm bằng test. Claude chỉ đồng bộ động tác/hit_frame cho Luna, không thay máu/damage/tốc độ/AI trong phần ráp hình.

