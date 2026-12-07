"""
All 13 Synchronized Digital Pixel-Art Acts for 《无中生有 Ex Nihilo》 MV.
Every scene is 100% deterministic from frame time `t` and precomputed audio features,
allowing instant keyframe previews and blazing multi-core parallel full-MV rendering.
"""
import math
import numpy as np
from pixel_core import (
    W, H, PALETTES, BAYER4,
    fill_dither_vertical, fill_dither_radial, draw_mode7_checkered_floor,
    draw_vortex_tunnel, draw_spiral_galaxy_bg, draw_aurora_sky,
    draw_crescent_moon, draw_ellipse_shadow,
    draw_spotlight_cone, draw_dither_glow, put_pixel, blend_pixel,
    draw_rect, draw_rect_outline, draw_line, draw_circle, draw_star4,
    draw_diamond, draw_filled_tri, blit_sprite, apply_digital_postfx,
    apply_mosaic_dissolve, apply_iris_wipe, apply_velvet_curtains,
    draw_ribbon_trail,
)
from sprites import SPRITES, draw_spinning_card, draw_magician, draw_marionette
from typography import draw_pixel_text, draw_lyric_bar, draw_digital_hud
from audio_analyzer import get_active_lyric, BEAT_PERIOD


# Deterministic pseudo-random table so particles are 100% reproducible across cores
_RNG = np.random.default_rng(20261128)
STAR_X = _RNG.uniform(0, W, 240).astype(np.float32)
STAR_Y = _RNG.uniform(0, H, 240).astype(np.float32)
STAR_Z = _RNG.uniform(0.15, 1.0, 240).astype(np.float32)
STAR_P = _RNG.uniform(0, 6.283, 240).astype(np.float32)

SHARD_ANG = _RNG.uniform(0, 6.283, 140).astype(np.float32)
SHARD_SPD = _RNG.uniform(22.0, 145.0, 140).astype(np.float32)
SHARD_SZ  = _RNG.integers(1, 5, 140)
SHARD_COL = _RNG.integers(0, 6, 140)

CONFETTI_X = _RNG.uniform(0, W, 110).astype(np.float32)
CONFETTI_Y = _RNG.uniform(0, H, 110).astype(np.float32)
CONFETTI_S = _RNG.uniform(18.0, 52.0, 110).astype(np.float32)
CONFETTI_P = _RNG.uniform(0, 6.283, 110).astype(np.float32)

# Precomputed city skyline building heights & window patterns (for Acts 2, 3, 6, 11)
BLDG_H = _RNG.integers(28, 108, 40)
BLDG_W = _RNG.integers(14, 28, 40)
BLDG_WIN = _RNG.random((40, 20, 8))

FIREWORK_PAL = [
    (255, 68, 116),   # crimson rose
    (255, 224, 102),  # imperial gold
    (64, 240, 255),   # electric cyan
    (255, 112, 224),  # hot magenta
    (118, 255, 198),  # mint star
    (255, 248, 232),  # pearl white
]


def _clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _ease_out(x):
    x = _clamp01(x)
    return 1.0 - (1.0 - x) * (1.0 - x)


def _ease_in_out(x):
    x = _clamp01(x)
    return x * x * (3.0 - 2.0 * x)


# ---------------------------------------------------------------------------
# REUSABLE SCENIC BUILDING BLOCKS (Pixel Art Architecture, Fireworks, 3D, etc.)
# ---------------------------------------------------------------------------
def _draw_twinkle_stars(buf, t, count=110, y_max=220, drift_x=0.0, drift_y=0.0, bright=1.0):
    for i in range(count):
        sx = (STAR_X[i] + t * drift_x * STAR_Z[i]) % W
        sy = (STAR_Y[i] + t * drift_y * STAR_Z[i]) % y_max
        tw = 0.5 + 0.5 * math.sin(t * (2.5 + STAR_Z[i] * 4.0) + STAR_P[i])
        if tw * bright < 0.28:
            continue
        col = FIREWORK_PAL[i % 6] if (i % 5 == 0) else (255, 248, 228)
        if STAR_Z[i] > 0.78 and tw > 0.72:
            draw_star4(buf, sx, sy, 2 if tw < 0.9 else 3, col[0], col[1], col[2])
        else:
            put_pixel(buf, int(sx), int(sy),
                      int(col[0] * min(1.0, tw * bright)),
                      int(col[1] * min(1.0, tw * bright)),
                      int(col[2] * min(1.0, tw * bright)))


def _draw_pixel_firework(buf, cx, cy, age, seed_idx=0, scale=1.0):
    """Crisp multi-ring pixel-art firework burst with trailing ember dots."""
    if age < 0.0 or age > 1.35:
        return
    p = age / 1.35
    rad = _ease_out(min(1.0, age / 0.85)) * 46.0 * scale
    fade = 1.0 - max(0.0, (p - 0.55) / 0.45)
    c1 = FIREWORK_PAL[seed_idx % 6]
    c2 = FIREWORK_PAL[(seed_idx + 2) % 6]
    if age < 0.14:
        draw_dither_glow(buf, cx, cy, 20.0 * scale * (1.0 - age * 5.0), 255, 250, 220, 0.75)

    n_spokes = 16
    for k in range(n_spokes):
        ang = (k / float(n_spokes)) * 6.28318 + seed_idx * 0.37
        # Gravity droop on tips
        gx = math.cos(ang) * rad
        gy = math.sin(ang) * rad + age * age * 14.0 * scale
        px = cx + gx
        py = cy + gy
        # 3-dot trailing spark tail
        for tr in range(3):
            f_tr = max(0.0, 1.0 - tr * 0.16)
            tx = cx + math.cos(ang) * rad * f_tr
            ty = cy + math.sin(ang) * rad * f_tr + (age * f_tr) ** 2 * 14.0 * scale
            col = c1 if tr == 0 else c2
            m = fade * (1.0 - tr * 0.28)
            if m > 0.12:
                r, g, b = int(col[0] * m), int(col[1] * m), int(col[2] * m)
                if tr == 0 and fade > 0.5:
                    draw_star4(buf, tx, ty, 2 if (k & 1) == 0 else 1, r, g, b)
                else:
                    put_pixel(buf, int(tx), int(ty), r, g, b)
    # Inner secondary ring
    if age > 0.08:
        rad2 = rad * 0.52
        for k in range(10):
            ang = (k / 10.0) * 6.28318 + 0.31
            px = cx + math.cos(ang) * rad2
            py = cy + math.sin(ang) * rad2 + age * age * 8.0 * scale
            m = fade * 0.9
            if m > 0.15:
                put_pixel(buf, int(px), int(py), int(255 * m), int(244 * m), int(180 * m))


def _draw_3d_polyhedron(buf, cx, cy, radius, rx, ry, rz, edge_col, fill_col=None, glow_col=None):
    """Project & draw a crisp rotating 3D pixel octahedron/crystal."""
    verts = [
        (0, -1.25, 0), (0, 1.25, 0),
        (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)
    ]
    edges = [
        (0, 2), (0, 3), (0, 4), (0, 5),
        (1, 2), (1, 3), (1, 4), (1, 5),
        (2, 4), (4, 3), (3, 5), (5, 2)
    ]
    faces = [
        (0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2),
        (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5)
    ]
    cx_, sx_ = math.cos(rx), math.sin(rx)
    cy_, sy_ = math.cos(ry), math.sin(ry)
    cz_, sz_ = math.cos(rz), math.sin(rz)

    proj = []
    for vx, vy, vz in verts:
        # Rotate Y
        x1 = vx * cy_ - vz * sy_
        z1 = vx * sy_ + vz * cy_
        y1 = vy
        # Rotate X
        y2 = y1 * cx_ - z1 * sx_
        z2 = y1 * sx_ + z1 * cx_
        x2 = x1
        # Rotate Z
        x3 = x2 * cz_ - y2 * sz_
        y3 = x2 * sz_ + y2 * cz_
        z3 = z2
        persp = 3.2 / (3.8 - z3)
        proj.append((cx + x3 * radius * persp, cy + y3 * radius * persp, z3))

    if glow_col is not None:
        draw_dither_glow(buf, cx, cy, radius * 1.45, glow_col[0], glow_col[1], glow_col[2], 0.45)

    if fill_col is not None:
        # Painter's sort visible faces
        flist = []
        for a, b, c in faces:
            pa, pb, pc = proj[a], proj[b], proj[c]
            cross = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
            if cross > 0:
                avg_z = (pa[2] + pb[2] + pc[2]) / 3.0
                flist.append((avg_z, pa, pb, pc))
        flist.sort(key=lambda item: item[0])
        for z_val, pa, pb, pc in flist:
            shade = _clamp01(0.55 + z_val * 0.35)
            draw_filled_tri(
                buf, pa[0], pa[1], pb[0], pb[1], pc[0], pc[1],
                int(fill_col[0] * shade), int(fill_col[1] * shade), int(fill_col[2] * shade)
            )

    for a, b in edges:
        draw_line(buf, proj[a][0], proj[a][1], proj[b][0], proj[b][1],
                  edge_col[0], edge_col[1], edge_col[2], 1)
    for px, py, _ in proj:
        draw_diamond(buf, px, py, 2, 2, 255, 250, 224)


def _draw_ferris_wheel(buf, cx, cy, rad, t, col_rim=(255, 208, 108), col_spoke=(170, 52, 92)):
    """Iconic pixel-art carnival Ferris Wheel rotating on the skyline!"""
    draw_circle(buf, cx, cy, rad, col_rim[0], col_rim[1], col_rim[2], filled=False)
    draw_circle(buf, cx, cy, rad * 0.72, col_spoke[0], col_spoke[1], col_spoke[2], filled=False)
    # Support A-frame legs
    draw_line(buf, cx, cy, cx - rad * 0.55, cy + rad * 1.25, 42, 14, 52, 2)
    draw_line(buf, cx, cy, cx + rad * 0.55, cy + rad * 1.25, 42, 14, 52, 2)
    n_cars = 12
    for i in range(n_cars):
        ang = t * 0.45 + (i / float(n_cars)) * 6.28318
        gx = cx + math.cos(ang) * rad
        gy = cy + math.sin(ang) * rad
        draw_line(buf, cx, cy, gx, gy, col_spoke[0], col_spoke[1], col_spoke[2], 1)
        car_col = FIREWORK_PAL[i % 4]
        draw_rect(buf, gx - 2, gy, gx + 3, gy + 4, car_col[0], car_col[1], car_col[2])
        put_pixel(buf, int(gx), int(gy + 1), 255, 250, 232)
    draw_circle(buf, cx, cy, 4, 255, 226, 128, True, 24, 10, 38)


def _draw_circus_tent(buf, cx, base_y, w_half, h_tent, stripe_c1, stripe_c2):
    """Classic striped crimson-ivory carnival tent pixel silhouette."""
    peak_y = base_y - h_tent
    n_stripes = 7
    for i in range(n_stripes):
        x0 = cx - w_half + (i / float(n_stripes)) * (w_half * 2)
        x1 = cx - w_half + ((i + 1) / float(n_stripes)) * (w_half * 2)
        c = stripe_c1 if (i & 1) == 0 else stripe_c2
        draw_filled_tri(buf, cx, peak_y, x0, base_y - h_tent * 0.35, x1, base_y - h_tent * 0.35, c[0], c[1], c[2])
        draw_rect(buf, x0, base_y - h_tent * 0.35, x1 + 1, base_y, int(c[0] * 0.8), int(c[1] * 0.8), int(c[2] * 0.8))
    # Pennant flag on peak
    draw_line(buf, cx, peak_y, cx, peak_y - 10, 255, 220, 110, 1)
    draw_filled_tri(buf, cx, peak_y - 10, cx + 10, peak_y - 7, cx, peak_y - 4, 255, 62, 104)


def _draw_sky_castle(buf, cx, base_y, scale=1.0, col_main=(56, 24, 92), col_hi=(255, 212, 118), alpha=1.0):
    """Fairytale pixel castle silhouette with spires, arches, and lit windows."""
    s = scale
    # Central keep + flanking towers
    towers = [
        (-42, 42, 16), (-22, 62, 16), (0, 82, 22), (22, 62, 16), (42, 42, 16)
    ]
    for tx, th, tw in towers:
        x0 = cx + (tx - tw * 0.5) * s
        x1 = cx + (tx + tw * 0.5) * s
        y0 = base_y - th * s
        draw_rect(buf, x0, y0, x1, base_y, col_main[0], col_main[1], col_main[2], alpha)
        # Pointed spire roof
        draw_filled_tri(
            buf, cx + tx * s, y0 - tw * 1.05 * s,
            x0 - 2 * s, y0, x1 + 2 * s, y0,
            int(col_main[0] * 1.4) % 255 if col_main[0] < 180 else 220,
            min(255, int(col_main[1] * 1.2 + 20)),
            min(255, int(col_main[2] * 1.2 + 30))
        )
        # Glowing castle windows
        for wy in range(int(y0 + 8 * s), int(base_y - 8 * s), max(6, int(11 * s))):
            draw_rect(buf, cx + tx * s - 2 * s, wy, cx + tx * s + 2 * s, wy + 4 * s,
                      col_hi[0], col_hi[1], col_hi[2], alpha)
        # Spire pennant star
        draw_star4(buf, cx + tx * s, y0 - tw * 1.08 * s, max(1, int(2 * s)), col_hi[0], col_hi[1], col_hi[2])


