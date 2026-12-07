"""Low-level crisp pixel-art rasterization primitives, Bayer dithering, and palettes.
Operates natively on a 480x270 RGBA uint8 canvas (exact 4x integer scale to 1920x1080).
Bounding-box accelerated for high-FPS rendering.
"""
import math
import numpy as np
import cv2

PW = 480
PH = 270

_BAYER4 = (np.array([
    [ 0,  8,  2, 10],
    [12,  4, 14,  6],
    [ 3, 11,  1,  9],
    [15,  7, 13,  5],
], dtype=np.float32) + 0.5) / 16.0

BAYER_GRID = np.tile(_BAYER4, (PH // 4 + 1, PW // 4 + 1))[:PH, :PW]
_CROSS_KERNEL = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=np.uint8)

PAL = {
    "void":       (  6,   4,  12, 255),
    "obsidian":   ( 17,  11,  31, 255),
    "indigo":     ( 32,  21,  56, 255),
    "slate":      ( 58,  52,  82, 255),
    "ash_dark":   ( 44,  40,  52, 255),
    "ash_mid":    ( 88,  84,  98, 255),
    "ash_light":  (145, 142, 156, 255),

    # Silver-white hair & marble
    "hair_sh":    ( 76,  84, 112, 255),
    "hair_mid":   (152, 162, 188, 255),
    "hair_hi":    (220, 228, 244, 255),
    "hair_spec":  (252, 252, 255, 255),

    # Skin tones
    "skin_sh":    (128,  78,  72, 255),
    "skin_mid":   (204, 150, 128, 255),
    "skin_hi":    (244, 206, 178, 255),

    # Armor / Coat
    "coat_dark":  ( 16,  14,  28, 255),
    "coat_mid":   ( 34,  30,  54, 255),
    "coat_hi":    ( 64,  58,  94, 255),
    "cloth_w":    (218, 212, 222, 255),

    # Crimson & Ember
    "blood_dk":   ( 78,  10,  24, 255),
    "crimson":    (168,  22,  38, 255),
    "ember":      (232,  64,  28, 255),

    # Solar Gold
    "gold_dk":    (152,  76,  14, 255),
    "gold_mid":   (238, 138,  20, 255),
    "gold_hi":    (255, 204,  52, 255),
    "gold_hot":   (255, 244, 156, 255),
    "white_hot":  (255, 253, 236, 255),

    # Astral Cyan / Stained Glass
    "cyan_dk":    ( 10,  36,  66, 255),
    "cyan_mid":   ( 34, 128, 184, 255),
    "cyan_hi":    (112, 226, 255, 255),
    "cyan_hot":   (220, 252, 255, 255),

    # Glitch Magenta
    "mag_dk":     (110,  16,  72, 255),
    "mag_hi":     (255,  48, 128, 255),
}


def new_canvas(w=PW, h=PH):
    return np.zeros((h, w, 4), dtype=np.uint8)


def _rgba(col):
    if len(col) == 3:
        return (int(col[0]), int(col[1]), int(col[2]), 255)
    return (int(col[0]), int(col[1]), int(col[2]), int(col[3]))


def px_poly(canvas, pts, color):
    if len(pts) < 3:
        return
    arr = np.round(np.asarray(pts, dtype=np.float32)).astype(np.int32).reshape((-1, 1, 2))
    cv2.fillPoly(canvas, [arr], _rgba(color), lineType=cv2.LINE_4)


def px_line(canvas, p0, p1, color, thickness=1):
    x0, y0 = int(round(p0[0])), int(round(p0[1]))
    x1, y1 = int(round(p1[0])), int(round(p1[1]))
    cv2.line(canvas, (x0, y0), (x1, y1), _rgba(color), max(1, int(round(thickness))), lineType=cv2.LINE_4)


def px_circle(canvas, cx, cy, r, color, thickness=-1):
    if r < 0.5:
        return
    cv2.circle(canvas, (int(round(cx)), int(round(cy))), max(1, int(round(r))), _rgba(color), thickness, lineType=cv2.LINE_4)


def px_ellipse(canvas, cx, cy, rx, ry, angle_deg, color, thickness=-1):
    if rx < 0.5 or ry < 0.5:
        return
    cv2.ellipse(
        canvas,
        (int(round(cx)), int(round(cy))),
        (max(1, int(round(rx))), max(1, int(round(ry)))),
        float(angle_deg), 0, 360, _rgba(color), thickness, lineType=cv2.LINE_4,
    )


def px_rect(canvas, x0, y0, x1, y1, color, thickness=-1):
    cv2.rectangle(canvas, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), _rgba(color), thickness, lineType=cv2.LINE_4)


