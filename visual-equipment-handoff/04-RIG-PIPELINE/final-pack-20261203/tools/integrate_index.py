#!/usr/bin/env python3
"""Apply the Final Pack edits to staging-videotest/index.html.
Every replacement is asserted to occur exactly once (or the stated count).
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
IDX = os.path.join(ROOT, "staging-videotest", "index.html")
BUILD = "videotest31full"

text = open(IDX, encoding="utf-8").read()
orig_len = len(text)

def rep(old, new, count=1, label=""):
    global text
    n = text.count(old)
    assert n == count, f"{label}: expected {count} occurrence(s), found {n}"
    text = text.replace(old, new)
    print("OK", label)

# E1 build tag
rep("window.__GAME_BUILD = 'videotest30skill';",
    f"window.__GAME_BUILD = '{BUILD}';", 1, "E1 build tag")

# E2 CSS for paper-doll overlays
rep(".char-fig img{ position:relative; z-index:1; max-width:100%; max-height:100%; object-fit:contain; filter:drop-shadow(0 6px 10px rgba(0,0,0,.45)); }",
    ".char-fig img{ position:relative; z-index:1; max-width:100%; max-height:100%; object-fit:contain; filter:drop-shadow(0 6px 10px rgba(0,0,0,.45)); }\n"
    "      .char-fig img.pd-ov{ position:absolute; left:50%; bottom:0; transform:translateX(-50%); z-index:2; pointer-events:none; }",
    1, "E2 pd-ov CSS")

# E3 itemIconHTML rarity layer
old_icon = """function itemIconHTML(it) {
  const meta = CONFIG.itemSlots[it.slot];
  const glyph = icon(ITEM_BADGE[it.slot] || meta.icon);
  if (it.slot === 'armor' || it.slot === 'boots') {
    const tier = it.il >= 60 ? 'lv60' : it.il >= 40 ? 'lv40' : it.il >= 20 ? 'lv20' : 'lv1';
    const src = ASSETS.equip[P.classId + '-' + P.gender + '-' + it.slot + '-' + tier];
    if (src) return '<span class="ia-wrap">' + glyph + '<img class="item-art" src="' + src + '" alt="" onerror="this.style.display=\\'none\\'"></span>';
  }
  return glyph;
}"""
new_icon = """function itemIconHTML(it) {
  const meta = CONFIG.itemSlots[it.slot];
  const glyph = icon(ITEM_BADGE[it.slot] || meta.icon);
  let inner = glyph;
  if (it.slot === 'armor' || it.slot === 'boots') {
    const tier = it.il >= 60 ? 'lv60' : it.il >= 40 ? 'lv40' : it.il >= 20 ? 'lv20' : 'lv1';
    const src = ASSETS.equip[P.classId + '-' + P.gender + '-' + it.slot + '-' + tier];
    if (src) inner += '<img class="item-art" src="' + src + '" alt="" onerror="this.style.display=\\'none\\'">';
  }
  /* FINALPACK-20261203: icon riêng theo ĐỘ HIẾM phủ trên cùng (8 ô x 4
     phẩm); thiếu file/lỗi tải thì onerror ẩn -> lớp dưới (ảnh trang bị /
     glyph loại chung) hiện như cũ. */
  const rr = Math.max(0, Math.min(3, it.rarity | 0));
  inner += '<img class="item-art" src="/fx/icon-item-' + it.slot + '-r' + rr + '.webp?v=""" + BUILD + """'" alt="" onerror="this.style.display=\\'none\\'">';
  return '<span class="ia-wrap">' + inner + '</span>';
}
/* FINALPACK-20261203: PAPER-DOLL panel — lớp tranh trang bị đang mặc
   (áo/giày/mũ/vũ khí theo độ hiếm) phủ đúng khung hình tĩnh ở panel Nhân
   vật + Trang bị. Ảnh phủ cùng tỉ lệ canvas với ảnh hero tĩnh nên khớp
   1:1; renderChar() (điểm hội tụ mỗi lần thay đồ) gọi hàm này. */
