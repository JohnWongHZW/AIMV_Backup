"""
Numba-accelerated Digital Pixel-Art Rendering Core (480x270 native -> 1920x1080 4x).
Features hue-shifted artist palettes, Bayer 4x4 ordered dithering, 3D Mode-7 planes,
raycasted vortex tunnels, volumetric dithered spotlights, 3D spiral galaxy,
crisp pixel sprite blitting with auto-outlines, and beat-reactive digital post-FX.
"""
import math
import numpy as np
from numba import njit, prange

W = 480
H = 270

# 4x4 Bayer ordered dithering matrix normalized to [0, 1)
BAYER4 = np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5],
], dtype=np.float32) / 16.0

# ---------------------------------------------------------------------------
# CURATED HUE-SHIFTED PIXEL-ART PALETTES (Each ramp: shadow -> mid -> highlight)
# ---------------------------------------------------------------------------
PALETTES = {
    "void_gold": np.array([
        [7, 4, 14],      # 0 deep void
        [20, 10, 34],    # 1 dark plum
        [48, 20, 66],    # 2 royal shadow
        [118, 30, 68],   # 3 crimson dusk
        [216, 36, 66],   # 4 elation crimson
        [248, 120, 72],  # 5 warm ember
        [255, 208, 102], # 6 starlight gold
        [255, 248, 224], # 7 incandescent cream
    ], dtype=np.uint8),

    "crimson_theater": np.array([
        [14, 6, 22],     # 0 velvet abyss
        [44, 12, 42],    # 1 plum shadow
        [98, 16, 48],    # 2 deep burgundy
        [168, 22, 54],   # 3 stage crimson
        [228, 42, 74],   # 4 bright ruby
        [255, 118, 92],  # 5 coral glow
        [255, 212, 118], # 6 stage gold
        [252, 245, 232], # 7 porcelain ivory
    ], dtype=np.uint8),

    "midnight_fire": np.array([
        [8, 9, 24],      # 0 midnight abyss
        [18, 22, 52],    # 1 deep navy
        [34, 42, 84],    # 2 twilight blue
        [62, 68, 116],   # 3 cool slate
        [142, 58, 72],   # 4 warm shadow
        [232, 102, 56],  # 5 flame orange
        [255, 194, 86],  # 6 hearth gold
        [255, 246, 210], # 7 fire core
    ], dtype=np.uint8),

    "candy_sky": np.array([
        [52, 24, 88],    # 0 plum outline
        [106, 52, 152],  # 1 grape shadow
        [186, 86, 188],  # 2 berry violet
        [252, 118, 182], # 3 bubblegum pink
        [255, 174, 210], # 4 cotton candy
        [136, 234, 255], # 5 sky cyan
        [255, 238, 158], # 6 lemon cream
        [255, 252, 246], # 7 sugar white
    ], dtype=np.uint8),

    "cyber_arcade": np.array([
        [10, 6, 24],     # 0 CRT void
        [28, 14, 64],    # 1 cyber indigo
        [94, 22, 148],   # 2 ultraviolet
        [235, 36, 134],  # 3 hot magenta
        [255, 92, 184],  # 4 neon pink
        [36, 228, 255],  # 5 electric cyan
        [114, 255, 198], # 6 mint pulse
        [252, 252, 255], # 7 pure phosphor
    ], dtype=np.uint8),

    "cosmic_galaxy": np.array([
        [6, 5, 18],      # 0 deep space
        [22, 12, 56],    # 1 space violet
        [64, 22, 112],   # 2 nebula purple
        [176, 30, 108],  # 3 cosmic magenta
        [244, 68, 114],  # 4 supernova rose
        [58, 206, 255],  # 5 starlight cyan
        [255, 214, 114], # 6 stardust gold
        [255, 250, 240], # 7 star white
    ], dtype=np.uint8),

    "twilight_opera": np.array([
        [14, 8, 28],     # 0 dusk indigo
        [46, 18, 68],    # 1 opera violet
        [112, 34, 96],   # 2 sunset plum
        [192, 58, 92],   # 3 twilight rose
        [242, 112, 86],  # 4 dusk tangerine
        [255, 184, 104], # 5 warm amber
        [255, 234, 162], # 6 golden hour
        [255, 249, 234], # 7 spotlight ivory
    ], dtype=np.uint8),

    "prismatic_finale": np.array([
        [14, 6, 30],     # 0 midnight star
        [58, 16, 98],    # 1 royal amethyst
        [218, 26, 82],   # 2 imperial crimson
        [255, 86, 152],  # 3 electric rose
        [255, 198, 72],  # 4 imperial gold
        [64, 242, 255],  # 5 prism cyan
        [168, 255, 216], # 6 aurora mint
        [255, 253, 248], # 7 blinding starlight
    ], dtype=np.uint8),
}


@njit(inline="always")
def _clamp_u8(v):
    if v < 0:
        return 0
    if v > 255:
        return 255
    return int(v)


