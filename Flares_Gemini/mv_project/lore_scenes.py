"""HSR 3.4 Canonical Lore Pixel-Art Setpieces & Characters (480x270 native pixel space):
- Aedes Elysiae (哀丽秘榭) golden wheat fields, windmill & Black Tide corruption
- Okhema & Colossal Titan Kephale holding the Dawn Device (奥赫玛 & 凯法勒)
- Flame Reaver (盗火行者) combat sprite & Cracked Lunar Mask Identity Reveal
- Chrysos Heirs Easter Eggs: Cyrene, Aglaea, Mydei, Castorice, Tribbie, Anaxa
- Lord Ravager Zephyro (绝灭大君·焚风) monochrome storm duel & Mountain of Swords
- Galactic Icarus Solar-Meteor Charge across deep space
- Nanook, Aeon of Destruction (毁灭星神纳努克) cosmic bust + Cheek Scar & Golden Blood Drop!
- Astral Express (星穹列车) streaking across the dawn sky
"""
import math
import numpy as np
import cv2

from pixel_primitives import (
    PW, PH, PAL, new_canvas, px_poly, px_line, px_circle, px_ellipse, px_rect,
    px_dither_poly, px_dither_gradient_poly, apply_pixel_outline, alpha_blit,
    add_blit, px_glow_dot, px_star_flare
)
from pixel_hero import _quad_strand, draw_dawnmaker

# Extra Lore-Specific Pixel Palettes
LORE_PAL = {
    "wheat_dk":   (112,  82,  24, 255),
    "wheat_mid":  (204, 156,  42, 255),
    "wheat_hi":   (252, 224,  98, 255),
    "grass_dk":   ( 34,  64,  38, 255),
    "grass_mid":  ( 66, 114,  52, 255),
    "pink_dk":    (148,  52, 108, 255),
    "pink_mid":   (236, 120, 178, 255),
    "pink_hi":    (255, 206, 232, 255),
    "violet_dk":  ( 64,  24, 118, 255),
    "violet_mid": (146,  68, 224, 255),
    "violet_hi":  (220, 172, 255, 255),
    "emer_dk":    ( 16,  86,  68, 255),
    "emer_hi":    ( 76, 236, 178, 255),
    "nanook_dk":  ( 48,  34,  32, 255),
    "nanook_mid": ( 92,  64,  54, 255),
    "nanook_hi":  (148, 108,  86, 255),
    "z_black":    (  8,   8,  14, 255),
    "z_slate":    ( 72,  78,  98, 255),
    "z_white":    (248, 250, 255, 255),
}


# ---------------------------------------------------------------------------
# 1. AEDES ELYSIAE (哀丽秘榭) GOLDEN WHEAT FIELD, WINDMILL & CYRENE PETALS
# ---------------------------------------------------------------------------

def draw_aedes_elysiae_wheat(canvas, t, burn=0.0, show_windmill=True, show_petals=True, y_base=186, draw_hills=True):
    """Swaying golden wheat fields of Aedes Elysiae (burn=0 serene dawn, burn=1 Black Tide blaze!)."""
    if draw_hills:
        col_hill_a = LORE_PAL["grass_mid"] if burn < 0.45 else PAL["blood_dk"]
        col_hill_b = LORE_PAL["grass_dk"] if burn < 0.45 else PAL["void"]
        hill_back = [(0, PH), (0, y_base + 4), (110, y_base - 12), (245, y_base + 2), (370, y_base - 18), (PW, y_base - 4), (PW, PH)]
        px_dither_gradient_poly(canvas, hill_back, col_hill_a, col_hill_b, y_base - 18, PH)

    # Rustic wooden windmill on right hillside!
    if show_windmill:
        wx, wy = 368, y_base - 14
        tower_c = PAL["obsidian"] if burn > 0.5 else (82, 58, 46, 255)
        roof_c = PAL["crimson"] if burn > 0.5 else (142, 74, 52, 255)
        px_poly(canvas, [(wx - 11, wy + 10), (wx - 6, wy - 28), (wx + 6, wy - 28), (wx + 11, wy + 10)], tower_c)
        px_poly(canvas, [(wx - 9, wy - 28), (wx, wy - 38), (wx + 9, wy - 28)], roof_c)
        px_rect(canvas, wx - 2, wy - 16, wx + 2, wy - 10, PAL["gold_hot"])
        ang0 = t * (0.65 if burn < 0.5 else 2.2)
        hx, hy = wx, wy - 26
        for k in range(4):
            a = ang0 + k * math.pi * 0.5
            ca, sa = math.cos(a), math.sin(a)
            px_line(canvas, (hx, hy), (hx + ca * 26, hy + sa * 26), PAL["void"] if burn > 0.6 else (54, 36, 28, 255), 2)
            nx, ny = -sa, ca
            sail = [
                (hx + ca * 6, hy + sa * 6),
                (hx + ca * 25, hy + sa * 25),
                (hx + ca * 25 + nx * 6, hy + sa * 25 + ny * 6),
                (hx + ca * 6 + nx * 5, hy + sa * 6 + ny * 5),
            ]
            px_dither_poly(canvas, sail, PAL["ember"] if burn > 0.55 else PAL["cloth_w"],
                           PAL["gold_hi"] if burn > 0.55 else LORE_PAL["wheat_mid"], 0.45)

    if draw_hills:
        fg_hill = [(0, PH), (0, y_base + 18), (150, y_base + 8), (310, y_base + 16), (PW, y_base + 6), (PW, PH)]
        px_poly(canvas, fg_hill, PAL["void"] if burn > 0.5 else LORE_PAL["wheat_dk"])

    # Hundreds of layered pixel golden wheat stalks swaying in rhythmic wind waves!
    n_stalks = 135 if draw_hills else 95
    for i in range(n_stalks):
        row = i % 3
        x = (i * (PW / n_stalks) + row * 1.4) % PW
        yb = y_base + 16 + row * (22 if draw_hills else 14) + int(math.sin(x * 0.025) * 5)
        h = (22 if draw_hills else 16) + row * 6 + (i % 5) * 3
        wind = math.sin(t * (2.6 + burn * 4.0) + x * 0.045 + row) * (5.5 + row * 2.2)
        tip_x = x + wind
        tip_y = yb - h

        is_burnt = burn > 0.05 and ((1.0 - x / PW) < burn * 1.18 + math.sin(i) * 0.12)
        if is_burnt:
            stem_c = PAL["void"]
            head_c = PAL["ember"] if (i % 3 == 0) else PAL["gold_mid"]
        elif not draw_hills:
            # Twilight-gold backlit wheat stalks blending organically into dark hilltop!
            stem_c = PAL["gold_dk"] if row < 2 else LORE_PAL["wheat_dk"]
            head_c = PAL["gold_hi"] if (i % 2 == 0) else LORE_PAL["wheat_hi"]
        else:
            stem_c = LORE_PAL["wheat_dk"] if row == 0 else LORE_PAL["wheat_mid"]
            head_c = LORE_PAL["wheat_hi"] if (i % 2 == 0) else PAL["gold_hi"]

        px_line(canvas, (x, yb), (tip_x, tip_y), stem_c, 1)
        px_line(canvas, (tip_x - wind * 0.25, tip_y + 5), (tip_x, tip_y), head_c, 2 if row == 2 else 1)

    # Cyrene's drifting pink-lavender memory petals (PhiLia093)!
    if show_petals:
        for k in range(28):
            px = (k * 43.7 + t * (28.0 + (k % 4) * 10.0)) % (PW + 20) - 10
            py = (k * 29.3 + t * (12.0 + (k % 3) * 6.0) + math.sin(t * 3.0 + k) * 9.0) % PH
            c = LORE_PAL["pink_hi"] if k % 2 == 0 else LORE_PAL["pink_mid"]
            if burn > 0.65 and k % 3 == 0:
                c = PAL["ember"]
            px_rect(canvas, px, py, px + 2, py + 1, c)