const PD_SLOTS = ['armor', 'boots', 'hat', 'weapon'];
function pdRefreshFigures() {
  const hk = P.classId + '-' + P.gender;
  for (const fid of ['charHeroImg', 'equipHeroImg']) {
    const img = el(fid); if (!img || !img.parentNode) continue;
    for (const slot of PD_SLOTS) {
      let ov = img.parentNode.querySelector('img.pd-ov[data-slot="' + slot + '"]');
      if (!ov) {
        ov = document.createElement('img');
        ov.className = 'pd-ov'; ov.dataset.slot = slot; ov.alt = '';
        ov.onerror = function () { this.style.display = 'none'; };
        img.parentNode.appendChild(ov);
      }
      const it = P.equipped && P.equipped[slot];
      if (it) {
        const r = Math.max(0, Math.min(3, it.rarity | 0));
        ov.src = '/fx/pd-' + hk + '__' + slot + '-r' + r + '.webp?v=""" + BUILD + """';
        ov.style.display = '';
      } else ov.style.display = 'none';
    }
  }
}"""
rep(old_icon, new_icon, 1, "E3 itemIconHTML + pdRefreshFigures")

# E4 renderChar hook
rep("""    el('charHeroImg').src = ASSETS.hero[P.classId + '-' + P.gender];
    el('equipHeroImg').src = ASSETS.hero[P.classId + '-' + P.gender];""",
    """    el('charHeroImg').src = ASSETS.hero[P.classId + '-' + P.gender];
    el('equipHeroImg').src = ASSETS.hero[P.classId + '-' + P.gender];
    pdRefreshFigures(); /* FINALPACK-20261203: phủ tranh trang bị đang mặc */""",
    1, "E4 renderChar hook")

# E5 anchor table (before const Sprites)
anchors = json.load(open(os.path.join(BASE, "paperdoll", "hat-anchors.json")))
compact = {h: {s: [v["cx"], v["top"], v["w"]] for s, v in states.items()} for h, states in anchors.items()}
anchor_js = ("/* FINALPACK-20261203: neo mũ trong thế giới — [cx, top, bề rộng đầu]\n"
             "   theo từng hero x trạng thái, đo offline từ chính các dải hoạt ảnh. */\n"
             "const PD_HAT_ANCHOR = " + json.dumps(compact, separators=(",", ":")) + ";\n"
             "const PD_HAT_IMG = {};\n")
rep("const Sprites = {", anchor_js + "const Sprites = {", 1, "E5 anchor table")

# E6 heroAnimDraw _pdSelf mark
rep("""  heroAnimDraw(ctx, h, t, height, k, strip) {""",
    """  heroAnimDraw(ctx, h, t, height, k, strip) {
    if (h === hero && !h._pdSelf) h._pdSelf = 1; /* FINALPACK-20261203: dấu hero của người chơi cho lớp mũ (bản sao nông qua Object.assign vẫn mang theo) */""",
    1, "E6 _pdSelf")

# E7 heroStripDraw hat hook (after the base drawImage)
rep("""    ctx.drawImage(entry.img, sx, 0, CW, CH, -dw / 2, dy, dw, cellH);
    /* v0.10.13: nhuộm của dải tạo LƯỜI ngay tại lần vẽ chớp đầu tiên */""",
    """    ctx.drawImage(entry.img, sx, 0, CW, CH, -dw / 2, dy, dw, cellH);
    /* FINALPACK-20261203: mũ đang mặc vẽ đè lên đầu hero TRONG THẾ GIỚI
       (chỉ hero của người chơi; neo PD_HAT_ANCHOR đo từ chính dải). */
    if (h._pdSelf && typeof P !== 'undefined' && P.equipped && P.equipped.hat && tintPrefix) {
      const hk2 = P.classId + '-' + P.gender;
      if (tintPrefix.indexOf(hk2 + '-') === 0) {
        const st = tintPrefix.slice(hk2.length + 1);
        const A = PD_HAT_ANCHOR[hk2];
        const an = A && (A[st] || A[st.replace(/_(side|back|left|right)$/, '')] || A.run || A.idle);
        if (an) {
          const ck = P.classId + '-r' + Math.max(0, Math.min(3, P.equipped.hat.rarity | 0));
          let him = PD_HAT_IMG[ck];
          if (!him) { him = new Image(); him.src = '/fx/hat-' + ck + '.webp?v=""" + BUILD + """'; PD_HAT_IMG[ck] = him; }
          if (him.naturalWidth) {
            const hw = Math.max(170, Math.min(320, an[2] * 1.05));
            const hh = hw * him.naturalHeight / him.naturalWidth;
            ctx.drawImage(him, -dw / 2 + (an[0] - hw / 2) * k, dy + (an[1] + Math.min(an[2], 320) * 0.30 - hh) * k, hw * k, hh * k);
          }
        }
      }
    }
    /* v0.10.13: nhuộm của dải tạo LƯỜI ngay tại lần vẽ chớp đầu tiên */""",
    1, "E7 hat draw hook")

open(IDX, "w", encoding="utf-8").write(text)
print(f"DONE index {orig_len} -> {len(text)} bytes")