@njit(parallel=True, cache=True)
def fill_dither_vertical(buf, pal, y_start, y_end, stop_min, stop_max, phase_x=0.0):
    """Fill vertical range with Bayer-4x4 ordered dithered palette gradient."""
    h, w, _ = buf.shape
    n_col = pal.shape[0]
    y0 = max(0, y_start)
    y1 = min(h, y_end)
    span = max(1.0, float(y_end - y_start))
    for y in prange(y0, y1):
        t = (y - y_start) / span
        val = stop_min + t * (stop_max - stop_min)
        by = y & 3
        for x in range(w):
            # Subtle horizontal shimmer optional
            v = val + (0.08 * math.sin(x * 0.025 + phase_x) if phase_x != 0.0 else 0.0)
            if v < 0.0:
                v = 0.0
            elif v > n_col - 1.001:
                v = n_col - 1.001
            idx0 = int(v)
            frac = v - idx0
            d = BAYER4[by, x & 3]
            idx = idx0 + 1 if frac > d and idx0 + 1 < n_col else idx0
            buf[y, x, 0] = pal[idx, 0]
            buf[y, x, 1] = pal[idx, 1]
            buf[y, x, 2] = pal[idx, 2]


@njit(parallel=True, cache=True)
def fill_dither_radial(buf, pal, cx, cy, radius, inner_idx, outer_idx, swirl=0.0, t=0.0):
    """Dithered radial glow / cosmic nebula backdrop."""
    h, w, _ = buf.shape
    n_col = pal.shape[0]
    inv_r = 1.0 / max(1.0, radius)
    for y in prange(h):
        dy = y - cy
        by = y & 3
        for x in range(w):
            dx = x - cx
            dist = math.sqrt(dx * dx + dy * dy) * inv_r
            if swirl != 0.0:
                ang = math.atan2(dy, dx)
                dist += 0.14 * math.sin(ang * 4.0 + dist * 6.0 - t * swirl)
            if dist < 0.0:
                dist = 0.0
            elif dist > 1.0:
                dist = 1.0
            v = inner_idx + dist * (outer_idx - inner_idx)
            if v < 0.0:
                v = 0.0
            elif v > n_col - 1.001:
                v = n_col - 1.001
            idx0 = int(v)
            frac = v - idx0
            idx = idx0 + 1 if frac > BAYER4[by, x & 3] and idx0 + 1 < n_col else idx0
            buf[y, x, 0] = pal[idx, 0]
            buf[y, x, 1] = pal[idx, 1]
            buf[y, x, 2] = pal[idx, 2]


@njit(parallel=True, cache=True)
def draw_mode7_checkered_floor(
    buf, horizon_y, scroll_z, scroll_x, tilt,
    c1_r, c1_g, c1_b, c2_r, c2_g, c2_b,
    fog_r, fog_g, fog_b, tile_scale=0.075, curve=0.0, neon_grid=False
):
    """
    Crisp 16-bit Mode-7 3D perspective checkered floor / highway with spacious square tiles
    and Bayer distance fog.
    """
    h, w, _ = buf.shape
    cx = w * 0.5
    y0 = max(0, int(horizon_y))
    for y in prange(y0, h):
        dy = float(y - horizon_y) + 2.5
        z = 46.0 / dy  # perspective depth
        fog = min(1.0, z * 0.105)
        by = y & 3
        curve_shift = curve * z * z * 0.85
        for x in range(w):
            sx = (x - cx) * z * tile_scale + scroll_x + curve_shift
            sz = z * (tile_scale * 16.0) + scroll_z
            if tilt != 0.0:
                cs = math.cos(tilt)
                sn = math.sin(tilt)
                rx = sx * cs - sz * sn
                rz = sx * sn + sz * cs
                sx, sz = rx, rz
            ix = int(math.floor(sx))
            iz = int(math.floor(sz))
            checker = (ix + iz) & 1

            # Optional glowing tile border lines for digital cyber-highway feel
            fx = sx - math.floor(sx)
            fz = sz - math.floor(sz)
            is_edge = neon_grid and (fx < 0.055 or fx > 0.945 or fz < 0.055 or fz > 0.945)

            if is_edge:
                tr, tg, tb = 255, 224, 128
            elif checker == 0:
                tr, tg, tb = c1_r, c1_g, c1_b
            else:
                tr, tg, tb = c2_r, c2_g, c2_b

            # Bayer ordered fog blending into horizon
            d = BAYER4[by, x & 3]
            if fog > 0.85 or (fog > 0.28 and (fog - 0.28) / 0.57 > d):
                blend = min(1.0, fog * 1.04)
                buf[y, x, 0] = int(tr * (1.0 - blend) + fog_r * blend)
                buf[y, x, 1] = int(tg * (1.0 - blend) + fog_g * blend)
                buf[y, x, 2] = int(tb * (1.0 - blend) + fog_b * blend)
            else:
                buf[y, x, 0] = tr
                buf[y, x, 1] = tg
                buf[y, x, 2] = tb


