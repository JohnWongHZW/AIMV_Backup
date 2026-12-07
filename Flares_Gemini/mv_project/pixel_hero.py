"""Handcrafted procedural pixel-art character sprites for Phainon & Dawnmaker.
All coordinates operate in 480x270 native pixel space for razor-sharp 4x integer 1080p scaling.
"""
import math
import numpy as np
from pixel_primitives import (
    PW, PH, PAL, new_canvas, px_poly, px_line, px_circle, px_ellipse, px_rect,
    px_dither_poly, px_dither_gradient_poly, apply_pixel_outline, alpha_blit,
    add_blit, px_glow_dot, px_star_flare
)


def _rot(pts, cx, cy, angle_rad):
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def _xform(pts, ox, oy, scale=1.0, flip=1.0, rot_rad=0.0):
    c, s = math.cos(rot_rad), math.sin(rot_rad)
    out = []
    for x, y in pts:
        sx = x * scale * flip
        sy = y * scale
        rx = sx * c - sy * s + ox
        ry = sx * s + sy * c + oy
        out.append((rx, ry))
    return out


def draw_dawnmaker(canvas, hx, hy, angle_rad, length=74.0, scale=1.0, fire_intensity=1.0, t=0.0):
    """Draw the iconic sun-forged greatsword Dawnmaker anchored at its hilt (hx, hy)."""
    sp = new_canvas(canvas.shape[1], canvas.shape[0])
    L = length * scale
    W = 6.2 * scale

    # Build sword along +X axis from grip (-16) to tip (+L), then rotate by angle_rad
    def pt(x, y):
        c, s = math.cos(angle_rad), math.sin(angle_rad)
        return (hx + x * c - y * s, hy + x * s + y * c)

    # Pommel & grip
    grip = [pt(-17 * scale, -1.8 * scale), pt(0, -1.8 * scale), pt(0, 1.8 * scale), pt(-17 * scale, 1.8 * scale)]
    px_poly(sp, grip, PAL["coat_mid"])
    pommel = [pt(-21 * scale, 0), pt(-17 * scale, -3.5 * scale), pt(-14 * scale, 0), pt(-17 * scale, 3.5 * scale)]
    px_poly(sp, pommel, PAL["gold_hi"])

    # Main greatsword blade (obsidian outer edge + golden inner bevel + white-hot core)
    blade_outer = [
        pt(2 * scale, -W),
        pt(L * 0.78, -W * 0.85),
        pt(L * 0.88, -W * 1.15),  # Solar notch / flare barb
        pt(L, 0),
        pt(L * 0.88, W * 1.15),
        pt(L * 0.78, W * 0.85),
        pt(2 * scale, W),
    ]
    px_poly(sp, blade_outer, PAL["coat_dark"])

    # Golden upper & lower cutting bevels
    bevel_top = [pt(3 * scale, -W), pt(L * 0.78, -W * 0.85), pt(L * 0.88, -W * 1.12), pt(L, 0), pt(L * 0.75, -W * 0.35), pt(3 * scale, -W * 0.45)]
    bevel_bot = [pt(3 * scale, W), pt(L * 0.78, W * 0.85), pt(L * 0.88, W * 1.12), pt(L, 0), pt(L * 0.75, W * 0.35), pt(3 * scale, W * 0.45)]
    px_poly(sp, bevel_top, PAL["gold_hi"])
    px_poly(sp, bevel_bot, PAL["gold_mid"])

    # Glowing molten fuller core
    core = [pt(5 * scale, -W * 0.34), pt(L * 0.80, -W * 0.22), pt(L * 0.94, 0), pt(L * 0.80, W * 0.22), pt(5 * scale, W * 0.34)]
    px_poly(sp, core, PAL["white_hot"] if fire_intensity > 0.6 else PAL["gold_hot"])

    # Sunburst ornate crossguard
    guard = [
        pt(-2 * scale, -W * 2.1),
        pt(4 * scale, -W * 1.6),
        pt(9 * scale, -W * 1.05),
        pt(5 * scale, 0),
        pt(9 * scale, W * 1.05),
        pt(4 * scale, W * 1.6),
        pt(-2 * scale, W * 2.1),
        pt(-4 * scale, 0),
    ]
    px_poly(sp, guard, PAL["gold_hi"])
    px_circle(sp, *pt(2 * scale, 0), max(1.5, 2.8 * scale), PAL["white_hot"])

    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)

    # Blazing solar flame licks along blade
    if fire_intensity > 0.15:
        fl = new_canvas(canvas.shape[1], canvas.shape[0])
        n_licks = int(6 + 6 * fire_intensity)
        for i in range(n_licks):
            frac = 0.12 + 0.82 * ((i / n_licks + t * 0.8) % 1.0)
            side = -1 if (i % 2 == 0) else 1
            bx, by = pt(L * frac, side * W * 0.85)
            wobble = math.sin(t * 16.0 + i * 2.1) * 4.5 * scale
            fx, fy = pt(L * (frac + 0.12), side * (W * 1.9 + 5.5 * fire_intensity * scale) + wobble)
            tip = [
                pt(L * max(0.05, frac - 0.06), side * W * 0.55),
                (fx, fy),
                pt(L * min(0.99, frac + 0.08), side * W * 0.65),
            ]
            px_poly(fl, tip, PAL["ember"] if i % 3 == 0 else PAL["gold_mid"])
            if fire_intensity > 0.7:
                px_line(fl, (bx, by), (fx, fy), PAL["gold_hot"], 1)
        px_star_flare(fl, *pt(2 * scale, 0), 10 * scale * fire_intensity, 10 * scale * fire_intensity, PAL["gold_mid"], PAL["white_hot"])
        add_blit(canvas, fl, min(1.0, fire_intensity))