def _draw_confetti(buf, t, count=80, speed_mul=1.0, colors=None):
    cols = colors if colors is not None else FIREWORK_PAL
    for i in range(count):
        cy = (CONFETTI_Y[i] + t * CONFETTI_S[i] * speed_mul) % (H + 20) - 10
        cx = (CONFETTI_X[i] + math.sin(t * 2.4 + CONFETTI_P[i]) * 18.0) % W
        c = cols[i % len(cols)]
        flip = abs(math.cos(t * 5.0 + CONFETTI_P[i]))
        cw = 3 if flip > 0.45 else 1
        ch = 2 if (i & 1) == 0 else 3
        draw_rect(buf, cx, cy, cx + cw, cy + ch, c[0], c[1], c[2])


def _draw_pixel_cloud(buf, cx, cy, scale=1.0, top_c=(255, 248, 252), bot_c=(255, 178, 214), out_c=(112, 54, 152)):
    """Fluffy layered pixel-art cloud with bottom pastel shading."""
    s = scale
    puffs = [(-18, 4, 11), (-6, -2, 15), (10, 0, 13), (22, 5, 9), (0, 6, 12)]
    for ox, oy, r in puffs:
        draw_circle(buf, cx + ox * s, cy + oy * s, (r + 1.2) * s, out_c[0], out_c[1], out_c[2])
    for ox, oy, r in puffs:
        draw_circle(buf, cx + ox * s, cy + (oy + 1.5) * s, r * s, bot_c[0], bot_c[1], bot_c[2])
    for ox, oy, r in puffs:
        draw_circle(buf, cx + ox * s, cy + (oy - 1.2) * s, r * 0.85 * s, top_c[0], top_c[1], top_c[2])