@njit(parallel=True, cache=True)
def draw_vortex_tunnel(buf, pal, t, cx, cy, twist, speed, beat_pulse, mode=0):
    """
    High-speed 3D pixel raycasted checkered / kaleidoscope vortex tunnel!
    High-contrast figure-ground shading so foreground cards & hero pop vividly!
    """
    h, w, _ = buf.shape
    n_col = pal.shape[0]
    for y in prange(h):
        dy = y - cy
        by = y & 3
        for x in range(w):
            dx = x - cx
            dist = math.sqrt(dx * dx + dy * dy) + 1.5
            ang = math.atan2(dy, dx)
            z = 42.0 / dist
            u = ang / (math.pi * 2.0) * 12.0 + twist * math.sin(z * 0.45 + t * 1.4) + t * 0.55
            v = z * 1.35 - t * speed

            iu = int(math.floor(u))
            iv = int(math.floor(v))
            fu = u - iu
            fv = v - iv

            if mode == 0:
                chk = (iu + iv) & 1
                border = (fu < 0.07 or fu > 0.93 or fv < 0.07 or fv > 0.93)
                if dist < 12.0 + beat_pulse * 6.0:
                    c_val = 6.5
                elif border:
                    c_val = 5.6 if (iv & 1) == 0 else 4.6
                elif chk == 0:
                    c_val = 3.2 + 0.7 * math.sin(v * 0.6)
                else:
                    c_val = 0.9 + 0.4 * math.cos(u * 0.8)
            else:
                # Rich deep-contrast cyber kaleidoscope petals
                petal = math.sin(ang * 8.0 + z * 1.6 - t * 3.8) * math.cos(z * 1.9 - t * speed * 1.2)
                c_val = 2.1 + 2.35 * petal + beat_pulse * 0.75

            # Deep tunnel vignette with warm glowing vanish core
            glow = max(0.0, 1.0 - dist / 90.0)
            c_val = c_val * (0.38 + 0.62 * min(1.0, dist / 72.0)) + glow * (2.1 + beat_pulse * 1.2)
            if c_val < 0.0:
                c_val = 0.0
            elif c_val > n_col - 1.001:
                c_val = n_col - 1.001

            i0 = int(c_val)
            idx = i0 + 1 if (c_val - i0) > BAYER4[by, x & 3] and i0 + 1 < n_col else i0
            buf[y, x, 0] = pal[idx, 0]
            buf[y, x, 1] = pal[idx, 1]
            buf[y, x, 2] = pal[idx, 2]


@njit(parallel=True, cache=True)
def draw_spiral_galaxy_bg(buf, pal, cx, cy, t, tilt_y=0.52, arms=3, beat_pulse=0.0):
    """3D tilted rotating dithered pixel spiral galaxy & deep cosmic nebula."""
    h, w, _ = buf.shape
    n_col = pal.shape[0]
    rot = t * 0.45
    cs = math.cos(rot)
    sn = math.sin(rot)
    for y in prange(h):
        dy0 = (y - cy) / max(0.2, tilt_y)
        by = y & 3
        for x in range(w):
            dx0 = x - cx
            # Rotate galactic plane
            gx = dx0 * cs - dy0 * sn
            gy = dx0 * sn + dy0 * cs
            r = math.sqrt(gx * gx + gy * gy)
            ang = math.atan2(gy, gx)

            # Logarithmic spiral arms
            spiral = math.sin(ang * arms - math.log(r + 6.0) * 4.2 + t * 0.8)
            arm_bright = max(0.0, spiral) ** 1.7
            core = math.exp(-(r * r) / (680.0 + beat_pulse * 320.0))
            halo = math.exp(-r / (95.0 + beat_pulse * 22.0))
            # Subtle nebula wave
            neb = 0.5 + 0.5 * math.sin(x * 0.022 + t * 0.5) * math.cos(y * 0.03 - t * 0.35)

            v = core * 7.5 + halo * (2.2 + arm_bright * 4.4) + neb * 1.15
            if v < 0.0:
                v = 0.0
            elif v > n_col - 1.001:
                v = n_col - 1.001

            i0 = int(v)
            idx = i0 + 1 if (v - i0) > BAYER4[by, x & 3] and i0 + 1 < n_col else i0
            buf[y, x, 0] = pal[idx, 0]
            buf[y, x, 1] = pal[idx, 1]
            buf[y, x, 2] = pal[idx, 2]