# ---------------------------------------------------------------------------
# 2. OKHEMA & COLOSSAL TITAN KEPHALE HOLDING THE DAWN DEVICE (凯法勒 + 黎明机器)
# ---------------------------------------------------------------------------

def draw_okhema_kephale(canvas, t, crack=0.0):
    """Wide establishing shot of Okhema marble city & towering Titan Kephale holding the Dawn Device."""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)

    # Distant terraced classical Okhema marble cityscape & domes
    city_blocks = [
        (0, 212, 58, 270), (54, 198, 108, 270), (104, 216, 154, 270),
        (326, 214, 378, 270), (374, 196, 428, 270), (424, 210, 480, 270),
    ]
    for (x0, y0, x1, y1) in city_blocks:
        px_rect(sp, x0, y0, x1, y1, PAL["obsidian"])
        px_line(sp, (x0, y0), (x1, y0), PAL["gold_mid"], 1)
        # Tiny illuminated golden window pixels across Okhema!
        for wx in range(x0 + 6, x1 - 6, 9):
            for wy in range(y0 + 8, min(y1 - 8, y0 + 44), 10):
                if (wx * 3 + wy) % 5 != 0:
                    px_rect(sp, wx, wy, wx + 2, wy + 3, PAL["gold_hi"])
    # Classical domes left & right
    px_ellipse(sp, 82, 198, 24, 16, 0, PAL["indigo"], -1)
    px_ellipse(sp, 402, 196, 24, 16, 0, PAL["indigo"], -1)

    # COLOSSAL TITAN STATUE KEPHALE (center, kneeling/upholding the blazing Dawn Device!)
    cx, gy = 240, 256
    # Broad heroic titan torso & kneeling pillar-like limbs
    torso = [(cx - 34, gy), (cx - 46, gy - 68), (cx - 28, gy - 114), (cx + 28, gy - 114), (cx + 46, gy - 68), (cx + 34, gy)]
    px_dither_poly(sp, torso, PAL["void"], PAL["indigo"], 0.4)
    # Bowed titan head beneath the weight of the sun
    px_circle(sp, cx, gy - 118, 14, PAL["obsidian"])
    px_line(sp, (cx - 12, gy - 126), (cx + 12, gy - 126), PAL["gold_hi"], 2)  # Titan laurel brow

    # Two massive raised stone arms holding up the Dawn Device orb!
    l_arm = [(cx - 32, gy - 108), (cx - 70, gy - 134), (cx - 52, gy - 168), (cx - 38, gy - 162), (cx - 52, gy - 134), (cx - 22, gy - 96)]
    r_arm = [(cx + 32, gy - 108), (cx + 70, gy - 134), (cx + 52, gy - 168), (cx + 38, gy - 162), (cx + 52, gy - 134), (cx + 22, gy - 96)]
    px_poly(sp, l_arm, PAL["obsidian"])
    px_poly(sp, r_arm, PAL["obsidian"])
    # Golden solar rim-lighting along Kephale's raised shoulders & inner arms!
    px_line(sp, (cx - 32, gy - 108), (cx - 52, gy - 168), PAL["gold_hi"], 2)
    px_line(sp, (cx + 32, gy - 108), (cx + 52, gy - 168), PAL["gold_hi"], 2)

    # Black-Tide / Golden fissures cracking through Kephale when crack > 0!
    if crack > 0.1:
        fcol = PAL["crimson"] if crack > 0.6 else PAL["gold_hot"]
        px_line(sp, (cx - 4, gy - 106), (cx + 8, gy - 78), fcol, 2)
        px_line(sp, (cx + 8, gy - 78), (cx - 10, gy - 42), fcol, 2)
        px_line(sp, (cx + 8, gy - 78), (cx + 26, gy - 62), PAL["ember"], 1)

    # THE DAWN DEVICE (黎明机器) — Giant Mechanical-Celestial Sun Orb held overhead!
    dx, dy = cx, gy - 178
    r_orb = 30.0
    px_circle(fl, dx, dy, r_orb + 6, PAL["ember"], 2)
    px_circle(fl, dx, dy, r_orb, PAL["gold_mid"], -1)
    px_circle(fl, dx, dy, r_orb * 0.72, PAL["gold_hi"], -1)
    px_circle(fl, dx, dy, r_orb * 0.44, PAL["white_hot"], -1)
    # Mechanical astrolabe cage rings rotating around the Dawn Device
    px_ellipse(sp, dx, dy, r_orb * 1.45, r_orb * 0.45, t * 28.0, PAL["gold_hot"], 2)
    px_ellipse(sp, dx, dy, r_orb * 1.35, r_orb * 0.42, -t * 22.0 + 60.0, PAL["gold_mid"], 1)
    px_star_flare(fl, dx, dy, 65, 22, PAL["gold_hi"], PAL["white_hot"])

    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.92)


# ---------------------------------------------------------------------------
# 3. FLAME REAVER (盗火行者) & CRACKED LUNAR MASK IDENTITY REVEAL!
# ---------------------------------------------------------------------------

