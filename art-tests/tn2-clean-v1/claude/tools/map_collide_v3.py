"""Codex map batch (Đầm Lầy Độc, Lâu Đài Bóng Đêm 2800², Thảo Nguyên 2 clean 2804x2244 x2): Upscayl 4x master ->
game size + ART_DIRECTION grade -> collision grid (same RLE as FOREST_GRID) + zones + debug. TN2 also compared with
the old FOREST_GRID.
Usage: python map_collide_v3.py <maps_v3_dir> <old_collision_reference.json>
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).parent))
import map_collide as mc
import maps_upscale_grade as mg
Image.MAX_IMAGE_PIXELS = None

MAPS = {
    "swamp": {"id": "dam_lay_doc", "name": "Đầm Lầy Độc", "world": (2800, 2800), "grid": (100, 100), "grade": 0.85},
    "castle": {"id": "lau_dai_bong_dem", "name": "Lâu Đài Bóng Đêm", "world": (2800, 2800), "grid": (100, 100), "grade": 0.9},
    "tn2f": {"id": "thao_nguyen_2_faithful", "name": "Thảo Nguyên 2 (bám bố cục)", "world": (2804, 2244), "grid": (100, 80), "grade": 0.66},
    "tn2c": {"id": "thao_nguyen_2_clean80", "name": "Thảo Nguyên 2 (thoáng 80%)", "world": (2804, 2244), "grid": (100, 80), "grade": 0.66},
}


def tex_of(L, blur=2.5, win=5):
    Lb = ndi.gaussian_filter(L, blur)
    return np.sqrt(np.clip(ndi.gaussian_filter(Lb * Lb, win) - ndi.gaussian_filter(Lb, win) ** 2, 0, None))


def obstacles(key, im):
    L, C, h = mc.lab(im); tex = tex_of(L)
    if key == "swamp":
        toxic = (C > 0.14) & (h > 110) & (h < 160) & (L > 0.55)          # glowing green pools
        dark = ndi.gaussian_filter(L, 3) < 0.42                            # trees, roots, rock clumps
        return toxic | dark | (tex > 0.045)
    if key == "castle":
        floor_L = np.median(L[im.shape[0] // 3:2 * im.shape[0] // 3, im.shape[1] // 3:2 * im.shape[1] // 3])
        struct = (tex > 0.040) | (np.abs(ndi.gaussian_filter(L, 4) - floor_L) > 0.14)    # walls, towers, arches, dark sky
        return struct
    return mc._obstacles("m1", im)                                           # Thảo Nguyên: forest rule set


TARGETS = {"safe": (0.5, 0.86, 8), "boss": (0.5, 0.18, 10), "elite": (0.18, 0.5, 8), "portal": (0.82, 0.5, 3)}


def spread_zones(open_g):
    """Fixed layout (start bottom, boss top, elite left, portal right) snapped to the nearest roomy open cell."""
    H, W = open_g.shape; dist = ndi.distance_transform_edt(open_g); yy, xx = np.mgrid[:H, :W]; out = {}
    for k, (tx, ty, r) in TARGETS.items():
        ok = dist >= min(3, dist.max())
        d2 = np.where(ok, (xx - tx * W) ** 2 + (yy - ty * H) ** 2, np.inf)
        y, x = np.unravel_index(np.argmin(d2), d2.shape)
        out[k] = {"x": round((x + 0.5) / W, 3), "y": round((y + 0.5) / H, 3), "r": round(min(r, dist[y, x]) / W, 3)}
    return out


def main():
    d, ref = Path(sys.argv[1]), Path(sys.argv[2]); (d / "game").mkdir(exist_ok=True); (d / "debug").mkdir(exist_ok=True); out = {}
    old = json.loads(ref.read_text(encoding="utf-8"))
    old_rle = old.get("grid_rle") or old.get("FOREST_GRID_RLE") or old.get("rle") or next((v for v in old.values() if isinstance(v, list) and v and isinstance(v[0], str)), None)
    for key, cfg in MAPS.items():
        src = np.asarray(Image.open(d / "src" / f"{key}.png").convert("RGB")); H, W = src.shape[:2]
        GW, GH = cfg["grid"]; cy, cx = H / GH, W / GW
        ob = ndi.binary_opening(obstacles(key, src), iterations=1)
        frac = np.array([[ob[int(r * cy):int((r + 1) * cy), int(c * cx):int((c + 1) * cx)].mean() for c in range(GW)] for r in range(GH)])
        open_g = ndi.binary_opening(frac < 0.35, iterations=1)
        lab_, n = ndi.label(open_g)
        if n:
            sz = ndi.sum(open_g, lab_, range(1, n + 1)); open_g = np.isin(lab_, 1 + np.nonzero(sz >= 30)[0])
        open_g[0, :] = open_g[-1, :] = open_g[:, 0] = open_g[:, -1] = False
        open_g, links = mc.connect_regions(open_g, frac, min_cells=30)
        # drop specks: blocked islands < 3 cells (tufts, path pebbles); castle: dark floor stains not touching the walls
        bl, bn = ndi.label(~open_g)
        if bn:
            bsz = ndi.sum(~open_g, bl, range(1, bn + 1))
            border = set(np.unique(np.concatenate([bl[0], bl[-1], bl[:, 0], bl[:, -1]]))) - {0}
            for j in range(1, bn + 1):
                if bsz[j - 1] < 3 or (key == "castle" and j not in border and bsz[j - 1] < 200): open_g[bl == j] = True
        blocked = ~open_g; comp, ncomp = ndi.label(open_g); z = spread_zones(open_g)
        info = {}
        if key.startswith("tn2") and old_rle:
            og = np.zeros((80, 100), bool)
            for r, line in enumerate(old_rle[:80]):
                for part in [p for p in line.split(",") if p.strip()]:
                    a, _, b = part.partition("-"); a = int(a); b = int(b) if b else a; og[r, a:b + 1] = True
            info = {"old_grid_blocked_pct": round(100 * og.mean(), 1), "same_cells_pct": round(100 * float((og == blocked).mean()), 1),
                    "old_blocked_now_open": int((og & ~blocked).sum()), "old_open_now_blocked": int((~og & blocked).sum())}
        # game image
        Wg, Hg = cfg["world"]
        big = Image.open(d / "up4" / f"{key}.png").convert("RGB").resize((Wg, Hg), Image.LANCZOS)
        mg.GROUND_CHROMA = cfg["grade"]; g = Image.fromarray(mg.grade(np.asarray(big)))
        g.save(d / "game" / f"{cfg['id']}_{Wg}x{Hg}.webp", quality=90, method=6)
        # debug
        sw, sh = 1400, round(1400 * Hg / Wg)
        ov = g.resize((sw, sh)).convert("RGBA"); lay = Image.new("RGBA", ov.size); dr = ImageDraw.Draw(lay); px, py = sw / GW, sh / GH
        for r in range(GH):
            for c in range(GW):
                if blocked[r, c]: dr.rectangle([c * px, r * py, (c + 1) * px - 1, (r + 1) * py - 1], fill=(255, 0, 0, 90))
        for nm, col in (("safe", (60, 255, 60)), ("elite", (255, 200, 0)), ("boss", (255, 60, 255)), ("portal", (0, 230, 255))):
            p = z[nm]; X, Y, rr = p["x"] * sw, p["y"] * sh, max(10, p["r"] * sw)
            dr.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=col + (255,), width=4); dr.text((X + 6, Y - 6), nm, fill=col + (255,))
        ov.alpha_composite(lay); ov.convert("RGB").save(d / "debug" / f"{cfg['id']}_collision.jpg", quality=85)
        out[cfg["id"]] = {"name": cfg["name"], "image": f"game/{cfg['id']}_{Wg}x{Hg}.webp", "world": [Wg, Hg], "grid": [GW, GH],
                          "blocked_pct": round(100 * float(blocked.mean()), 1), "walkable_pct": round(100 * float(open_g.mean()), 1),
                          "walkable_regions": int(ncomp), "auto_crossings_cells": links, "zones": z, "vs_old_forest_grid": info or None,
                          "grid_rle": mc.rle(blocked)}
        print(key, cfg["id"], "walkable %.1f%%" % (100 * open_g.mean()), "regions", ncomp, info, flush=True)
    (d / "maps_collision.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