@njit(parallel=True, cache=True)
def draw_aurora_sky(buf, pal, t, beat_pulse):
    """Sweeping silky pixel aurora curtains over deep midnight starry sky (Act 12 climax)."""
    h, w, _ = buf.shape
    n_col = pal.shape[0]
    for y in prange(h):
        by = y & 3
        yn = y / float(h)
        for x in range(w):
            xn = x / float(w)
            w1 = math.sin(xn * 4.2 + t * 1.1 + math.sin(xn * 2.1 - t * 0.6) * 0.7)
            w2 = math.sin(xn * 5.8 - t * 1.4 + math.cos(xn * 2.8 + t * 0.5) * 0.6)
            # Sweeping diagonal aurora ribbons with rich midnight sky contrast
            band1 = math.exp(-((yn - (0.28 + 0.14 * w1)) ** 2) / 0.0085)
            band2 = math.exp(-((yn - (0.56 + 0.12 * w2)) ** 2) / 0.011)
            shimmer = 0.72 + 0.28 * math.sin(x * 0.065 + y * 0.025 + t * 2.4)
            v = yn * 0.95 + (band1 * 4.2 + band2 * 3.1) * shimmer + beat_pulse * 0.45
            if v < 0.0:
                v = 0.0
            elif v > n_col - 1.001:
                v = n_col - 1.001
            i0 = int(v)
            idx = i0 + 1 if (v - i0) > BAYER4[by, x & 3] and i0 + 1 < n_col else i0
            buf[y, x, 0] = pal[idx, 0]
            buf[y, x, 1] = pal[idx, 1]
            buf[y, x, 2] = pal[idx, 2]


@njit(cache=True)
def draw_crescent_moon(buf, cx, cy, radius, offset_x, offset_y, r, g, b):
    """True masked pixel crescent moon (lets dithered sky shine cleanly through the cutout!)."""
    h, w, _ = buf.shape
    rad = int(radius) + 1
    r2 = (radius + 0.35) ** 2
    br2 = (radius * 0.86) ** 2
    y0 = max(0, int(cy) - rad)
    y1 = min(h, int(cy) + rad + 1)
    x0 = max(0, int(cx) - rad)
    x1 = min(w, int(cx) + rad + 1)
    bx = cx + offset_x
    by = cy + offset_y
    for y in range(y0, y1):
        dy = y - cy
        bdy = y - by
        for x in range(x0, x1):
            dx = x - cx
            if dx * dx + dy * dy <= r2:
                bdx = x - bx
                if bdx * bdx + bdy * bdy > br2:
                    buf[y, x, 0] = r
                    buf[y, x, 1] = g
                    buf[y, x, 2] = b


@njit(cache=True)
def draw_ellipse_shadow(buf, cx, cy, rx, ry, r, g, b, alpha=0.5):
    """Flat translucent pixel ground shadow ellipse (for hovering/surfing sprites)."""
    h, w, _ = buf.shape
    y0 = max(0, int(cy - ry) - 1)
    y1 = min(h, int(cy + ry) + 2)
    x0 = max(0, int(cx - rx) - 1)
    x1 = min(w, int(cx + rx) + 2)
    inv_rx2 = 1.0 / max(1.0, rx * rx)
    inv_ry2 = 1.0 / max(1.0, ry * ry)
    inv_a = 1.0 - alpha
    for y in range(y0, y1):
        dy = y - cy
        ny2 = dy * dy * inv_ry2
        for x in range(x0, x1):
            dx = x - cx
            if dx * dx * inv_rx2 + ny2 <= 1.0:
                buf[y, x, 0] = _clamp_u8(buf[y, x, 0] * inv_a + r * alpha)
                buf[y, x, 1] = _clamp_u8(buf[y, x, 1] * inv_a + g * alpha)
                buf[y, x, 2] = _clamp_u8(buf[y, x, 2] * inv_a + b * alpha)


@njit(cache=True)
def draw_spotlight_cone(buf, x0, y0, x1, y1, half_w_end, r, g, b, strength=0.45):
    """Volumetric Bayer-dithered stage spotlight beam."""
    h, w, _ = buf.shape
    dx = x1 - x0
    dy = y1 - y0
    length2 = dx * dx + dy * dy + 1e-6
    min_y = max(0, int(min(y0, y1) - half_w_end))
    max_y = min(h, int(max(y0, y1) + half_w_end) + 1)
    min_x = max(0, int(min(x0, x1) - half_w_end))
    max_x = min(w, int(max(x0, x1) + half_w_end) + 1)
    for y in range(min_y, max_y):
        by = y & 3
        for x in range(min_x, max_x):
            px = x - x0
            py = y - y0
            proj = (px * dx + py * dy) / length2
            if proj < 0.0 or proj > 1.15:
                continue
            # Perpendicular distance to cone axis
            cx = x0 + proj * dx
            cy = y0 + proj * dy
            perp = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            cone_w = 2.5 + proj * half_w_end
            if perp < cone_w:
                edge = 1.0 - (perp / cone_w)
                falloff = edge * (1.0 - proj * 0.35) * strength
                if falloff > BAYER4[by, x & 3] * 0.55:
                    a = min(0.85, falloff)
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] + r * a)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] + g * a)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] + b * a)