def draw_flame_reaver(canvas, ox, oy, scale=1.45, t=0.0, flip=-1.0, slash_phase=0.0):
    """The Flame Reaver (盗火行者 / 黑厄): hooded dark cloak, silver lunar mask, broken black-white sword."""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)

    def P(x, y): return (ox + x * scale * flip, oy + y * scale)
    p = slash_phase % 1.0
    sway = math.sin(t * 10.0) * 5.0

    # Tattered abyssal dark-indigo hooded cloak billowing menacingly
    cloak = [
        P(-10, -48), P(8, -48), P(14, -28),
        P(-26 - sway, -2), P(-38 - sway * 1.3, 0),
        P(-20 - sway * 0.6, -24), P(-16, -38),
    ]
    px_poly(sp, cloak, PAL["void"])
    px_dither_poly(sp, [P(-8, -44), P(8, -44), P(12, -16), P(-18 - sway * 0.4, -4)], PAL["obsidian"], PAL["indigo"], 0.45)

    # Legs in aggressive combat stance
    px_line(sp, P(-2, -20), P(-12, 0), PAL["coat_dark"], max(2, int(3.5 * scale)))
    px_line(sp, P(4, -20), P(14, 0), PAL["coat_mid"], max(2, int(3.5 * scale)))

    # Deep pointed hood & ICONIC SILVER CRACKED LUNAR MASK!
    hood = [P(-12, -48), P(-2, -56), P(10, -52), P(12, -38), P(-10, -38)]
    px_poly(sp, hood, PAL["void"])
    mask = [P(-2, -49), P(8, -48), P(9, -40), P(3, -36), P(-3, -40)]
    px_poly(sp, mask, PAL["hair_hi"])
    # Vertical abyssal slit + eerie glowing magenta-gold eye glint!
    px_line(sp, P(3, -49), P(3, -37), PAL["void"], 1)
    px_rect(sp, *P(4, -45), *P(6.5, -43), PAL["mag_hi"])

    # Black-and-white broken lunar ceremonial greatsword!
    hand = P(12, -28) if p < 0.4 else P(18, -20)
    ang = (-2.3 + p * 2.2) if flip > 0 else (math.pi + 2.3 - p * 2.2)
    c, s = math.cos(ang), math.sin(ang)
    L = 68.0 * scale
    W = 5.5 * scale
    def bp(x, y): return (hand[0] + x * c - y * s, hand[1] + x * s + y * c)
    # Jagged cracked monochrome-violet blade
    blade = [bp(0, -W), bp(L * 0.65, -W * 0.9), bp(L * 0.72, -W * 0.2), bp(L, -W * 0.6), bp(L * 0.88, W * 0.8), bp(0, W)]
    px_poly(sp, blade, PAL["void"])
    px_poly(sp, [bp(2, -W * 0.7), bp(L * 0.62, -W * 0.6), bp(L * 0.62, 0), bp(2, 0)], PAL["hair_hi"])
    px_line(fl, bp(0, 0), bp(L * 0.92, 0), PAL["mag_hi"], 2)
    # Crescent lunar hilt guard
    px_circle(sp, *bp(0, 0), 7.5 * scale, PAL["ash_light"], 2)

    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.9)


def draw_mask_shatter_reveal(canvas, cx=240, cy=135, scale=1.2, t=0.0, crack_prog=0.5):
    """ICONIC PLOT TWIST CLOSE-UP: Flame Reaver's sculpted lunar mask cracks apart revealing Phainon's fierce golden eye!"""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)
    def P(x, y): return (cx + x * scale, cy + y * scale)

    # Underneath layer: Sculpted Phainon face, furrowed brows, nose bridge & burning molten-gold eyes!
    px_poly(sp, [P(-46, -54), P(46, -54), P(42, 16), P(18, 44), P(0, 56), P(-18, 44), P(-42, 16)], PAL["skin_mid"])
    px_dither_poly(sp, [P(-46, -54), P(-2, -54), P(-8, 52), P(-42, 16)], PAL["skin_sh"], PAL["skin_mid"], 0.38)
    px_line(sp, P(0, -10), P(-2, 10), PAL["skin_sh"], 2)
    px_line(sp, P(-14, 28), P(14, 27), PAL["void"], 2)
    for sx in (-1, 1):
        px_line(sp, P(sx * 34, -22), P(sx * 8, -14), PAL["hair_sh"], 3)
        px_poly(sp, [P(sx * 34, -17), P(sx * 9, -10), P(sx * 11, -2), P(sx * 32, -5)], PAL["void"])
        px_poly(sp, [P(sx * 31, -12), P(sx * 11, -7), P(sx * 13, -3), P(sx * 29, -5)], PAL["white_hot"])
        px_circle(sp, *P(sx * 20, -7), 5.0 * scale, PAL["gold_mid"])
        px_circle(sp, *P(sx * 20, -7), 2.7 * scale, PAL["gold_hot"])
        px_circle(sp, *P(sx * 20, -7), 1.2 * scale, PAL["void"])
    # Silver hair bangs sweeping over forehead
    px_poly(sp, _quad_strand(P(-12, -72), P(-6, -38), P(-14, -4), 10 * scale, 1.5 * scale, 5), PAL["hair_hi"])
    px_poly(sp, _quad_strand(P(12, -72), P(22, -38), P(14, -8), 9 * scale, 1.5 * scale, 5), PAL["hair_mid"])

    # Top layer: Sleek curved gothic lunar mask splitting cleanly along a jagged diagonal fault!
    sep = crack_prog * 36.0
    rot_drop = crack_prog * 12.0
    mask_l = [
        P(-50 - sep, -42 + rot_drop), P(-28 - sep, -68 + rot_drop), P(-4 - sep, -72 + rot_drop),
        P(-12 - sep, -24 + rot_drop), P(4 - sep, 8 + rot_drop), P(-6 - sep, 60 + rot_drop),
        P(-34 - sep, 42 + rot_drop), P(-54 - sep, 6 + rot_drop),
    ]
    mask_r = [
        P(2 + sep * 1.25, -72 - rot_drop * 0.35), P(28 + sep * 1.25, -68 - rot_drop * 0.35),
        P(50 + sep * 1.25, -42 - rot_drop * 0.35), P(54 + sep * 1.25, 6 - rot_drop * 0.35),
        P(34 + sep * 1.25, 42 - rot_drop * 0.35), P(6 + sep * 1.25, 60 - rot_drop * 0.35),
        P(10 + sep * 1.25, 8 - rot_drop * 0.35), P(-8 + sep * 1.25, -24 - rot_drop * 0.35),
    ]
    px_dither_poly(sp, mask_l, PAL["hair_sh"], PAL["hair_mid"], 0.62)
    px_dither_poly(sp, mask_r, PAL["hair_mid"], PAL["hair_hi"], 0.68)
    # Ornate dark obsidian lunar eye-slits & carved temple filigree
    px_poly(sp, [P(-42 - sep, -20 + rot_drop), P(-16 - sep, -10 + rot_drop), P(-18 - sep, -4 + rot_drop), P(-40 - sep, -12 + rot_drop)], PAL["void"])
    px_poly(sp, [P(42 + sep * 1.25, -20 - rot_drop * 0.35), P(16 + sep * 1.25, -10 - rot_drop * 0.35), P(18 + sep * 1.25, -4 - rot_drop * 0.35), P(40 + sep * 1.25, -12 - rot_drop * 0.35)], PAL["void"])
    px_line(sp, P(-44 - sep, 12 + rot_drop), P(-18 - sep, 38 + rot_drop), PAL["indigo"], 2)
    px_line(sp, P(44 + sep * 1.25, 12 - rot_drop * 0.35), P(18 + sep * 1.25, 38 - rot_drop * 0.35), PAL["indigo"], 2)
    # Blazing golden-crimson fracture seam!
    px_line(fl, P(-4 - sep, -72 + rot_drop), P(-12 - sep, -24 + rot_drop), PAL["gold_hot"], 2)
    px_line(fl, P(-12 - sep, -24 + rot_drop), P(4 - sep, 8 + rot_drop), PAL["ember"], 2)
    px_line(fl, P(4 - sep, 8 + rot_drop), P(-6 - sep, 60 + rot_drop), PAL["gold_hot"], 2)
    px_line(fl, P(2 + sep * 1.25, -72 - rot_drop * 0.35), P(-8 + sep * 1.25, -24 - rot_drop * 0.35), PAL["gold_hot"], 2)

    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)

    if crack_prog > 0.22:
        px_star_flare(fl, *P(20, -7), 32 * scale * crack_prog, 14 * scale * crack_prog, PAL["gold_mid"], PAL["white_hot"])
    for k in range(18):
        ang = k * 2.399
        dist = crack_prog * (32 + (k % 5) * 24)
        fx = cx + math.cos(ang) * dist
        fy = cy + math.sin(ang) * dist
        px_poly(fl, [(fx, fy - 3), (fx + 4, fy), (fx, fy + 3), (fx - 2, fy)], PAL["hair_hi"] if k % 2 == 0 else PAL["gold_hot"])
    add_blit(canvas, fl, 0.95)