def px_dither_poly(canvas, pts, col_a, col_b, ratio=0.5):
    if len(pts) < 3:
        return
    arr = np.round(np.asarray(pts, dtype=np.float32)).astype(np.int32)
    x0 = max(0, int(arr[:, 0].min()))
    x1 = min(canvas.shape[1] - 1, int(arr[:, 0].max()))
    y0 = max(0, int(arr[:, 1].min()))
    y1 = min(canvas.shape[0] - 1, int(arr[:, 1].max()))
    if x1 < x0 or y1 < y0:
        return
    mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), dtype=np.uint8)
    shifted = (arr - np.array([x0, y0], dtype=np.int32)).reshape((-1, 1, 2))
    cv2.fillPoly(mask, [shifted], 255, lineType=cv2.LINE_4)
    m = mask > 0
    bayer = BAYER_GRID[y0:y1 + 1, x0:x1 + 1]
    use_b = m & (bayer < ratio)
    use_a = m & (~use_b)
    sub = canvas[y0:y1 + 1, x0:x1 + 1]
    sub[use_a] = _rgba(col_a)
    sub[use_b] = _rgba(col_b)


def px_dither_gradient_poly(canvas, pts, col_top, col_bot, y_top=None, y_bot=None):
    if len(pts) < 3:
        return
    arr = np.round(np.asarray(pts, dtype=np.float32)).astype(np.int32)
    x0 = max(0, int(arr[:, 0].min()))
    x1 = min(canvas.shape[1] - 1, int(arr[:, 0].max()))
    y0 = max(0, int(arr[:, 1].min()))
    y1 = min(canvas.shape[0] - 1, int(arr[:, 1].max()))
    if x1 < x0 or y1 < y0:
        return
    if y_top is None:
        y_top = float(y0)
    if y_bot is None:
        y_bot = float(max(y0 + 1, y1))
    mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), dtype=np.uint8)
    shifted = (arr - np.array([x0, y0], dtype=np.int32)).reshape((-1, 1, 2))
    cv2.fillPoly(mask, [shifted], 255, lineType=cv2.LINE_4)
    m = mask > 0
    ys = np.arange(y0, y1 + 1, dtype=np.float32)[:, None]
    t = np.clip((ys - y_top) / max(1.0, y_bot - y_top), 0.0, 1.0)
    bayer = BAYER_GRID[y0:y1 + 1, x0:x1 + 1]
    use_bot = m & (bayer < t)
    use_top = m & (~use_bot)
    sub = canvas[y0:y1 + 1, x0:x1 + 1]
    sub[use_top] = _rgba(col_top)
    sub[use_bot] = _rgba(col_bot)


def _nonzero_bbox(alpha, pad=2):
    rows = np.any(alpha, axis=1)
    if not np.any(rows):
        return None
    cols = np.any(alpha, axis=0)
    y0, y1 = np.where(rows)[0][[0, -1]]
    x0, x1 = np.where(cols)[0][[0, -1]]
    h, w = alpha.shape
    return (max(0, y0 - pad), min(h, y1 + 1 + pad), max(0, x0 - pad), min(w, x1 + 1 + pad))


def apply_pixel_outline(sprite_rgba, outline_color=(10, 6, 18, 255), thickness=1):
    """Add crisp 1px pixel-art outline around non-transparent sprite pixels (bbox fast-path)."""
    bb = _nonzero_bbox(sprite_rgba[:, :, 3] > 128, pad=thickness + 1)
    if bb is None:
        return sprite_rgba
    y0, y1, x0, x1 = bb
    sub = sprite_rgba[y0:y1, x0:x1]
    solid = (sub[:, :, 3] > 128).astype(np.uint8)
    dil = cv2.dilate(solid, _CROSS_KERNEL, iterations=thickness)
    border = (dil > 0) & (solid == 0)
    sub[border] = _rgba(outline_color)
    return sprite_rgba