@njit(cache=True)
def draw_dither_glow(buf, cx, cy, radius, r, g, b, intensity=0.85):
    """Crisp pixel-art additive radial glow with Bayer 4x4 falloff."""
    h, w, _ = buf.shape
    rad = int(radius) + 1
    y0 = max(0, int(cy) - rad)
    y1 = min(h, int(cy) + rad + 1)
    x0 = max(0, int(cx) - rad)
    x1 = min(w, int(cx) + rad + 1)
    inv_r = 1.0 / max(1.0, float(radius))
    for y in range(y0, y1):
        dy = y - cy
        by = y & 3
        for x in range(x0, x1):
            dx = x - cx
            d = math.sqrt(dx * dx + dy * dy) * inv_r
            if d < 1.0:
                fall = (1.0 - d) * (1.0 - d) * intensity
                if fall > BAYER4[by, x & 3] * 0.45:
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] + r * fall)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] + g * fall)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] + b * fall)


@njit(cache=True)
def put_pixel(buf, x, y, r, g, b):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        buf[y, x, 0] = r
        buf[y, x, 1] = g
        buf[y, x, 2] = b


@njit(cache=True)
def blend_pixel(buf, x, y, r, g, b, a):
    if 0 <= x < buf.shape[1] and 0 <= y < buf.shape[0]:
        inv = 1.0 - a
        buf[y, x, 0] = _clamp_u8(buf[y, x, 0] * inv + r * a)
        buf[y, x, 1] = _clamp_u8(buf[y, x, 1] * inv + g * a)
        buf[y, x, 2] = _clamp_u8(buf[y, x, 2] * inv + b * a)


@njit(cache=True)
def draw_rect(buf, x0, y0, x1, y1, r, g, b, alpha=1.0):
    h, w, _ = buf.shape
    ax0 = max(0, int(x0))
    ay0 = max(0, int(y0))
    ax1 = min(w, int(x1))
    ay1 = min(h, int(y1))
    if ax0 >= ax1 or ay0 >= ay1:
        return
    if alpha >= 0.99:
        for y in range(ay0, ay1):
            for x in range(ax0, ax1):
                buf[y, x, 0] = r
                buf[y, x, 1] = g
                buf[y, x, 2] = b
    else:
        inv = 1.0 - alpha
        for y in range(ay0, ay1):
            for x in range(ax0, ax1):
                buf[y, x, 0] = _clamp_u8(buf[y, x, 0] * inv + r * alpha)
                buf[y, x, 1] = _clamp_u8(buf[y, x, 1] * inv + g * alpha)
                buf[y, x, 2] = _clamp_u8(buf[y, x, 2] * inv + b * alpha)


@njit(cache=True)
def draw_rect_outline(buf, x0, y0, x1, y1, r, g, b, thickness=1):
    draw_rect(buf, x0, y0, x1, y0 + thickness, r, g, b, 1.0)
    draw_rect(buf, x0, y1 - thickness, x1, y1, r, g, b, 1.0)
    draw_rect(buf, x0, y0, x0 + thickness, y1, r, g, b, 1.0)
    draw_rect(buf, x1 - thickness, y0, x1, y1, r, g, b, 1.0)


@njit(cache=True)
def draw_line(buf, x0, y0, x1, y1, r, g, b, thickness=1):
    """Crisp Bresenham pixel line (with optional thickness)."""
    ix0, iy0, ix1, iy1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(ix1 - ix0)
    dy = -abs(iy1 - iy0)
    sx = 1 if ix0 < ix1 else -1
    sy = 1 if iy0 < iy1 else -1
    err = dx + dy
    h, w, _ = buf.shape
    half = thickness // 2
    while True:
        if thickness <= 1:
            if 0 <= ix0 < w and 0 <= iy0 < h:
                buf[iy0, ix0, 0] = r
                buf[iy0, ix0, 1] = g
                buf[iy0, ix0, 2] = b
        else:
            for oy in range(-half, thickness - half):
                py = iy0 + oy
                if 0 <= py < h:
                    for ox in range(-half, thickness - half):
                        px = ix0 + ox
                        if 0 <= px < w:
                            buf[py, px, 0] = r
                            buf[py, px, 1] = g
                            buf[py, px, 2] = b
        if ix0 == ix1 and iy0 == iy1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            ix0 += sx
        if e2 <= dx:
            err += dx
            iy0 += sy


@njit(cache=True)
def draw_circle(buf, cx, cy, radius, r, g, b, filled=True, outline_r=-1, outline_g=-1, outline_b=-1):
    """Crisp pixel circle with optional 1px dark outline."""
    h, w, _ = buf.shape
    rad = int(radius)
    if rad <= 0:
        put_pixel(buf, int(cx), int(cy), r, g, b)
        return
    icx, icy = int(cx), int(cy)
    r2 = (radius + 0.35) * (radius + 0.35)
    r_in2 = max(0.0, (radius - 0.9) * (radius - 0.9))
    y0 = max(0, icy - rad - 1)
    y1 = min(h, icy + rad + 2)
    x0 = max(0, icx - rad - 1)
    x1 = min(w, icx + rad + 2)
    has_outline = outline_r >= 0
    for y in range(y0, y1):
        dy = y - icy
        dy2 = dy * dy
        for x in range(x0, x1):
            dx = x - icx
            d2 = dx * dx + dy2
            if d2 <= r2:
                if has_outline and d2 >= r_in2:
                    buf[y, x, 0] = outline_r
                    buf[y, x, 1] = outline_g
                    buf[y, x, 2] = outline_b
                elif filled or d2 >= r_in2:
                    buf[y, x, 0] = r
                    buf[y, x, 1] = g
                    buf[y, x, 2] = b


