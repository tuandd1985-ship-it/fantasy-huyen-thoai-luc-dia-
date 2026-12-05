/* TRÍCH từ staging-videotest/index.html (build videotest69defringe) — ASSETS.partsAnim của Kiếm Sĩ Nam. */
  partsAnim: {
    'swordsman-male': {
      idle: { src: __A.k34, dur: [600, 600] },
      /* v0.10.26 — run + run_side đã thay bằng bản RUN CYCLE V3 (Claude
         lắp từ rig sẵn có, Luna audit đạt: ô 768×640, 8 khung, chân
         y=620, chân quét ~23px/bước thế giới, nhấc chân ~3,8px, nhún
         thân ~4,9%) — chỉ đổi HÌNH, cơ chế chọn khung theo walkPh giữ
         nguyên. */
      run: { src: __A.k35, dur: [35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35] },
      /* v0.10.3 — BẢN V2 (Claude lắp từ bộ nghiêng + tay kiếm mới của
         Codex, Luna QC: ghép chồng bộ nghiêng lệch 0px, mép sạch, chân
         y=620): attack + 4 skill chính dùng dải _v2 với thời lượng /
         khung hit theo animations_v2; Kiếm Vũ v2 XOAY NGƯỜI THẬT 8
         khung (chính diện → nghiêng phải → nghiêng trái → chính diện,
         kiếm ngang suốt vòng); Trảm Kiếm / Thiên Kiếm có khung lấy đà
         kiếm giơ cao. hurt GIỮ bản v1 (v2 không có hurt). idle_side /
         run_side = đứng / chạy NHÌN NGHIÊNG — lớp vẽ chỉ chọn khi
         thành phần ngang của hướng chạy chiếm ưu thế (xem heroAnimDraw). */
      idle_side: { src: __A.k36, dur: [600, 600] },
      /* v0.10.26 — run_side cũng là bản RUN CYCLE V3 (xem ghi chú ở run
         phía trên): strip MỚI có 8 khung như run chính diện nên dur đổi
         sang 8×70ms; src giữ nguyên. */
      run_side: { src: __A.k37, dur: [70, 70, 70, 70, 70, 70, 70, 70] },
      /* VIDEOTEST-16F: bo trai/phai THAT tu video (chi ban thu nay) */
      run_left: { src: __A.k970, dur: [35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35] },
      run_right: { src: __A.k47, dur: [35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35] },
      /* v0.10.10 — BỘ NHÌN TỪ SAU (Codex vẽ, Claude ráp, Luna QC lệch
         0px): idle_back / run_back = đứng / chạy NHÌN TỪ SAU — lớp vẽ
         chỉ chọn khi thành phần dọc chiếm ưu thế và đang đi LÊN
         (vy < 0), cùng trễ hysteresis ×1,3 như dải nghiêng (xem
         heroAnimDraw). Kiếm Vũ v2 thay bằng bản 10 KHUNG có khung
         LƯNG THẬT ở vị trí 4 và 8; hit vẫn khung 2, hồi chiêu / sát
         thương không đổi. */
      idle_back: { src: __A.k38, dur: [600, 600] },
      run_back: { src: __A.k39, dur: [25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25] },
      attack: { src: __A.k40, dur: [70, 80, 60, 100, 90], hit: 2 },
      hurt: { src: __A.k41, dur: [80, 110, 110] },
      skill1: { src: __A.k42, dur: [60, 90, 90, 50, 110, 120, 90, 90], hit: 4 },
      skill2: { src: __A.k43, dur: [60, 80, 70, 70, 70, 70, 70, 70, 70, 100], hit: 2 },
      skill3: { src: __A.k44, dur: [80, 120, 90, 60, 160, 110, 100], hit: 3, perFrame: true },
      skill4: { src: __A.k45, dur: [90, 100, 160, 200, 80, 140, 110], hit: 4, perFrame: true },
      /* VIỆC-A1 — dải hướng bên (videotest16, kiểm tra 002: 30/30 ĐẠT, gốc quay phải, trái lật faceS=-1; dur/hit/perFrame kế thừa front) */
      attack_side: { src: __A.k940, dur: [70, 80, 60, 100, 90], hit: 2 },
      skill1_side: { src: __A.k941, dur: [60, 90, 90, 50, 110, 120, 90, 90], hit: 4 },
      skill2_side: { src: __A.k942, dur: [60, 80, 70, 70, 70, 70, 70, 70, 70, 100], hit: 2 },
      skill3_side: { src: __A.k943, dur: [80, 120, 90, 60, 160, 110, 100], hit: 3, perFrame: true },
      skill4_side: { src: __A.k944, dur: [90, 100, 160, 200, 80, 140, 110], hit: 4, perFrame: true },
    },
