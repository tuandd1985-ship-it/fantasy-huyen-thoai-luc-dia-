"""Lắp map từ các khối vẽ riêng (cây, bụi, đá, nhà, cờ...) lên một nền.

    python assemble_map.py <props_dir> <layout.json> <out_dir>

props_dir/props.json (bộ khối, Codex giao):
  {"props": [{"id": "cay_soi", "file": "cay_soi.png", "kind": "cay",
              "world_h": 260,            # chiều cao khi đặt vào map (px thế giới); hoặc "scale": 0.25
              "foot": [441, 1000],        # điểm chạm đất trong ảnh gốc (không có -> tự dò đáy alpha)
              "base_w": 120,              # bề rộng chân chạm đất trong ảnh gốc (không bắt buộc)
              "footprint": [[x, y], ...]  # (không bắt buộc) đa giác chân đế, toạ độ ảnh gốc; có thì dùng thay luật mặc định
             }]}
kind: cay | bui | da | nha | co | cot | hang-rao | hoa | khac   (hoa = đi xuyên được, không chặn)

layout.json (đặt khối lên map):
  {"map": "lang_khoi_dau", "world": [2800, 2800], "cell": 28,
   "ground": "ground.png",                      # nền sạch, đường dẫn tương đối với layout.json
   "terrain_block": "terrain.png",              # (không bắt buộc) mask trắng = chặn sẵn (nước, vách)
   "terrain_from": {"file": "maps_collision.json", "map": "lang_khoi_dau"},   # (không bắt buộc) lấy lưới cũ làm địa hình
   "place": [{"prop": "cay_soi", "x": 1040, "y": 2220, "flip": false, "scale": 1.0}, ...]}
  x, y = vị trí điểm chạm đất (foot) trên map.

Xuất ra out_dir:
  props_game/*.webp   khối đã thu về đúng cỡ thế giới (RGBA lossless, cắt sát)
  layers.json         ground + danh sách vật thể (file, kind, x, y, w, h, baseY, footprint) đã sắp theo baseY
  collision.json      lưới chặn RLE (cùng định dạng maps_collision.json) + % chặn + số vùng đi được
  preview.jpg         map ghép + chân đế (vàng) + ô chặn (đỏ)
  checks.json         cảnh báo: khối ra ngoài map, chân đè nhau, chân đè địa hình, vùng đi được bị chia cắt
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

# luật chân đế mặc định theo loại: (rộng theo tỉ lệ bề rộng khối nếu không có base_w, tỉ lệ sâu/rộng, hình)
RULES = {"cay": (0.20, 0.45, "ellipse"), "bui": (0.80, 0.40, "ellipse"), "da": (0.85, 0.45, "ellipse"),
         "nha": (0.90, 0.45, "rect"), "co": (0.25, 0.60, "ellipse"), "cot": (0.40, 0.60, "ellipse"),
         "hang-rao": (1.00, 0.08, "rect"), "khac": (0.60, 0.40, "ellipse"), "hoa": None}


def auto_foot(a):
    ys = np.nonzero((a > 128).any(1))[0]; yb = ys.max()
    yt = ys.min(); band = a[int(yb - 0.25 * (yb - yt)):yb + 1].astype(float)   # bottom quarter: mass centre = where it stands
    w = band.sum(0)
    return [float((np.arange(a.shape[1]) * w).sum() / max(w.sum(), 1)), float(yb)]


def load_props(pdir):
    spec = json.load(open(os.path.join(pdir, "props.json"), encoding="utf-8"))
    props = {}
    for p in spec["props"]:
        im = Image.open(os.path.join(pdir, p["file"])).convert("RGBA")
        a = np.array(im)[..., 3]
        bb = im.getbbox()
        s = p["world_h"] / (bb[3] - bb[1]) if "world_h" in p else p.get("scale", 1.0)
        foot = p.get("foot") or auto_foot(a)
        props[p["id"]] = dict(p, im=im, bbox=bb, s=s, foot=foot)
    return props


def sprite(P, flip, k):
    """crop to alpha bbox, scale by P.s*k, flip; return image, foot (in sprite px), footprint polygon or None"""
    x0, y0, x1, y1 = P["bbox"]; s = P["s"] * k
    im = P["im"].crop(P["bbox"])
    w, h = max(1, round((x1 - x0) * s)), max(1, round((y1 - y0) * s))
    im = im.resize((w, h), Image.LANCZOS)
    a = np.array(im); a[a[..., 3] < 6] = 0; im = Image.fromarray(a)          # drop resampling dust
    fx, fy = (P["foot"][0] - x0) * s, (P["foot"][1] - y0) * s
    poly = [((x - x0) * s, (y - y0) * s) for x, y in P["footprint"]] if P.get("footprint") else None
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); fx = w - fx
        if poly: poly = [(w - x, y) for x, y in poly]
    return im, (fx, fy), poly, s


def footprint_poly(P, im, foot, poly, s):
    if poly: return poly
    r = RULES.get(P["kind"], RULES["khac"])
    if r is None: return None
    bw = P["base_w"] * s if P.get("base_w") else r[0] * im.width
    d = max(6.0, r[1] * bw); fx, fy = foot
    if r[2] == "rect":
        return [(fx - bw / 2, fy - d), (fx + bw / 2, fy - d), (fx + bw / 2, fy), (fx - bw / 2, fy)]
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False)          # ellipse whose bottom touches the foot point
    return [(fx + bw / 2 * np.cos(a_), fy - d / 2 + d / 2 * np.sin(a_)) for a_ in t]


def rle_rows(g):
    rows = []
    for r in range(g.shape[0]):
        c = np.nonzero(g[r])[0]; out = []; i = 0
        while i < len(c):
            j = i
            while j + 1 < len(c) and c[j + 1] == c[j] + 1: j += 1
            out.append(str(c[i]) if i == j else "%d-%d" % (c[i], c[j])); i = j + 1
        rows.append(",".join(out))
    return rows


def main(pdir, layout_path, out):
    L = json.load(open(layout_path, encoding="utf-8")); base = os.path.dirname(os.path.abspath(layout_path))
    W, H = L["world"]; cell = L.get("cell", 28); GW, GH = W // cell, H // cell
    os.makedirs(os.path.join(out, "props_game"), exist_ok=True)
    props = load_props(pdir)
    ground = Image.open(os.path.join(base, L["ground"])).convert("RGB")
    assert ground.size == (W, H), "ground phải đúng %dx%d" % (W, H)
    terrain = np.zeros((H, W), bool)
    if L.get("terrain_block"):
        terrain = np.array(Image.open(os.path.join(base, L["terrain_block"])).convert("L").resize((W, H), Image.NEAREST)) > 127
    tgrid = np.zeros((GH, GW), bool)
    if L.get("terrain_from"):
        tf = L["terrain_from"]; rows = json.load(open(os.path.join(base, tf["file"]), encoding="utf-8"))[tf["map"]]["grid_rle"]
        for r, row in enumerate(rows):
            for part in (row.split(",") if row else []):
                p, _, q = part.partition("-"); tgrid[r, int(p):int(q or p) + 1] = True
    foot_mask = np.zeros((H, W), bool); objs = []; warn = []; cache = {}
    for n, pl in enumerate(L["place"]):
        P = props[pl["prop"]]; flip = bool(pl.get("flip")); k = float(pl.get("scale", 1.0))
        key = (pl["prop"], flip, round(k, 3))
        if key not in cache:
            im, foot, poly, s = sprite(P, flip, k)
            name = "%s%s%s.webp" % (pl["prop"], "_f" if flip else "", "" if k == 1 else "_s%03d" % round(k * 100))
            im.save(os.path.join(out, "props_game", name), "WEBP", lossless=True, quality=100, method=6, exact=True)
            cache[key] = (im, foot, footprint_poly(P, im, foot, poly, s), name)
        im, foot, fp, name = cache[key]
        x0, y0 = round(pl["x"] - foot[0]), round(pl["y"] - foot[1])
        if x0 < 0 or y0 < 0 or x0 + im.width > W or y0 + im.height > H: warn.append("#%d %s: khối ra ngoài map" % (n, pl["prop"]))
        fpw = None
        if fp:
            fpw = [(x0 + x, y0 + y) for x, y in fp]
            m = Image.new("1", (W, H)); ImageDraw.Draw(m).polygon(fpw, fill=1); m = np.array(m)
            if (m & foot_mask).sum() > 0.2 * m.sum(): warn.append("#%d %s: chân đè lên chân khối khác" % (n, pl["prop"]))
            if (m & terrain).sum() > 0.5 * m.sum(): warn.append("#%d %s: chân nằm trên địa hình chặn (nước/vách)" % (n, pl["prop"]))
            foot_mask |= m
        objs.append(dict(file="props_game/" + name, prop=pl["prop"], kind=P["kind"], x=x0, y=y0, w=im.width, h=im.height,
                         baseY=int(round(pl["y"])), footprint=[[round(x, 1), round(y, 1)] for x, y in fpw] if fpw else None))
    objs.sort(key=lambda o: (o["baseY"], o["x"]))
    # collision: terrain grid OR terrain mask OR footprints (a cell blocks at >= 25 % cover, thin trunks block their contact cell)
    cov = lambda m: m[:GH * cell, :GW * cell].reshape(GH, cell, GW, cell).mean((1, 3))
    grid = tgrid | (cov(terrain) >= 0.35) | (cov(foot_mask) >= 0.25)
    for o in objs:
        if o["footprint"]:
            xs = [p[0] for p in o["footprint"]]; cx, by = (min(xs) + max(xs)) / 2, o["baseY"] - 2
            if 0 <= by < H and 0 <= cx < W: grid[int(by) // cell, int(cx) // cell] = True
    grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
    lab, nreg = ndi.label(~grid)
    if nreg > 1:
        sz = ndi.sum(np.ones_like(lab), lab, range(1, nreg + 1))
        warn.append("lưới bị chia %d vùng đi được (lớn nhất %d ô, nhỏ nhất %d ô): xem preview" % (nreg, sz.max(), sz.min()))
    # composite
    comp = ground.convert("RGBA")
    for o in objs: comp.alpha_composite(Image.open(os.path.join(out, o["file"])), (max(0, o["x"]), max(0, o["y"])))
    comp.convert("RGB").save(os.path.join(out, "composite.jpg"), quality=92)
    pv = comp.copy(); ovl = Image.new("RGBA", pv.size); d = ImageDraw.Draw(ovl)
    for r in range(GH):
        for c in range(GW):
            if grid[r, c]: d.rectangle([c * cell, r * cell, c * cell + cell - 1, r * cell + cell - 1], fill=(255, 0, 0, 70))
    for o in objs:
        if o["footprint"]: d.polygon([tuple(p) for p in o["footprint"]], outline=(255, 230, 0, 255), fill=(255, 230, 0, 90))
        d.line([(o["x"], o["baseY"]), (o["x"] + o["w"], o["baseY"])], fill=(0, 220, 255, 160), width=1)
    pv.alpha_composite(ovl); pv.convert("RGB").save(os.path.join(out, "preview.jpg"), quality=88)
    if L.get("hero_test"):
        hero = Image.open(os.path.join(base, L["hero_test"]["file"])).convert("RGBA"); hero = hero.crop(hero.getbbox())
        hh = L["hero_test"].get("h", 96); hero = hero.resize((round(hero.width * hh / hero.height), hh), Image.LANCZOS)
        frames = []
        for fx, fy in L["hero_test"]["feet"]:
            box = (int(fx - 220), int(fy - 300), int(fx + 220), int(fy + 100))
            for fade in (False, True):
                c = ground.convert("RGBA").crop(box); hb = (fx - hero.width // 2, fy - hh, fx + hero.width // 2, fy); done = False
                for o in objs:
                    if o["x"] > box[2] or o["y"] > box[3] or o["x"] + o["w"] < box[0] or o["y"] + o["h"] < box[1]: continue
                    if not done and o["baseY"] > fy: c.alpha_composite(hero, (int(hb[0] - box[0]), int(hb[1] - box[1]))); done = True
                    im = Image.open(os.path.join(out, o["file"]))
                    over = o["baseY"] > fy and not (o["x"] > hb[2] or o["x"] + o["w"] < hb[0] or o["y"] > hb[3] or o["y"] + o["h"] < hb[1])
                    if fade and over:
                        a_ = np.array(im); a_[..., 3] = (a_[..., 3] * 0.35).astype(np.uint8); im = Image.fromarray(a_)
                    c.alpha_composite(im, (o["x"] - box[0], o["y"] - box[1]))
                if not done: c.alpha_composite(hero, (int(hb[0] - box[0]), int(hb[1] - box[1])))
                frames.append(c.convert("RGB"))
        sh = Image.new("RGB", (2 * 440 + 30, len(L["hero_test"]["feet"]) * 410 + 10), (24, 24, 28))
        for i, f in enumerate(frames): sh.paste(f, (10 + (i % 2) * 450, 10 + (i // 2) * 410))
        sh.save(os.path.join(out, "hero_test.jpg"), quality=90)
    json.dump(dict(map=L.get("map"), world=[W, H], ground=os.path.relpath(os.path.join(base, L["ground"]), out).replace("\\", "/"),
                   draw="ground -> Y-sort(objects by baseY + characters by feet y); fade 0.35 when baseY > hero feet and boxes overlap",
                   objects=objs), open(os.path.join(out, "layers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({L.get("map", "map"): dict(world=[W, H], grid=[GW, GH], cell_px=cell, blocked_pct=round(100 * grid.mean(), 1),
                                         walkable_regions=int(nreg), grid_rle=rle_rows(grid))},
              open(os.path.join(out, "collision.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(objects=len(objs), sprites=len(cache), warnings=warn), open(os.path.join(out, "checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("objects", len(objs), "sprites", len(cache), "blocked %.1f%%" % (100 * grid.mean()), "regions", nreg, "warnings", len(warn))
    for w_ in warn[:20]: print(" -", w_)


if __name__ == "__main__":
    main(*sys.argv[1:4])