@njit(cache=True)
def draw_star4(buf, cx, cy, size, r, g, b):
    """Iconic crisp 4-point pixel-art sparkle star ✦."""
    icx, icy, s = int(cx), int(cy), int(size)
    if s <= 1:
        put_pixel(buf, icx, icy, r, g, b)
        return
    for d in range(-s, s + 1):
        put_pixel(buf, icx + d, icy, r, g, b)
        put_pixel(buf, icx, icy + d, r, g, b)
    # Bright core diamond
    if s >= 3:
        put_pixel(buf, icx - 1, icy - 1, r, g, b)
        put_pixel(buf, icx + 1, icy - 1, r, g, b)
        put_pixel(buf, icx - 1, icy + 1, r, g, b)
        put_pixel(buf, icx + 1, icy + 1, r, g, b)
        put_pixel(buf, icx, icy, 255, 255, 255)


@njit(cache=True)
def draw_diamond(buf, cx, cy, rx, ry, r, g, b, outline_r=-1, outline_g=-1, outline_b=-1):
    """Crisp pixel diamond (♦ suit / sparkle / carnival motif)."""
    h, w, _ = buf.shape
    icx, icy = int(cx), int(cy)
    irx, iry = max(1, int(rx)), max(1, int(ry))
    y0 = max(0, icy - iry)
    y1 = min(h, icy + iry + 1)
    x0 = max(0, icx - irx)
    x1 = min(w, icx + irx + 1)
    for y in range(y0, y1):
        ny = abs(y - icy) / float(irx if iry == 0 else iry)
        for x in range(x0, x1):
            nx = abs(x - icx) / float(irx)
            s = nx + ny
            if s <= 1.0:
                if outline_r >= 0 and s > 0.82:
                    buf[y, x, 0] = outline_r
                    buf[y, x, 1] = outline_g
                    buf[y, x, 2] = outline_b
                else:
                    buf[y, x, 0] = r
                    buf[y, x, 1] = g
                    buf[y, x, 2] = b


@njit(cache=True)
def draw_filled_tri(buf, x0, y0, x1, y1, x2, y2, r, g, b):
    """Fast integer scanline filled triangle for crisp low-poly / 3D pixel meshes."""
    h, w, _ = buf.shape
    min_x = max(0, int(min(x0, min(x1, x2))))
    max_x = min(w - 1, int(max(x0, max(x1, x2))))
    min_y = max(0, int(min(y0, min(y1, y2))))
    max_y = min(h - 1, int(max(y0, max(y1, y2))))
    denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(denom) < 1e-4:
        return
    inv_d = 1.0 / denom
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            w0 = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) * inv_d
            w1 = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) * inv_d
            w2 = 1.0 - w0 - w1
            if w0 >= 0.0 and w1 >= 0.0 and w2 >= 0.0:
                buf[y, x, 0] = r
                buf[y, x, 1] = g
                buf[y, x, 2] = b