def draw_slash_arc(canvas, cx, cy, radius, a_start, a_end, thickness=16.0, hot_color=None):
    """Crisp Sakuga anime pixel greatsword crescent slash smear."""
    if hot_color is None:
        hot_color = PAL["white_hot"]
    fl = new_canvas(canvas.shape[1], canvas.shape[0])
    steps = 18
    outer_pts = []
    inner_pts = []
    mid_outer = []
    mid_inner = []
    for i in range(steps + 1):
        u = i / steps
        ang = a_start + (a_end - a_start) * u
        # Taper thickness cleanly at tail (u=0) and sharp tip (u=1)
        taper = math.sin(u * math.pi) ** 0.75 * (0.35 + 0.65 * u)
        r_out = radius + thickness * 0.55 * taper
        r_in = radius - thickness * 0.85 * taper
        r_mo = radius + thickness * 0.48 * taper
        r_mi = radius - thickness * 0.18 * taper
        ca, sa = math.cos(ang), math.sin(ang)
        outer_pts.append((cx + r_out * ca, cy + r_out * sa))
        inner_pts.append((cx + r_in * ca, cy + r_in * sa))
        mid_outer.append((cx + r_mo * ca, cy + r_mo * sa))
        mid_inner.append((cx + r_mi * ca, cy + r_mi * sa))

    poly_outer = outer_pts + list(reversed(inner_pts))
    px_dither_poly(fl, poly_outer, PAL["ember"], PAL["gold_mid"], 0.62)
    poly_core = mid_outer + list(reversed(mid_inner))
    px_poly(fl, poly_core, PAL["gold_hi"])
    # Razor-bright leading edge
    for i in range(len(outer_pts) - 1):
        if i > steps // 4:
            px_line(fl, outer_pts[i], outer_pts[i + 1], hot_color, 2 if i > steps // 2 else 1)
    add_blit(canvas, fl, 0.96)


def _draw_flame_wings(canvas, ox, oy, scale, t, num_pairs=2, spread=1.0, intensity=1.0):
    """Draw multi-layered blazing seraphic pixel flame wings behind Phainon."""
    fl = new_canvas(canvas.shape[1], canvas.shape[0])
    for pair in range(num_pairs):
        base_ang = (-0.52 + pair * 0.34) * spread
        wing_len = (58.0 - pair * 8.0) * scale * (0.85 + 0.25 * spread)
        flap = math.sin(t * 7.5 - pair * 0.9) * 0.16
        for side in (-1, 1):
            ang = base_ang + flap
            # Primary wing arm + 5 sweeping feather plumes
            for k in range(5):
                kf = k / 4.0
                fa = ang + kf * 0.42
                plen = wing_len * (1.0 - 0.32 * kf) * (0.92 + 0.12 * math.sin(t * 15.0 + k * 1.4 + pair))
                sx = ox + side * (5 + kf * 12) * scale
                sy = oy - (6 - pair * 5 - kf * 4) * scale
                mx = sx + side * math.cos(fa) * plen * 0.55
                my = sy + math.sin(fa) * plen * 0.55 - 8 * scale * (1 - kf)
                ex = sx + side * math.cos(fa + 0.14) * plen
                ey = sy + math.sin(fa + 0.14) * plen + math.sin(t * 18.0 + k * 1.7) * 3.0 * scale

                w_base = (5.5 - kf * 2.2) * scale
                plume_out = [
                    (sx, sy - w_base * 0.5),
                    (mx, my - w_base),
                    (ex, ey),
                    (mx, my + w_base * 0.7),
                    (sx, sy + w_base * 0.6),
                ]
                col_a = PAL["crimson"] if pair >= 2 else PAL["ember"]
                col_b = PAL["gold_mid"] if k % 2 == 0 else PAL["gold_hi"]
                px_dither_poly(fl, plume_out, col_a, col_b, 0.58)
                # Inner white-gold feather spine
                plume_in = [
                    (sx, sy),
                    (mx, my - w_base * 0.25),
                    (ex * 0.85 + sx * 0.15, ey * 0.85 + sy * 0.15),
                    (mx, my + w_base * 0.18),
                ]
                px_poly(fl, plume_in, PAL["gold_hot"] if k < 3 else PAL["gold_hi"])
    add_blit(canvas, fl, min(1.0, intensity))


def _quad_strand(p0, pc, p1, w0, w1, steps=6):
    """Build a sleek tapered curved anime hair strand polygon via quadratic Bezier."""
    left, right = [], []
    for i in range(steps + 1):
        u = i / steps
        iu = 1.0 - u
        x = iu * iu * p0[0] + 2 * iu * u * pc[0] + u * u * p1[0]
        y = iu * iu * p0[1] + 2 * iu * u * pc[1] + u * u * p1[1]
        dx = 2 * iu * (pc[0] - p0[0]) + 2 * u * (p1[0] - pc[0])
        dy = 2 * iu * (pc[1] - p0[1]) + 2 * u * (p1[1] - pc[1])
        L = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        w = w0 * (1.0 - u) ** 0.85 + w1 * u
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + list(reversed(right))


def _draw_spiky_hair(sp, hx, hy, scale, flip, t, wind=1.0):
    """Iconic silver-white spiky anime hair silhouette with curved wind-swept strands."""
    def p(x, y):
        return (hx + x * scale * flip, hy + y * scale)

    w1 = math.sin(t * 11.0) * 2.0 * wind
    w2 = math.sin(t * 13.5 + 1.2) * 2.6 * wind
    w3 = math.cos(t * 9.5 + 0.6) * 2.0 * wind

    # Crown base
    px_circle(sp, *p(-1, -4), 6.2 * scale, PAL["hair_sh"])

    # Sweeping curved back spikes (dark silver)
    for (a, b, c, w0) in [
        (p(-3, -6), p(-9 - w1 * 0.5, -9), p(-14 - w2, -5), 3.4 * scale),
        (p(-2, -7), p(-7 - w2 * 0.4, -13), p(-11 - w1, -12), 3.2 * scale),
        (p(0, -8),  p(-2, -14), p(-5 - w3 * 0.6, -16), 3.0 * scale),
        (p(2, -8),  p(6, -13), p(11, -9), 3.0 * scale),
        (p(-4, -1), p(-9 - w2 * 0.5, 1), p(-12 - w1, 5), 2.8 * scale),
    ]:
        px_poly(sp, _quad_strand(a, b, c, w0, 0.4 * scale, 5), PAL["hair_sh"])

    # Mid-tone layered anime locks
    for (a, b, c, w0) in [
        (p(-2, -8), p(-6 - w1 * 0.3, -11), p(-11 - w2 * 0.7, -8), 3.0 * scale),
        (p(0, -9),  p(3, -13), p(9, -10), 2.8 * scale),
        (p(3, -7),  p(9, -5), p(11, 1), 2.6 * scale),
        (p(1, -6),  p(3, -1), p(1, 3), 2.4 * scale),
        (p(-3, -5), p(-6, -1), p(-7 - w1 * 0.3, 4), 2.5 * scale),
    ]:
        px_poly(sp, _quad_strand(a, b, c, w0, 0.4 * scale, 5), PAL["hair_mid"])

    # Bright silver highlight bangs
    for (a, b, c, w0) in [
        (p(-1, -9), p(2, -11.5), p(7, -8), 2.0 * scale),
        (p(2, -7),  p(7, -4.5), p(8.5, 0), 1.8 * scale),
        (p(0, -6.5), p(1.5, -2.5), p(0.5, 1.5), 1.6 * scale),
        (p(-4, -7), p(-7, -8.5), p(-9.5 - w2 * 0.4, -5.5), 1.7 * scale),
    ]:
        px_poly(sp, _quad_strand(a, b, c, w0, 0.3 * scale, 4), PAL["hair_hi"])
    px_line(sp, p(-2, -9.5), p(5, -8), PAL["hair_spec"], 1)


def draw_phainon_full(canvas, ox, oy, scale=1.35, pose="run", t=0.0, flip=1.0,
                      flame_wings=0, wing_spread=1.0, sword_fire=1.0, halo=0.0,
                      slash_phase=0.0, eye_glow=1.0, wind=1.0):
    """Draw articulated full-body pixel-art Phainon with Dawnmaker & optional flame wings."""
    # Back layers: Halo & Flame wings
    if halo > 0.05:
        hl = new_canvas(canvas.shape[1], canvas.shape[0])
        hr = 26 * scale * (0.9 + 0.1 * math.sin(t * 6.0))
        hcx, hcy = ox, oy - 36 * scale
        px_circle(hl, hcx, hcy, hr, PAL["gold_hi"], 1)
        px_circle(hl, hcx, hcy, hr * 0.78, PAL["ember"], 1)
        # 8 rotating radiant spikes on the sun crown
        for k in range(8):
            a = t * 1.4 + k * math.pi / 4.0
            r0 = hr * 0.85
            r1 = hr * (1.42 if k % 2 == 0 else 1.20)
            px_line(hl, (hcx + math.cos(a) * r0, hcy + math.sin(a) * r0),
                    (hcx + math.cos(a) * r1, hcy + math.sin(a) * r1), PAL["gold_hot"], 1)
        add_blit(canvas, hl, min(1.0, halo))

    if flame_wings > 0:
        _draw_flame_wings(canvas, ox, oy - 22 * scale, scale, t, num_pairs=flame_wings, spread=wing_spread, intensity=min(1.0, sword_fire + 0.25))

    sp = new_canvas(canvas.shape[1], canvas.shape[0])

    def P(x, y):
        return (ox + x * scale * flip, oy + y * scale)

    # Pose kinematics (anchor oy = ground/feet level; head around y = -44)
    if pose == "kneel_chains":
        torso_lean = 0.22
        hip = (0, -14)
        sh = (4, -30)
        head = (7, -38)
        l_knee, l_foot = (-8, -5), (-14, 0)
        r_knee, r_foot = (10, -8), (6, 0)
        l_hand = (13, -20)
        r_hand = (15, -24)
        sword_ang = None
    elif pose == "run":
        cyc = t * 14.5
        bob = abs(math.sin(cyc)) * 3.5
        hip = (0, -21 - bob)
        sh = (6, -37 - bob)
        head = (9, -45 - bob)
        s1, s2 = math.sin(cyc), math.sin(cyc + math.pi)
        l_knee = (s1 * 10, -11 - bob * 0.5)
        l_foot = (s1 * 16 - 3, -max(0, -math.cos(cyc) * 7))
        r_knee = (s2 * 10, -11 - bob * 0.5)
        r_foot = (s2 * 16 - 3, -max(0, -math.cos(cyc + math.pi) * 7))
        l_hand = (14 + s2 * 4, -29 - bob)
        r_hand = (-6 + s1 * 4, -27 - bob)
        sword_ang = (-2.65 if flip > 0 else -0.49) + math.sin(cyc) * 0.14
    elif pose == "slash":
        # slash_phase in [0, 1): 0..0.25 windup, 0.25..0.65 active cleave, 0.65..1.0 follow-through
        p = slash_phase % 1.0
        hip = (2, -22)
        sh = (9 if p > 0.25 else -2, -37)
        head = (12 if p > 0.25 else 0, -45)
        l_knee, l_foot = (-9, -11), (-16, 0)
        r_knee, r_foot = (12, -11), (18, 0)
        if p < 0.25:
            r_hand = (-10, -46)
            l_hand = (-4, -40)
            sword_ang = (-2.4 if flip > 0 else -0.74)
        elif p < 0.65:
            u = (p - 0.25) / 0.40
            r_hand = (16, -34 + u * 16)
            l_hand = (11, -30 + u * 12)
            sword_ang = (-1.1 + u * 2.2) if flip > 0 else (math.pi + 1.1 - u * 2.2)
        else:
            r_hand = (18, -18)
            l_hand = (10, -24)
            sword_ang = 0.85 if flip > 0 else (math.pi - 0.85)
    elif pose == "ascend" or pose == "apotheosis":
        hover = math.sin(t * 4.5) * 4.0
        hip = (0, -24 + hover)
        sh = (1, -41 + hover)
        head = (2, -50 + hover)
        l_knee, l_foot = (-6, -12 + hover), (-10, 2 + hover)
        r_knee, r_foot = (7, -14 + hover), (4, -1 + hover)
        if pose == "apotheosis":
            r_hand = (16, -48 + hover)
            l_hand = (-15, -36 + hover)
            sword_ang = (-1.28 if flip > 0 else -1.86) + math.sin(t * 5.0) * 0.08
        else:
            r_hand = (15, -34 + hover)
            l_hand = (-14, -34 + hover)
            sword_ang = (0.35 if flip > 0 else math.pi - 0.35) + math.sin(t * 6.0) * 0.1
    elif pose == "leap_cleave":
        # Airborne overhead massive strike!
        hip = (-2, -26)
        sh = (4, -42)
        head = (8, -50)
        l_knee, l_foot = (-10, -15), (-18, -5)
        r_knee, r_foot = (10, -16), (6, -3)
        u = min(1.0, max(0.0, slash_phase))
        r_hand = (12, -52 + u * 34)
        l_hand = (8, -48 + u * 30)
        sword_ang = (-1.7 + u * 2.6) if flip > 0 else (math.pi + 1.7 - u * 2.6)
    else:  # stand_back
        hip = (0, -23)
        sh = (0, -40)
        head = (0, -48)
        l_knee, l_foot = (-5, -11), (-6, 0)
        r_knee, r_foot = (5, -11), (6, 0)
        l_hand = (-10, -26)
        r_hand = (10, -26)
        sword_ang = None

    # 1. Flowing Split Mantle / Cape (behind body!)
    wave1 = math.sin(t * 10.0) * 6.0 * wind
    wave2 = math.sin(t * 10.0 - 1.3) * 10.0 * wind
    wave3 = math.sin(t * 10.0 - 2.4) * 13.0 * wind
    cape_dir = -1.0 if pose in ("run", "slash", "leap_cleave") else (-0.45 if pose == "kneel_chains" else -0.25)
    cape_outer = [
        P(sh[0] - 4, sh[1]),
        P(sh[0] + cape_dir * 18 - 6, sh[1] + 10 + wave1 * 0.4),
        P(sh[0] + cape_dir * 34 - 10, sh[1] + 24 + wave2 * 0.7),
        P(sh[0] + cape_dir * 42 - 6, sh[1] + 34 + wave3),
        P(sh[0] + cape_dir * 24 - 2, sh[1] + 29 + wave2 * 0.5),
        P(hip[0] - 2, hip[1] + 2),
    ]
    px_poly(sp, cape_outer, PAL["coat_dark"])
    # Golden inner lining edge on cape
    px_line(sp, P(sh[0] + cape_dir * 34 - 10, sh[1] + 24 + wave2 * 0.7),
            P(sh[0] + cape_dir * 42 - 6, sh[1] + 34 + wave3), PAL["gold_mid"], max(1, int(scale)))
    px_line(sp, P(sh[0] + cape_dir * 42 - 6, sh[1] + 34 + wave3),
            P(sh[0] + cape_dir * 24 - 2, sh[1] + 29 + wave2 * 0.5), PAL["gold_hi"], max(1, int(scale)))

    # Secondary scarf tail
    scarf = [
        P(sh[0] - 2, sh[1] - 2),
        P(sh[0] + cape_dir * 22 - 4, sh[1] + 2 - wave1 * 0.5),
        P(sh[0] + cape_dir * 36 - 8, sh[1] + 9 - wave2 * 0.7),
        P(sh[0] + cape_dir * 20 - 2, sh[1] + 9 - wave1 * 0.3),
    ]
    px_poly(sp, scarf, PAL["cloth_w"])

    # 2. Sleek Tapered Armored Legs & Pointed Greaves/Boots
    def draw_tapered_seg(a, b, wa, wb, col):
        pa, pb = P(*a), P(*b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        ra, rb = wa * scale * 0.5, wb * scale * 0.5
        pts = [
            (pa[0] + nx * ra, pa[1] + ny * ra),
            (pb[0] + nx * rb, pb[1] + ny * rb),
            (pb[0] - nx * rb, pb[1] - ny * rb),
            (pa[0] - nx * ra, pa[1] - ny * ra),
        ]
        px_poly(sp, pts, col)

    def draw_limb(a, b, c, w_up, w_lo, col_up, col_lo, is_leg=False):
        draw_tapered_seg(a, b, w_up, w_up * 0.78, col_up)
        draw_tapered_seg(b, c, w_lo, w_lo * 0.55, col_lo)
        if is_leg:
            # Sleek pointed warrior boot toe!
            pc = P(*c)
            toe = [
                (pc[0] - 2 * scale * flip, pc[1] - 2 * scale),
                (pc[0] + 6 * scale * flip, pc[1] + 0.5 * scale),
                (pc[0] - 2 * scale * flip, pc[1] + 1.5 * scale),
            ]
            px_poly(sp, toe, col_lo)

    draw_limb(hip, l_knee, l_foot, 5.2, 4.2, PAL["coat_dark"], PAL["coat_mid"], is_leg=True)
    draw_limb(hip, r_knee, r_foot, 5.4, 4.4, PAL["coat_mid"], PAL["coat_hi"], is_leg=True)
    # Gold kneeguard plates
    px_poly(sp, [P(r_knee[0] - 2, r_knee[1] - 2), P(r_knee[0] + 3, r_knee[1]), P(r_knee[0] - 1, r_knee[1] + 3)], PAL["gold_hi"])
    px_poly(sp, [P(l_knee[0] - 2, l_knee[1] - 2), P(l_knee[0] + 3, l_knee[1]), P(l_knee[0] - 1, l_knee[1] + 3)], PAL["gold_mid"])

    # 3. Torso & Armored Chestplate (white inner tunic + dark-gold coat + glowing Coreflame scar!)
    torso = [
        P(sh[0] - 7, sh[1]),
        P(sh[0] + 7, sh[1]),
        P(hip[0] + 5, hip[1]),
        P(hip[0] - 5, hip[1]),
    ]
    px_poly(sp, torso, PAL["coat_mid"])
    # White tunic V-chest
    tunic = [
        P(sh[0] - 3.5, sh[1] + 1),
        P(sh[0] + 4.5, sh[1] + 1),
        P(hip[0] + 1.5, hip[1] - 2),
        P(hip[0] - 1.5, hip[1] - 2),
    ]
    px_poly(sp, tunic, PAL["cloth_w"])
    # Gold pauldron shoulders
    px_poly(sp, [P(sh[0] - 9, sh[1] - 2), P(sh[0] - 3, sh[1] - 3), P(sh[0] - 4, sh[1] + 4), P(sh[0] - 10, sh[1] + 3)], PAL["gold_hi"])
    px_poly(sp, [P(sh[0] + 3, sh[1] - 3), P(sh[0] + 10, sh[1] - 2), P(sh[0] + 10, sh[1] + 3), P(sh[0] + 4, sh[1] + 4)], PAL["gold_hi"])
    # Gold sash belt
    px_line(sp, P(hip[0] - 5, hip[1] - 1), P(hip[0] + 5, hip[1] - 1), PAL["gold_hi"], max(1, int(round(2 * scale))))

    # Glowing Golden Blood Coreflame in Chest!
    cx_chest, cy_chest = P((sh[0] + hip[0]) * 0.5 + 1.0, (sh[1] + hip[1]) * 0.5 - 2.0)
    if sword_fire > 0.2:
        px_circle(sp, cx_chest, cy_chest, max(1.5, 2.8 * scale), PAL["gold_hi"])
        px_circle(sp, cx_chest, cy_chest, max(1.0, 1.5 * scale), PAL["white_hot"])

    # 4. Arms & Gauntlets
    l_elb = ((sh[0] - 5 + l_hand[0]) * 0.5, (sh[1] + l_hand[1]) * 0.5 + 3)
    r_elb = ((sh[0] + 5 + r_hand[0]) * 0.5, (sh[1] + r_hand[1]) * 0.5 + 3)
    draw_limb((sh[0] - 5, sh[1] + 2), l_elb, l_hand, 3.0, 2.8, PAL["coat_mid"], PAL["gold_mid"])
    draw_limb((sh[0] + 5, sh[1] + 2), r_elb, r_hand, 3.2, 3.0, PAL["coat_hi"], PAL["gold_hi"])

    # 5. Head, Face & Spiky Silver Hair
    hx_px, hy_px = P(*head)
    if pose != "stand_back":
        face = [
            P(head[0] - 4, head[1] - 5),
            P(head[0] + 5, head[1] - 5),
            P(head[0] + 5.5, head[1] + 2),
            P(head[0] + 1.5, head[1] + 6),
            P(head[0] - 3.5, head[1] + 3),
        ]
        px_poly(sp, face, PAL["skin_mid"])
        # Glowing fierce eye pixel
        ex, ey = P(head[0] + 3.0, head[1] - 0.5)
        eye_c = PAL["gold_hot"] if eye_glow > 0.5 else PAL["cyan_hi"]
        px_rect(sp, ex - 0.5 * scale, ey - 0.5 * scale, ex + 1.2 * scale, ey + 0.8 * scale, eye_c)
    _draw_spiky_hair(sp, hx_px, hy_px, scale, flip, t, wind=wind)

    # Apply crisp 1px pixel-art silhouette outline
    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)

    # 6. Draw Dawnmaker in hand
    if sword_ang is not None:
        rhx, rhy = P(*r_hand)
        draw_dawnmaker(canvas, rhx, rhy, sword_ang, length=72.0 if pose != "apotheosis" else 92.0,
                       scale=scale * 0.72, fire_intensity=sword_fire, t=t)

    # 7. Glowing chest flare & eye spark additive accent
    if sword_fire > 0.35 and pose != "stand_back":
        gl = new_canvas(canvas.shape[1], canvas.shape[0])
        px_star_flare(gl, cx_chest, cy_chest, 12 * scale * sword_fire, 12 * scale * sword_fire, PAL["gold_mid"], PAL["white_hot"])
        if eye_glow > 0.7:
            ex, ey = P(head[0] + 3.0, head[1] - 0.5)
            px_star_flare(gl, ex, ey, 8 * scale * eye_glow, 4 * scale * eye_glow, PAL["gold_hi"], PAL["white_hot"])
        add_blit(canvas, gl, 0.9)


def draw_phainon_portrait(canvas, cx, cy, scale=1.0, t=0.0, rage=0.7, digital_split=0.0,
                          gold_veins=0.6, flame_rise=0.8):
    """Hyper-detailed anime pixel-art close-up bust of Phainon (inspired by cover art).
    Operates at native 480x270 (~190x190 px detailed portrait).
    """
    sp = new_canvas(canvas.shape[1], canvas.shape[0])

    def P(x, y):
        return (cx + x * scale, cy + y * scale)

    w1 = math.sin(t * 7.0) * 3.5
    w2 = math.cos(t * 9.5 + 0.8) * 4.5
    w3 = math.sin(t * 12.0 + 1.6) * 3.0

    # 1. Broad Armored Shoulders & Mantle
    shoulders = [
        P(-96, 98), P(-76, 48), P(-34, 34), P(34, 34), P(78, 48), P(96, 98)
    ]
    px_poly(sp, shoulders, PAL["coat_dark"])
    # Left & Right ornate gold pauldrons
    px_poly(sp, [P(-86, 62), P(-68, 42), P(-36, 36), P(-44, 62), P(-76, 76)], PAL["coat_mid"])
    px_line(sp, P(-86, 62), P(-68, 42), PAL["gold_hi"], max(2, int(2 * scale)))
    px_line(sp, P(-68, 42), P(-36, 36), PAL["gold_hi"], max(2, int(2 * scale)))
    px_poly(sp, [P(86, 62), P(68, 42), P(36, 36), P(44, 62), P(76, 76)], PAL["coat_mid"])
    px_line(sp, P(86, 62), P(68, 42), PAL["gold_hi"], max(2, int(2 * scale)))
    px_line(sp, P(68, 42), P(36, 36), PAL["gold_hi"], max(2, int(2 * scale)))

    # White inner collar / chest opening with glowing solar heart
    px_poly(sp, [P(-30, 38), P(30, 38), P(18, 92), P(-18, 92)], PAL["cloth_w"])
    px_poly(sp, [P(-16, 46), P(16, 46), P(8, 86), P(-8, 86)], PAL["obsidian"])

    # 2. Neck & Shadow
    px_poly(sp, [P(-18, 22), P(18, 22), P(22, 48), P(-22, 48)], PAL["skin_sh"])
    px_poly(sp, [P(-12, 26), P(10, 26), P(14, 46), P(-10, 46)], PAL["skin_mid"])

    # 3. Back Layer of Sculpted Curved Spiky Silver Hair (flowing anime silhouette!)
    px_circle(sp, *P(0, -34), 46 * scale, PAL["hair_sh"])
    back_strands = [
        (P(-32, -48), P(-74 - w1, -46), P(-96 - w2, -16), 16 * scale),
        (P(-36, -24), P(-72 - w2, -6),  P(-84 - w1, 34),  15 * scale),
        (P(-26, -6),  P(-56 - w1, 20),  P(-64 - w2, 46),  11 * scale),
        (P(32, -48),  P(74 + w1, -46),  P(96 + w2, -16),  16 * scale),
        (P(36, -24),  P(72 + w2, -6),   P(84 + w1, 34),   15 * scale),
        (P(26, -6),   P(56 + w1, 20),   P(64 + w2, 46),   11 * scale),
        (P(-18, -62), P(-44 - w2 * 0.5, -86), P(-62 - w1 * 0.6, -74), 14 * scale),
        (P(0, -68),   P(-12, -96 - w3 * 0.5), P(-26 - w1 * 0.4, -92), 14 * scale),
        (P(8, -68),   P(28 + w3 * 0.5, -98),  P(48 + w2 * 0.4, -84),  15 * scale),
        (P(22, -60),  P(58 + w1 * 0.5, -78),  P(80 + w2 * 0.5, -56),  14 * scale),
    ]
    for a, b, c, w0 in back_strands:
        px_poly(sp, _quad_strand(a, b, c, w0, 1.2 * scale, 6), PAL["hair_sh"])

    # 4. Sculpted Angular Anime Face (sharp anime jawline & chin!)
    face_poly = [
        P(-34, -36), P(34, -36),
        P(33, -2), P(22, 20),
        P(4, 34), P(0, 36), P(-4, 34),
        P(-22, 20), P(-33, -2),
    ]
    px_poly(sp, face_poly, PAL["skin_mid"])
    # Left cheek cel shadow + forehead hair shadow + bright right cheek plane
    px_dither_poly(sp, [P(-34, -36), P(-2, -36), P(-8, 32), P(-22, 20), P(-33, -2)], PAL["skin_sh"], PAL["skin_mid"], 0.38)
    px_poly(sp, [P(8, -16), P(30, -10), P(28, 4), P(16, 20), P(7, 8)], PAL["skin_hi"])
    # Subtle cheekbone & chin shadow lines
    px_line(sp, P(-20, 18), P(-4, 33), PAL["skin_sh"], 1)
    if flame_rise > 0.3:
        px_line(sp, P(-19, 21), P(0, 35), PAL["gold_hi"], max(1, int(1.5 * scale)))
        px_line(sp, P(0, 35), P(19, 21), PAL["gold_hot"], max(1, int(2 * scale)))

    # 5. Intense Furrowed Brows & Fierce Sculpted Anime Eyes (higher, sharper!)
    # Thick slanted upper eyelash frames
    px_poly(sp, [P(-30, -17), P(-6, -10), P(-8, -4), P(-27, -7)], PAL["void"])
    px_poly(sp, [P(30, -17), P(6, -10), P(8, -4), P(27, -7)], PAL["void"])
    # Sharp white sclera
    px_poly(sp, [P(-26, -12), P(-8, -8), P(-10, -3), P(-24, -5)], PAL["white_hot"])
    px_poly(sp, [P(26, -12), P(8, -8), P(10, -3), P(24, -5)], PAL["white_hot"])
    # Irises: shift from piercing astral blue-violet to blazing molten gold with `rage`
    iris_outer = PAL["gold_mid"] if rage > 0.45 else PAL["cyan_mid"]
    iris_inner = PAL["gold_hot"] if rage > 0.45 else PAL["cyan_hi"]
    px_circle(sp, *P(-16, -7.5), max(2.5, 4.2 * scale), iris_outer)
    px_circle(sp, *P(16, -7.5), max(2.5, 4.2 * scale), iris_outer)
    px_circle(sp, *P(-16, -7.5), max(1.5, 2.3 * scale), iris_inner)
    px_circle(sp, *P(16, -7.5), max(1.5, 2.3 * scale), iris_inner)
    px_circle(sp, *P(-16, -7.5), max(1, 1.0 * scale), PAL["void"])
    px_circle(sp, *P(16, -7.5), max(1, 1.0 * scale), PAL["void"])
    px_rect(sp, *P(-18, -9.5), *P(-16.5, -8.0), PAL["white_hot"])
    px_rect(sp, *P(14, -9.5), *P(15.5, -8.0), PAL["white_hot"])
    # Lower eyelid accent ticks
    px_line(sp, P(-23, -3), P(-11, -1.5), PAL["skin_sh"], 1)
    px_line(sp, P(23, -3), P(11, -1.5), PAL["skin_sh"], 1)

    # Sharp furrowed silver brows
    px_line(sp, P(-31, -20), P(-5, -13), PAL["hair_sh"], max(2, int(2.2 * scale)))
    px_line(sp, P(31, -20), P(5, -13), PAL["hair_sh"], max(2, int(2.2 * scale)))
    px_line(sp, P(-4, -12), P(-3, -7), PAL["skin_sh"], 1)  # fierce brow furrow crease!
    px_line(sp, P(4, -12), P(3, -7), PAL["skin_sh"], 1)

    # Clean anime nose shadow
    px_line(sp, P(0, -6), P(-1.5, 5), PAL["skin_sh"], max(1, int(1.3 * scale)))
    px_line(sp, P(-1.5, 5), P(1.5, 6), PAL["skin_sh"], 1)

    # Gritted fierce teeth / resolute mouth
    if rage > 0.6:
        mouth = [P(-13, 16), P(13, 15), P(10, 22), P(-10, 23)]
        px_poly(sp, mouth, PAL["void"])
        teeth = [P(-11, 17), P(11, 16.5), P(9, 20.8), P(-9, 21.5)]
        px_poly(sp, teeth, PAL["white_hot"])
        px_line(sp, P(-10, 19), P(10, 18.5), PAL["ash_mid"], 1)
    else:
        px_line(sp, P(-10, 18), P(0, 17), PAL["void"], max(1, int(1.5 * scale)))
        px_line(sp, P(0, 17), P(10, 18.5), PAL["void"], max(1, int(1.5 * scale)))

    # 6. Golden Blood Fissures / Veins cracking on cheek & brow!
    if gold_veins > 0.15:
        vcol = PAL["gold_hot"] if gold_veins > 0.6 else PAL["gold_mid"]
        px_line(sp, P(24, 12), P(15, 6), vcol, 1)
        px_line(sp, P(15, 6), P(19, 0), vcol, 1)
        px_line(sp, P(15, 6), P(9, 9), PAL["ember"], 1)
        px_line(sp, P(-25, 4), P(-18, 12), vcol, 1)
        px_line(sp, P(-18, 12), P(-22, 19), PAL["ember"], 1)

    # 7. Foreground Sweeping Curved Spiky Silver-White Bangs & Framing Locks!
    fg_mid_strands = [
        # Sweeping crown & side bangs framing face cleanly
        (P(-10, -72), P(-44, -64), P(-68 - w1 * 0.6, -24), 13 * scale),
        (P(-28, -56), P(-56 - w1 * 0.5, -28), P(-54 - w2 * 0.6, 22), 11 * scale),
        (P(-24, -60), P(-34, -36), P(-28, -10), 9.5 * scale),
        # Iconic center-swept spiky locks dipping between brows!
        (P(-8, -74),  P(-12, -46), P(-15, -14), 8.5 * scale),
        (P(4, -76),   P(2, -44),   P(-3, -6),   9.0 * scale),
        (P(14, -72),  P(22, -46),  P(18, -14),  8.5 * scale),
        # Right sweeping face-framing locks
        (P(14, -72),  P(46, -60),  P(68 + w1 * 0.6, -22), 13 * scale),
        (P(28, -54),  P(56 + w1 * 0.5, -24), P(54 + w2 * 0.6, 24), 11 * scale),
        # Wild swept top spikes
        (P(-6, -68),  P(-34 - w2 * 0.4, -84), P(-56 - w1 * 0.5, -62), 11 * scale),
        (P(4, -70),   P(24 + w3 * 0.5, -94),  P(46 + w1 * 0.4, -74),  12 * scale),
        (P(22, -62),  P(54 + w2 * 0.4, -72),  P(76 + w1 * 0.5, -42),  11 * scale),
    ]
    for a, b, c, w0 in fg_mid_strands:
        px_poly(sp, _quad_strand(a, b, c, w0, 1.0 * scale, 6), PAL["hair_mid"])

    # Bright silver cel-shaded highlight ribbons inside the bangs!
    fg_hi_strands = [
        (P(-4, -70),  P(-26, -60), P(-44, -32), 7.0 * scale),
        (P(4, -72),   P(4, -46),   P(-1, -16),  5.2 * scale),
        (P(14, -68),  P(22, -46),  P(19, -20),  5.0 * scale),
        (P(18, -66),  P(44, -52),  P(56 + w1 * 0.4, -22), 7.2 * scale),
        (P(30, -48),  P(50 + w1 * 0.4, -22), P(48 + w2 * 0.4, 12), 5.5 * scale),
        (P(-28, -48), P(-48 - w1 * 0.4, -22), P(-46 - w2 * 0.4, 10), 5.5 * scale),
        (P(6, -68),   P(24 + w3 * 0.4, -86), P(40 + w1 * 0.3, -72), 6.0 * scale),
    ]
    for a, b, c, w0 in fg_hi_strands:
        px_poly(sp, _quad_strand(a, b, c, w0, 0.8 * scale, 5), PAL["hair_hi"])

    # Crisp anime white specular crown arc + warm golden flame rim-light along lower locks
    px_line(sp, P(-24, -58), P(-6, -66), PAL["hair_spec"], max(1, int(1.6 * scale)))
    px_line(sp, P(6, -66), P(28, -56), PAL["hair_spec"], max(1, int(1.6 * scale)))
    if flame_rise > 0.3:
        px_line(sp, P(34, -10), P(54 + w2 * 0.6, 24), PAL["gold_hi"], max(1, int(1.6 * scale)))
        px_line(sp, P(-34, -10), P(-54 - w2 * 0.6, 22), PAL["gold_mid"], max(1, int(1.4 * scale)))

    sp = apply_pixel_outline(sp, PAL["void"], 1)

    # 8. Optional Cyber-Digital Neural Glitch Split (for Act 4 "Creepin' up my brain")
    if digital_split > 0.05:
        split_x = int(cx - 4 * scale + math.sin(t * 5.0) * 10 * digital_split)
        h, w = sp.shape[:2]
        left_mask = np.zeros((h, w), dtype=bool)
        left_mask[:, :max(0, min(w, split_x))] = True
        solid_left = left_mask & (sp[:, :, 3] > 128)
        # Convert left half into glowing cyan-wireframe scanline matrix!
        lum = (0.299 * sp[:, :, 0] + 0.587 * sp[:, :, 1] + 0.114 * sp[:, :, 2]) / 255.0
        yy = np.arange(h)[:, None]
        scan = ((yy + int(t * 24)) % 3) != 0
        # Blend toward cyan digital readout
        mix = min(1.0, digital_split)
        r_new = np.where(scan, lum * 40, lum * 12)
        g_new = np.where(scan, lum * 195 + 25, lum * 75)
        b_new = np.where(scan, lum * 255, lum * 130)
        sp[:, :, 0] = np.where(solid_left, (sp[:, :, 0] * (1 - mix) + r_new * mix).astype(np.uint8), sp[:, :, 0])
        sp[:, :, 1] = np.where(solid_left, (sp[:, :, 1] * (1 - mix) + g_new * mix).astype(np.uint8), sp[:, :, 1])
        sp[:, :, 2] = np.where(solid_left, (sp[:, :, 2] * (1 - mix) + b_new * mix).astype(np.uint8), sp[:, :, 2])
        # Glowing vertical digital seam line
        px_line(sp, (split_x, max(0, int(cy - 95 * scale))), (split_x, min(h - 1, int(cy + 95 * scale))), PAL["cyan_hot"], 1)

    alpha_blit(canvas, sp)

    # 9. Blazing Eye Solar Crosses & Rising Chest Flames (Additive Glow Layer)
    fl = new_canvas(canvas.shape[1], canvas.shape[0])
    if rage > 0.45:
        flare_s = (rage - 0.3) * 24.0 * scale
        px_star_flare(fl, *P(-16, -7.5), flare_s, flare_s * 0.42, PAL["gold_mid"], PAL["white_hot"])
        px_star_flare(fl, *P(16, -7.5), flare_s * 1.15, flare_s * 0.48, PAL["gold_mid"], PAL["white_hot"])
    elif digital_split > 0.2:
        px_star_flare(fl, *P(-16, -7.5), 14 * scale, 6 * scale, PAL["cyan_mid"], PAL["cyan_hot"])
        px_star_flare(fl, *P(16, -7.5), 16 * scale, 7 * scale, PAL["gold_mid"], PAL["white_hot"])

    if flame_rise > 0.1:
        # Blazing golden coreflame heart erupting at chest bottom
        px_glow_dot(fl, *P(0, 68), 8 * scale * flame_rise, 32 * scale * flame_rise, PAL["white_hot"], PAL["gold_mid"])
        # Swirling pixel flame tendrils sweeping across foreground!
        for k in range(10):
            phase = (t * 2.2 + k * 0.37) % 1.0
            sx = (-65 + k * 14.5 + math.sin(t * 8.0 + k * 1.9) * 12) * scale
            sy = (98 - phase * 115 * flame_rise) * scale
            sw = (11 - phase * 8) * scale
            pts = [
                P(sx / scale - sw * 0.5, sy / scale + 16),
                P(sx / scale + math.sin(t * 14 + k) * 9, sy / scale - 14),
                P(sx / scale + sw * 0.5, sy / scale + 16),
            ]
            px_dither_poly(fl, pts, PAL["ember"], PAL["gold_hi"], 0.65)
            if k % 2 == 0:
                px_line(fl, P(sx / scale, sy / scale + 12), P(sx / scale + math.sin(t * 14 + k) * 8, sy / scale - 10), PAL["gold_hot"], 1)
    add_blit(canvas, fl, 0.92)


def draw_eye_cutin(canvas, cy=135, strip_h=64, t=0.0, ignition=1.0, tilt=0.0):
    """Dramatic widescreen pixel-art anime eye cut-in bar (snapping open into golden flame!)."""
    w = canvas.shape[1]
    sp = new_canvas(w, canvas.shape[0])
    # Diagonal/horizontal black-bordered letterbox strip
    y0 = int(cy - strip_h * 0.5)
    y1 = int(cy + strip_h * 0.5)
    pts_bg = [(0, y0 + tilt), (w, y0 - tilt), (w, y1 - tilt), (0, y1 + tilt)]
    px_poly(sp, pts_bg, PAL["obsidian"])
    # High-contrast golden speed streaks inside cut-in
    for k in range(14):
        yy = y0 + 5 + (k * (strip_h - 10)) // 14
        x_shift = int((t * 420 + k * 53) % (w + 160)) - 80
        px_line(sp, (x_shift, yy), (x_shift + 75, yy), PAL["gold_dk"] if k % 2 == 0 else PAL["blood_dk"], 1)

    # Draw oversized hyper-sharp pixel eye pair centered
    for side in (-1, 1):
        ex = w * 0.5 + side * 74
        ey = cy
        # Skin highlight patch around eye
        px_poly(sp, [(ex - 54, ey - 22), (ex + 54, ey - 22), (ex + 46, ey + 20), (ex - 46, ey + 20)], PAL["skin_mid"])
        # Fierce slanted brow shadow
        brow = [
            (ex - 48 * side, ey - 18),
            (ex + 44 * side, ey - 6),
            (ex + 40 * side, ey - 15),
            (ex - 52 * side, ey - 25),
        ]
        px_poly(sp, brow, PAL["void"])
        # Eyelid opening animated by ignition
        open_h = max(2.0, min(14.0, 2.0 + 12.0 * ignition))
        eye_white = [
            (ex - 36 * side, ey - open_h * 0.4),
            (ex - 8 * side, ey - open_h),
            (ex + 32 * side, ey - open_h * 0.2),
            (ex + 18 * side, ey + open_h * 0.65),
            (ex - 26 * side, ey + open_h * 0.55),
        ]
        px_poly(sp, eye_white, PAL["white_hot"])
        # Thick upper lash line
        px_line(sp, (ex - 38 * side, ey - open_h * 0.4), (ex - 8 * side, ey - open_h - 1), PAL["void"], 3)
        px_line(sp, (ex - 8 * side, ey - open_h - 1), (ex + 34 * side, ey - open_h * 0.2), PAL["void"], 3)

        # Glowing Iris (blue -> blazing gold cross)
        ir_r = min(open_h * 0.92, 10.5)
        col_out = PAL["gold_mid"] if ignition > 0.5 else PAL["cyan_mid"]
        col_in = PAL["gold_hot"] if ignition > 0.5 else PAL["cyan_hi"]
        px_circle(sp, ex + 2 * side, ey, ir_r, PAL["void"])
        px_circle(sp, ex + 2 * side, ey, max(2, ir_r - 1.5), col_out)
        px_circle(sp, ex + 2 * side, ey, max(1.5, ir_r * 0.55), col_in)
        px_circle(sp, ex + 2 * side, ey, max(1, ir_r * 0.24), PAL["void"])
        px_rect(sp, ex - 2, ey - 4, ex + 1, ey - 1, PAL["white_hot"])

    # Silver hair spikes slashing across the center bridge
    px_poly(sp, [(w * 0.5 - 18, y0), (w * 0.5 + 14, y0), (w * 0.5 + 4, y1), (w * 0.5 - 6, y1 - 8)], PAL["hair_hi"])
    px_poly(sp, [(w * 0.5 - 6, y0), (w * 0.5 + 10, y0), (w * 0.5 + 2, y1 - 6)], PAL["hair_spec"])

    # Clip cleanly to strip border & add bright golden border frames
    mask = np.zeros((canvas.shape[0], w), dtype=np.uint8)
    import cv2
    cv2.fillPoly(mask, [np.round(np.array(pts_bg)).astype(np.int32).reshape((-1, 1, 2))], 255, lineType=cv2.LINE_4)
    sp[mask == 0] = 0
    px_line(sp, (0, y0 + tilt), (w, y0 - tilt), PAL["gold_hot"], 2)
    px_line(sp, (0, y1 + tilt), (w, y1 - tilt), PAL["gold_hot"], 2)
    alpha_blit(canvas, sp)

    if ignition > 0.55:
        fl = new_canvas(w, canvas.shape[0])
        s = (ignition - 0.45) * 48.0
        px_star_flare(fl, w * 0.5 - 72, cy, s, s * 0.35, PAL["gold_mid"], PAL["white_hot"])
        px_star_flare(fl, w * 0.5 + 76, cy, s, s * 0.35, PAL["gold_mid"], PAL["white_hot"])
        add_blit(canvas, fl, 0.95)


def draw_reaching_hand(canvas, cx, cy, scale=1.0, t=0.0):
    """Expressive backlit pixel hand reaching upward through shattered glass in Act 8."""
    sp = new_canvas(canvas.shape[1], canvas.shape[0])
    sway = math.sin(t * 2.2) * 3.0

    def P(x, y):
        return (cx + (x + sway * (1.0 - max(0, y) / 90.0)) * scale, cy + y * scale)

    # Forearm & wrist rising from bottom edge
    arm = [P(-12, 95), P(10, 95), P(9, 28), P(-10, 28)]
    px_poly(sp, arm, PAL["coat_dark"])
    # Torn cuff & glowing gold cuff trim
    px_poly(sp, [P(-13, 38), P(12, 34), P(11, 46), P(-14, 48)], PAL["coat_mid"])
    px_line(sp, P(-13, 38), P(12, 34), PAL["gold_mid"], 1)

    # Palm
    palm = [P(-11, 28), P(10, 28), P(14, 4), P(9, -6), P(-9, -6), P(-15, 8)]
    px_poly(sp, palm, PAL["obsidian"])

    # Five articulated reaching fingers (slight curl toward a tiny golden spark!)
    fingers = [
        # Thumb
        [P(-14, 14), P(-26, 2), P(-30, -8), P(-24, -10), P(-17, -1), P(-10, 8)],
        # Index
        [P(-10, -4), P(-15, -24), P(-12, -38), P(-6, -37), P(-7, -22), P(-4, -5)],
        # Middle
        [P(-3, -6), P(-4, -30), P(0, -45), P(5, -43), P(3, -27), P(3, -6)],
        # Ring
        [P(4, -5), P(9, -26), P(14, -39), P(18, -36), P(14, -22), P(9, -4)],
        # Pinky
        [P(10, -2), P(19, -18), P(24, -28), P(27, -25), P(21, -13), P(14, 4)],
    ]
    for f in fingers:
        px_poly(sp, f, PAL["obsidian"])
        # Delicate cyan-gold rim light along upper finger edges!
        px_line(sp, f[1], f[2], PAL["cyan_hi"], 1)
        px_line(sp, f[2], f[3], PAL["gold_hot"], 1)

    sp = apply_pixel_outline(sp, PAL["cyan_dk"], 1)
    alpha_blit(canvas, sp)

    # Floating tiny golden ember right above the fingertips
    fl = new_canvas(canvas.shape[1], canvas.shape[0])
    ex, ey = P(0 + math.sin(t * 3.1) * 4, -58 + math.cos(t * 2.5) * 4)
    px_glow_dot(fl, ex, ey, 2.5 * scale, 16 * scale, PAL["white_hot"], PAL["gold_hi"])
    px_star_flare(fl, ex, ey, 14 * scale, 14 * scale, PAL["gold_mid"], PAL["white_hot"])
    add_blit(canvas, fl, 0.95)
