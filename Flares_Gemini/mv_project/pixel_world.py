"""Pixel-art world architecture, adversaries, cosmic setpieces, and particle physics at 480x270."""
import math
import numpy as np
from pixel_primitives import (
    PW, PH, PAL, new_canvas, px_poly, px_line, px_circle, px_ellipse, px_rect,
    px_dither_poly, px_dither_gradient_poly, apply_pixel_outline, alpha_blit,
    add_blit, px_glow_dot, px_star_flare
)


# ---------------------------------------------------------------------------
# 1. AMPHOREUS CLASSICAL ARCHITECTURE & FALLING HEAVENS
# ---------------------------------------------------------------------------

def draw_marble_column(canvas, cx, y_bot, width=22, height=160, broken=False,
                       rim_side=1, glow_col=None, dark_col=None, mid_col=None):
    """Draw a fluted classical Amphoreus marble pillar with optional fracture & solar rim light."""
    if glow_col is None:
        glow_col = PAL["gold_hi"]
    if dark_col is None:
        dark_col = PAL["obsidian"]
    if mid_col is None:
        mid_col = PAL["indigo"]

    x0 = cx - width * 0.5
    x1 = cx + width * 0.5
    y_top = y_bot - height

    if broken:
        pts = [
            (x0, y_bot), (x0, y_top + 14),
            (x0 + width * 0.28, y_top + 4),
            (x0 + width * 0.52, y_top + 19),
            (x0 + width * 0.78, y_top),
            (x1, y_top + 12),
            (x1, y_bot),
        ]
    else:
        pts = [(x0, y_bot), (x0, y_top), (x1, y_top), (x1, y_bot)]
    px_poly(canvas, pts, dark_col)

    # Fluted marble highlight stripes
    n_flutes = max(2, int(width // 6))
    for k in range(n_flutes):
        fx = x0 + (k + 0.5) * (width / n_flutes)
        top_offset = 18 if broken else 6
        px_line(canvas, (fx, y_top + top_offset), (fx, y_bot - 6), mid_col, 1)

    # Base plinth & top capital (if intact)
    px_rect(canvas, x0 - 4, y_bot - 7, x1 + 4, y_bot, dark_col)
    px_line(canvas, (x0 - 4, y_bot - 7), (x1 + 4, y_bot - 7), mid_col, 1)
    if not broken:
        px_rect(canvas, x0 - 5, y_top, x1 + 5, y_top + 7, dark_col)
        px_line(canvas, (x0 - 5, y_top + 7), (x1 + 5, y_top + 7), glow_col, 1)

    # Hot backlit solar rim edge!
    rim_x = x1 if rim_side >= 0 else x0
    px_line(canvas, (rim_x, y_top + (12 if broken else 0)), (rim_x, y_bot), glow_col, 1)


def draw_aqueduct_parallax(canvas, scroll_x, y_ground=224, t=0.0, fire_glow=0.8, theme="solar"):
    """Multi-layer scrolling classical Amphoreus ruins & aqueduct bridge."""
    glow = PAL["gold_hi"] if theme == "solar" else (PAL["mag_hi"] if theme == "corrupt" else PAL["cyan_hi"])
    dark = PAL["void"] if theme != "glass" else (8, 12, 26, 255)
    mid = PAL["indigo"] if theme != "glass" else PAL["cyan_dk"]

    # Layer A: Distant silhouetted aqueduct arches (slow parallax 0.25x)
    arch_span = 68
    off_far = -(scroll_x * 0.25) % arch_span
    y_far = y_ground - 46
    for i in range(-1, PW // arch_span + 3):
        ax = off_far + i * arch_span
        px_rect(canvas, ax, y_far, ax + 14, y_ground, dark)
        px_rect(canvas, ax, y_far - 8, ax + arch_span, y_far + 6, dark)
        px_line(canvas, (ax, y_far - 8), (ax + arch_span, y_far - 8), mid, 1)
        # Broken top gaps
        if i % 3 == 1:
            px_poly(canvas, [(ax + 24, y_far - 8), (ax + 44, y_far - 8), (ax + 34, y_far + 3)], PAL["obsidian"])

    # Layer B: Midground broken Greek columns (0.6x parallax)
    col_span = 92
    off_mid = -(scroll_x * 0.6) % col_span
    for i in range(-1, PW // col_span + 3):
        cx = off_mid + i * col_span
        seed = (int(scroll_x * 0.6 // col_span) + i) * 7
        broken = (seed % 3) != 0
        h = 95 + (seed * 19) % 75
        draw_marble_column(canvas, cx, y_ground, width=18, height=h, broken=broken,
                           rim_side=1 if cx < PW * 0.5 else -1, glow_col=glow, dark_col=dark, mid_col=mid)

    # Layer C: Ground stone roadway / cracked marble deck (1.0x parallax)
    px_rect(canvas, 0, y_ground, PW, PH, dark)
    px_line(canvas, (0, y_ground), (PW, y_ground), glow, 2)
    tile_w = 32
    off_g = -(scroll_x * 1.0) % tile_w
    for i in range(-1, PW // tile_w + 3):
        tx = off_g + i * tile_w
        px_line(canvas, (tx, y_ground + 2), (tx - 16, PH), mid, 1)
        if fire_glow > 0.35 and (i % 2 == 0):
            # Molten golden cracks pulsing in the floor!
            px_line(canvas, (tx + 6, y_ground + 5), (tx + 14, y_ground + 16), PAL["gold_mid"], 1)
            px_line(canvas, (tx + 14, y_ground + 16), (tx + 10, y_ground + 28), PAL["ember"], 1)


def draw_falling_heavens(canvas, t, fall_progress=0.0):
    """Upside-down floating golden sanctuaries cracking apart and plummeting as meteors!"""
    sp = new_canvas(PW, PH)
    temples = [
        (95, 38, 0.85, 0.0),
        (248, 22, 1.15, 0.2),
        (392, 46, 0.78, 0.35),
    ]
    for idx, (bx, by, sc, delay) in enumerate(temples):
        fp = max(0.0, fall_progress - delay)
        y = by + fp * fp * 165.0 + math.sin(t * 2.5 + idx) * 4.0
        tilt = math.sin(t * 1.5 + idx * 2.1) * 3.0 + fp * (18.0 if idx % 2 == 0 else -16.0)
        # Upside-down Greek pediment + columns + golden halo spires
        w = 48 * sc
        h = 34 * sc
        # Hanging triangular roof pointing DOWN
        ped = [(bx - w, y), (bx + w, y + tilt * 0.4), (bx, y + h + tilt * 0.3)]
        px_dither_poly(sp, ped, PAL["obsidian"], PAL["gold_dk"], 0.45)
        px_line(sp, ped[0], ped[2], PAL["gold_hi"], 1)
        px_line(sp, ped[1], ped[2], PAL["gold_hi"], 1)
        # Inverted columns hanging upward into clouds
        for k in range(-2, 3):
            cx = bx + k * (14 * sc)
            px_rect(sp, cx - 3 * sc, y - 28 * sc, cx + 3 * sc, y, PAL["coat_mid"])
            px_line(sp, (cx + 3 * sc, y - 28 * sc), (cx + 3 * sc, y), PAL["gold_mid"], 1)
        # Fiery entry streaks as they fall ("heavens, let them fall!")
        if fp > 0.05:
            fl = new_canvas(PW, PH)
            for k in range(5):
                ox = bx + (k - 2) * 16 * sc
                flame_h = (22 + 55 * fp) * (0.7 + 0.3 * math.sin(t * 20 + k * 2))
                pts = [(ox - 7 * sc, y + 6), (ox + 7 * sc, y + 6), (ox + tilt * 0.4, y - flame_h)]
                px_dither_poly(fl, pts, PAL["ember"], PAL["gold_hi"], 0.65)
            add_blit(canvas, fl, min(1.0, fp * 2.0))
    alpha_blit(canvas, sp)


def draw_broken_face_statue(canvas, cx, cy, scale=1.0, crack_amt=0.5, t=0.0):
    """Crumbling classical marble bust ("broken faces") cracking into digital ash pixels."""
    sp = new_canvas(PW, PH)
    def P(x, y): return (cx + x * scale, cy + y * scale)
    # Marble head profile split in two drifting halves!
    split = crack_amt * 9.0 * scale
    left_half = [
        P(-22 - split, -34), P(-2 - split, -38), P(-4 - split, -8),
        P(2 - split, 10), P(-6 - split, 32), P(-20 - split, 22), P(-26 - split, -6)
    ]
    right_half = [
        P(2 + split, -38), P(22 + split, -32), P(26 + split, -6),
        P(20 + split, 22), P(6 + split, 32), P(4 + split, 8), P(0 + split, -12)
    ]
    px_dither_poly(sp, left_half, PAL["ash_dark"], PAL["ash_mid"], 0.5)
    px_dither_poly(sp, right_half, PAL["ash_mid"], PAL["ash_light"], 0.55)
    # Hollow dark marble eye sockets with corrupted red-gold glare
    px_poly(sp, [P(-16 - split, -8), P(-6 - split, -6), P(-8 - split, -1), P(-15 - split, -2)], PAL["void"])
    px_poly(sp, [P(16 + split, -8), P(6 + split, -6), P(8 + split, -1), P(15 + split, -2)], PAL["void"])
    if crack_amt > 0.2:
        px_circle(sp, *P(-11 - split, -4), max(1, 2 * scale), PAL["crimson"])
        px_circle(sp, *P(11 + split, -4), max(1, 2 * scale), PAL["gold_hi"])
    # Cracked golden-magenta core seam between halves
    px_line(sp, P(0, -34), P(-2, -6), PAL["gold_hot"], 1)
    px_line(sp, P(-2, -6), P(3, 12), PAL["mag_hi"], 1)
    px_line(sp, P(3, 12), P(0, 30), PAL["gold_hot"], 1)
    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)

    # Dissolving floating pixel cubes drifting off the cracked statue
    rng_seed = int(cx * 13 + cy * 7)
    for k in range(18):
        ang = (k * 2.39996 + rng_seed) % 6.283
        dist = ((t * 18.0 + k * 5.7) % 38.0) * (0.3 + crack_amt)
        px_x = cx + math.cos(ang) * (14 + dist) * scale
        px_y = cy + math.sin(ang) * (14 + dist) * scale - dist * 0.45
        sz = 2 if k % 3 == 0 else 1
        col = PAL["gold_hi"] if k % 4 == 0 else (PAL["mag_hi"] if k % 5 == 0 else PAL["ash_light"])
        px_rect(canvas, px_x, px_y, px_x + sz, px_y + sz, col)


# ---------------------------------------------------------------------------
# 2. ADVERSARIES (SHADOW BEASTS, SKELETAL KNIGHTS, DEATH PARADE)
# ---------------------------------------------------------------------------

def draw_shadow_beast(canvas, ox, oy, scale=1.2, t=0.0, flip=-1.0, lunge=0.0):
    """Ferocious dark-violet horned shadow beast with glowing crimson eyes."""
    sp = new_canvas(PW, PH)
    def P(x, y): return (ox + x * scale * flip, oy + y * scale)
    cyc = t * 15.0 + ox * 0.1
    body = [
        P(-26, -12), P(-10, -24), P(14, -22 - lunge * 6),
        P(26, -14 - lunge * 8), P(18, -5), P(-16, -4),
    ]
    px_poly(sp, body, PAL["void"])
    # Jagged dorsal shadow spikes
    for k in range(4):
        sx = -18 + k * 10
        px_poly(sp, [P(sx - 4, -18), P(sx - 7, -30 - (k % 2) * 5), P(sx + 3, -20)], PAL["obsidian"])
    # Horned skull & open maw
    px_poly(sp, [P(18, -22), P(34, -26), P(26, -15)], PAL["indigo"])
    px_poly(sp, [P(20, -14), P(32, -10), P(22, -6)], PAL["void"])
    # Four galloping claw legs
    s1, s2 = math.sin(cyc), math.sin(cyc + math.pi)
    px_line(sp, P(14, -10), P(20 + s1 * 10, 0), PAL["void"], max(2, int(3 * scale)))
    px_line(sp, P(8, -10), P(10 + s2 * 10, 0), PAL["obsidian"], max(2, int(3 * scale)))
    px_line(sp, P(-14, -10), P(-18 + s2 * 10, 0), PAL["void"], max(2, int(3 * scale)))
    px_line(sp, P(-20, -10), P(-26 + s1 * 10, 0), PAL["obsidian"], max(2, int(3 * scale)))
    # Glowing crimson beast eye & fangs
    px_rect(sp, *P(22, -20), *P(25, -18), PAL["mag_hi"])
    px_line(sp, P(24, -14), P(27, -11), PAL["white_hot"], 1)
    sp = apply_pixel_outline(sp, PAL["blood_dk"], 1)
    alpha_blit(canvas, sp)


def draw_skeleton_knight(canvas, ox, oy, scale=1.25, t=0.0, flip=-1.0, shatter=0.0):
    """Armored skeletal phantom warrior ("I'll fight with skeletons") that explodes on impact."""
    if shatter > 0.05:
        # Shattering pixel bone & ember debris!
        for k in range(28):
            ang = k * 2.399 + ox * 0.1
            spd = 24.0 + (k % 7) * 14.0
            bx = ox + math.cos(ang) * spd * shatter
            by = oy - 24 * scale + math.sin(ang) * spd * shatter + 32 * shatter * shatter
            col = PAL["white_hot"] if k % 3 == 0 else (PAL["gold_hi"] if k % 4 == 0 else PAL["ash_light"])
            px_rect(canvas, bx, by, bx + 2, by + 2, col)
        return

    sp = new_canvas(PW, PH)
    def P(x, y): return (ox + x * scale * flip, oy + y * scale)
    sway = math.sin(t * 7.0 + ox) * 2.5

    # Tattered dark war cloak
    px_poly(sp, [P(-8, -38), P(4, -38), P(-18 - sway, -2), P(-2, -6)], PAL["obsidian"])
    # Skeletal legs & ribcage
    px_line(sp, P(-4, -20), P(-9, 0), PAL["ash_light"], max(2, int(2.2 * scale)))
    px_line(sp, P(4, -20), P(10, 0), PAL["ash_light"], max(2, int(2.2 * scale)))
    px_line(sp, P(0, -38), P(0, -20), PAL["ash_light"], max(2, int(2.5 * scale)))
    for r in range(3):
        ry = -34 + r * 4
        px_line(sp, P(-6, ry), P(6, ry), PAL["cloth_w"], 1)
    # Horned skull helm
    px_circle(sp, *P(1, -44), 5.5 * scale, PAL["cloth_w"])
    px_poly(sp, [P(-4, -47), P(-10, -56), P(-1, -49)], PAL["ash_mid"])
    px_poly(sp, [P(5, -47), P(11, -56), P(2, -49)], PAL["ash_mid"])
    # Crimson glowing socket
    px_rect(sp, *P(2, -45), *P(4.5, -43), PAL["crimson"])
    # Crimson halberd / greatspear
    px_line(sp, P(10, -26), P(28, -52 + sway), PAL["ash_mid"], max(1, int(1.6 * scale)))
    px_line(sp, P(10, -26), P(-6, -4), PAL["ash_dark"], max(1, int(1.6 * scale)))
    px_poly(sp, [P(24, -48 + sway), P(36, -58 + sway), P(32, -42 + sway)], PAL["crimson"])
    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)


def draw_death_parade(canvas, y_horizon, t, alpha_amt=1.0):
    """Solemn silhouetted phantoms silently marching along the horizon (Act 8 Bridge)."""
    if alpha_amt <= 0.02:
        return
    sp = new_canvas(PW, PH)
    n = 11
    for i in range(n):
        x = (i * 54 - t * 14.0) % (PW + 60) - 30
        h = 26 + (i % 3) * 6
        sway = math.sin(t * 2.4 + i * 1.3) * 1.5
        # Tall hooded phantom figure
        body = [
            (x - 5, y_horizon),
            (x - 4 + sway * 0.5, y_horizon - h + 7),
            (x + sway, y_horizon - h),
            (x + 4 + sway * 0.5, y_horizon - h + 7),
            (x + 5, y_horizon),
        ]
        px_poly(sp, body, (10, 16, 30, int(215 * alpha_amt)))
        # Tiny pale lantern/ember carried by every other phantom
        if i % 2 == 0:
            lx, ly = x + 6, y_horizon - h * 0.45 + math.sin(t * 3.0 + i) * 1.5
            px_glow_dot(sp, lx, ly, 1.0, 4.5, PAL["cyan_hot"], PAL["cyan_mid"])
    alpha_blit(canvas, sp)


# ---------------------------------------------------------------------------
# 3. COSMIC SETPIECES: 12 COREFLAMES, CHAINS, STAINED GLASS, DIVINE EYE
# ---------------------------------------------------------------------------

def draw_coreflames_3d(canvas, cx, cy, rx, ry, t, layer="both", scale=1.0, explode=0.0):
    """12 sacred Amphoreus Coreflame runes orbiting in true 3D perspective."""
    fl = new_canvas(PW, PH)
    for k in range(12):
        ang = t * 1.35 + k * (2.0 * math.pi / 12.0)
        z = math.sin(ang)  # -1 = back, +1 = front
        if layer == "back" and z >= 0:
            continue
        if layer == "front" and z < 0:
            continue
        rad_mult = 1.0 + explode * (1.8 + 0.4 * (k % 3))
        x = cx + math.cos(ang) * rx * rad_mult
        y = cy + math.sin(ang) * ry * rad_mult + math.sin(t * 3.0 + k) * 4.0
        persp = (0.65 + 0.55 * (z * 0.5 + 0.5)) * scale
        r_core = 2.4 * persp
        r_halo = 9.0 * persp
        # Diamond rune core + vertical solar flame tongue
        px_glow_dot(fl, x, y, r_core, r_halo, PAL["white_hot"], PAL["gold_mid"] if k % 3 else PAL["ember"])
        diam = [(x, y - 5.5 * persp), (x + 3.2 * persp, y), (x, y + 4.0 * persp), (x - 3.2 * persp, y)]
        px_poly(fl, diam, PAL["gold_hot"])
        if z > 0.2:
            px_star_flare(fl, x, y, 7 * persp, 11 * persp, PAL["gold_hi"], PAL["white_hot"])
    add_blit(canvas, fl, 0.92)


def draw_cosmic_chains(canvas, t, break_progress=0.0, num_chains=4):
    """Giant perspective pixel chains spanning screen; violently snap apart when break_progress > 0."""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)
    configs = [
        ((0, 38), (480, 226), 1.0),
        ((0, 224), (480, 46), 1.05),
        ((60, 0), (420, 270), 0.9),
        ((410, 0), (85, 270), 0.95),
    ][:num_chains]

    for idx, (p0, p1, sc) in enumerate(configs):
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        ang = math.atan2(dy, dx)
        ang_deg = math.degrees(ang)
        dist = math.hypot(dx, dy)
        links = 22
        vib = (1.0 - min(1.0, break_progress * 2.0)) * math.sin(t * 48.0 + idx * 2.0) * 2.5

        # Gap opens from midpoint outward!
        bp = max(0.0, break_progress - idx * 0.08)
        for i in range(links):
            u = i / (links - 1)
            # Determine if left side or right side of the snap
            side = -1.0 if u < 0.5 else 1.0
            if bp > 0.01:
                recoil = bp * 0.55
                u_eff = u + side * recoil
                if u_eff < -0.08 or u_eff > 1.08:
                    continue
                whip = side * bp * 32.0 * math.sin(u * 6.0 + t * 14.0)
                gravity = bp * bp * 70.0 * (1.0 - abs(u - 0.5) * 1.8)
            else:
                u_eff = u
                whip = vib * math.sin(u * math.pi)
                gravity = 0.0

            lx = p0[0] + dx * u_eff - math.sin(ang) * whip
            ly = p0[1] + dy * u_eff + math.cos(ang) * whip + gravity
            is_flat = (i % 2 == 0)
            rx = (13.0 if is_flat else 9.0) * sc
            ry = (5.5 if is_flat else 3.0) * sc
            # Glowing heated links near center snap!
            heat = max(0.0, 1.0 - abs(u - 0.5) * 4.0)
            col = PAL["gold_hot"] if (heat > 0.45 and (bp > 0 or break_progress > -0.2)) else PAL["ash_mid"]
            px_ellipse(sp, lx, ly, rx, ry, ang_deg, PAL["void"], 4)
            px_ellipse(sp, lx, ly, rx, ry, ang_deg, col, 2)

        # Explosive golden spark burst right at the snap center!
        if 0.01 < bp < 0.65:
            mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
            flare_r = (1.0 - bp / 0.65) * 42.0
            px_star_flare(fl, mx, my, flare_r, flare_r, PAL["gold_hi"], PAL["white_hot"])
            for s in range(14):
                sa = s * 0.45 + idx * 1.7
                sd = bp * (90 + (s % 5) * 32)
                sx = mx + math.cos(sa) * sd
                sy = my + math.sin(sa) * sd + bp * bp * 55
                px_rect(fl, sx, sy, sx + 2, sy + 2, PAL["gold_hot"] if s % 2 == 0 else PAL["ember"])

    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.95)


def draw_glass_shards(canvas, t, y_water=176, shard_count=26, glow_warmth=0.35):
    """Floating luminous stained-glass pixel shards + serene ripple reflection in astral water (Act 8)."""
    fl = new_canvas(PW, PH)
    for i in range(shard_count):
        # Deterministic rich floating 3D trajectories
        seed = i * 37.13 + 5.7
        bx = (seed * 41.7 + t * (4.0 + (i % 4) * 2.2)) % (PW + 60) - 30
        by = 18 + (seed * 19.3) % (y_water - 36) + math.sin(t * 1.4 + seed) * 8.0
        rot = t * (0.45 if i % 2 == 0 else -0.38) + seed
        sz = 7.0 + (i % 5) * 3.8
        spin_x = 0.45 + 0.55 * abs(math.cos(t * 0.9 + seed))

        # Faceted crystal shard polygon
        pts_local = [(-sz * spin_x, -sz * 0.4), (0, -sz * 1.2), (sz * 0.85 * spin_x, -sz * 0.2), (sz * 0.2 * spin_x, sz * 1.1)]
        c, s = math.cos(rot), math.sin(rot)
        pts = [(bx + x * c - y * s, by + x * s + y * c) for x, y in pts_local]

        # Color alternates astral cyan-glass & nostalgic warm golden memory shards
        is_gold = (i % 4 == 0) or (glow_warmth > 0.6 and i % 3 == 0)
        col_a = PAL["gold_dk"] if is_gold else PAL["cyan_dk"]
        col_b = PAL["gold_hi"] if is_gold else PAL["cyan_mid"]
        edge = PAL["white_hot"] if is_gold else PAL["cyan_hot"]

        px_dither_poly(fl, pts, col_a, col_b, 0.52)
        for k in range(len(pts)):
            px_line(fl, pts[k], pts[(k + 1) % len(pts)], edge, 1)
        # Inner bright specular glint when angled toward light
        if abs(math.sin(t * 1.8 + seed)) > 0.72:
            px_star_flare(fl, bx, by, sz * 0.9, sz * 0.9, col_b, PAL["white_hot"])

        # Shimmering pixel reflection mirrored in astral ocean below y_water!
        ry = y_water + (y_water - by) * 0.52
        if y_water + 2 < ry < PH - 2:
            rip = math.sin(t * 4.5 + ry * 0.35 + i) * 4.5
            rw = sz * 0.9
            px_line(fl, (bx - rw + rip, ry), (bx + rw + rip, ry), col_b, 1)
            if is_gold:
                px_line(fl, (bx - rw * 0.5 - rip * 0.6, ry + 3), (bx + rw * 0.5 - rip * 0.6, ry + 3), PAL["gold_mid"], 1)

    add_blit(canvas, fl, 0.88)


def draw_divine_eye(canvas, cx, cy, scale=1.0, t=0.0, split_amt=0.0):
    """Colossal geometric Golden God-Eye / Fate Engine Mandala that cleaves cleanly in half!"""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)

    # Diagonal cleave vector (from bottom-left to top-right)
    nx, ny = -0.62, 0.78  # normal to the diagonal cut

    def render_half(side_sign, target_sp, target_fl):
        ox = cx + side_sign * nx * split_amt * 28.0
        oy = cy + side_sign * ny * split_amt * 28.0
        R = 68.0 * scale

        # Outer rotating sacred astrolabe rings
        px_circle(target_sp, ox, oy, R, PAL["gold_dk"], 2)
        px_circle(target_sp, ox, oy, R * 0.84, PAL["gold_hi"], 1)
        # 12 astrolabe spokes & geometric diamond nodes
        for k in range(12):
            a = t * 0.6 * (1 if k % 2 == 0 else -0.5) + k * math.pi / 6.0
            r0, r1 = R * 0.84, R * 1.12
            px_line(target_sp, (ox + math.cos(a) * r0, oy + math.sin(a) * r0),
                    (ox + math.cos(a) * r1, oy + math.sin(a) * r1), PAL["gold_mid"], 1)
            nx_p, ny_p = ox + math.cos(a) * R, oy + math.sin(a) * R
            px_circle(target_fl, nx_p, ny_p, 2.2 * scale, PAL["gold_hot"])

        # Almond-shaped divine eye sclera
        eye_pts = [
            (ox - R * 0.76, oy),
            (ox - R * 0.32, oy - R * 0.36),
            (ox, oy - R * 0.44),
            (ox + R * 0.32, oy - R * 0.36),
            (ox + R * 0.76, oy),
            (ox + R * 0.32, oy + R * 0.36),
            (ox, oy + R * 0.44),
            (ox - R * 0.32, oy + R * 0.36),
        ]
        px_poly(target_sp, eye_pts, PAL["obsidian"])
        for k in range(len(eye_pts)):
            px_line(target_sp, eye_pts[k], eye_pts[(k + 1) % len(eye_pts)], PAL["gold_hot"], 2)

        # Blazing golden celestial iris + vertical slit pupil
        px_circle(target_sp, ox, oy, R * 0.30, PAL["ember"])
        px_circle(target_sp, ox, oy, R * 0.23, PAL["gold_hi"])
        px_circle(target_sp, ox, oy, R * 0.14, PAL["white_hot"])
        slit = [(ox, oy - R * 0.26), (ox + R * 0.05, oy), (ox, oy + R * 0.26), (ox - R * 0.05, oy)]
        px_poly(target_sp, slit, PAL["void"])
        px_star_flare(target_fl, ox, oy, R * 0.55, R * 0.22, PAL["gold_mid"], PAL["white_hot"])

    if split_amt <= 0.01:
        render_half(0.0, sp, fl)
    else:
        # Render both halves separately and clip strictly along the diagonal slash plane!
        yy, xx = np.mgrid[0:PH, 0:PW]
        signed_d = (xx - cx) * nx + (yy - cy) * ny
        for side_sign in (-1.0, 1.0):
            s_tmp = new_canvas(PW, PH)
            f_tmp = new_canvas(PW, PH)
            render_half(side_sign, s_tmp, f_tmp)
            keep = (signed_d * side_sign) >= (split_amt * 6.0)
            s_tmp[~keep] = 0
            f_tmp[~keep] = 0
            alpha_blit(sp, s_tmp)
            add_blit(fl, f_tmp, 1.0)
        # Blinding diagonal white-gold cleave beam ripping right through the sky!
        beam_w = max(2, int((1.0 - min(0.8, split_amt * 0.6)) * 12))
        p_a = (cx - ny * 260, cy + nx * 260)
        p_b = (cx + ny * 260, cy - nx * 260)
        px_line(fl, p_a, p_b, PAL["gold_mid"], beam_w + 6)
        px_line(fl, p_a, p_b, PAL["white_hot"], beam_w)

    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.95)


def draw_sagging_chain(canvas, p0, p1, sag=16.0, links=14, col=None):
    """Draw a crisp pixel-art linked chain sagging naturally between two anchor points."""
    if col is None:
        col = PAL["ash_light"]
    for i in range(links):
        u = i / max(1, links - 1)
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u + math.sin(u * math.pi) * sag
        dx = (p1[0] - p0[0]) / links
        dy = (p1[1] - p0[1]) / links + math.cos(u * math.pi) * sag * math.pi / links
        ang_deg = math.degrees(math.atan2(dy, dx))
        rx = 5.0 if i % 2 == 0 else 3.2
        ry = 2.4 if i % 2 == 0 else 1.4
        px_ellipse(canvas, x, y, rx, ry, ang_deg, PAL["void"], 2)
        px_ellipse(canvas, x, y, rx, ry, ang_deg, col, 1)


def draw_outro_hilltop(canvas, t, sunrise_prog=0.5):
    """Serene pixel-art closing shot: hilltop silhouette, planted Dawnmaker, Phainon silhouette, distant ruins & dawn."""
    from pixel_hero import draw_dawnmaker, draw_phainon_full

    # Distant ruined Amphoreus marble columns far across the misty valley
    for (rx, rh) in ((48, 36), (72, 26), (94, 42), (382, 34), (408, 22), (434, 44)):
        px_rect(canvas, rx - 3, 198 - rh, rx + 3, 205, PAL["indigo"])
        px_line(canvas, (rx + 3, 198 - rh), (rx + 3, 205), PAL["gold_dk"], 1)

    # Distant soft mountain ridges
    ridge1 = [(0, 270), (0, 206), (65, 192), (140, 202), (235, 186), (340, 198), (425, 188), (480, 196), (480, 270)]
    px_dither_gradient_poly(canvas, ridge1, PAL["indigo"], PAL["obsidian"], 186, 235)

    # Foreground heroic cliff hilltop on the left-center
    hill = [(0, 270), (0, 212), (88, 204), (175, 196), (255, 206), (330, 232), (480, 248), (480, 270)]
    px_poly(canvas, hill, PAL["void"])
    for i in range(1, len(hill) - 2):
        px_line(canvas, hill[i], hill[i + 1], PAL["gold_hi"] if i < 4 else PAL["gold_dk"], 1)

    # Grass pixel blades swaying gently in morning breeze
    for k in range(32):
        gx = 12 + k * 9
        gy = 205 if gx < 240 else 215 + (gx - 240) * 0.25
        sw = math.sin(t * 2.2 + k * 0.7) * 2.5
        px_line(canvas, (gx, gy), (gx + sw, gy - 6 - (k % 3) * 2), PAL["void"], 1)

    # Phainon standing peacefully facing the dawn beside planted Dawnmaker!
    draw_phainon_full(canvas, 136, 202, scale=1.12, pose="stand_back", t=t, flip=1.0,
                      flame_wings=0, sword_fire=0.0, eye_glow=0.0, wind=0.75)

    # Dawnmaker greatsword planted upright in the hilltop!
    sx, sy = 186, 152
    draw_dawnmaker(canvas, sx, sy, math.pi * 0.5 + 0.06, length=68.0, scale=0.82,
                   fire_intensity=0.32 + 0.22 * math.sin(t * 2.5), t=t)

    # Fluttering white-gold scarf + Cyrene's delicate pink-gold memory ribbon blowing in the dawn breeze!
    sp = new_canvas(PW, PH)
    w1 = math.sin(t * 3.8) * 5.0
    w2 = math.sin(t * 3.8 - 1.2) * 8.5
    scarf = [
        (sx - 2, sy + 2),
        (sx + 18, sy - 2 + w1 * 0.4),
        (sx + 44, sy + 4 + w2 * 0.7),
        (sx + 56, sy + 12 + w2),
        (sx + 38, sy + 13 + w2 * 0.5),
        (sx + 16, sy + 6 + w1 * 0.3),
    ]
    px_poly(sp, scarf, PAL["cloth_w"])
    px_line(sp, scarf[2], scarf[3], PAL["gold_hi"], 1)
    # Secondary pink-lavender memory ribbon (PhiLia093 / Cyrene easter egg!)
    w3 = math.sin(t * 4.4 - 0.8) * 6.5
    rib = [
        (sx, sy + 5),
        (sx + 16, sy + 8 + w1 * 0.3),
        (sx + 38, sy + 14 + w3 * 0.7),
        (sx + 48, sy + 19 + w3),
        (sx + 35, sy + 18 + w3 * 0.5),
    ]
    px_poly(sp, rib, (242, 146, 198, 255))
    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)