# ---------------------------------------------------------------------------
# 4. CHRYSOS HEIRS EASTER EGGS (阿格莱雅 / 万敌 / 遐蝶 / 缇宝 / 那刻夏 / 昔涟)
# ---------------------------------------------------------------------------

def draw_aglaea_threads(canvas, t, snap_prog=0.0):
    """Aglaea's shimmering Golden Threads (黄金织线) crisscrossing Okhema & snapping into golden sparks!"""
    fl = new_canvas(PW, PH)
    lines = [
        ((0, 32), (480, 140)), ((0, 88), (480, 28)), ((0, 165), (480, 74)),
        ((40, 0), (430, 235)), ((420, 0), (65, 220)), ((0, 120), (480, 195)),
    ]
    for i, (p0, p1) in enumerate(lines):
        wob = math.sin(t * 14.0 + i * 1.7) * 3.0
        mx = (p0[0] + p1[0]) * 0.5
        my = (p0[1] + p1[1]) * 0.5 + wob
        if snap_prog < 0.25 + i * 0.08:
            px_line(fl, p0, (mx, my), PAL["gold_hi"], 1)
            px_line(fl, (mx, my), p1, PAL["gold_hot"], 1)
        else:
            # Snapped thread recoiling into glowing gold beads!
            u = min(1.0, (snap_prog - (0.25 + i * 0.08)) * 2.5)
            p_l = (p0[0] + (mx - p0[0]) * (1.0 - u), p0[1] + (my - p0[1]) * (1.0 - u) + u * 24)
            p_r = (p1[0] + (mx - p1[0]) * (1.0 - u), p1[1] + (my - p1[1]) * (1.0 - u) + u * 24)
            px_line(fl, p0, p_l, PAL["gold_mid"], 1)
            px_line(fl, p1, p_r, PAL["gold_mid"], 1)
            if u < 0.6:
                px_star_flare(fl, mx, my, 16 * (1 - u), 16 * (1 - u), PAL["gold_hi"], PAL["white_hot"])
    add_blit(canvas, fl, 0.88)


def draw_mydei_lion_crest(canvas, cx, cy, scale=1.0, t=0.0, alpha=0.9):
    """Mydei (万敌 / 悬锋王储): Fierce Crimson-Gold Castrum Kremnos Lion Crest & Blood-Crystal Aura!"""
    fl = new_canvas(PW, PH)
    def P(x, y): return (cx + x * scale, cy + y * scale)
    # Roaring geometric pixel lion mane rays
    for k in range(12):
        a = k * (2.0 * math.pi / 12.0) + math.sin(t * 6.0) * 0.04
        r0, r1 = 22 * scale, (38 if k % 2 == 0 else 31) * scale
        tri = [
            (cx + math.cos(a - 0.18) * r0, cy + math.sin(a - 0.18) * r0),
            (cx + math.cos(a) * r1, cy + math.sin(a) * r1),
            (cx + math.cos(a + 0.18) * r0, cy + math.sin(a + 0.18) * r0),
        ]
        px_poly(fl, tri, PAL["crimson"] if k % 2 == 0 else PAL["gold_mid"])
    # Lion head angular shield
    head = [P(-16, -14), P(16, -14), P(20, 4), P(0, 22), P(-20, 4)]
    px_poly(fl, head, PAL["blood_dk"])
    px_line(fl, P(-16, -14), P(16, -14), PAL["gold_hi"], 2)
    px_line(fl, P(-20, 4), P(0, 22), PAL["gold_hi"], 2)
    px_line(fl, P(20, 4), P(0, 22), PAL["gold_hi"], 2)
    # Glowing fierce lion eyes & blood-crystal crown
    px_poly(fl, [P(-12, -4), P(-4, -1), P(-10, 2)], PAL["gold_hot"])
    px_poly(fl, [P(12, -4), P(4, -1), P(10, 2)], PAL["gold_hot"])
    px_poly(fl, [P(-4, -18), P(0, -28), P(4, -18), P(0, -10)], PAL["crimson"])
    add_blit(canvas, fl, alpha)


def draw_castorice_butterflies(canvas, t, count=16, cx=240, cy=135, spread_x=220, spread_y=110):
    """Castorice (遐蝶): Luminous Amethyst-Violet Pixel Death Butterflies fluttering softly."""
    fl = new_canvas(PW, PH)
    for k in range(count):
        seed = k * 19.7 + 3.1
        bx = cx + math.sin(t * (0.65 + (k % 4) * 0.15) + seed) * spread_x
        by = cy + math.cos(t * (0.55 + (k % 3) * 0.2) + seed * 1.3) * spread_y - (t * 8.0) % 40
        by = by % PH
        flap = 0.25 + 0.75 * abs(math.sin(t * (7.0 + (k % 3) * 2.0) + seed))
        sz = 5.0 + (k % 3) * 2.5
        # Left & Right faceted pixel butterfly wings!
        lw = [(bx, by), (bx - sz * 1.4 * flap, by - sz), (bx - sz * 1.1 * flap, by + sz * 0.7)]
        rw = [(bx, by), (bx + sz * 1.4 * flap, by - sz), (bx + sz * 1.1 * flap, by + sz * 0.7)]
        px_poly(fl, lw, LORE_PAL["violet_mid"] if k % 2 == 0 else LORE_PAL["violet_hi"])
        px_poly(fl, rw, LORE_PAL["violet_mid"] if k % 2 == 0 else LORE_PAL["violet_hi"])
        px_line(fl, (bx, by - 2), (bx, by + 3), PAL["white_hot"], 1)
    add_blit(canvas, fl, 0.90)


