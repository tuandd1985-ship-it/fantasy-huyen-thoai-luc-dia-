/* TRÍCH từ index.html — PAPER-DOLL worn2 (lớp mặc cho figure PANEL). */
/* videotest44uiv2: PAPER-DOLL worn2 — lớp đồ "mặc thật" cắt diff
   trên đúng figure idle in-game (fig-<hero>.webp), phủ cho CẢ 2 view
   (Nhân Vật: charHeroImg, Trang Bị: eqHeroImg). renderChar() /
   renderEquip() là điểm hội tụ mỗi lần thay đồ. */
const PD_SLOTS = ['armor', 'boots', 'hat', 'weapon'];
function pdPaintFigure(img) {
  if (!img || !img.parentNode) return;
  const hk = P.classId + '-' + P.gender;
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
      ov.src = '/fx/figov-' + hk + '__' + slot + '-r' + r + '.webp?v=videotest44uiv2';
      ov.style.display = '';
    } else ov.style.display = 'none';
  }
}