# ---------------------------------------------------------------------------
# 4. DETERMINISTIC HIGH-DENSITY VECTORIZED PIXEL PARTICLE SYSTEMS
# ---------------------------------------------------------------------------

def draw_embers(canvas, t, count=140, speed_x=-32.0, speed_y=-48.0, palette="solar", intensity=1.0):
    """Fully vectorized NumPy rising pixel embers/sparks (<0.3ms/frame)."""
    if intensity <= 0.05 or count <= 0:
        return
    idx = np.arange(count, dtype=np.float32)
    h1 = np.mod(np.sin(idx * 12.9898 + 1.23) * 43758.5453, 1.0)
    h2 = np.mod(np.sin(idx * 78.233 + 4.56) * 43758.5453, 1.0)
    h3 = np.mod(np.sin(idx * 39.425 + 7.89) * 43758.5453, 1.0)

    spd = 0.55 + h3 * 1.15
    ix = np.mod(h1 * PW + t * speed_x * spd + np.sin(t * (2.5 + h2 * 3.0) + idx) * 10.0, PW).astype(np.int32)
    iy = np.mod(h2 * PH + t * speed_y * spd, PH).astype(np.int32)

    if palette == "solar":
        cols = np.array([PAL["ember"], PAL["gold_mid"], PAL["gold_hi"], PAL["white_hot"]], dtype=np.uint8)
    elif palette == "glass":
        cols = np.array([PAL["cyan_mid"], PAL["cyan_hi"], PAL["cyan_hot"], PAL["gold_hot"]], dtype=np.uint8)
    elif palette == "corrupt":
        cols = np.array([PAL["crimson"], PAL["mag_hi"], PAL["gold_hi"], PAL["white_hot"]], dtype=np.uint8)
    else:
        cols = np.array([PAL["ash_mid"], PAL["ash_light"], PAL["gold_mid"], PAL["white_hot"]], dtype=np.uint8)

    c_arr = cols[np.arange(count) % len(cols)]
    canvas[iy, ix] = c_arr

    # Make every 5th ember a crisp 2x2 glowing pixel spark
    if intensity > 0.6:
        m2 = (np.arange(count) % 5 == 0) & (ix < PW - 1) & (iy < PH - 1)
        x2, y2, c2 = ix[m2], iy[m2], c_arr[m2]
        canvas[y2, x2 + 1] = c2
        canvas[y2 + 1, x2] = c2
        canvas[y2 + 1, x2 + 1] = c2