def draw_tribbie_gate(canvas, cx, cy, scale=1.0, t=0.0, alpha=0.85):
    """Tribbie (缇宝): Spinning Century Gate (百界门) & Three Mini-Star Orbs (Tribbie/Trianne/Trinnon)."""
    fl = new_canvas(PW, PH)
    R = 40.0 * scale
    px_circle(fl, cx, cy, R, PAL["gold_hi"], 2)
    px_circle(fl, cx, cy, R * 0.78, PAL["crimson"], 1)
    # Infinity hourglass / keyhole doorway in center
    door = [(cx - 10 * scale, cy + 20 * scale), (cx - 10 * scale, cy - 8 * scale),
            (cx, cy - 22 * scale), (cx + 10 * scale, cy - 8 * scale), (cx + 10 * scale, cy + 20 * scale)]
    px_dither_poly(fl, door, PAL["cyan_mid"], PAL["gold_hot"], 0.55)
    # Three orbiting crimson-gold stars representing the trio!
    for k in range(3):
        a = t * 2.4 + k * (2.0 * math.pi / 3.0)
        sx, sy = cx + math.cos(a) * R * 1.18, cy + math.sin(a) * R * 1.18
        px_glow_dot(fl, sx, sy, 2.5 * scale, 8.5 * scale, PAL["white_hot"], PAL["crimson"])
    add_blit(canvas, fl, alpha)


def draw_anaxa_astrolabe(canvas, cx, cy, scale=1.0, t=0.0, alpha=0.82):
    """Anaxa (那刻夏): Emerald-Gold Alchemical Transmutation Circle & Piercing Eye of Truth."""
    fl = new_canvas(PW, PH)
    R = 56.0 * scale
    px_circle(fl, cx, cy, R, LORE_PAL["emer_hi"], 1)
    px_circle(fl, cx, cy, R * 0.76, PAL["gold_hi"], 1)
    # Rotating inscribed hexagram (alchemical star)
    for off in (0.0, math.pi / 3.0):
        pts = [(cx + math.cos(t * 0.9 + off + k * 2.094) * R * 0.96,
                cy + math.sin(t * 0.9 + off + k * 2.094) * R * 0.96) for k in range(3)]
        for k in range(3):
            px_line(fl, pts[k], pts[(k + 1) % 3], LORE_PAL["emer_hi"] if off == 0 else PAL["gold_mid"], 1)
    px_star_flare(fl, cx, cy, 18 * scale, 8 * scale, LORE_PAL["emer_hi"], PAL["white_hot"])
    add_blit(canvas, fl, alpha)


def draw_cyrene_memory_shard(canvas, cx, cy, scale=1.0, t=0.0):
    """Cyrene (昔涟 / PhiLia093): Luminous pink-gold crystal shard containing crescent sickle & memory ribbon!"""
    fl = new_canvas(PW, PH)
    bob = math.sin(t * 2.2) * 4.0
    y = cy + bob
    S = 26.0 * scale
    # Faceted diamond-crystal stained glass frame
    pts = [(cx, y - S * 1.35), (cx + S * 0.95, y - S * 0.1), (cx, y + S * 1.25), (cx - S * 0.95, y - S * 0.1)]
    px_dither_poly(fl, pts, LORE_PAL["pink_dk"], LORE_PAL["pink_mid"], 0.62)
    for k in range(4):
        px_line(fl, pts[k], pts[(k + 1) % 4], LORE_PAL["pink_hi"], 2)
    # Delicate silver-pink crescent moon sickle inside the shard!
    px_circle(fl, cx - 2 * scale, y - 2 * scale, 10 * scale, PAL["white_hot"], -1)
    px_circle(fl, cx + 3 * scale, y - 4 * scale, 9 * scale, LORE_PAL["pink_mid"], -1)
    # Radiant star glint
    px_star_flare(fl, cx, y - 2 * scale, 22 * scale, 22 * scale, LORE_PAL["pink_mid"], PAL["white_hot"])
    add_blit(canvas, fl, 0.95)


# ---------------------------------------------------------------------------
# 5. LORD RAVAGER ZEPHYRO (绝灭大君·焚风) & MOUNTAIN OF FALLEN SWORDS (万剑冢)
# ---------------------------------------------------------------------------

def draw_zephyro(canvas, ox, oy, scale=1.55, t=0.0, flip=-1.0, slash_phase=0.0):
    """Lord Ravager Zephyro (绝灭大君·焚风): stark white-hole brilliance & pitch-black void armor."""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)
    def P(x, y): return (ox + x * scale * flip, oy + y * scale)
    hover = math.sin(t * 6.0) * 4.0
    p = slash_phase % 1.0

    # Swirling monochrome void cloak & jagged storm ribbons behind Zephyro
    for k in range(4):
        w = math.sin(t * 14.0 + k * 1.5) * 9.0
        rib = [
            P(-6, -42 + k * 7 + hover),
            P(-30, -34 + k * 9 + w + hover),
            P(-56, -24 + k * 11 - w + hover),
            P(-28, -28 + k * 9 + w * 0.5 + hover),
        ]
        px_poly(sp, rib, LORE_PAL["z_black"] if k % 2 == 0 else LORE_PAL["z_white"])

    # Tall sleek dark-armored Lord Ravager silhouette
    torso = [P(-9, -46 + hover), P(9, -46 + hover), P(6, -20 + hover), P(-6, -20 + hover)]
    px_poly(sp, torso, LORE_PAL["z_black"])
    px_line(sp, P(-9, -46 + hover), P(9, -46 + hover), LORE_PAL["z_white"], 2)
    px_line(sp, P(0, -44 + hover), P(0, -22 + hover), LORE_PAL["z_white"], 1)  # vertical white-hole seam
    # Sharp horned white-gold crown / void head
    px_poly(sp, [P(-5, -56 + hover), P(5, -56 + hover), P(6, -47 + hover), P(-6, -47 + hover)], LORE_PAL["z_black"])
    px_poly(sp, [P(-5, -56 + hover), P(-13, -68 + hover), P(-1, -57 + hover)], LORE_PAL["z_white"])
    px_poly(sp, [P(5, -56 + hover), P(13, -68 + hover), P(1, -57 + hover)], LORE_PAL["z_white"])
    # Piercing white-hole horizontal visor slit!
    px_line(fl, P(-6, -52 + hover), P(8, -52 + hover), LORE_PAL["z_white"], 2)
    px_star_flare(fl, *P(2, -52 + hover), 20 * scale, 5 * scale, LORE_PAL["z_slate"], LORE_PAL["z_white"])

    # Sleek levitating greaves
    px_line(sp, P(-4, -20 + hover), P(-10, 0 + hover), LORE_PAL["z_black"], max(2, int(3.2 * scale)))
    px_line(sp, P(4, -20 + hover), P(10, 0 + hover), LORE_PAL["z_black"], max(2, int(3.2 * scale)))

    # Razor-thin BLINDING WHITE ANNIHILATION BLADE!
    hx, hy = P(14, -34 + hover)
    ang = (-1.9 + p * 2.5) if flip > 0 else (math.pi + 1.9 - p * 2.5)
    L = 86.0 * scale
    tx, ty = hx + math.cos(ang) * L, hy + math.sin(ang) * L
    px_line(sp, (hx, hy), (tx, ty), LORE_PAL["z_black"], max(4, int(5 * scale)))
    px_line(fl, (hx, hy), (tx, ty), LORE_PAL["z_white"], max(2, int(2.5 * scale)))

    sp = apply_pixel_outline(sp, LORE_PAL["z_white"], 1)
    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.96)