@njit(cache=True)
def blit_sprite(buf, sprite, cx, cy, scale_x=1.0, scale_y=1.0, flip_x=False,
                angle=0.0, tint_r=255, tint_g=255, tint_b=255, tint_mix=0.0,
                alpha=1.0, additive=False):
    """
    Crisp nearest-neighbor pixel sprite blitter supporting scale, flip, rotation,
    color flash/tint, and additive glow. sprite shape: (sh, sw, 4) RGBA uint8.
    """
    sh, sw, _ = sprite.shape
    h, w, _ = buf.shape
    if scale_x <= 0.01 or scale_y <= 0.01 or alpha <= 0.01:
        return
    half_w = sw * 0.5 * scale_x
    half_h = sh * 0.5 * scale_y
    if abs(angle) < 1e-4:
        x0 = max(0, int(cx - half_w))
        x1 = min(w, int(cx + half_w) + 1)
        y0 = max(0, int(cy - half_h))
        y1 = min(h, int(cy + half_h) + 1)
        inv_sx = 1.0 / scale_x
        inv_sy = 1.0 / scale_y
        for y in range(y0, y1):
            sy = int((y - (cy - half_h)) * inv_sy)
            if sy < 0 or sy >= sh:
                continue
            for x in range(x0, x1):
                sx = int((x - (cx - half_w)) * inv_sx)
                if flip_x:
                    sx = sw - 1 - sx
                if sx < 0 or sx >= sw:
                    continue
                sa = sprite[sy, sx, 3]
                if sa < 128:
                    continue
                sr = sprite[sy, sx, 0]
                sg = sprite[sy, sx, 1]
                sb = sprite[sy, sx, 2]
                if tint_mix > 0.0:
                    im = 1.0 - tint_mix
                    sr = int(sr * im + tint_r * tint_mix)
                    sg = int(sg * im + tint_g * tint_mix)
                    sb = int(sb * im + tint_b * tint_mix)
                if additive:
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] + sr * alpha)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] + sg * alpha)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] + sb * alpha)
                elif alpha >= 0.99:
                    buf[y, x, 0] = sr
                    buf[y, x, 1] = sg
                    buf[y, x, 2] = sb
                else:
                    ia = 1.0 - alpha
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] * ia + sr * alpha)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] * ia + sg * alpha)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] * ia + sb * alpha)
    else:
        cs = math.cos(-angle)
        sn = math.sin(-angle)
        rad = int(math.sqrt(half_w * half_w + half_h * half_h)) + 2
        x0 = max(0, int(cx) - rad)
        x1 = min(w, int(cx) + rad + 1)
        y0 = max(0, int(cy) - rad)
        y1 = min(h, int(cy) + rad + 1)
        inv_sx = 1.0 / scale_x
        inv_sy = 1.0 / scale_y
        for y in range(y0, y1):
            dy = y - cy
            for x in range(x0, x1):
                dx = x - cx
                rx = (dx * cs - dy * sn) * inv_sx + sw * 0.5
                ry = (dx * sn + dy * cs) * inv_sy + sh * 0.5
                sx = int(math.floor(rx))
                sy = int(math.floor(ry))
                if flip_x:
                    sx = sw - 1 - sx
                if sx < 0 or sx >= sw or sy < 0 or sy >= sh:
                    continue
                if sprite[sy, sx, 3] < 128:
                    continue
                sr = sprite[sy, sx, 0]
                sg = sprite[sy, sx, 1]
                sb = sprite[sy, sx, 2]
                if tint_mix > 0.0:
                    im = 1.0 - tint_mix
                    sr = int(sr * im + tint_r * tint_mix)
                    sg = int(sg * im + tint_g * tint_mix)
                    sb = int(sb * im + tint_b * tint_mix)
                if additive:
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] + sr * alpha)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] + sg * alpha)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] + sb * alpha)
                elif alpha >= 0.99:
                    buf[y, x, 0] = sr
                    buf[y, x, 1] = sg
                    buf[y, x, 2] = sb
                else:
                    ia = 1.0 - alpha
                    buf[y, x, 0] = _clamp_u8(buf[y, x, 0] * ia + sr * alpha)
                    buf[y, x, 1] = _clamp_u8(buf[y, x, 1] * ia + sg * alpha)
                    buf[y, x, 2] = _clamp_u8(buf[y, x, 2] * ia + sb * alpha)