def _draw_eq_tower(buf, x_center, base_y, width, max_h, spec_slice, c_bot, c_top):
    """Crisp segmented arcade equalizer bar tower."""
    n_segs = 14
    level = float(np.mean(spec_slice)) if len(spec_slice) > 0 else 0.0
    lit = int(min(n_segs, level * n_segs * 1.15))
    seg_h = max(2, int(max_h / n_segs) - 1)
    for s in range(n_segs):
        y1 = base_y - s * (seg_h + 1)
        y0 = y1 - seg_h
        f = s / float(n_segs - 1)
        if s < lit:
            r = int(c_bot[0] * (1 - f) + c_top[0] * f)
            g = int(c_bot[1] * (1 - f) + c_top[1] * f)
            b = int(c_bot[2] * (1 - f) + c_top[2] * f)
            draw_rect(buf, x_center - width // 2, y0, x_center + width // 2, y1, r, g, b)
        else:
            draw_rect(buf, x_center - width // 2, y0, x_center + width // 2, y1, 34, 18, 56, 0.55)


# ===========================================================================
# ACT 01 (0.00s - 8.50s): EX NIHILO — GENESIS FROM A SINGLE PIXEL
# ===========================================================================
def scene_01_genesis(buf, t, audio_f, intro_credits):
    bp = audio_f["beat_pulse"]
    # Pure digital void
    buf[:, :, 0] = 7
    buf[:, :, 1] = 4
    buf[:, :, 2] = 14

    cx, cy = 240, 128

    # Subtle digital coordinate grid materializing after 1.5s
    if t > 1.5:
        grid_a = _clamp01((t - 1.5) / 2.5) * 0.28
        for gx in range(0, W, 24):
            draw_line(buf, gx, 0, gx, H, int(64 * grid_a), int(34 * grid_a), int(108 * grid_a))
        for gy in range(0, H, 24):
            draw_line(buf, 0, gy, W, gy, int(64 * grid_a), int(34 * grid_a), int(108 * grid_a))

    # Stage 1 (0.0 - 1.5s): Blinking CRT prompt in pure void + intro credits boot-up
    if t < 1.5:
        if (int(t * 6.0) & 1) == 0:
            draw_rect(buf, cx - 2, cy - 3, cx + 2, cy + 3, 255, 224, 120)
    else:
        # Stage 2 (1.5s+): ONE GOLDEN PIXEL ignites & sends out shockwave rings!
        age1 = t - 1.5
        glow_r = min(130.0, age1 * 28.0 + bp * 16.0)
        fill_dither_radial(buf, PALETTES["void_gold"], cx, cy, max(12.0, glow_r * 1.45),
                           min(5.2, 2.0 + age1 * 0.55), 0.0, swirl=0.5, t=t)
        _draw_twinkle_stars(buf, t, count=int(min(130, age1 * 28)), y_max=H, bright=min(1.0, age1 / 3.0))

        # Expanding pixel rings on 1.5s and 5.0s pulses
        for pulse_t, col in ((1.5, (255, 212, 108)), (5.0, (255, 58, 108)), (7.2, (64, 238, 255))):
            if t >= pulse_t:
                dt = t - pulse_t
                if dt < 2.2:
                    rr = _ease_out(dt / 2.2) * 195.0
                    draw_circle(buf, cx, cy, rr, col[0], col[1], col[2], filled=False)
                    if rr > 14:
                        draw_circle(buf, cx, cy, rr - 6, col[0] // 2, col[1] // 2, col[2] // 2, filled=False)

        # Rotating 3D genesis diamond crystal unfolding at center
        crys_r = _ease_out(min(1.0, age1 / 1.8)) * (36.0 + bp * 8.0)
        _draw_3d_polyhedron(
            buf, cx, cy - 10, crys_r,
            rx=t * 0.9, ry=t * 1.4, rz=t * 0.5,
            edge_col=(255, 232, 138),
            fill_col=(188, 28, 66) if t > 4.9 else None,
            glow_col=(255, 178, 86)
        )

        # Orbiting 4 playing cards after 4.8s
        if t > 4.8:
            orbit_p = _ease_out((t - 4.8) / 1.4)
            for k in range(4):
                ang = t * 1.8 + k * 1.5708
                ox = cx + math.cos(ang) * 95.0 * orbit_p
                oy = cy - 8 + math.sin(ang) * 34.0 * orbit_p
                draw_spinning_card(buf, ox, oy, t, k * 1.1, scale=0.95 * orbit_p, suit_idx=k)

        # Giant iconic pixel title card appearing dramatically after 4.95s!
        if t > 4.95:
            tp = _ease_out((t - 4.95) / 0.85)
            draw_pixel_text(
                buf, "无  中  生  有", cx, 114, style="title_cn",
                top_col=(255, 252, 236), bot_col=(255, 198, 86),
                outline=(32, 8, 42), shadow=(148, 20, 56),
                reveal_prog=tp, alpha=tp
            )
            draw_pixel_text(
                buf, "E X   N I H I L O", cx, 146, style="title_en",
                top_col=(255, 96, 146), bot_col=(255, 224, 136),
                outline=(20, 6, 34), reveal_prog=tp, alpha=tp
            )
            draw_pixel_text(
                buf, "HOYO-MiX  feat.  當山みれい", cx, 166, style="cjk_12",
                top_col=(182, 240, 255), bot_col=(132, 188, 244),
                alpha=_clamp01((t - 5.4) / 0.6)
            )

        # Center genesis pixel sparkle
        draw_star4(buf, cx, cy - 10, int(4 + bp * 5), 255, 252, 232)

    # Boot-up terminal credits along bottom-left (lines 1-4 from LRC!)
    for idx, (ct, ctext) in enumerate(intro_credits[:4]):
        if t >= ct and t < 7.8:
            a = _clamp01((t - ct) / 0.45) * _clamp01((7.8 - t) / 0.6)
            draw_pixel_text(
                buf, f"> {ctext}", 14, 202 + idx * 14, style="cjk_12",
                top_col=(228, 214, 246), bot_col=(162, 144, 198),
                align="left", reveal_prog=_clamp01((t - ct) / 0.65), alpha=a
            )

    # Pre-drop converging light rays (7.8s - 8.5s)
    if t > 7.75:
        p = (t - 7.75) / 0.75
        for k in range(16):
            ang = k * 0.3927 + t * 3.0
            r0 = max(2.0, (1.0 - p) * 180.0)
            r1 = r0 + 48.0
            draw_line(buf, cx + math.cos(ang) * r0, cy + math.sin(ang) * r0,
                      cx + math.cos(ang) * r1, cy + math.sin(ang) * r1, 255, 242, 168, 2)
        draw_dither_glow(buf, cx, cy, 30.0 + p * 140.0, 255, 248, 224, p * 0.95)


# ===========================================================================
# ACT 02 (8.50s - 23.00s): OVERTURE — THE DIGITAL CARNIVAL EXPRESS
# ===========================================================================
def scene_02_carnival_overture(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    spec = audio_f["spectrum"]
    lt = t - 8.50
    horizon = 134 + int(math.sin(lt * 1.4) * 5)

    # 1. Lush crimson-twilight dithered sky
    fill_dither_vertical(buf, PALETTES["crimson_theater"], 0, horizon + 4, 0.2, 5.4, phase_x=lt * 0.8)
    _draw_twinkle_stars(buf, t, count=85, y_max=horizon - 8, drift_x=-8.0)

    # Giant radiant carnival moon with smiling Elation mask emblem!
    moon_x = 355 - int(lt * 3.5)
    moon_y = 58
    draw_dither_glow(buf, moon_x, moon_y, 52 + bp * 10, 255, 198, 96, 0.45)
    draw_circle(buf, moon_x, moon_y, 26, 255, 240, 178, True, 255, 204, 96)
    blit_sprite(buf, SPRITES["mask_wink" if (int(t * 2) % 4 == 0) else "mask_smile"],
                moon_x, moon_y, scale_x=1.25, scale_y=1.25, alpha=0.85)

    # 2. Far Parallax Carnival Skyline (Ferris Wheel + Striped Tents)
    _draw_ferris_wheel(buf, 108 + int(math.sin(lt * 0.4) * 14), horizon - 38, 36, t)
    for k in range(5):
        tx = ((k * 118 - lt * 18.0) % (W + 100)) - 50
        _draw_circus_tent(buf, tx, horizon + 2, 26, 36 + (k % 2) * 10, (196, 26, 62), (252, 240, 224))

    # 3. Mode-7 High-Speed Checkered Crimson-Ivory Highway (spacious crisp square tiles!)
    curve = math.sin(lt * 0.65) * 0.28
    draw_mode7_checkered_floor(
        buf, horizon, scroll_z=lt * 6.5, scroll_x=math.sin(lt * 0.9) * 1.6, tilt=0.0,
        c1_r=206, c1_g=28, c1_b=64,
        c2_r=248, c2_g=238, c2_b=226,
        fog_r=248, fog_g=118, fog_b=92,
        tile_scale=0.072, curve=curve, neon_grid=True
    )

    # Glowing horizon neon band
    draw_rect(buf, 0, horizon - 1, W, horizon + 2, 255, 232, 138, 0.85)

    # 4. Audio-reactive Neon Equalizer Towers flanking the carnival highway
    for side in (-1, 1):
        for i in range(4):
            bx = 240 + side * (112 + i * 28)
            _draw_eq_tower(
                buf, bx, horizon + 4 + i * 4, 14, 52 + i * 8,
                spec[i * 6:(i + 1) * 6],
                (236, 38, 102), (255, 234, 128)
            )

    # 5. Hero Magician surfing on a giant glowing playing card across the highway!
    surf_x = 240 + math.sin(lt * 1.55) * 78.0
    surf_y = 184 + math.sin(lt * 3.1) * 7.0
    surf_tilt = math.cos(lt * 1.55) * 0.16
    # Sleek translucent hovering ground shadow ellipse
    draw_ellipse_shadow(buf, surf_x, surf_y + 34, 26, 6, 28, 6, 36, 0.52)
    # Giant glowing surfboard playing card underneath her feet
    blit_sprite(buf, SPRITES["card_diamond"], surf_x, surf_y + 18,
                scale_x=2.6, scale_y=0.95, angle=surf_tilt)
    # Rainbow sparkle wake behind surfing card
    for k in range(14):
        wk = k / 14.0
        wx = surf_x - math.cos(lt * 1.55) * 16.0 - k * 4.5 + math.sin(t * 14 + k) * 4.0
        wy = surf_y + 20 + k * 2.2
        c = FIREWORK_PAL[k % 6]
        draw_star4(buf, wx, wy, 2 if k < 6 else 1, c[0], c[1], c[2])

    facing = 1 if math.cos(lt * 1.55) >= 0 else -1
    tip_x, tip_y = draw_magician(buf, surf_x, surf_y - 14, t, bp, scale=1.32, facing=facing, pose="surf")
    # Wand sparkle burst
    draw_star4(buf, tip_x + math.sin(t * 9) * 6, tip_y - 6, 2, 64, 240, 255)

    # 6. Foreground flying 3D spinning playing cards rushing past camera
    for k in range(6):
        z_cyc = ((lt * 0.85 + k * 0.167) % 1.0)
        side = -1 if (k & 1) == 0 else 1
        cx = 240 + side * (36 + z_cyc * 215)
        cy = horizon - 18 + (z_cyc - 0.35) * 115 + math.sin(t * 3 + k) * 14
        sc = 0.45 + z_cyc * 1.25
        draw_spinning_card(buf, cx, cy, t * 1.3, k * 1.4, scale=sc, suit_idx=k, tilt=side * 0.22)

    # Smooth iris close at end of Act 02 -> Act 03 (22.25s - 23.00s)
    if t > 22.25:
        p = _clamp01((t - 22.25) / 0.75)
        rad = (1.0 - _ease_in_out(p)) * 285.0
        apply_iris_wipe(buf, 240, 148, max(2.0, rad), 8, 9, 24)


# ===========================================================================
# ACT 03 (23.00s - 37.00s): VERSE 1A — WAKING TO FIRE & PAINTING COLORS!
# ===========================================================================
def scene_03_fire_to_color(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 23.00

    # Color paint-wave progress starts at 30.22s ("I reached for a burst of colors")
    # Sweeps diagonally across the entire screen from 30.22s -> 35.8s!
    color_prog = _clamp01((t - 30.20) / 4.8)
    # "till the black turns into white" high-key ivory bloom (34.6s -> 37.0s)
    white_prog = _clamp01((t - 34.60) / 2.2)

    # 1. Dual-world backdrop: Midnight Indigo Fire vs Vibrant Polychrome Pastel-Neon!
    fill_dither_vertical(buf, PALETTES["midnight_fire"], 0, H, 0.0, 2.8)
    _draw_twinkle_stars(buf, t, count=90, y_max=150, bright=0.85)

    # Diagonal colorized half (everything where x + y*0.65 < wave_pos turns into vivid rainbow art!)
    wave_edge = -80.0 + _ease_in_out(color_prog) * (W + H * 0.65 + 160.0)
    if color_prog > 0.01:
        # Paint luminous warm-pastel sky behind the paint wave!
        y_grid = np.arange(H, dtype=np.float32)[:, None]
        x_grid = np.arange(W, dtype=np.float32)[None, :]
        dist_wave = wave_edge - (x_grid + y_grid * 0.55) + np.sin(y_grid * 0.09 + t * 5.0) * 14.0
        mask_c = dist_wave > 0
        # Vibrant sky colors (candy cyan -> rose -> cream gold -> white!)
        sky_r = np.clip(95 + y_grid * 0.72 + white_prog * 140, 0, 255).astype(np.uint8)
        sky_g = np.clip(185 + np.sin(x_grid * 0.015 + t) * 35 + white_prog * 70, 0, 255).astype(np.uint8)
        sky_b = np.clip(245 - y_grid * 0.12 + white_prog * 10, 0, 255).astype(np.uint8)
        buf[:, :, 0] = np.where(mask_c, sky_r, buf[:, :, 0])
        buf[:, :, 1] = np.where(mask_c, sky_g, buf[:, :, 1])
        buf[:, :, 2] = np.where(mask_c, sky_b, buf[:, :, 2])

        # Sparkling rainbow leading paint brush ribbon right along the wave front!
        band = (dist_wave > -10) & (dist_wave <= 10)
        buf[band, 0] = 255
        buf[band, 1] = 236
        buf[band, 2] = 128
        band2 = (dist_wave > 10) & (dist_wave <= 20)
        buf[band2, 0] = 255
        buf[band2, 1] = 74
        buf[band2, 2] = 152

    # 2. Quiet Sleeping Pixel Cityscape -> Lights up & transforms into colorful wonderland!
    ground_y = 212
    bx = 0
    for i in range(24):
        bw = int(BLDG_W[i]) + 4
        bh = int(BLDG_H[i])
        y0 = ground_y - bh
        is_colored = (bx + bw * 0.5 + y0 * 0.55) < wave_edge
        # Distance from Magician's warm firelight at center
        d_fire = abs((bx + bw * 0.5) - 240)
        lit_by_fire = lt > (d_fire / 48.0)

        if is_colored:
            # Vibrant pastel-neon painted architecture!
            c_idx = i % 4
            b_cols = [(242, 74, 134), (72, 198, 246), (168, 96, 232), (255, 168, 92)]
            bc = b_cols[c_idx]
            if white_prog > 0.2:
                bc = tuple(int(c * (1 - white_prog * 0.5) + 250 * white_prog * 0.5) for c in bc)
            draw_rect(buf, bx, y0, bx + bw - 2, ground_y, bc[0], bc[1], bc[2])
            draw_rect_outline(buf, bx, y0, bx + bw - 2, ground_y, 68, 24, 96, 1)
        else:
            # Moody midnight indigo silhouette
            draw_rect(buf, bx, y0, bx + bw - 2, ground_y, 20, 24, 54)
            draw_rect_outline(buf, bx, y0, bx + bw - 2, ground_y, 38, 46, 88, 1)

        # Glowing pixel windows waking up progressively!
        for wy in range(y0 + 6, ground_y - 8, 9):
            for wx in range(bx + 4, bx + bw - 6, 6):
                seed = BLDG_WIN[i % 40, (wy // 9) % 20, (wx // 6) % 8]
                if seed > 0.42 and (lit_by_fire or is_colored):
                    wc = (255, 250, 232) if is_colored else (255, 208, 102)
                    draw_rect(buf, wx, wy, wx + 3, wy + 4, wc[0], wc[1], wc[2])
        bx += bw

    # Ground terrace
    g_col = (242, 232, 246) if color_prog > 0.65 else (26, 22, 48)
    draw_rect(buf, 0, ground_y, W, H, g_col[0], g_col[1], g_col[2])
    # Checkered terrace edge
    for cx_tile in range(0, W, 12):
        c_t = (255, 96, 148) if ((cx_tile // 12) & 1) == 0 else (255, 238, 178)
        if not ((cx_tile + ground_y * 0.55) < wave_edge):
            c_t = (62, 54, 96) if ((cx_tile // 12) & 1) == 0 else (38, 34, 68)
        draw_rect(buf, cx_tile, ground_y, cx_tile + 12, ground_y + 5, c_t[0], c_t[1], c_t[2])

    # 3. Gentle indigo pixel rain BEFORE color wave; colorful paint splashes & pixel flowers AFTER!
    for i in range(55):
        rx = (CONFETTI_X[i] - t * 28.0) % W
        ry = (CONFETTI_Y[i] + t * 145.0) % ground_y
        if (rx + ry * 0.55) > wave_edge:
            draw_line(buf, rx, ry, rx - 2, ry + 7, 102, 126, 186, 1)
        else:
            c = FIREWORK_PAL[i % 6]
            draw_star4(buf, rx, ry, 2 if (i % 3 == 0) else 1, c[0], c[1], c[2])

    # Blooming pixel flowers along terrace once painted
    if color_prog > 0.25:
        for k in range(14):
            fx = 22 + k * 34
            if (fx + ground_y * 0.55) < wave_edge:
                fc = FIREWORK_PAL[k % 5]
                stem_h = 8 + (k % 3) * 4
                draw_line(buf, fx, ground_y, fx, ground_y - stem_h, 66, 212, 138, 1)
                draw_circle(buf, fx, ground_y - stem_h, 3, fc[0], fc[1], fc[2], True)
                put_pixel(buf, fx, ground_y - stem_h, 255, 248, 170)

    # 4. Warm flickering Hearth Fire (23.0 - 30.8s)
    fire_x, fire_y = 240, 198
    if t < 31.8:
        fa = _clamp01((31.8 - t) / 1.2)
        draw_dither_glow(buf, fire_x, fire_y - 8, (58 + bp * 24) * fa, 255, 136, 56, 0.55 * fa)
        # Layered animated pixel flame tongues
        for layer, (rad, col) in enumerate([
            (11, (228, 52, 56)), (8, (255, 132, 48)), (5, (255, 218, 92)), (2.5, (255, 252, 224))
        ]):
            flicker_x = math.sin(t * (14.0 + layer * 4.0)) * (2.5 - layer * 0.4)
            flicker_h = (rad * 1.9 + math.cos(t * 18.0 + layer) * 2.5) * fa
            draw_filled_tri(
                buf, fire_x + flicker_x, fire_y - flicker_h - 4,
                fire_x - rad * fa, fire_y, fire_x + rad * fa, fire_y,
                col[0], col[1], col[2]
            )

    # 5. Hero Magician waking beside the fire, then sweeping her baton to paint the sky!
    if t < 30.2:
        # Standing gently beside firelight
        mx = 202
        my = 186
        draw_magician(buf, mx, my, t, bp, scale=1.35, facing=1, pose="dance" if t > 26.5 else "serene")
    else:
        # Leaping joyfully across the scene painting rainbow sparks!
        sweep = _ease_out((t - 30.2) / 3.5)
        mx = 202 + sweep * 68 + math.sin(t * 2.8) * 14
        my = 184 - math.sin(sweep * math.pi) * 32
        tx, ty = draw_magician(buf, mx, my, t, bp, scale=1.4, facing=1, pose="cast")
        # Flowing rainbow paintbrush trail from her baton!
        for k in range(18):
            ang = t * 4.5 - k * 0.22
            px = tx - k * 6.5 + math.sin(ang) * 9.0
            py = ty + math.cos(ang) * 11.0
            c = FIREWORK_PAL[k % 6]
            draw_circle(buf, px, py, max(1.0, 3.2 - k * 0.14), c[0], c[1], c[2])

    # Radiant white-cream inversion burst right on "till the black turns into white"!
    if white_prog > 0.05:
        draw_rect(buf, 0, 0, W, H, 255, 250, 244, white_prog * 0.85)


# ===========================================================================
# ACT 04 (37.00s - 51.00s): VERSE 1B — SWEET ILLUSION & SUGAR RAIN!
# ===========================================================================
def scene_04_sugar_illusion(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 37.00

    # 1. Lush Pastel Candy-Sky gradient (cotton candy pink -> sky cyan -> lemon cream)
    fill_dither_vertical(buf, PALETTES["candy_sky"], 0, H, 5.2, 2.3, phase_x=lt * 0.6)

    # 2. "turn the heavy world around" (40.5s - 43.2s): Dramatic Upside-Down World Flip!
    flip_p = _ease_in_out(_clamp01((t - 40.6) / 2.2))

    # Giant ornate pixel clock gears in the sky for "like tomorrow never never ever will arrive" (44.0s+)
    if t > 43.4:
        ck_a = _ease_out((t - 43.4) / 0.8)
        cx_c, cy_c = 240, 108
        r_clk = 62.0 * ck_a
        draw_dither_glow(buf, cx_c, cy_c, r_clk * 1.4, 255, 240, 168, 0.42 * ck_a)
        draw_circle(buf, cx_c, cy_c, r_clk, 255, 248, 232, False)
        draw_circle(buf, cx_c, cy_c, r_clk - 6, 255, 206, 102, False)
        # Roman tick marks around clock face
        for m in range(12):
            ang = m * 0.5236
            draw_line(buf,
                      cx_c + math.cos(ang) * (r_clk - 9), cy_c + math.sin(ang) * (r_clk - 9),
                      cx_c + math.cos(ang) * (r_clk - 2), cy_c + math.sin(ang) * (r_clk - 2),
                      255, 224, 118, 2)
        # Clock hands: tick forward -> FREEZE at 45.2s -> SPIN RAPIDLY BACKWARDS!
        if t < 45.2:
            h_ang = (t - 43.4) * 1.2 - 1.57
            m_ang = (t - 43.4) * 5.0 - 1.57
        else:
            bt = t - 45.2
            h_ang = 1.8 * 1.2 - 1.57 - bt * 4.5
            m_ang = 1.8 * 5.0 - 1.57 - bt * 18.0
        draw_line(buf, cx_c, cy_c, cx_c + math.cos(h_ang) * r_clk * 0.52,
                  cy_c + math.sin(h_ang) * r_clk * 0.52, 226, 42, 92, 3)
        draw_line(buf, cx_c, cy_c, cx_c + math.cos(m_ang) * r_clk * 0.78,
                  cy_c + math.sin(m_ang) * r_clk * 0.78, 62, 224, 255, 2)
        draw_circle(buf, cx_c, cy_c, 4, 255, 214, 96, True, 52, 24, 88)

    # 3. Floating Cotton Candy Clouds & Dessert Islands (with 180-deg world roll!)
    for k in range(6):
        cx = ((k * 96 + lt * (16.0 + (k % 2) * 8.0)) % (W + 100)) - 50
        cy = 52 + (k % 3) * 48 + math.sin(t * 2.0 + k) * 6.0
        _draw_pixel_cloud(buf, cx, cy, scale=0.85 + (k % 2) * 0.35)

    # Heavy shadowed city along bottom turns upside-down into floating pastel sweets!
    if flip_p < 0.98:
        inv_a = 1.0 - flip_p
        roll_y = int(H - 38 * inv_a)
        for i in range(16):
            bx = i * 32
            bh = 18 + (i * 13) % 28
            draw_rect(buf, bx, roll_y - int(bh * inv_a), bx + 28, H, 68, 38, 104, inv_a)
    # Floating pixel macarons & cupcakes rising smoothly on pastel cloud rafts!
    sweet_items = [
        (78, 178, "cupcake", 1.55),
        (164, 198, "macaron_pink", 1.5),
        (322, 192, "macaron_cyan", 1.5),
        (408, 172, "cupcake", 1.45),
        (122, 92, "macaron_cyan", 1.1),
        (366, 86, "macaron_pink", 1.1),
    ]
    for idx, (sx, sy, skey, sc) in enumerate(sweet_items):
        bob = math.sin(t * 3.2 + idx * 1.3) * 7.0
        # Dramatic flip swing during 40.6-42.8s
        y_pos = sy + bob - (1.0 - flip_p) * 14.0 if idx < 4 else sy + bob
        ang = flip_p * math.pi * 2.0 if (40.5 < t < 43.0) else math.sin(t * 2.0 + idx) * 0.14
        if idx < 4:
            _draw_pixel_cloud(buf, sx, y_pos + 16, scale=0.9)
        blit_sprite(buf, SPRITES[skey], sx, y_pos, scale_x=sc, scale_y=sc, angle=ang)

    # 4. Shimmering Diagonal Pixel Sugar-Crystal & Star-Candy Rain!
    for i in range(65):
        rx = (CONFETTI_X[i] - t * 34.0) % W
        ry = (CONFETTI_Y[i] + t * (62.0 + (i % 4) * 18.0)) % H
        if i % 5 == 0:
            blit_sprite(buf, SPRITES["star_candy"], rx, ry, scale_x=0.85, scale_y=0.85, angle=t * 2.5 + i)
        else:
            c = [(255, 252, 246), (255, 232, 146), (255, 148, 206), (144, 240, 255)][i % 4]
            draw_diamond(buf, rx, ry, 2, 2, c[0], c[1], c[2])

    # 5. Golden Pixel Butterflies fluttering from the reversed clock (45.2s+)
    if t > 44.8:
        for k in range(10):
            bt = t - 44.8
            ang = k * 0.628 + bt * 0.85
            rr = min(195.0, bt * 48.0 + k * 14.0)
            bf_x = 240 + math.cos(ang) * rr
            bf_y = 112 + math.sin(ang * 1.4) * rr * 0.48
            flap = SPRITES["butterfly_open"] if (int(t * 14 + k) & 1) == 0 else SPRITES["butterfly_shut"]
            blit_sprite(buf, flap, bf_x, bf_y, scale_x=1.25, scale_y=1.25, angle=math.cos(ang) * 0.25)

    # 6. Joyful Magician dancing atop a giant fluffy center cloud!
    mx = 240 + math.sin(lt * 1.8) * 32.0
    my = 166 + math.cos(lt * 2.6) * 6.0
    _draw_pixel_cloud(buf, mx, my + 24, scale=1.35)
    draw_magician(buf, mx, my, t, bp, scale=1.42, facing=1 if math.cos(lt * 1.8) >= 0 else -1, pose="dance")

    # White sugar-sparkle fade-in at 37.0s
    if lt < 0.7:
        draw_rect(buf, 0, 0, W, H, 255, 250, 244, (1.0 - lt / 0.7) * 0.85)


# ===========================================================================
# ACT 05 (51.00s - 65.15s): PRE-CHORUS 1 — BA EE YA EE ARCADE FEVER + LIGHT UP!
# ===========================================================================
def scene_05_ba_ee_ya_arcade(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    spec = audio_f["spectrum"]
    lt = t - 51.00

    # --- SPECIAL DRAMATIC DROP MOMENT: 63.00s - 65.15s ("It's time to light up!") ---
    if t >= 62.95:
        dt = t - 62.95
        p = _clamp01(dt / 2.20)
        # Pitch-dark theatrical stage with charging star-core!
        buf[:, :, 0] = 10
        buf[:, :, 1] = 5
        buf[:, :, 2] = 20

        # Burning cyber-fuse racing left -> center (0.0 -> 1.45s)
        fuse_p = _clamp01(dt / 1.45)
        fuse_x = int(40 + fuse_p * 200)
        draw_line(buf, fuse_x, 198, 240, 198, 96, 56, 128, 3)
        draw_line(buf, 40, 198, fuse_x, 198, 255, 196, 86, 2)
        draw_dither_glow(buf, fuse_x, 198, 18 + bp * 12, 255, 120, 62, 0.85)
        draw_star4(buf, fuse_x, 198, 5, 255, 252, 200)

        # Magician silhouette raising baton in spotlight!
        draw_spotlight_cone(buf, 240, -10, 240, 220, 72, 255, 212, 118, 0.34)
        draw_magician(buf, 240, 174, t, bp, scale=1.35, pose="cast", expr="wink")

        # Kinetic giant stacked pixel typography synced to vocal words!
        # 63.37 "It's time to light up!" / 时刻已到，点亮舞台！
        words = [
            (63.15, "IT'S", 46, (255, 250, 238), (255, 204, 112)),
            (63.50, "TIME TO", 74, (68, 238, 255), (146, 192, 255)),
            (63.95, "LIGHT UP!", 108, (255, 252, 168), (255, 68, 126)),
        ]
        for wt, wtxt, wy, tc, bc in words:
            if t >= wt:
                pop = _ease_out(min(1.0, (t - wt) / 0.16))
                sc = 2 if wtxt == "LIGHT UP!" else 1
                style = "en_22" if sc == 1 else "en_18"
                draw_pixel_text(
                    buf, wtxt, 240, int(wy - (1.0 - pop) * 14), style=style,
                    top_col=tc, bot_col=bc, outline=(24, 6, 38), shadow=(180, 24, 72),
                    scale=sc, alpha=pop
                )
        if t >= 63.35:
            zp = _ease_out(min(1.0, (t - 63.35) / 0.25))
            draw_pixel_text(
                buf, "时刻已到，点亮舞台！", 240, 234, style="cjk_16",
                top_col=(255, 248, 178), bot_col=(255, 118, 152),
                outline=(22, 6, 36), shadow=(120, 18, 56), alpha=zp
            )

        # Explosive white-gold detonation buildup (64.65s -> 65.15s)
        if t > 64.62:
            ep = _clamp01((t - 64.62) / 0.53)
            draw_dither_glow(buf, 240, 135, 20 + ep * 240, 255, 248, 212, 0.95)
            draw_rect(buf, 0, 0, W, H, 255, 252, 240, ep * ep * 0.92)
        return

    # --- 51.00s - 62.95s: HYPER-KINETIC RETRO POP-ART SPLIT-SCREEN COLLAGE ---
    bar = int(lt / (BEAT_PERIOD * 2.0))
    beat_i = int(lt / BEAT_PERIOD)

    # Diagonal checkered kinetic pop backdrop switching vibrant themes each bar!
    bg_pairs = [
        ((216, 28, 72), (38, 12, 68)),
        ((42, 18, 108), (242, 46, 138)),
        ((18, 116, 178), (28, 14, 64)),
        ((232, 92, 54), (66, 18, 86)),
    ]
    cA, cB = bg_pairs[bar % 4]
    y_idx = np.arange(H)[:, None]
    x_idx = np.arange(W)[None, :]
    chk = (((x_idx + int(lt * 70)) // 20) + ((y_idx + int(lt * 40)) // 20)) & 1
    buf[:, :, 0] = np.where(chk == 0, cA[0], cB[0])
    buf[:, :, 1] = np.where(chk == 0, cA[1], cB[1])
    buf[:, :, 2] = np.where(chk == 0, cA[2], cB[2])

    # Dynamic 3-Panel Comic / Arcade Split-Screen Grid (shifts geometry on bars!)
    split_x1 = 152 + int(math.sin(bar * 1.7) * 18)
    split_x2 = 328 + int(math.cos(bar * 1.3) * 18)

    # Left Panel: Spinning Playing Cards & Giant Smiling Mask
    draw_rect(buf, 10, 24, split_x1 - 4, 224, 22, 10, 44)
    draw_rect_outline(buf, 10, 24, split_x1 - 4, 224, 255, 214, 102, 2)
    mask_spr = SPRITES["mask_wink" if (beat_i & 1) == 1 else "mask_smile"]
    sc_m = 2.0 + bp * 0.45
    blit_sprite(buf, mask_spr, (10 + split_x1 - 4) // 2, 104, scale_x=sc_m, scale_y=sc_m,
                angle=math.sin(t * 5.0) * 0.18)
    draw_spinning_card(buf, 50, 176, t * 1.8, 0.0, scale=1.25, suit_idx=beat_i % 3)
    draw_spinning_card(buf, split_x1 - 42, 176, t * 1.8, 1.5, scale=1.25, suit_idx=(beat_i + 1) % 3)

    # Center Hero Panel: High-Contrast Spotlight + Magician Dancing Wildly!
    draw_rect(buf, split_x1 + 2, 18, split_x2 - 2, 230, 16, 8, 34)
    draw_rect_outline(buf, split_x1 + 2, 18, split_x2 - 2, 230, 62, 238, 255, 2)
    # Concentric arcade rhythm rings behind Magician
    for r_idx in range(4):
        rr = ((lt * 95.0 + r_idx * 28.0) % 92.0) + 12.0
        rc = FIREWORK_PAL[(r_idx + bar) % 6]
        draw_circle(buf, (split_x1 + split_x2) // 2, 128, rr, rc[0], rc[1], rc[2], filled=False)
    draw_magician(buf, (split_x1 + split_x2) // 2, 134, t, bp, scale=1.72,
                  facing=1 if (bar & 1) == 0 else -1, pose="dance", expr="wink" if (beat_i % 4 == 0) else "sing")

    # Right Panel: Live 16-Band Neon Spectrum + Bouncing Kinetic Pop Callouts!
    draw_rect(buf, split_x2 + 4, 24, W - 10, 224, 24, 10, 46)
    draw_rect_outline(buf, split_x2 + 4, 24, W - 10, 224, 255, 86, 162, 2)
    rx0 = split_x2 + 14
    rw = W - 24 - rx0
    for b in range(12):
        val = float(spec[min(31, b * 2 + 2)])
        bh = int(val * 110)
        bx = rx0 + int(b * (rw / 12.0))
        c = FIREWORK_PAL[b % 6]
        draw_rect(buf, bx, 212 - bh, bx + 6, 212, c[0], c[1], c[2])

    # Rhythmic Pop-Art Syllable Callouts ("BA!", "EE!", "YA!", "YEAH~") popping on beats!
    syllables = ["BA!", "EE!", "YA!", "EE!", "BA-BA!", "YEAH~", "★+1000", "ELATION!"]
    cur_syl = syllables[beat_i % len(syllables)]
    pop_s = 1.0 + bp * 0.25
    draw_pixel_text(
        buf, cur_syl, (split_x2 + W - 6) // 2, 66 - int(bp * 8), style="en_18",
        top_col=(255, 248, 152), bot_col=(255, 82, 156),
        wave_amp=1.8, wave_phase=t * 14.0
    )
    draw_pixel_text(
        buf, f"COMBO x{16 + beat_i * 4}", (split_x2 + W - 6) // 2, 98, style="en_11",
        top_col=(72, 244, 255), bot_col=(140, 255, 206)
    )


# ===========================================================================
# ACT 06 (65.15s - 82.80s): CHORUS 1 — GALAXY GLOWING SO BRIGHT!
# ===========================================================================
def scene_06_chorus1_galaxy(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 65.15

    # 3-phase continuous cosmic ascent!
    # Phase 1 (0.0-4.0s): World crumbling joyfully into floating tiles
    # Phase 2 (4.0-7.5s): Rocket ascent through star-streaks beyond the sky
    # Phase 3 (7.5-17.65s): Full 3D Spiral Galaxy + Fireworks + Smiling Constellation!
    gal_blend = _clamp01((lt - 3.0) / 3.5)

    # 1. Deep Cosmic Spiral Galaxy Backdrop!
    draw_spiral_galaxy_bg(
        buf, PALETTES["cosmic_galaxy"],
        cx=240 + int(math.sin(lt * 0.5) * 28),
        cy=118 + int(math.cos(lt * 0.4) * 14),
        t=lt, tilt_y=0.46 + 0.12 * math.sin(lt * 0.35), arms=3, beat_pulse=bp
    )

    # 2. Warp-speed vertical/radial streaking stars
    for i in range(130):
        ang = STAR_P[i] + STAR_X[i] * 0.01
        spd = 38.0 + STAR_Z[i] * 145.0
        dist = ((lt * spd + STAR_Y[i] * 2.0) % 260.0) + 8.0
        x0 = 240 + math.cos(ang) * dist
        y0 = 122 + math.sin(ang) * dist * 0.65
        streak = 4.0 + STAR_Z[i] * (16.0 if 3.2 < lt < 8.5 else 7.0)
        x1 = 240 + math.cos(ang) * (dist + streak)
        y1 = 122 + math.sin(ang) * (dist + streak) * 0.65
        c = FIREWORK_PAL[i % 6] if (i % 4 == 0) else (255, 248, 232)
        draw_line(buf, x0, y0, x1, y1, c[0], c[1], c[2], 1)

    # 3. Phase 1 ("all the world falls down tonight"): Playful anti-gravity falling checkered tiles & towers!
    if lt < 6.2:
        fall_p = lt / 6.2
        for k in range(14):
            tx = 20 + k * 34
            drop = (fall_p * fall_p) * (160 + (k % 5) * 45)
            ty = 178 + drop - math.sin(k * 1.1) * 22
            if ty < H + 30:
                c = (228, 36, 74) if (k & 1) == 0 else (252, 242, 224)
                draw_rect(buf, tx, ty, tx + 24, ty + 18, c[0], c[1], c[2])
                draw_rect_outline(buf, tx, ty, tx + 24, ty + 18, 24, 10, 38, 1)
                draw_diamond(buf, tx + 12, ty + 9, 4, 4, 255, 212, 102)

    # 4. Pixel Ringed Planet (Saturn of Elation) gliding on upper left!
    if lt > 4.5:
        pa = _ease_out((lt - 4.5) / 1.5)
        px, py = 86 + int(math.sin(lt * 0.5) * 14), 68
        # Back ring arc
        for deg in range(180, 360, 8):
            a = math.radians(deg)
            rx = px + math.cos(a) * 44 * pa
            ry = py + math.sin(a) * 12 * pa
            draw_rect(buf, rx - 1, ry - 1, rx + 2, ry + 1, 255, 208, 112)
        draw_circle(buf, px, py, 20 * pa, 244, 72, 126, True, 56, 18, 88)
        draw_circle(buf, px - 5 * pa, py - 5 * pa, 7 * pa, 255, 168, 198, True)
        # Front ring arc
        for deg in range(0, 180, 8):
            a = math.radians(deg)
            rx = px + math.cos(a) * 44 * pa
            ry = py + math.sin(a) * 12 * pa
            draw_rect(buf, rx - 1, ry - 1, rx + 2, ry + 2, 72, 238, 255)

    # 5. Smiling Elation Constellation tracing in the stars (10.5s+)
    if lt > 10.2:
        ca = _ease_out((lt - 10.2) / 1.2)
        cx_s, cy_s = 382, 74
        pts = [
            (cx_s - 28, cy_s - 8), (cx_s - 18, cy_s - 18), (cx_s - 8, cy_s - 8),   # left ^ eye
            (cx_s + 8, cy_s - 8), (cx_s + 18, cy_s - 18), (cx_s + 28, cy_s - 8),   # right ^ eye
            (cx_s - 22, cy_s + 10), (cx_s - 8, cy_s + 20), (cx_s + 8, cy_s + 20), (cx_s + 22, cy_s + 10)  # smile
        ]
        segs = [(0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9)]
        for a, b in segs:
            draw_line(buf, pts[a][0], pts[a][1], pts[b][0], pts[b][1],
                      int(255 * ca), int(236 * ca), int(146 * ca), 1)
        for ptx, pty in pts:
            draw_star4(buf, ptx, pty, 3 if bp > 0.5 else 2, 255, 250, 210)

    # 6. Beat-synced Pixel Fireworks blooming across the galaxy!
    fw_period = BEAT_PERIOD * 2.0
    for slot in range(4):
        k = int((lt + slot * 0.45) / fw_period)
        age = (lt + slot * 0.45) - k * fw_period
        fx = 75 + ((k * 137 + slot * 97) % 330)
        fy = 44 + ((k * 73 + slot * 53) % 108)
        _draw_pixel_firework(buf, fx, fy, age, seed_idx=k + slot, scale=0.95 + (slot % 2) * 0.28)

    # 7. Hero Magician soaring freely through stardust with glowing comet ribbons!
    mx = 240 + math.sin(lt * 1.45) * 92.0
    my = 148 + math.cos(lt * 2.1) * 26.0
    # Dual stardust wake ribbons
    n_tr = 16
    txs = np.zeros(n_tr, dtype=np.float32)
    tys = np.zeros(n_tr, dtype=np.float32)
    tws = np.zeros(n_tr, dtype=np.float32)
    for i in range(n_tr):
        ti = lt - i * 0.045
        txs[i] = 240 + math.sin(ti * 1.45) * 92.0
        tys[i] = 152 + math.cos(ti * 2.1) * 26.0 + math.sin(t * 9 - i) * 3.0
        tws[i] = max(1.0, 4.0 - i * 0.22)
    draw_ribbon_trail(buf, txs, tys, tws, 62, 238, 255, 255, 212, 108, checkered=True)

    facing = 1 if math.cos(lt * 1.45) >= 0 else -1
    draw_magician(buf, mx, my, t, bp, scale=1.36, facing=facing, pose="fly")

    # Opening impact flash from "IT'S TIME TO LIGHT UP!"
    if lt < 0.55:
        draw_rect(buf, 0, 0, W, H, 255, 252, 238, (1.0 - lt / 0.55) * 0.9)


# ===========================================================================
# ACT 07 (82.80s - 93.60s): POST-CHORUS 1 — ELATION_OS BRASS SYMPHONY!
# ===========================================================================
def scene_07_cyber_brass_os(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    spec = audio_f["spectrum"]
    wave = audio_f["waveform"]
    lt = t - 82.80

    # 1. Deep Cyber-Arcade OS Grid Backdrop
    fill_dither_vertical(buf, PALETTES["cyber_arcade"], 0, H, 0.0, 2.4)
    # Perspective cyber floor grid at bottom
    draw_mode7_checkered_floor(
        buf, 188, scroll_z=lt * 6.0, scroll_x=lt * 1.2, tilt=0.0,
        c1_r=26, c1_g=14, c1_b=64, c2_r=44, c2_g=18, c2_b=98,
        fog_r=28, fog_g=14, fog_b=64, tile_scale=0.18, neon_grid=True
    )

    def _draw_os_window(x0, y0, x1, y1, title, bar_col):
        # Drop shadow
        draw_rect(buf, x0 + 3, y0 + 3, x1 + 3, y1 + 3, 6, 3, 16, 0.8)
        # Window body
        draw_rect(buf, x0, y0, x1, y1, 14, 9, 32, 0.92)
        draw_rect_outline(buf, x0, y0, x1, y1, bar_col[0], bar_col[1], bar_col[2], 1)
        # Title bar
        draw_rect(buf, x0, y0, x1, y0 + 13, bar_col[0], bar_col[1], bar_col[2])
        draw_pixel_text(buf, title, x0 + 5, y0 + 7, style="en_11",
                        top_col=(18, 8, 34), bot_col=(18, 8, 34),
                        outline=(255, 250, 240), shadow=bar_col, align="left")
        # Retro close/min buttons
        draw_rect(buf, x1 - 10, y0 + 3, x1 - 4, y0 + 9, 255, 248, 232)

    # Window 1 (Top-Left): Live Oscilloscope Waveform [AUDIO_WAVE.EXE]
    p1 = _ease_out(min(1.0, lt / 0.45))
    if p1 > 0.1:
        _draw_os_window(14, 24, 178, 118, "AUDIO_WAVE.EXE", (62, 234, 255))
        mid_y = 78
        for i in range(63):
            xA = 20 + int(i * 152 / 63.0)
            xB = 20 + int((i + 1) * 152 / 63.0)
            yA = mid_y + int(np.clip(wave[i] * 58.0, -34, 34))
            yB = mid_y + int(np.clip(wave[i + 1] * 58.0, -34, 34))
            draw_line(buf, xA, yA, xB, yB, 114, 255, 198, 2)

    # Window 2 (Top-Right): 3D Spinning Crystal Prism [3D_ELATION.DAT]
    p2 = _ease_out(min(1.0, max(0.0, lt - 0.35) / 0.45))
    if p2 > 0.1:
        _draw_os_window(302, 24, 466, 134, "3D_ELATION.DAT", (255, 86, 168))
        _draw_3d_polyhedron(
            buf, 384, 86, 30 + bp * 9, rx=t * 1.6, ry=t * 2.1, rz=t * 0.7,
            edge_col=(255, 232, 136), fill_col=(228, 42, 128), glow_col=(255, 86, 168)
        )

    # Window 3 (Bottom-Left): 20-Band Brass Equalizer [BRASS_SYNC.SYS]
    p3 = _ease_out(min(1.0, max(0.0, lt - 0.7) / 0.45))
    if p3 > 0.1:
        _draw_os_window(14, 128, 172, 224, "BRASS_SYNC.SYS", (255, 212, 98))
        for b in range(18):
            val = float(spec[min(31, b + 2)])
            bh = max(2, int(val * 70))
            bx = 22 + b * 8
            c = FIREWORK_PAL[b % 6]
            draw_rect(buf, bx, 216 - bh, bx + 6, 216, c[0], c[1], c[2])

    # 2. Animated Gleaming Golden Brass Instruments (Saxophone & Trumpet) blasting soundwaves!
    sax_x, sax_y = 330, 184 - int(bp * 8)
    trp_x, trp_y = 414, 166 - int(bp * 10)
    # Soundwave rings emitting from brass bells
    for ring_i in range(3):
        rr = ((lt * 75.0 + ring_i * 22.0) % 66.0) + 6.0
        draw_circle(buf, trp_x - 24, trp_y, rr * 0.65, 255, 228, 118, filled=False)
    blit_sprite(buf, SPRITES["saxophone"], sax_x, sax_y, scale_x=2.1, scale_y=2.1,
                angle=math.sin(t * 7.1) * 0.16)
    blit_sprite(buf, SPRITES["trumpet"], trp_x, trp_y, scale_x=2.0, scale_y=2.0,
                flip_x=True, angle=-math.cos(t * 7.1) * 0.14)

    # Floating glowing pixel music notes streaming across screen
    for k in range(10):
        nx = ((trp_x - 16 - lt * 64.0 - k * 38.0) % (W + 40)) - 20
        ny = 148 + math.sin(t * 4.5 + k * 1.1) * 32.0
        blit_sprite(buf, SPRITES["music_note"], nx, ny, scale_x=1.2, scale_y=1.2)

    # 3. Center Magician grooving & conducting the brass section!
    draw_magician(buf, 236, 152, t, bp, scale=1.52, facing=1, pose="cast")

    # 4. Velvet Crimson Theater Curtain sweeping closed at 92.65s -> 93.60s!
    if t > 92.65:
        cp = _ease_in_out((t - 92.65) / 0.95)
        apply_velvet_curtains(buf, cp, t)


# ===========================================================================
# ACT 08 (93.60s - 107.50s): VERSE 2 — TWILIGHT SPELL & THE VELVET THEATER!
# ===========================================================================
def scene_08_twilight_theater(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 93.60

    # 1. Sumptuous Twilight Sunset Opera Sky
    fill_dither_vertical(buf, PALETTES["twilight_opera"], 0, 198, 0.2, 6.2, phase_x=lt * 0.4)
    _draw_twinkle_stars(buf, t, count=75, y_max=115, bright=0.9)

    # Giant amber-gold dusk crescent moon (true pixel cutout so dithered sky shines through!)
    draw_dither_glow(buf, 240, 96, 72 + bp * 12, 255, 178, 92, 0.40)
    draw_crescent_moon(buf, 240, 96, 34, 13, -7, 255, 240, 166)

    # 2. "making legends rise" (96.5s+): Golden Holographic Castles & Chess Legends ascending!
    rise_p = _ease_out(_clamp01((t - 96.2) / 3.4))
    if rise_p > 0.02:
        cast_y = int(236 - rise_p * 44)
        _draw_sky_castle(buf, 240, cast_y, scale=1.18, col_main=(74, 28, 104), col_hi=(255, 224, 128), alpha=0.88)
        # Flanking giant rising golden pixel Queen Chess Monoliths!
        for side in (-1, 1):
            qx = 240 + side * 124
            qy = 216 - rise_p * 52 + math.sin(t * 2.4 + side) * 5.0
            draw_dither_glow(buf, qx, qy, 26, 255, 208, 104, 0.35 * rise_p)
            blit_sprite(buf, SPRITES["chess_queen"], qx, qy, scale_x=2.3, scale_y=2.3, alpha=0.9 * rise_p)

    # 3. Grand Wooden Pixel Opera Stage Floor & Golden Footlights!
    stage_y = 192
    draw_mode7_checkered_floor(
        buf, stage_y, scroll_z=0.5, scroll_x=0.0, tilt=0.0,
        c1_r=82, c1_g=24, c1_b=54, c2_r=52, c2_g=14, c2_b=40,
        fog_r=148, fog_g=46, fog_b=78, tile_scale=0.068
    )
    draw_rect(buf, 0, stage_y - 2, W, stage_y + 1, 255, 212, 110)
    # Glowing footlight bulbs along stage edge
    for fx in range(24, W - 20, 36):
        draw_dither_glow(buf, fx, 232, 12 + bp * 5, 255, 214, 108, 0.45)
        draw_circle(buf, fx, 234, 3, 255, 246, 186, True, 56, 18, 42)

    # 4. Dual Volumetric Dithered Stage Spotlights!
    sway = math.sin(lt * 1.1) * 24.0
    draw_spotlight_cone(buf, 92, -10, 162 + sway, 210, 56, 255, 198, 108, 0.32)
    draw_spotlight_cone(buf, 388, -10, 318 - sway, 210, 56, 162, 196, 255, 0.30)

    # 5. Hero Magician (left) casting shimmering golden sparks toward the sleeping Marionette (right)!
    mx, my = 158, 174
    tx, ty = draw_magician(buf, mx, my, t, bp, scale=1.42, facing=1, pose="cast")

    # Introduce Co-Star: THE CLOCKWORK MARIONETTE hanging gracefully on strings!
    pup_a = _ease_out(_clamp01((t - 99.0) / 1.8))
    if pup_a > 0.02:
        px, py = 324, 162 - (1.0 - pup_a) * 65.0
        draw_marionette(buf, px, py, t, bp, scale=1.42, awake=0.0, strings_alpha=pup_a, facing=-1)
        # Golden stardust thread drifting from Magician's wand toward Marionette's heart!
        for k in range(12):
            u = ((lt * 0.7 + k / 12.0) % 1.0)
            sx = tx + (px - tx) * u
            sy = ty + (py - ty) * u - math.sin(u * math.pi) * 28.0 + math.sin(t * 7 + k) * 4.0
            draw_star4(buf, sx, sy, 2 if (k % 3 == 0) else 1, 255, 234, 134)

    # Rising golden dust motes
    for i in range(40):
        dx = (STAR_X[i] + math.sin(t * 1.6 + i) * 14.0) % W
        dy = (H - ((STAR_Y[i] + t * 24.0) % H))
        put_pixel(buf, int(dx), int(dy), 255, 232, 148)

    # 6. Crimson Velvet Curtains physically PARTING OPEN ("pulling back the velvet curtain")!
    # Stays framing the stage sides gracefully at 0.14 once open!
    open_p = _ease_in_out(_clamp01(lt / 2.6))
    curtain_amt = 1.0 - open_p * 0.86
    apply_velvet_curtains(buf, curtain_amt, t)
    # Ornate top velvet valance drape
    draw_rect(buf, 0, 0, W, 12, 128, 16, 44)
    draw_rect(buf, 0, 12, W, 14, 255, 212, 102)


# ===========================================================================
# ACT 09 (107.50s - 121.75s): PRE-CHORUS 2 — KALEIDOSCOPE VORTEX + LIGHT UP 2!
# ===========================================================================
def scene_09_vortex_prechorus2(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 107.50

    # --- DRAMATIC DROP HUSH 2: 119.45s - 121.75s ("It's time to light up!") ---
    if t >= 119.45:
        dt = t - 119.45
        p = _clamp01(dt / 2.30)
        buf[:, :, 0] = 9
        buf[:, :, 1] = 5
        buf[:, :, 2] = 22

        # Reaching hands choreography: Magician on left, Marionette on right approaching!
        sep = 84.0 - _ease_in_out(p) * 34.0
        draw_spotlight_cone(buf, 140, -10, 240 - sep, 210, 48, 255, 86, 142, 0.35)
        draw_spotlight_cone(buf, 340, -10, 240 + sep, 210, 48, 64, 234, 255, 0.35)
        draw_magician(buf, 240 - sep, 174, t, bp, scale=1.35, facing=1, pose="cast", expr="smile")
        draw_marionette(buf, 240 + sep, 170, t, bp, scale=1.35, awake=p * 0.45, strings_alpha=1.0, facing=-1)

        # Electric gold-cyan arc crackling between them!
        for k in range(10):
            u = k / 9.0
            ax = (240 - sep + 18) + u * (sep * 2 - 36)
            ay = 162 + math.sin(t * 24.0 + k * 2.1) * (6.0 * (1.0 - abs(u - 0.5) * 2.0))
            draw_star4(buf, ax, ay, 2 if (k & 1) == 0 else 1, 255, 244, 152)

        # Blazing kinetic title (bilingual!)
        if t >= 119.75:
            tp = _ease_out(min(1.0, (t - 119.75) / 0.25))
            draw_pixel_text(buf, "IT'S TIME TO", 240, 50, style="en_18",
                            top_col=(118, 244, 255), bot_col=(255, 248, 224), alpha=tp)
            draw_pixel_text(buf, "时刻已到，点亮舞台！", 240, 236, style="cjk_16",
                            top_col=(255, 248, 178), bot_col=(72, 238, 255),
                            outline=(22, 6, 36), shadow=(92, 14, 148), alpha=tp)
        if t >= 120.35:
            tp2 = _ease_out(min(1.0, (t - 120.35) / 0.22))
            draw_pixel_text(buf, "LIGHT UP!", 240, 86, style="en_22", scale=2,
                            top_col=(255, 252, 168), bot_col=(255, 58, 122),
                            shadow=(92, 14, 148), alpha=tp2)

        # Super-flash detonation right at 121.75s
        if t > 121.25:
            ep = _clamp01((t - 121.25) / 0.50)
            draw_dither_glow(buf, 240, 142, 30 + ep * 240, 255, 252, 232, 0.95)
            draw_rect(buf, 0, 0, W, H, 255, 252, 245, ep * ep * 0.94)
        return

    # --- 107.50s - 119.45s: HIGH-SPEED 3D RAYCASTED CHECKERED/KALEIDOSCOPE TUNNEL ---
    bar = int(lt / (BEAT_PERIOD * 2.0))
    pal_cycle = [
        PALETTES["crimson_theater"],
        PALETTES["cyber_arcade"],
        PALETTES["prismatic_finale"],
        PALETTES["cosmic_galaxy"],
    ]
    pal = pal_cycle[bar % 4]
    cx = 240 + int(math.sin(lt * 1.6) * 32)
    cy = 132 + int(math.cos(lt * 1.2) * 18)
    mode = 1 if (bar % 2 == 1) else 0
    draw_vortex_tunnel(buf, pal, t, cx, cy, twist=1.35 + bp * 0.5, speed=4.8, beat_pulse=bp, mode=mode)

    # Flying 3D playing cards & golden diamonds rocketing out of the vortex center!
    for k in range(10):
        z = (lt * 1.15 + k * 0.1) % 1.0
        ang = k * 0.6283 + lt * 1.1
        dist = 14.0 + (z * z) * 230.0
        px = cx + math.cos(ang) * dist
        py = cy + math.sin(ang) * dist * 0.72
        sc = 0.35 + z * 1.45
        if k % 3 == 0:
            blit_sprite(buf, SPRITES["mask_smile" if (k & 1) else "crown"], px, py, scale_x=sc, scale_y=sc, angle=ang * 0.4)
        else:
            draw_spinning_card(buf, px, py, t * 1.8, k, scale=sc, suit_idx=k)

    # Hero Magician zooming boldly down the kaleidoscope tunnel!
    mx = 240 + math.cos(lt * 2.2) * 44.0
    my = 152 + math.sin(lt * 3.0) * 18.0
    draw_magician(buf, mx, my, t, bp, scale=1.38, facing=1 if math.sin(lt * 2.2) <= 0 else -1, pose="fly")


# ===========================================================================
# ACT 10 (121.75s - 145.00s): CHORUS 2 — MARIONETTE AWAKENS & STAR COLLISION!
# ===========================================================================
def scene_10_chorus2_awakening(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 121.75

    # Sub-choreography milestones mapped to exact Chorus 2 lyrics!
    # 121.82: "Every motion turns the wonder into light"
    # 125.15: "Take my hand and make the puppet come alive" -> SNAP AT 126.25s!
    # 128.81: "Let the stars collide and shatter in the night" -> COLLISION AT 130.10s!
    # 132.54: "May all the elation live on and never die" -> STARLIGHT WALTZ + FIREWORKS!
    # 139.46: "Oh~oh~ The Elation never dies"

    # 1. Deep Starry Cosmic Theater Sky
    fill_dither_radial(buf, PALETTES["cosmic_galaxy"], 240, 126, 225, 3.2 + bp * 0.8, 0.0, swirl=0.6, t=t)
    _draw_twinkle_stars(buf, t, count=140, y_max=H, drift_x=6.0)

    # 2. Glowing Rainbow Elliptical Orbital Dance Floor Ring
    ring_cx, ring_cy = 240, 186
    for k in range(72):
        a = (k / 72.0) * 6.28318 + t * 0.7
        rx = ring_cx + math.cos(a) * 165.0
        ry = ring_cy + math.sin(a) * 32.0
        c = FIREWORK_PAL[k % 6]
        draw_rect(buf, rx - 1, ry - 1, rx + 2, ry + 1, c[0], c[1], c[2])

    # 3. Phase B/C: STAR COLLISION & CRYSTAL SHATTER (128.4s - 134.5s)!
    if 128.4 <= t <= 135.5:
        col_t = 130.05
        if t < col_t:
            ap = _ease_in_out((t - 128.4) / (col_t - 128.4))
            # Two massive luminous stars hurtling toward center!
            s1x = 24 + ap * 216
            s2x = 456 - ap * 216
            sy = 78
            draw_dither_glow(buf, s1x, sy, 46, 255, 68, 108, 0.78)
            draw_circle(buf, s1x, sy, 16, 255, 224, 118, True, 255, 72, 116)
            draw_star4(buf, s1x, sy, 12, 255, 252, 228)

            draw_dither_glow(buf, s2x, sy, 46, 62, 234, 255, 0.78)
            draw_circle(buf, s2x, sy, 16, 178, 248, 255, True, 62, 234, 255)
            draw_star4(buf, s2x, sy, 12, 255, 252, 255)
        else:
            # SHATTER EXPLOSION INTO 140 GLITTERING RAINBOW PIXEL CRYSTAL SHARDS!
            dt_sh = t - col_t
            fade = _clamp01(1.0 - dt_sh / 5.2)
            # Expanding shockwave rings
            if dt_sh < 1.6:
                rr = _ease_out(dt_sh / 1.6) * 230.0
                draw_circle(buf, 240, 78, rr, 255, 244, 152, filled=False)
                draw_circle(buf, 240, 78, rr * 0.76, 68, 238, 255, filled=False)
            for i in range(125):
                dist = dt_sh * SHARD_SPD[i]
                sx = 240 + math.cos(SHARD_ANG[i]) * dist
                sy = 78 + math.sin(SHARD_ANG[i]) * dist * 0.72 + dt_sh * dt_sh * 18.0
                if 0 <= sx < W and 0 <= sy < H:
                    c = FIREWORK_PAL[SHARD_COL[i]]
                    sz = int(SHARD_SZ[i])
                    if sz >= 3 and fade > 0.4:
                        draw_diamond(buf, sx, sy, sz, sz, int(c[0] * fade), int(c[1] * fade), int(c[2] * fade))
                    else:
                        draw_star4(buf, sx, sy, max(1, sz - 1), int(c[0] * fade), int(c[1] * fade), int(c[2] * fade))

    # 4. Grand Fireworks & Confetti after awakening (132.5s+)
    if t > 132.2:
        fw_p = BEAT_PERIOD * 2.0
        for slot in range(3):
            k = int((lt + slot * 0.6) / fw_p)
            age = (lt + slot * 0.6) - k * fw_p
            fx = 68 + ((k * 149 + slot * 113) % 344)
            fy = 38 + ((k * 61 + slot * 41) % 86)
            _draw_pixel_firework(buf, fx, fy, age, seed_idx=k + slot * 2, scale=1.05)

    # 5. Character Choreography: Touching Hands -> Awakening -> Synchronized Starlight Waltz!
    awake_t = 126.20
    if t < awake_t:
        # Approaching each other across the luminous orbital ring
        ap = _ease_in_out(_clamp01((t - 122.0) / (awake_t - 122.0)))
        mx = 112 + ap * 96
        px = 368 - ap * 96
        my, py = 166, 162
        tx, ty = draw_magician(buf, mx, my, t, bp, scale=1.45, facing=1, pose="cast")
        draw_marionette(buf, px, py, t, bp, scale=1.45, awake=ap * 0.35, strings_alpha=1.0, facing=-1)
        # Luminous arc of motion behind Magician
        for k in range(14):
            ang = t * 5.0 - k * 0.25
            draw_star4(buf, tx - k * 6, ty + math.sin(ang) * 14, 2 if k < 6 else 1, 255, 236, 138)
    else:
        dt_aw = t - awake_t
        # Shockwave snap severing puppet strings!
        if dt_aw < 1.1:
            rr = _ease_out(dt_aw / 1.1) * 175.0
            draw_circle(buf, 240, 158, rr, 255, 224, 108, filled=False)
            draw_circle(buf, 240, 158, rr * 0.8, 62, 238, 255, filled=False)
            # Snapped string sparks flying upward!
            for s_i in range(16):
                ang = -1.57 + (s_i - 7.5) * 0.18
                sx = 256 + math.cos(ang) * dt_aw * 110.0
                sy = 148 + math.sin(ang) * dt_aw * 110.0
                draw_star4(buf, sx, sy, 2, 255, 244, 156)

        # Joyful synchronized waltz orbiting together!
        waltz_r = 46.0 + math.sin(dt_aw * 1.4) * 24.0
        mx = 240 - math.cos(dt_aw * 1.2) * waltz_r
        my = 162 + math.sin(dt_aw * 2.4) * 12.0
        px = 240 + math.cos(dt_aw * 1.2) * waltz_r
        py = 162 - math.sin(dt_aw * 2.4) * 12.0
        draw_magician(buf, mx, my, t, bp, scale=1.42, facing=1 if mx < px else -1, pose="dance")
        draw_marionette(buf, px, py, t, bp, scale=1.42, awake=1.0, strings_alpha=0.0, facing=-1 if mx < px else 1)
        # Glowing golden star bond connecting their joined hands when close!
        if abs(mx - px) < 76:
            draw_line(buf, mx, my - 2, px, py - 2, 255, 244, 156, 2)
            draw_star4(buf, (mx + px) * 0.5, (my + py) * 0.5 - 2, 4 + int(bp * 3), 255, 252, 220)

    # 6. Triumphant Bilingual Banner on "The Elation never dies" (140.8s - 144.8s)
    if 140.8 <= t <= 144.8:
        ba = _clamp01((t - 140.8) / 0.35) * _clamp01((144.8 - t) / 0.4)
        draw_pixel_text(
            buf, "★ 欢 愉 永 不 落 幕 ★", 240, 38, style="cjk_16",
            top_col=(255, 252, 186), bot_col=(255, 198, 92),
            wave_amp=1.2, wave_phase=t * 8.0, alpha=ba
        )
        draw_pixel_text(
            buf, "THE ELATION NEVER DIES", 240, 58, style="en_12",
            top_col=(118, 244, 255), bot_col=(255, 108, 178),
            alpha=ba
        )

    # Entry detonation flash (121.75s) & Collision flash (130.05s)
    if lt < 0.45:
        draw_rect(buf, 0, 0, W, H, 255, 252, 242, (1.0 - lt / 0.45) * 0.88)
    if 130.02 <= t <= 130.45:
        draw_rect(buf, 0, 0, W, H, 255, 250, 224, (1.0 - (t - 130.02) / 0.43) * 0.78)


# ===========================================================================
# ACT 11 (145.00s - 164.05s): BRIDGE — CYBER-PARADE RUN -> THE SILENT BREATH!
# ===========================================================================
def scene_11_bridge_parade_and_breath(buf, t, audio_f):
    bp = audio_f["beat_pulse"]

    # --- PART B (157.50s - 164.05s): THE BREATH BEFORE SUPERNOVA (Pure Cinema!) ---
    if t >= 157.50:
        dt = t - 157.50
        sw = _clamp01((t - 162.15) / 1.90)  # Swell from 162.15s -> 164.05s!
        # Ultra-serene deep indigo starry snowglobe void
        fill_dither_radial(buf, PALETTES["void_gold"], 240, 128, 210,
                           2.2 + sw * 4.2, 0.0, swirl=0.25, t=t)
        _draw_twinkle_stars(buf, t, count=145, y_max=H, drift_y=-4.0, bright=0.92)

        # Delicate celestial snowglobe astrolabe halo framing our quiet hero
        draw_circle(buf, 240, 132, 82 + sw * 18, 126, 74, 152, filled=False)
        draw_circle(buf, 240, 132, 74 + sw * 14, 255, 206, 108, filled=False)
        for k in range(8):
            a = k * 0.7854 + dt * 0.28
            draw_star4(buf, 240 + math.cos(a) * (78 + sw * 16),
                       132 + math.sin(a) * (78 + sw * 16), 2, 255, 232, 146)

        # Gentle floating golden embers drifting upward in slow motion
        for i in range(48):
            ex = (STAR_X[i] + math.sin(t * 1.1 + i) * 14.0) % W
            ey = (H - ((STAR_Y[i] + dt * (10.0 + (i % 4) * 5.0)) % H))
            put_pixel(buf, int(ex), int(ey), 255, 224, 128)

        # Serene floating Magician gently looking up at ONE glowing golden Genesis Pixel Orb!
        pose = "serene" if sw < 0.25 else "cast"
        draw_magician(buf, 240, 154, t, bp * 0.4, scale=1.50, pose=pose,
                      expr="serene" if sw < 0.3 else "smile", glow=False)

        # The Single Genesis Orb floating right above her cupped hands!
        orb_y = 92 + math.sin(dt * 2.4) * 4.0
        hb = 0.5 + 0.5 * math.sin(dt * (3.6 if sw < 0.1 else 16.0))
        orb_r = 5.5 + hb * 3.0 + sw * 30.0
        draw_dither_glow(buf, 240, orb_y, 32.0 + hb * 18.0 + sw * 185.0, 255, 218, 118, 0.65 + sw * 0.35)
        draw_circle(buf, 240, orb_y, orb_r, 255, 252, 232, True, 255, 206, 92)
        draw_star4(buf, 240, orb_y, int(7 + hb * 5 + sw * 28), 255, 252, 240)

        # Blazing crack-rays during final drum/brass swell (162.2s - 164.05s)
        if sw > 0.05:
            for k in range(18):
                ang = k * 0.349 + dt * 1.8
                l_ray = sw * 240.0
                draw_line(buf, 240, orb_y, 240 + math.cos(ang) * l_ray, orb_y + math.sin(ang) * l_ray,
                          255, 244, 178, 2 if (k & 1) == 0 else 1)
            # Supernova whiteout right at 164.05s
            if sw > 0.72:
                wo = (sw - 0.72) / 0.28
                draw_rect(buf, 0, 0, W, H, 255, 252, 244, wo * wo * 0.96)
        return

    # --- PART A (145.00s - 157.50s): 16-BIT SIDE-SCROLLING PIXEL CYBER-PARADE RUN! ---
    lt = t - 145.00
    scroll = lt * 128.0

    # 1. Neon Sunset-Indigo Arcade Sky + Giant Smiling Elation Moon!
    fill_dither_vertical(buf, PALETTES["cyber_arcade"], 0, H, 0.3, 3.6, phase_x=lt)
    _draw_twinkle_stars(buf, t, count=85, y_max=135, drift_x=-14.0)
    draw_dither_glow(buf, 368, 66, 56 + bp * 10, 255, 198, 128, 0.42)
    draw_circle(buf, 368, 66, 28, 255, 244, 192, True, 255, 198, 96)
    blit_sprite(buf, SPRITES["mask_smile"], 368, 66, scale_x=1.3, scale_y=1.3, alpha=0.85)

    # 2. Far Parallax Neon City Skyline scrolling smoothly
    for i in range(28):
        bx = ((i * 28 - scroll * 0.28) % (W + 80)) - 40
        bh = int(BLDG_H[i % 40]) * 0.85 + 22
        by0 = int(196 - bh)
        draw_rect(buf, bx, by0, bx + 24, 210, 32, 16, 68)
        draw_rect(buf, bx, by0, bx + 24, by0 + 2, 255, 86, 168)
        for wy in range(by0 + 8, 192, 10):
            draw_rect(buf, bx + 4, wy, bx + 8, wy + 4, 62, 234, 255)
            draw_rect(buf, bx + 14, wy, bx + 18, wy + 4, 255, 212, 108)

    # 3. Foreground Scrollable Checkered Neon Rooftop Platforms & Playing Card Springboards!
    plat_w = 132
    gap = 38
    stride = plat_w + gap
    for k in range(-1, 6):
        px0 = int(k * stride - (scroll % stride))
        px1 = px0 + plat_w
        py = 196 + ((k + int(scroll // stride)) % 2) * 14
        # Rooftop body + crisp glowing cyan/crimson checkered top trim!
        draw_rect(buf, px0, py, px1, H, 22, 10, 44)
        for tx in range(px0, px1, 12):
            c = (255, 62, 118) if (((tx - px0) // 12) & 1) == 0 else (255, 236, 152)
            draw_rect(buf, tx, py, min(px1, tx + 12), py + 6, c[0], c[1], c[2])
        draw_rect_outline(buf, px0, py, px1, H, 62, 234, 255, 1)

        # Collectible glittering stars & springboard card over gaps!
        spring_x = px1 + gap // 2
        blit_sprite(buf, SPRITES["card_heart"], spring_x, 198, scale_x=1.4, scale_y=0.65)
        for s_i in range(3):
            sx = px0 + 32 + s_i * 32
            sy = py - 24 - int(math.sin(t * 6.0 + s_i) * 4)
            draw_star4(buf, sx, sy, 3, 255, 240, 128)

    # 4. Both Heroes (Magician + Awakened Marionette) Dashing & Leaping Across Rooftops!
    jump_arc1 = abs(math.sin(lt * 3.8)) * 34.0
    jump_arc2 = abs(math.sin(lt * 3.8 - 0.65)) * 34.0
    draw_magician(buf, 204, 174 - jump_arc1, t, bp, scale=1.32, facing=1, pose="run")
    draw_marionette(buf, 134, 174 - jump_arc2, t, bp, scale=1.28, awake=1.0, strings_alpha=0.0, facing=1)

    # Floating arcade score popups ("+500!", "★ MIRACLE!")
    pop_i = int(lt * 2.2)
    pop_age = (lt * 2.2) % 1.0
    pop_txt = ["+500 ★", "+1000!", "MIRACLE!", "ELATION!"][pop_i % 4]
    draw_pixel_text(
        buf, pop_txt, 224 + (pop_i % 3) * 28, int(124 - pop_age * 30), style="en_11",
        top_col=(255, 248, 138), bot_col=(68, 242, 255), alpha=1.0 - pop_age
    )

    # Gentle dissolve into the silent breath at 156.6s - 157.5s
    if t > 156.6:
        dp = (t - 156.6) / 0.9
        apply_mosaic_dissolve(buf, int(1 + dp * 14))
        draw_rect(buf, 0, 0, W, H, 10, 6, 22, dp * 0.88)


# ===========================================================================
# ACT 12 (164.05s - 195.50s): GRAND ELATION SUPERNOVA FINALE (DOUBLE CHORUS!)
# ===========================================================================
def scene_12_grand_finale(buf, t, audio_f):
    bp = audio_f["beat_pulse"]
    lt = t - 164.05

    # Part A (164.05 - 178.90): Sky-Castle & Spinning Cosmic Carousel Panorama!
    # Part B (178.90 - 195.50): PRISMATIC HYPER-FINALE (Aurora + Warp Rings + Grand Fireworks!)
    if t < 178.90:
        # --- PART A: GRAND SKY-CASTLE & COSMIC CAROUSEL ---
        horizon = 178
        draw_spiral_galaxy_bg(buf, PALETTES["prismatic_finale"], 240, 88, lt * 0.8, tilt_y=0.55, arms=4, beat_pulse=bp)
        _draw_twinkle_stars(buf, t, count=120, y_max=horizon)

        # Rainbow Mode-7 Starbridge rushing below (spacious square tiles!)
        draw_mode7_checkered_floor(
            buf, horizon, scroll_z=lt * 7.5, scroll_x=math.sin(lt * 0.7) * 1.4, tilt=0.0,
            c1_r=224, c1_g=38, c1_b=96, c2_r=255, c2_g=218, c2_b=112,
            fog_r=255, fog_g=118, fog_b=168, tile_scale=0.072, neon_grid=True
        )

        # Towering Illuminated Floating Sky-Castle in background!
        _draw_sky_castle(buf, 240, horizon + 4, scale=1.35, col_main=(62, 18, 104), col_hi=(255, 232, 128))

        # Spinning Illuminated Pixel Cosmic Carousel in center-midground!
        car_cx, car_cy = 240, 146
        # Striped dome roof
        _draw_circus_tent(buf, car_cx, car_cy - 12, 64, 34, (236, 36, 84), (255, 244, 212))
        # Carousel glowing platform
        draw_rect(buf, car_cx - 64, car_cy + 20, car_cx + 64, car_cy + 27, 255, 212, 102)
        draw_rect(buf, car_cx - 60, car_cy + 22, car_cx + 60, car_cy + 25, 224, 34, 78)
        # Orbiting hanging golden poles & giant spinning cards/sweets around carousel!
        for k in range(6):
            ang = lt * 1.9 + k * 1.0472
            px = car_cx + math.cos(ang) * 52.0
            py = car_cy + 4 + math.sin(t * 4.5 + k) * 6.0
            depth = math.sin(ang)
            sc = 0.78 + (depth + 1.0) * 0.25
            draw_line(buf, px, car_cy - 12, px, car_cy + 20, 255, 226, 128, 1)
            if k % 2 == 0:
                draw_spinning_card(buf, px, py, t * 1.4, k, scale=sc, suit_idx=k)
            else:
                blit_sprite(buf, SPRITES["mask_smile" if (k == 1) else "star_candy"], px, py, scale_x=sc, scale_y=sc)

        # Fireworks erupting left & right on every beat!
        fw_p = BEAT_PERIOD * 1.5
        for slot in range(4):
            k = int((lt + slot * 0.35) / fw_p)
            age = (lt + slot * 0.35) - k * fw_p
            fx = 44 + ((k * 163 + slot * 119) % 392)
            fy = 26 + ((k * 47 + slot * 31) % 68)
            _draw_pixel_firework(buf, fx, fy, age, seed_idx=k + slot, scale=1.0)

        # Sugar-star rain + celebratory confetti
        _draw_confetti(buf, t, count=55, speed_mul=1.2)

        # Magician & Awakened Marionette dancing side-by-side in front of the Cosmic Carousel!
        draw_magician(buf, 178 + math.sin(lt * 2.0) * 18, 186, t, bp, scale=1.42, facing=1, pose="dance")
        draw_marionette(buf, 302 - math.sin(lt * 2.0) * 18, 184, t, bp, scale=1.42, awake=1.0, strings_alpha=0.0, facing=-1)

        # Entry supernova flash at 164.05s
        if lt < 0.65:
            draw_rect(buf, 0, 0, W, H, 255, 252, 244, (1.0 - lt / 0.65) * 0.95)

    else:
        # --- PART B (178.90s - 195.50s): PRISMATIC HYPER-FINALE! ---
        pt = t - 178.90
        # 1. Shimmering Iridescent Pixel Aurora Sky!
        draw_aurora_sky(buf, PALETTES["prismatic_finale"], pt, bp)
        _draw_twinkle_stars(buf, t, count=150, y_max=H, drift_x=18.0)

        # 2. Concentric 3D Hyper-Warp Starlight Rings expanding from center!
        for r_i in range(6):
            rp = ((pt * 1.35 + r_i / 6.0) % 1.0)
            rr = rp * rp * 250.0 + 10.0
            c = FIREWORK_PAL[(r_i + int(pt * 2)) % 6]
            draw_circle(buf, 240, 128, rr, c[0], c[1], c[2], filled=False)

        # 3. Massive Grand-Finale Pixel Fireworks Barrage!
        fw_p = BEAT_PERIOD * 1.25
        for slot in range(5):
            k = int((pt + slot * 0.28) / fw_p)
            age = (pt + slot * 0.28) - k * fw_p
            fx = 48 + ((k * 131 + slot * 97) % 384)
            fy = 32 + ((k * 59 + slot * 37) % 108)
            _draw_pixel_firework(buf, fx, fy, age, seed_idx=k + slot, scale=1.18)

        # 4. Twin Intertwined Figure-8 Light Ribbons + Soaring Heroes!
        n_tr = 22
        m_xs = np.zeros(n_tr, dtype=np.float32)
        m_ys = np.zeros(n_tr, dtype=np.float32)
        p_xs = np.zeros(n_tr, dtype=np.float32)
        p_ys = np.zeros(n_tr, dtype=np.float32)
        ws = np.zeros(n_tr, dtype=np.float32)
        for i in range(n_tr):
            ti = pt - i * 0.036
            m_xs[i] = 240 + math.sin(ti * 1.65) * 124.0
            m_ys[i] = 138 + math.sin(ti * 3.3) * 42.0
            p_xs[i] = 240 - math.sin(ti * 1.65) * 124.0
            p_ys[i] = 138 - math.sin(ti * 3.3) * 42.0
            ws[i] = max(1.0, 4.8 - i * 0.2)
        draw_ribbon_trail(buf, m_xs, m_ys, ws, 255, 56, 118, 255, 224, 108, checkered=True)
        draw_ribbon_trail(buf, p_xs, p_ys, ws, 64, 242, 255, 168, 255, 214, checkered=True)

        # Orbiting triumphant Elation Masks & Playing Cards
        for k in range(6):
            ang = pt * 1.4 + k * 1.0472
            ox = 240 + math.cos(ang) * 176.0
            oy = 128 + math.sin(ang) * 78.0
            if k % 2 == 0:
                draw_spinning_card(buf, ox, oy, t * 1.8, k, scale=1.1, suit_idx=k)
            else:
                blit_sprite(buf, SPRITES["mask_wink"], ox, oy, scale_x=1.2, scale_y=1.2)

        # Hero Duo soaring at the heads of the twin ribbons!
        draw_magician(buf, m_xs[0], m_ys[0] - 8, t, bp, scale=1.42,
                      facing=1 if math.cos(pt * 1.65) >= 0 else -1, pose="fly")
        draw_marionette(buf, p_xs[0], p_ys[0] - 8, t, bp, scale=1.42, awake=1.0,
                        strings_alpha=0.0, facing=-1 if math.cos(pt * 1.65) >= 0 else 1)

        _draw_confetti(buf, t, count=85, speed_mul=1.45)

        # Modulation shockwave flash right at 178.90s!
        if pt < 0.55:
            draw_rect(buf, 0, 0, W, H, 255, 248, 212, (1.0 - pt / 0.55) * 0.92)


# ===========================================================================
# ACT 13 (195.50s - 217.06s): CURTAIN CALL, CREDITS & RETURN TO ONE PIXEL!
# ===========================================================================
def scene_13_curtain_call(buf, t, audio_f, outro_credits):
    bp = audio_f["beat_pulse"]
    lt = t - 195.50

    # --- FINAL BOOKEND COLLAPSE TO ONE PIXEL (213.20s - 217.06s) ---
    if t >= 213.20:
        dt = t - 213.20
        buf[:, :, 0] = 7
        buf[:, :, 1] = 4
        buf[:, :, 2] = 14

        if dt < 1.3:
            # Graceful radial collapse of starlight back into center (240, 135)
            p = _ease_in_out(dt / 1.3)
            rad = (1.0 - p) * 165.0
            draw_circle(buf, 240, 135, rad, 255, 218, 118, filled=False)
            for k in range(16):
                a = k * 0.3927 + dt * 2.0
                draw_star4(buf, 240 + math.cos(a) * rad, 135 + math.sin(a) * rad * 0.65, 2, 255, 244, 178)

        # The Single Iconic Golden Genesis Pixel — winks at 215.1s, then fades gently!
        fade_end = _clamp01((216.85 - t) / 1.1)
        if fade_end > 0.02:
            wink = math.exp(-((t - 215.15) / 0.22) ** 2)
            glow_r = (8.0 + wink * 28.0) * fade_end
            draw_dither_glow(buf, 240, 135, glow_r, 255, 224, 118, 0.78 * fade_end)
            if wink > 0.22:
                draw_star4(buf, 240, 135, int(3 + wink * 9), 255, 252, 228)
            else:
                # Literally ONE crisp 2x2 golden pixel at dead center!
                draw_rect(buf, 239, 134, 241, 136,
                          int(255 * fade_end), int(238 * fade_end), int(152 * fade_end))
        return

    # --- 195.50s - 213.20s: GRAND STAGE BOW -> VELVET CURTAIN CLOSE -> CREDITS ROLL ---
    # 1. Warm Golden-Crimson Opera Stage Backdrop
    fill_dither_vertical(buf, PALETTES["crimson_theater"], 0, 192, 0.2, 4.4)
    _draw_twinkle_stars(buf, t, count=80, y_max=170)

    # Grand golden star arch on back stage wall
    draw_circle(buf, 240, 152, 86, 255, 208, 102, filled=False)
    draw_circle(buf, 240, 152, 80, 228, 42, 78, filled=False)
    draw_pixel_text(buf, "无 中 生 有", 240, 54, style="cjk_16",
                    top_col=(255, 244, 186), bot_col=(255, 192, 88))
    draw_pixel_text(buf, "EX NIHILO", 240, 74, style="en_12",
                    top_col=(255, 138, 178), bot_col=(255, 224, 138))

    # Stage floor
    draw_mode7_checkered_floor(
        buf, 190, scroll_z=0.4, scroll_x=0.0, tilt=0.0,
        c1_r=118, c1_g=22, c1_b=52, c2_r=68, c2_g=14, c2_b=40,
        fog_r=158, fog_g=32, fog_b=66, tile_scale=0.068
    )
    draw_rect(buf, 0, 188, W, 191, 255, 218, 112)

    # Converging Golden Spotlights on the Duo taking their Curtain Call Bow!
    draw_spotlight_cone(buf, 120, -10, 210, 210, 56, 255, 224, 128, 0.36)
    draw_spotlight_cone(buf, 360, -10, 270, 210, 56, 255, 186, 216, 0.34)

    # Duo takes a celebratory synchronized theatrical bow!
    bow_pose = "bow" if t > 199.5 else "dance"
    draw_magician(buf, 206, 170, t, bp, scale=1.48, facing=1, pose=bow_pose,
                  expr="wink" if t > 201.5 else "smile")
    draw_marionette(buf, 274, 168, t, bp, scale=1.48, awake=1.0, strings_alpha=0.0, facing=-1)

    # Rose petals, golden confetti & floating playing cards drifting peacefully
    _draw_confetti(buf, t, count=65, speed_mul=0.55,
                   colors=[(255, 68, 108), (255, 224, 118), (255, 148, 182), (255, 248, 232)])
    for k in range(4):
        cx = 72 + k * 112 + math.sin(t * 1.4 + k) * 18
        cy = 104 + math.cos(t * 1.6 + k * 1.3) * 16
        draw_spinning_card(buf, cx, cy, t * 0.9, k * 1.5, scale=0.95, suit_idx=k)

    # 2. Lush Velvet Curtains Glide Smoothly Closed (205.2s -> 207.8s)
    close_p = _ease_in_out(_clamp01((t - 205.2) / 2.6))
    curtain_amt = 0.14 + close_p * 0.86
    apply_velvet_curtains(buf, curtain_amt, t)
    draw_rect(buf, 0, 0, W, 12, 128, 16, 44)
    draw_rect(buf, 0, 12, W, 14, 255, 212, 102)

    # 3. Stylish Retro-Arcade End Credits Roll over Closed Velvet Curtain (207.2s - 213.2s)!
    if t >= 207.2:
        cr_t = t - 207.2
        fade_all = _clamp01(cr_t / 0.6) * _clamp01((213.15 - t) / 0.65)
        draw_rect(buf, 36, 20, 444, 252, 14, 6, 24, 0.80 * fade_all)
        draw_rect_outline(buf, 36, 20, 444, 252, 255, 212, 108, 1)

        # Header + Winking Elation Mask
        blit_sprite(buf, SPRITES["mask_wink" if (int(t * 2) & 1) else "mask_smile"],
                    240, 40, scale_x=1.05, scale_y=1.05, alpha=fade_all)
        draw_pixel_text(buf, "无中生有 EX NIHILO — STAFF CREDITS", 240, 62, style="cjk_12",
                        top_col=(255, 232, 138), bot_col=(255, 162, 92), alpha=fade_all)

        # Smoothly scrolling credits list wrapped neatly inside the credit frame!
        raw_lines = [txt for _, txt in outro_credits]
        if not raw_lines:
            raw_lines = ["出品 Produced by: HOYO-MiX", "人声 Vocal: 當山みれい"]
        wrapped = []
        for ln in raw_lines:
            # Estimate pixel width (CJK ~12px, ASCII ~6px) against 380px box limit
            est_w = sum(12 if ord(ch) > 127 else 6 for ch in ln)
            if est_w > 370 and ": " in ln:
                head, rest = ln.split(": ", 1)
                wrapped.append(head + ":")
                # Also split long slash-lists cleanly if still >370px
                if sum(12 if ord(ch) > 127 else 6 for ch in rest) > 370 and "/" in rest:
                    parts = rest.split("/")
                    mid_i = len(parts) // 2
                    wrapped.append("/".join(parts[:mid_i]))
                    wrapped.append("/".join(parts[mid_i:]))
                else:
                    wrapped.append(rest)
            else:
                wrapped.append(ln)

        scroll_y = cr_t * 42.0
        for idx, line in enumerate(wrapped):
            ly = int(94 + idx * 15 - scroll_y)
            if 76 <= ly <= 238:
                edge_a = min(_clamp01((ly - 74) / 14.0), _clamp01((242 - ly) / 14.0))
                draw_pixel_text(
                    buf, line, 240, ly, style="cjk_12",
                    top_col=(250, 244, 255), bot_col=(204, 190, 232),
                    alpha=fade_all * edge_a
                )


# ===========================================================================
# MASTER FRAME DISPATCHER — CONNECTS ALL 13 ACTS + LYRICS + HUD + POST-FX!
# ===========================================================================
ACT_META = [
    (0.00,   8.50,  "ACT 01", "EX_NIHILO",     (255, 212, 108)),
    (8.50,   23.00, "ACT 02", "CARNIVAL_EXP",  (255, 76, 118)),
    (23.00,  37.00, "ACT 03", "IGNITE_COLOR",  (255, 166, 86)),
    (37.00,  51.00, "ACT 04", "SUGAR_SKY",     (255, 146, 208)),
    (51.00,  65.15, "ACT 05", "BA_EE_YA_FEVR", (68, 238, 255)),
    (65.15,  82.80, "ACT 06", "GALAXY_BRIGHT", (255, 92, 166)),
    (82.80,  93.60, "ACT 07", "ELATION_OS",    (114, 255, 198)),
    (93.60,  107.5, "ACT 08", "VELVET_STAGE",  (255, 194, 96)),
    (107.5,  121.75,"ACT 09", "VORTEX_TUNNEL", (255, 72, 146)),
    (121.75, 145.0, "ACT 10", "PUPPET_AWAKE",  (68, 238, 255)),
    (145.0,  164.05,"ACT 11", "PARADE_BREATH", (255, 212, 108)),
    (164.05, 195.5, "ACT 12", "SUPERNOVA_FIN", (255, 86, 152)),
    (195.5,  220.0, "ACT 13", "CURTAIN_CALL",  (255, 212, 108)),
]


def render_frame(buf, frame_idx, audio, lyrics, intro_credits, outro_credits):
    """Render one complete 480x270 digital pixel-art frame with lyrics, HUD, and post-FX."""
    f = min(frame_idx, audio["n_frames"] - 1)
    t = float(audio["times"][f])
    bp = float(audio["beat_pulse"][f])
    rms = float(audio["rms"][f])
    onset = float(audio["onset"][f])
    spec = audio["spectrum"][f]

    audio_f = {
        "t": t,
        "beat_pulse": bp,
        "rms": rms,
        "bass": float(audio["bass"][f]),
        "mid": float(audio["mid"][f]),
        "high": float(audio["high"][f]),
        "onset": onset,
        "spectrum": spec,
        "waveform": audio["waveform"][f],
    }

    # Dispatch active scene
    if t < 8.50:
        scene_01_genesis(buf, t, audio_f, intro_credits)
    elif t < 23.00:
        scene_02_carnival_overture(buf, t, audio_f)
    elif t < 37.00:
        scene_03_fire_to_color(buf, t, audio_f)
    elif t < 51.00:
        scene_04_sugar_illusion(buf, t, audio_f)
    elif t < 65.15:
        scene_05_ba_ee_ya_arcade(buf, t, audio_f)
    elif t < 82.80:
        scene_06_chorus1_galaxy(buf, t, audio_f)
    elif t < 93.60:
        scene_07_cyber_brass_os(buf, t, audio_f)
    elif t < 107.50:
        scene_08_twilight_theater(buf, t, audio_f)
    elif t < 121.75:
        scene_09_vortex_prechorus2(buf, t, audio_f)
    elif t < 145.00:
        scene_10_chorus2_awakening(buf, t, audio_f)
    elif t < 164.05:
        scene_11_bridge_parade_and_breath(buf, t, audio_f)
    elif t < 195.50:
        scene_12_grand_finale(buf, t, audio_f)
    else:
        scene_13_curtain_call(buf, t, audio_f, outro_credits)

    # Identify act metadata
    act_code, act_title, accent = "ACT 01", "EX_NIHILO", (255, 212, 108)
    for t0, t1, code, title, acc in ACT_META:
        if t0 <= t < t1:
            act_code, act_title, accent = code, title, acc
            break

    # Digital Pixel Post-FX (beat-reactive RGB shift + crisp micro-glitches on big transitions)
    shift_px = 0
    if bp > 0.78 and rms > 0.52 and not (157.5 <= t <= 162.5) and t < 204.0:
        shift_px = 2 if bp > 0.98 else 1
    elif 162.3 <= t <= 164.05:
        shift_px = int((t - 162.3) * 2.4)

    glitch_amt = 0.0
    # Brief crisp digital glitch tear right at electronic transitions & drops!
    for gt in (8.45, 51.02, 65.15, 82.82, 107.52, 121.75, 130.05, 145.02, 164.05, 178.90):
        if abs(t - gt) < 0.14:
            glitch_amt = max(glitch_amt, 0.72 * (1.0 - abs(t - gt) / 0.14))

    flash_amt = 0.0
    if onset > 0.92 and rms > 0.65 and not (157.5 <= t <= 162.2) and t < 196.0:
        flash_amt = 0.09

    scanline_amt = 0.045 if (82.8 <= t < 93.6 or 51.0 <= t < 63.0 or t < 8.5) else 0.028
    apply_digital_postfx(
        buf, shift_px=shift_px, scanline_amt=scanline_amt,
        flash_amt=flash_amt, glitch_seed=f, glitch_amt=glitch_amt,
        vignette=0.18 if t < 213.0 else 0.05
    )

    # Subtle Digital HUD (hides cleanly during pure emotional cinema / curtain credits!)
    hud_alpha = 1.0
    if t < 1.5 or t > 206.0:
        hud_alpha = 0.0
    elif 157.2 <= t <= 164.0:
        hud_alpha = 0.0
    elif 62.95 <= t <= 65.15 or 119.45 <= t <= 121.75:
        hud_alpha = 0.0
    if hud_alpha > 0.05:
        # Shift HUD cleanly below top crimson theater valance during Act 08 & Act 13!
        hud_y_off = 12 if (93.60 <= t < 107.50 or t >= 195.50) else 0
        draw_digital_hud(buf, t, act_code, act_title, spec, bp, alpha=hud_alpha, y_off=hud_y_off)

    # Synchronized Bilingual Karaoke Pixel Lyrics (skip bottom bar during full-screen "It's time to light up!")
    if not (62.95 <= t <= 65.15 or 119.45 <= t <= 121.75):
        lyr = get_active_lyric(lyrics, t)
        if lyr is not None:
            en_txt, zh_txt, prog, elap, rem = lyr
            draw_lyric_bar(buf, en_txt, zh_txt, prog, elap, rem, t, bp, accent=accent)