def draw_zephyro_void_slashes(canvas, t, intensity=1.0):
    """Stark diagonal white-hole & pitch-black void cuts tearing across the entire screen!"""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)
    cuts = [
        ((20, 15), (465, 225)),
        ((470, 35), (15, 240)),
        ((0, 155), (480, 62)),
        ((95, 0), (390, 270)),
    ]
    for i, (p0, p1) in enumerate(cuts):
        phase = (t * 3.8 + i * 0.27) % 1.0
        if phase > 0.55:
            continue
        w = int((1.0 - phase / 0.55) * 9.0 * intensity) + 1
        px_line(sp, p0, p1, LORE_PAL["z_black"], w + 4)
        px_line(fl, p0, p1, LORE_PAL["z_white"], max(1, w))
    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.95)


def draw_mountain_of_swords(canvas, t, hero_rise=0.4):
    """万剑冢 (Fallen Mountain of Blades): endless hill of planted broken swords where battered Phainon rises again!"""
    from pixel_hero import draw_phainon_full

    # Jagged dark mountain ridge of fallen comrades' blades
    mtn = [(0, PH), (0, 225), (90, 206), (175, 192), (240, 184), (310, 194), (395, 210), (PW, 224), (PW, PH)]
    px_poly(canvas, mtn, PAL["void"])
    px_line(canvas, (90, 206), (240, 184), PAL["crimson"], 1)
    px_line(canvas, (240, 184), (395, 210), PAL["gold_dk"], 1)

    # 34 silhouetted broken swords & spears planted across the mound!
    for i in range(34):
        sx = 14 + i * 13.8 + math.sin(i * 5.3) * 4.0
        dist_c = abs(sx - 240)
        sy = 186 + dist_c * 0.16 + (i % 3) * 14
        ang = -math.pi * 0.5 + math.sin(i * 3.7) * 0.38
        L = 22 + (i % 4) * 11
        ex, ey = sx + math.cos(ang) * L, sy + math.sin(ang) * L
        # Blade silhouette + crossguard
        col = PAL["coat_mid"] if dist_c > 75 else PAL["ash_dark"]
        px_line(canvas, (sx, sy), (ex, ey), col, 2)
        nx, ny = -math.sin(ang), math.cos(ang)
        gx, gy = sx + math.cos(ang) * (L * 0.72), sy + math.sin(ang) * (L * 0.72)
        px_line(canvas, (gx - nx * 5, gy - ny * 5), (gx + nx * 5, gy + ny * 5), PAL["gold_dk"] if i % 3 == 0 else col, 2)
        # Occasional faint Coreflame spark dying out on fallen blades
        if i % 5 == 0:
            px_glow_dot(canvas, ex, ey, 1.0, 4.0, PAL["gold_hi"], PAL["ember"])

    # Battered Phainon forcing himself up from the center of the Sword Mountain, golden blood blazing!
    pose = "kneel_chains" if hero_rise < 0.55 else "apotheosis"
    draw_phainon_full(canvas, 240, 188, scale=1.42, pose=pose, t=t, flip=1.0,
                      flame_wings=1 if hero_rise > 0.4 else 0, wing_spread=0.6 + hero_rise * 0.6,
                      sword_fire=0.75 + hero_rise * 0.6, eye_glow=1.0, wind=2.4)


# ---------------------------------------------------------------------------
# 6. GALACTIC ICARUS SOLAR-METEOR CHARGE (化身巨型烈日撞穿星系!)
# ---------------------------------------------------------------------------

def draw_galactic_icarus_meteor(canvas, t, prog=0.5):
    """Extreme deep-space wide shot: Phainon transformed into a colossal blazing sun-comet tearing across galaxies!"""
    fl = new_canvas(PW, PH)
    # Meteor surges from bottom-left (40, 235) -> upper-right (415, 58)
    u = max(0.0, min(1.0, prog))
    mx = 65 + u * 310.0
    my = 225 - u * 155.0
    dx, dy = 0.894, -0.447  # direction vector
    nx, ny = 0.447, 0.894   # normal

    # Colossal blazing comet tail ripping across the spiral galaxy!
    for layer, (w, l_tail, col_a, col_b) in enumerate([
        (46.0, 280.0, PAL["crimson"], PAL["ember"]),
        (28.0, 225.0, PAL["ember"], PAL["gold_mid"]),
        (14.0, 165.0, PAL["gold_hi"], PAL["white_hot"]),
    ]):
        wob = math.sin(t * 24.0 + layer * 2.1) * 5.0
        pts = [
            (mx + dx * 22, my + dy * 22),
            (mx - dx * 20 + nx * w, my - dy * 20 + ny * w),
            (mx - dx * l_tail + nx * (w * 0.15 + wob), my - dy * l_tail + ny * (w * 0.15 + wob)),
            (mx - dx * 20 - nx * w, my - dy * 20 - ny * w),
        ]
        px_dither_poly(fl, pts, col_a, col_b, 0.62)

    # Blazing Icarus wing shock-cone flaring off the meteor head!
    for side in (-1, 1):
        wing = [
            (mx + dx * 18, my + dy * 18),
            (mx - dx * 48 + side * nx * 64, my - dy * 48 + side * ny * 64),
            (mx - dx * 96 + side * nx * 42, my - dy * 96 + side * ny * 42),
            (mx - dx * 18 + side * nx * 16, my - dy * 18 + side * ny * 16),
        ]
        px_dither_poly(fl, wing, PAL["ember"], PAL["gold_hi"], 0.68)

    # White-hot sun core & diamond flare!
    px_glow_dot(fl, mx, my, 12.0, 34.0, PAL["white_hot"], PAL["gold_hi"])
    px_star_flare(fl, mx, my, 68.0, 68.0, PAL["gold_mid"], PAL["white_hot"])

    # Shattered cosmic shockwave rings trailing along the flight path!
    for k in range(3):
        dist = 38.0 + ((t * 140.0 + k * 65.0) % 180.0)
        rx = mx - dx * dist
        ry = my - dy * dist
        r_ring = 14.0 + dist * 0.28
        px_ellipse(fl, rx, ry, r_ring * 0.35, r_ring, -26.5, PAL["gold_hot"] if k == 0 else PAL["ember"], 2)

    add_blit(canvas, fl, 0.96)


# ---------------------------------------------------------------------------
# 7. NANOOK, AEON OF DESTRUCTION & THE CHEEK SCAR + GOLDEN BLOOD DROP!
# ---------------------------------------------------------------------------