@njit(parallel=True, cache=True)
def apply_digital_postfx(buf, shift_px=0, scanline_amt=0.05, flash_amt=0.0,
                         flash_r=255, flash_g=248, flash_b=235,
                         glitch_seed=0, glitch_amt=0.0, vignette=0.18):
    """
    Crisp digital pixel-art post-processing:
    - Discrete integer RGB pixel-shift (chromatic punch on beat drops!)
    - Horizontal pixel-slice digital glitch tears
    - Subtle CRT scanline rhythm + corner vignette
    - Beat flash overlay
    """
    h, w, _ = buf.shape
    src = buf.copy()
    for y in prange(h):
        # Optional horizontal glitch tear band
        tear = 0
        if glitch_amt > 0.01:
            band = (y // 6 + glitch_seed * 17) * 2654435761
            band = (band >> 16) & 255
            if band < int(glitch_amt * 75):
                tear = int(((band % 19) - 9) * (1.0 + glitch_amt * 2.5))

        scan = 1.0 - scanline_amt if (y & 1) == 1 else 1.0
        ny = (y / float(h) - 0.5) * 2.0
        ny2 = ny * ny

        for x in range(w):
            nx = (x / float(w) - 0.5) * 2.0
            vig = 1.0 - vignette * (nx * nx + ny2) * 0.45
            if vig < 0.55:
                vig = 0.55
            mul = scan * vig

            bx = x + tear
            rx = bx - shift_px
            gx = bx
            blx = bx + shift_px

            if rx < 0: rx = 0
            elif rx >= w: rx = w - 1
            if gx < 0: gx = 0
            elif gx >= w: gx = w - 1
            if blx < 0: blx = 0
            elif blx >= w: blx = w - 1

            r = src[y, rx, 0] * mul
            g = src[y, gx, 1] * mul
            b = src[y, blx, 2] * mul

            if flash_amt > 0.005:
                inv_f = 1.0 - flash_amt
                r = r * inv_f + flash_r * flash_amt
                g = g * inv_f + flash_g * flash_amt
                b = b * inv_f + flash_b * flash_amt

            buf[y, x, 0] = _clamp_u8(r)
            buf[y, x, 1] = _clamp_u8(g)
            buf[y, x, 2] = _clamp_u8(b)


@njit(parallel=True, cache=True)
def apply_mosaic_dissolve(buf, block_size):
    """Pixelate image into chunky digital blocks (used for crisp scene transitions)."""
    if block_size <= 1:
        return
    h, w, _ = buf.shape
    bs = int(block_size)
    src = buf.copy()
    for y in prange(h):
        sy = min(h - 1, (y // bs) * bs + bs // 2)
        for x in range(w):
            sx = min(w - 1, (x // bs) * bs + bs // 2)
            buf[y, x, 0] = src[sy, sx, 0]
            buf[y, x, 1] = src[sy, sx, 1]
            buf[y, x, 2] = src[sy, sx, 2]


@njit(parallel=True, cache=True)
def apply_iris_wipe(buf, cx, cy, radius, r=10, g=5, b=18):
    """Classic theatrical circular pixel iris open/close transition."""
    h, w, _ = buf.shape
    r2 = radius * radius
    for y in prange(h):
        dy = y - cy
        dy2 = dy * dy
        for x in range(w):
            dx = x - cx
            if dx * dx + dy2 > r2:
                buf[y, x, 0] = r
                buf[y, x, 1] = g
                buf[y, x, 2] = b


@njit(parallel=True, cache=True)
def apply_velvet_curtains(buf, close_amt, t=0.0):
    """
    Sumptuous crimson-velvet pixel theater curtains with vertical folds,
    Bayer-dithered shading, and golden pixel tassel trim!
    close_amt: 0.0 (fully open) -> 1.0 (fully closed at center).
    """
    if close_amt <= 0.005:
        return
    h, w, _ = buf.shape
    half_w = w * 0.5
    edge = int(half_w * close_amt)
    for y in prange(h):
        by = y & 3
        sway = int(math.sin(y * 0.03 + t * 2.2) * 3.0 * (1.0 - close_amt * 0.7))
        # Left curtain
        lx_end = min(w, edge + sway + 6)
        for x in range(0, max(0, lx_end)):
            dist_edge = lx_end - x
            # Vertical velvet pleats
            pleat = 0.5 + 0.5 * math.sin((x - lx_end) * 0.28 + math.sin(y * 0.02) * 0.4)
            if dist_edge <= 3:
                # Golden brocade hem
                buf[y, x, 0] = 255
                buf[y, x, 1] = 212 if ((y + x) & 3) else 160
                buf[y, x, 2] = 96
            elif dist_edge <= 5:
                buf[y, x, 0] = 68
                buf[y, x, 1] = 10
                buf[y, x, 2] = 32
            else:
                v = pleat * 3.0
                i0 = int(v)
                shade = i0 + 1 if (v - i0) > BAYER4[by, x & 3] else i0
                if shade <= 0:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 74, 10, 34
                elif shade == 1:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 128, 16, 44
                elif shade == 2:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 186, 24, 56
                else:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 228, 48, 76

        # Right curtain (mirror)
        rx_start = max(0, w - edge - sway - 6)
        for x in range(rx_start, w):
            dist_edge = x - rx_start
            pleat = 0.5 + 0.5 * math.sin((x - rx_start) * 0.28 - math.sin(y * 0.02) * 0.4)
            if dist_edge <= 3:
                buf[y, x, 0] = 255
                buf[y, x, 1] = 212 if ((y + x) & 3) else 160
                buf[y, x, 2] = 96
            elif dist_edge <= 5:
                buf[y, x, 0] = 68
                buf[y, x, 1] = 10
                buf[y, x, 2] = 32
            else:
                v = pleat * 3.0
                i0 = int(v)
                shade = i0 + 1 if (v - i0) > BAYER4[by, x & 3] else i0
                if shade <= 0:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 74, 10, 34
                elif shade == 1:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 128, 16, 44
                elif shade == 2:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 186, 24, 56
                else:
                    buf[y, x, 0], buf[y, x, 1], buf[y, x, 2] = 228, 48, 76


@njit(cache=True)
def draw_ribbon_trail(buf, xs, ys, widths, r1, g1, b1, r2, g2, b2, checkered=True):
    """Draw flowing checkered or glowing pixel silk ribbon along a polyline."""
    n = len(xs)
    for i in range(n - 1):
        x0, y0 = xs[i], ys[i]
        x1, y1 = xs[i + 1], ys[i + 1]
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        w_cur = max(1, int(widths[i]))
        for s in range(steps + 1):
            f = s / float(steps)
            px = int(x0 + (x1 - x0) * f)
            py = int(y0 + (y1 - y0) * f)
            for oy in range(-w_cur, w_cur + 1):
                for ox in range(-w_cur // 2, w_cur // 2 + 1):
                    xx, yy = px + ox, py + oy
                    if 0 <= xx < buf.shape[1] and 0 <= yy < buf.shape[0]:
                        if checkered and (((i + (oy // 2)) & 1) == 1):
                            buf[yy, xx, 0] = r2
                            buf[yy, xx, 1] = g2
                            buf[yy, xx, 2] = b2
                        else:
                            buf[yy, xx, 0] = r1
                            buf[yy, xx, 1] = g1
                            buf[yy, xx, 2] = b1
