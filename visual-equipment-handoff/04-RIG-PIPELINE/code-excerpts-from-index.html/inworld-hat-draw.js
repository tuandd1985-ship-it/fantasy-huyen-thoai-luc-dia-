/* TRÍCH từ index.html — khối vẽ MŨ in-world trong heroAnimDraw (lớp trang bị in-world duy nhất hiện có). */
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
          if (!him) { him = new Image(); him.src = '/fx/hat-' + ck + '.webp?v=videotest31full'; PD_HAT_IMG[ck] = him; }
          if (him.naturalWidth) {
            const hw = Math.max(170, Math.min(320, an[2] * 1.05));
            const hh = hw * him.naturalHeight / him.naturalWidth;
            ctx.drawImage(him, -dw / 2 + (an[0] - hw / 2) * k, dy + (an[1] + Math.min(an[2], 320) * 0.30 - hh) * k, hw * k, hh * k);
          }
        }
      }
    }