def draw_nanook_bust(canvas, cx=240, cy=112, scale=1.0, t=0.0, scar_prog=0.0):
    """Towering impassive cosmic silhouette/bust of Nanook, Aeon of Destruction (毁灭星神纳努克)."""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)
    def P(x, y): return (cx + x * scale, cy + y * scale)

    # Dark celestial thorn-halo & golden destruction runes behind Nanook!
    R = 104 * scale
    px_circle(fl, *P(0, -14), R, PAL["gold_dk"], 2)
    px_circle(fl, *P(0, -14), R * 0.86, PAL["ember"], 1)
    for k in range(16):
        a = t * 0.25 + k * (math.pi / 8.0)
        r0, r1 = R * 0.88, R * (1.26 if k % 2 == 0 else 1.12)
        px_line(sp, (cx + math.cos(a) * r0, cy - 14 * scale + math.sin(a) * r0),
                (cx + math.cos(a) * r1, cy - 14 * scale + math.sin(a) * r1), PAL["void"], 3)
        px_line(fl, (cx + math.cos(a) * r0, cy - 14 * scale + math.sin(a) * r0),
                (cx + math.cos(a) * r1, cy - 14 * scale + math.sin(a) * r1), PAL["gold_hi"], 1)

    # Majestic flowing layered silver-white Aeon hair mane draping broadly behind neck & shoulders!
    w1 = math.sin(t * 2.0) * 4.5
    hair_back = [
        P(-44, -68), P(44, -68), P(72 + w1, 24), P(96 + w1, 108),
        P(52, 82), P(44, 42), P(-44, 42), P(-52, 82), P(-96 - w1, 108), P(-72 - w1, 24),
    ]
    px_dither_poly(sp, hair_back, PAL["hair_sh"], PAL["hair_mid"], 0.62)
    # Tattered flowing cosmic hair strands drifting outward in zero gravity
    for (a, b, c, w0) in [
        (P(-36, -54), P(-68 - w1, -4),  P(-86 - w1, 66), 14 * scale),
        (P(-28, -32), P(-56 - w1, 24),  P(-68 + w1, 96), 11 * scale),
        (P(36, -54),  P(68 + w1, -4),   P(86 + w1, 66),  14 * scale),
        (P(28, -32),  P(56 + w1, 24),   P(68 - w1, 96),  11 * scale),
    ]:
        px_poly(sp, _quad_strand(a, b, c, w0, 1.8 * scale, 6), PAL["hair_hi"])

    # Colossal bronze-dark celestial shoulders & muscular torso
    chest = [P(-132, 165), P(-94, 54), P(-34, 34), P(34, 34), P(94, 54), P(132, 165)]
    px_dither_poly(sp, chest, LORE_PAL["nanook_dk"], LORE_PAL["nanook_mid"], 0.52)
    # Golden destruction tattoos & collar fissures across shoulders!
    px_line(fl, P(-72, 66), P(-32, 54), PAL["gold_mid"], 1)
    px_line(fl, P(72, 66), P(32, 54), PAL["gold_mid"], 1)
    # Iconic draped white-gold celestial scarf/sash across left shoulder
    sash = [P(-116, 155), P(-92, 56), P(-48, 42), P(-62, 118), P(-90, 165)]
    px_poly(sp, sash, PAL["cloth_w"])
    px_line(sp, P(-92, 56), P(-48, 42), PAL["gold_hi"], 2)

    # NANOOK'S ICONIC BLAZING GOLDEN CHEST WOUND (胸口金色毁灭裂痕)!
    wound = [P(-12, 46), P(12, 46), P(22, 92), P(0, 150), P(-22, 92)]
    px_poly(sp, wound, PAL["void"])
    px_poly(fl, [P(-8, 52), P(8, 52), P(15, 92), P(0, 140), P(-15, 92)], PAL["gold_mid"])
    px_poly(fl, [P(-4, 60), P(4, 60), P(7, 92), P(0, 128), P(-7, 92)], PAL["white_hot"])

    # Sculpted Neck & Aristocratic Godlike Face
    px_poly(sp, [P(-16, 12), P(16, 12), P(20, 44), P(-20, 44)], LORE_PAL["nanook_dk"])
    face = [P(-30, -44), P(30, -44), P(28, -4), P(17, 22), P(4, 33), P(0, 35), P(-4, 33), P(-17, 22), P(-28, -4)]
    px_dither_poly(sp, face, LORE_PAL["nanook_dk"], LORE_PAL["nanook_mid"], 0.58)
    px_poly(sp, [P(3, -34), P(27, -30), P(24, -4), P(14, 19), P(3, 14)], LORE_PAL["nanook_hi"])
    px_line(sp, P(0, -14), P(-1.5, 6), LORE_PAL["nanook_dk"], 1)  # sculpted nose ridge

    # Impassive Cold Molten-Gold Aeon Eyes gazing down!
    for sx in (-1, 1):
        px_line(sp, P(sx * 25, -21), P(sx * 6, -18), PAL["hair_hi"], 2)
        px_poly(sp, [P(sx * 24, -17), P(sx * 7, -14), P(sx * 9, -8), P(sx * 22, -10)], PAL["void"])
        px_poly(sp, [P(sx * 21, -14), P(sx * 9, -12), P(sx * 11, -9), P(sx * 19, -10)], PAL["gold_hot"])
        px_circle(fl, *P(sx * 15, -11.5), 2.2 * scale, PAL["white_hot"])
    # Subtle stoic Aeon mouth (thin sculpted crease, never chunky bar!)
    px_line(sp, P(-8, 17), P(0, 16.5), PAL["void"], 1)
    px_line(sp, P(0, 16.5), P(8, 17), PAL["void"], 1)
    px_line(sp, P(-4, 20), P(4, 20), LORE_PAL["nanook_dk"], 1)

    # Crown & Swept Layered White Bangs framing Nanook's austere visage
    px_poly(sp, [P(-36, -42), P(-26, -74), P(0, -82), P(26, -74), P(36, -42), P(24, -36), P(-24, -36)], PAL["hair_hi"])
    for a, b, c, w0 in [
        (P(-16, -72), P(-32, -46), P(-36, -2), 10 * scale),
        (P(16, -72),  P(32, -46),  P(36, -2),  10 * scale),
        (P(-4, -74),  P(-10, -48), P(-14, -22), 7 * scale),
        (P(6, -74),   P(8, -46),   P(2, -18),   8 * scale),
    ]:
        px_poly(sp, _quad_strand(a, b, c, w0, 1.4 * scale, 5), PAL["hair_spec"])

    if scar_prog > 0.05:
        p0 = P(8, -2)
        p1 = P(8 + 16 * min(1.0, scar_prog), -2 + 10 * min(1.0, scar_prog))
        px_line(fl, p0, p1, PAL["gold_hi"], 3)
        px_line(fl, p0, p1, PAL["white_hot"], 1)
        px_star_flare(fl, *P(16, 3), 20 * scale * min(1.0, scar_prog), 8 * scale, PAL["gold_mid"], PAL["white_hot"])

    sp = apply_pixel_outline(sp, PAL["void"], 1)
    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.94)