def draw_speed_lines(canvas, cx, cy, t, count=36, color=None, inner_r=75.0, intensity=1.0):
    """Anime Sakuga radial pixel speed lines converging on focal point."""
    if intensity <= 0.05:
        return
    if color is None:
        color = PAL["gold_hi"]
    fl = new_canvas(PW, PH)
    for k in range(count):
        ang = (k / count) * 6.283185 + math.sin(k * 7.1 + int(t * 24) * 0.9) * 0.08
        r0 = inner_r + ((k * 37 + int(t * 24) * 29) % 70)
        r1 = 300.0
        p0 = (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
        p1 = (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
        px_line(fl, p0, p1, color if k % 3 else PAL["white_hot"], 2 if k % 5 == 0 else 1)
    add_blit(canvas, fl, min(1.0, intensity * 0.75))


def draw_shockwave_ring(canvas, cx, cy, age_s, max_r=220.0, color=None):
    """Crisp expanding double pixel shockwave ring triggered on heavy drops & hits."""
    if age_s < 0.0 or age_s > 0.65:
        return
    if color is None:
        color = PAL["gold_hot"]
    u = age_s / 0.65
    r = (1.0 - (1.0 - u) ** 2.6) * max_r
    fl = new_canvas(PW, PH)
    thick = max(1, int((1.0 - u) * 5.0))
    px_circle(fl, cx, cy, r, color, thick)
    if r > 12:
        px_circle(fl, cx, cy, r * 0.84, PAL["ember"], 1)
    add_blit(canvas, fl, (1.0 - u) * 0.95)


def draw_digital_rain_columns(canvas, t, count=26, color=None, intensity=0.6):
    """Subtle pixel-digital falling data ticks & glitch blocks (Amphoreus Scepter motif)."""
    if intensity <= 0.05:
        return
    if color is None:
        color = PAL["cyan_mid"]
    fl = new_canvas(PW, PH)
    for k in range(count):
        x = int((k * 19 + 7) % PW)
        spd = 35.0 + (k % 5) * 18.0
        y_head = int((t * spd + k * 41.3) % (PH + 60)) - 20
        length = 12 + (k % 4) * 8
        for j in range(0, length, 3):
            yy = y_head - j
            if 0 <= yy < PH:
                w_bit = 2 if ((k + j + int(t * 8)) % 3 == 0) else 1
                c = PAL["white_hot"] if j == 0 else color
                px_rect(fl, x, yy, x + w_bit, yy + 1, c)
    add_blit(canvas, fl, intensity)