def alpha_blit(dst, src):
    """Bounding-box accelerated alpha-over composite."""
    a = src[:, :, 3]
    bb = _nonzero_bbox(a > 0, pad=0)
    if bb is None:
        return
    y0, y1, x0, x1 = bb
    s = src[y0:y1, x0:x1]
    d = dst[y0:y1, x0:x1]
    sa_u8 = s[:, :, 3]
    opaque = sa_u8 == 255
    if np.all(opaque | (sa_u8 == 0)):
        d[opaque] = s[opaque]
        return
    m = sa_u8 > 0
    sa = sa_u8[m].astype(np.float32)[:, None] * (1.0 / 255.0)
    da = d[:, :, 3][m].astype(np.float32)[:, None] * (1.0 / 255.0)
    out_a = sa + da * (1.0 - sa)
    safe_a = np.maximum(out_a, 1e-5)
    rgb = (s[:, :, :3][m].astype(np.float32) * sa + d[:, :, :3][m].astype(np.float32) * da * (1.0 - sa)) / safe_a
    d[:, :, :3][m] = np.clip(rgb, 0, 255).astype(np.uint8)
    d[:, :, 3][m] = np.clip(out_a[:, 0] * 255.0, 0, 255).astype(np.uint8)


def add_blit(dst, src, intensity=1.0):
    """Bounding-box accelerated additive blend for glowing pixel FX."""
    a = src[:, :, 3]
    bb = _nonzero_bbox(a > 0, pad=0)
    if bb is None:
        return
    y0, y1, x0, x1 = bb
    s = src[y0:y1, x0:x1]
    d = dst[y0:y1, x0:x1]
    sa_u8 = s[:, :, 3]
    m = sa_u8 > 0
    w = (sa_u8[m].astype(np.float32)[:, None] * (intensity / 255.0))
    rgb = d[:, :, :3][m].astype(np.float32) + s[:, :, :3][m].astype(np.float32) * w
    d[:, :, :3][m] = np.clip(rgb, 0, 255).astype(np.uint8)
    d[:, :, 3][m] = np.maximum(d[:, :, 3][m], np.clip(sa_u8[m] * intensity, 0, 255).astype(np.uint8))


def px_glow_dot(canvas, cx, cy, r_core, r_halo, core_col, halo_col):
    ix, iy = int(round(cx)), int(round(cy))
    rh = int(math.ceil(r_halo))
    if rh < 1:
        return
    h, w = canvas.shape[:2]
    x0, x1 = max(0, ix - rh), min(w - 1, ix + rh)
    y0, y1 = max(0, iy - rh), min(h - 1, iy + rh)
    if x1 < x0 or y1 < y0:
        return
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    bayer = BAYER_GRID[y0:y1 + 1, x0:x1 + 1]
    ratio = np.clip(1.0 - (d - r_core) / max(1.0, r_halo - r_core), 0.0, 1.0)
    halo_m = (d <= r_halo) & (d > r_core) & (bayer < ratio * 0.85)
    core_m = d <= r_core
    sub = canvas[y0:y1 + 1, x0:x1 + 1]
    sub[halo_m] = _rgba(halo_col)
    sub[core_m] = _rgba(core_col)


def px_star_flare(canvas, cx, cy, rx, ry, col_outer, col_core):
    pts_h = [(cx - rx, cy), (cx, cy - max(1, ry * 0.16)), (cx + rx, cy), (cx, cy + max(1, ry * 0.16))]
    pts_v = [(cx, cy - ry), (cx + max(1, rx * 0.16), cy), (cx, cy + ry), (cx - max(1, rx * 0.16), cy)]
    px_poly(canvas, pts_h, col_outer)
    px_poly(canvas, pts_v, col_outer)
    pts_hc = [(cx - rx * 0.55, cy), (cx, cy - max(1, ry * 0.08)), (cx + rx * 0.55, cy), (cx, cy + max(1, ry * 0.08))]
    pts_vc = [(cx, cy - ry * 0.55), (cx + max(1, rx * 0.08), cy), (cx, cy + ry * 0.55), (cx - max(1, rx * 0.08), cy)]
    px_poly(canvas, pts_hc, col_core)
    px_poly(canvas, pts_vc, col_core)