def draw_nanook_cheek_blood_closeup(canvas, t, hit_age=0.0):
    """LEGENDARY ICONIC SHOT: Extreme close-up on Nanook's cheek — diagonal cut opens & ONE DROP OF GOLDEN BLOOD falls!"""
    sp = new_canvas(PW, PH)
    fl = new_canvas(PW, PH)

    # Sculpted curved contour of Nanook's right face, cheekbone & jawline in atmospheric low-key bronze!
    face_bg = [(92, 0), (430, 0), (416, 155), (366, 270), (144, 270), (112, 165)]
    px_dither_gradient_poly(sp, face_bg, LORE_PAL["nanook_mid"], LORE_PAL["nanook_dk"], 0, 260)
    # Sculpted curved cheekbone highlight plane (organic, not boxy!)
    cheek_hi = [(164, 92), (240, 86), (348, 102), (374, 158), (336, 210), (222, 206), (168, 164)]
    px_dither_poly(sp, cheek_hi, LORE_PAL["nanook_mid"], LORE_PAL["nanook_hi"], 0.62)
    # Sculpted nose bridge shadow along left side
    px_dither_poly(sp, [(106, 28), (154, 48), (168, 168), (138, 185), (108, 130)], LORE_PAL["nanook_dk"], PAL["void"], 0.35)
    # Subtle golden temple tattoo filigree on far right cheek
    px_line(fl, (366, 78), (394, 96), PAL["gold_dk"], 2)
    px_line(fl, (376, 114), (402, 128), PAL["gold_dk"], 1)

    # Sweeping layered silver-white hair locks framing left & right edges naturally!
    px_poly(sp, _quad_strand((110, -14), (72, 108), (116, 278), 44, 22, 6), PAL["hair_mid"])
    px_poly(sp, _quad_strand((88, -14),  (54, 96),  (84, 275),  36, 18, 6), PAL["hair_hi"])
    px_poly(sp, _quad_strand((436, -14), (398, 92), (434, 275), 42, 20, 6), PAL["hair_mid"])
    px_poly(sp, _quad_strand((462, -14), (432, 86), (464, 260), 34, 14, 6), PAL["hair_hi"])
    px_line(sp, (118, 0), (96, 120), PAL["hair_spec"], 2)

    # Cold piercing sculpted Golden Aeon Eye (upper center — calm, terrifying, divine!)
    eye_outer = [(186, 56), (268, 38), (346, 62), (324, 88), (248, 92), (198, 76)]
    px_poly(sp, eye_outer, PAL["void"])
    eye_glow = [(202, 60), (266, 46), (332, 64), (314, 80), (250, 84), (210, 72)]
    px_poly(sp, eye_glow, PAL["gold_mid"])
    px_circle(sp, 268, 66, 16, PAL["gold_hi"])
    px_circle(sp, 268, 66, 9, PAL["white_hot"])
    px_poly(sp, [(268, 50), (273, 66), (268, 82), (263, 66)], PAL["void"])
    # Curved white sculpted brow + upper lid crease
    px_poly(sp, _quad_strand((174, 34), (268, 22), (356, 44), 5.5, 2.0, 5), PAL["hair_hi"])
    px_line(sp, (206, 95), (316, 90), LORE_PAL["nanook_dk"], 2)

    # THE RAZOR DIAGONAL CHEEK SCAR opening cleanly across center-mid cheek (above subtitle zone!)
    slash_u = min(1.0, hit_age / 0.35)
    s0 = (192, 114)
    s1 = (192 + 136 * slash_u, 114 + 44 * slash_u)
    px_line(sp, s0, s1, PAL["void"], 4)
    px_line(fl, s0, s1, PAL["gold_hi"], 2)
    px_line(fl, s0, s1, PAL["white_hot"], 1)

    # A SINGLE RADIANT DROP OF GOLDEN AEON BLOOD (金血) welling up & trickling down in clear center frame!
    if hit_age > 0.22:
        du = min(1.0, (hit_age - 0.22) / 2.6)
        bx = 262.0 + math.sin(du * 4.5) * 1.5
        by = 138.0 + du * 56.0  # stays in 138..194 — 100% ABOVE the bottom banner!
        px_line(fl, (262, 136), (bx, by), PAL["gold_mid"], 3)
        px_line(fl, (262, 136), (bx, by), PAL["gold_hot"], 1)
        # Sculpted glowing golden blood teardrop with bright specular glint!
        drop = [(bx, by - 11), (bx + 6, by), (bx + 5, by + 6), (bx, by + 9), (bx - 5, by + 6), (bx - 6, by)]
        px_poly(sp, drop, PAL["gold_dk"])
        px_poly(fl, [(bx, by - 9), (bx + 4.5, by), (bx, by + 7), (bx - 4.5, by)], PAL["gold_hi"])
        px_rect(fl, bx - 2, by - 1, bx, by + 2, PAL["white_hot"])
        px_star_flare(fl, bx, by + 1, 26, 14, PAL["gold_mid"], PAL["white_hot"])

    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.96)


# ---------------------------------------------------------------------------
# 8. ASTRAL EXPRESS (星穹列车) STREAKING ACROSS THE DAWN SKY!
# ---------------------------------------------------------------------------

def draw_astral_express(canvas, t, prog=0.5):
    """Iconic pixel-art Astral Express gliding smoothly along a shimmering starlight rail in the dawn sky!"""
    fl = new_canvas(PW, PH)
    sp = new_canvas(PW, PH)

    # Sweeping gentle diagonal arc from left-top (30, 68) -> right-top (460, 34)
    u = max(-0.2, min(1.2, prog))
    tx = 24 + u * 432.0
    ty = 64 - u * 26.0 - math.sin(u * math.pi) * 10.0

    # Shimmering silver-gold Star Rail track trailing behind the train!
    for k in range(1, 55):
        uu = u - k * 0.015
        if uu < 0.0:
            break
        rx = 24 + uu * 432.0
        ry = 64 - uu * 26.0 - math.sin(uu * math.pi) * 10.0
        col = PAL["white_hot"] if k < 8 else (PAL["gold_hi"] if k % 2 == 0 else PAL["cyan_hi"])
        px_rect(fl, rx, ry, rx + 2, ry + 1, col)
        if k % 4 == 0:
            px_rect(fl, rx, ry + 3, rx + 1, ry + 3, PAL["gold_mid"])

    # Sleek pixel Astral Express locomotive + 3 illuminated passenger cars!
    if 0 <= tx <= PW:
        for car in range(4):
            cx = tx - car * 13.5
            cy = ty + car * 0.85
            if car == 0:
                # Iconic gold-and-white Astral Express nose cone!
                px_poly(sp, [(cx - 6, cy - 3), (cx + 6, cy - 2), (cx + 9, cy + 1), (cx - 6, cy + 2)], PAL["cloth_w"])
                px_line(sp, (cx - 6, cy - 2), (cx + 7, cy - 1), PAL["gold_hi"], 1)
                px_line(sp, (cx - 6, cy + 1), (cx + 6, cy + 1), PAL["crimson"], 1)
                px_star_flare(fl, cx + 8, cy, 14, 7, PAL["gold_hi"], PAL["white_hot"])
            else:
                px_rect(sp, cx - 5, cy - 2, cx + 5, cy + 2, PAL["cloth_w"])
                px_line(sp, (cx - 5, cy - 2), (cx + 5, cy - 2), PAL["gold_hi"], 1)
                # Glowing golden car windows!
                px_rect(fl, cx - 3, cy - 1, cx - 1, cy, PAL["gold_hot"])
                px_rect(fl, cx + 1, cy - 1, cx + 3, cy, PAL["gold_hot"])

    alpha_blit(canvas, sp)
    add_blit(canvas, fl, 0.92)
