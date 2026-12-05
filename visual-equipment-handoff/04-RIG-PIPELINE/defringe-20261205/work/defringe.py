import numpy as np
from scipy import ndimage

def _nearest_color(C, ref_mask):
    _res = ndimage.distance_transform_edt(~ref_mask, return_indices=True)
    _idx = _res[1] if isinstance(_res, tuple) else _res
    idx = tuple(i.astype(int) for i in _idx)
    return C[idx]

def _fence_punch(C, a_old, core):
    """Remove enclosed sheet-background bays (wooden fence gaps): pale warm
    low-sat regions fully enclosed by the prop, plus their soft shadow rim."""
    mn = C.min(axis=2); mx = C.max(axis=2)
    S = (mx - mn) / np.maximum(mx, 1)
    bg_like = (mn > 205) & (S < 0.18) & (C[..., 0] >= C[..., 2] - 6)
    lab, n = ndimage.label(bg_like & core)
    if not n: return core
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    punch = np.zeros_like(core)
    for l in range(1, n + 1):
        if l in border: continue
        m = lab == l
        if m.sum() >= 40 and a_old[m].mean() > 0.85:
            grow = m.copy()
            for _ in range(5):
                dil = ndimage.binary_dilation(grow) & core & ~grow
                cand = dil & (mn > 170) & (S < 0.22) & (C[..., 0] >= C[..., 2] - 10)
                if not cand.any(): break
                grow = grow | cand
            punch |= grow
    return core & ~punch

def defringe(rgba, erode_px, rim_fix=True, punch=False):
    """Clean a white-sheet cutout. rgba: HxWx4 float32 (RGB 0..255, A 0..255).
    1) skirt-kill: core = a>=0.5 (+fill holes <=30px, drop specks <6px)
    2) optional 1px erosion of the core (solid props only)
    3) new alpha = signed-distance 1px AA ramp around the core
    4) colour decontamination: un-premultiply from white where old alpha is a
       usable coverage estimate, nearest-interior colour elsewhere; rim fix for
       opaque-but-lightened edge pixels (JPEG halo baked into a=1 pixels)
    5) RGB bleed fill under transparent pixels (resize-safe)"""
    C = rgba[..., :3].astype(np.float32)
    a_old = rgba[..., 3].astype(np.float32) / 255.0
    core = a_old >= 0.5
    bg_lab, nbg = ndimage.label(~core)
    border = set(np.unique(np.concatenate([bg_lab[0, :], bg_lab[-1, :], bg_lab[:, 0], bg_lab[:, -1]]))) - {0}
    if nbg:
        hsizes = ndimage.sum_labels(np.ones_like(bg_lab, dtype=np.float32), bg_lab, np.arange(1, nbg + 1))
        small = [l for l in range(1, nbg + 1) if l not in border and hsizes[l - 1] <= 30]
        if small: core = core | np.isin(bg_lab, small)
    lab, n = ndimage.label(core)
    if n > 1:
        sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
        core = np.isin(lab, [l for l in range(1, n + 1) if sizes[l - 1] >= 6])
    if punch:
        core = _fence_punch(C, a_old, core)
    if erode_px > 0:
        core = ndimage.binary_erosion(core, iterations=erode_px)
    sd = ndimage.distance_transform_edt(core) - ndimage.distance_transform_edt(~core)
    a_new = np.clip(sd + 0.5, 0.0, 1.0)
    # --- decontamination ---
    interior = a_old >= 0.92
    if not interior.any(): interior = a_old >= 0.75
    T_prop = _nearest_color(C, interior)
    a_clip = np.clip(a_old, 0.30, 1.0)
    T_un = np.clip((C - (1.0 - a_clip)[..., None] * 255.0) / a_clip[..., None], 0, 255)
    w = np.clip((a_old - 0.30) / 0.15, 0.0, 1.0)[..., None]
    T = w * T_un + (1.0 - w) * T_prop
    contaminated = (a_old < 0.995) | (a_new < 1.0)
    out_rgb = np.where(contaminated[..., None], T, C)
    if rim_fix:
        dist_old = ndimage.distance_transform_edt(a_old >= 0.5)
        deep = (a_old >= 0.92) & (dist_old >= 4)
        if deep.any():
            T_deep = _nearest_color(C, deep)
            d_deep = ndimage.distance_transform_edt(~deep)
            lum = C.mean(axis=2); lum_d = T_deep.mean(axis=2)
            sat = (C.max(axis=2) - C.min(axis=2)) / np.maximum(C.max(axis=2), 1)
            band = (a_old >= 0.995) & (dist_old <= 2.0) & (dist_old >= 1.0) & core
            excess = lum - lum_d
            fix = band & (excess > 25) & (sat < 0.16) & (d_deep <= 10)
            if fix.any():
                ww = np.clip((excess - 25) / 70.0, 0, 0.8)[..., None]
                out_rgb = np.where(fix[..., None], out_rgb * (1 - ww) + T_deep * ww, out_rgb)
    out_rgb = np.where((a_new <= 0.0)[..., None], T_prop, out_rgb)
    return np.dstack([out_rgb, a_new * 255.0]).astype(np.float32)

def skirt_mass(rgba):
    """Pale semi-transparent mass OUTSIDE the a>=0.5 core (the visible halo),
    normalised per 100 px of core perimeter."""
    C = rgba[..., :3].astype(np.float32); a = rgba[..., 3].astype(np.float32) / 255.0
    core = a >= 0.5
    mn = C.min(axis=2); mx = C.max(axis=2)
    pale = (mn > 210) & ((mx - mn) < 38)
    outside = (~core) & (a > 0.01)
    mass = float((a * pale * outside).sum())
    per = float((ndimage.binary_dilation(core) & ~ndimage.binary_erosion(core)).sum())
    return mass, mass / max(per, 1) * 100
