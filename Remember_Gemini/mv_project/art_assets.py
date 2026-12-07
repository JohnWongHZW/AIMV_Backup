"""
Procedural high-resolution anti-aliased artistic sprite & illustration generator.
100% pure code (NumPy + Pillow mathematical curves, gradients, shading, SDFs).
Zero external images, zero AI image generation.
Each asset is generated at 2x-4x supersampled resolution and uploaded as crisp RGBA textures.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _downsample(img, scale=2):
    w, h = img.size
    return img.resize((w // scale, h // scale), Image.Resampling.LANCZOS)


def make_astrolabe_ring(size=1024, ring_type=0):
    """
    Ornate antique-gold celestial astrolabe ring with fine degree ticks,
    lunar phase emblems, filigree arcs, and star compass markers.
    """
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    R = S * 0.45

    gold_bright = (255, 236, 185, 255)
    gold_mid = (245, 205, 130, 210)
    gold_soft = (235, 185, 110, 125)
    ivory = (255, 248, 228, 240)

    if ring_type == 0:
        # Outer grand celestial ring with 360 degree ticks & 12 constellation medallions
        for rad_f, w, col in [
            (1.00, 5, gold_bright),
            (0.965, 2, gold_mid),
            (0.89, 4, gold_bright),
            (0.86, 2, gold_soft),
            (0.72, 2, gold_soft),
        ]:
            r = R * rad_f
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)

        # Fine degree ticks (every 2.5 deg)
        for deg_idx in range(144):
            a = math.radians(deg_idx * 2.5)
            major = (deg_idx % 12 == 0)
            med = (deg_idx % 4 == 0)
            r0 = R * (0.892 if major else (0.918 if med else 0.94))
            r1 = R * 0.964
            lw = 5 if major else (3 if med else 2)
            col = ivory if major else (gold_bright if med else gold_mid)
            draw.line(
                [cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                 cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
                fill=col, width=lw
            )

        # 12 Lunar phase & star medallions around the band
        for k in range(12):
            a = math.radians(k * 30.0)
            mx = cx + R * 0.805 * math.cos(a)
            my = cy + R * 0.805 * math.sin(a)
            mr = R * 0.042
            draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=gold_bright, width=3)
            # Four-point star diamond at even, crescent moon at odd
            if k % 2 == 0:
                pts = []
                for j in range(8):
                    ang = a + j * math.pi / 4.0
                    rr = mr * (0.78 if j % 2 == 0 else 0.24)
                    pts.append((mx + rr * math.cos(ang), my + rr * math.sin(ang)))
                draw.polygon(pts, fill=ivory)
            else:
                # Crescent via two overlapping circles drawn onto temp mask
                cr = mr * 0.62
                draw.ellipse([mx - cr, my - cr, mx + cr, my + cr], fill=gold_bright)
                ox = mx + cr * 0.42 * math.cos(a + 0.6)
                oy = my + cr * 0.42 * math.sin(a + 0.6)
                draw.ellipse([ox - cr * 0.86, oy - cr * 0.86, ox + cr * 0.86, oy + cr * 0.86], fill=(0, 0, 0, 0))

        # Delicate tangent chord geometry (sacred star polygon)
        for k in range(12):
            a1 = math.radians(k * 30.0)
            a2 = math.radians((k + 5) * 30.0)
            r = R * 0.72
            draw.line(
                [cx + r * math.cos(a1), cy + r * math.sin(a1),
                 cx + r * math.cos(a2), cy + r * math.sin(a2)],
                fill=(245, 210, 145, 70), width=2
            )
    else:
        # Inner counter-rotating compass & orbital ring
        for rad_f, w, col in [
            (0.68, 4, gold_bright),
            (0.64, 2, gold_soft),
            (0.46, 3, gold_mid),
            (0.28, 2, gold_soft),
        ]:
            r = R * rad_f
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)

        # Eccentric orbital arcs (off-center astrolabe stereographic projection!)
        for k in range(4):
            a = k * math.pi * 0.5 + 0.35
            ox = cx + R * 0.14 * math.cos(a)
            oy = cy + R * 0.14 * math.sin(a)
            er = R * 0.50
            draw.ellipse([ox - er, oy - er, ox + er, oy + er], outline=(255, 225, 165, 95), width=2)

        # 8 Compass needle rays
        for k in range(8):
            a = k * math.pi / 4.0
            major = (k % 2 == 0)
            r_out = R * (0.76 if major else 0.60)
            r_in = R * 0.10
            w_base = R * (0.022 if major else 0.013)
            px, py = -math.sin(a), math.cos(a)
            pts = [
                (cx + r_in * math.cos(a), cy + r_in * math.sin(a)),
                (cx + (r_in + R * 0.10) * math.cos(a) + px * w_base, cy + (r_in + R * 0.10) * math.sin(a) + py * w_base),
                (cx + r_out * math.cos(a), cy + r_out * math.sin(a)),
                (cx + (r_in + R * 0.10) * math.cos(a) - px * w_base, cy + (r_in + R * 0.10) * math.sin(a) - py * w_base),
            ]
            draw.polygon(pts, fill=ivory if major else gold_mid)

        # 72 inner vernier ticks
        for k in range(72):
            a = math.radians(k * 5.0)
            r0 = R * (0.642 if k % 6 == 0 else 0.656)
            r1 = R * 0.678
            draw.line(
                [cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                 cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
                fill=gold_bright, width=3 if k % 6 == 0 else 2
            )

    return _downsample(img, 2)


def make_bicycle_wheel(size=1024):
    """
    Crisp, poetic anime-cinema golden-lit bicycle wheel with double-wall rim,
    32 crossed tangent spokes, hub flange, spoke nipples, and soft metallic sheen.
    """
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    R = S * 0.45

    # Soft dark tire outer ring + warm backlit rim glow
    tire_outer = R * 1.00
    tire_inner = R * 0.925
    rim_inner = R * 0.878

    # Draw tire band
    draw.ellipse([cx - tire_outer, cy - tire_outer, cx + tire_outer, cy + tire_outer],
                 fill=(38, 32, 42, 235))
    draw.ellipse([cx - tire_inner, cy - tire_inner, cx + tire_inner, cy + tire_inner],
                 fill=(0, 0, 0, 0))

    # Warm sunlit metallic alloy rim
    draw.ellipse([cx - tire_inner, cy - tire_inner, cx + tire_inner, cy + tire_inner],
                 outline=(255, 232, 185, 250), width=int(R * 0.045))
    draw.ellipse([cx - rim_inner, cy - rim_inner, cx + rim_inner, cy + rim_inner],
                 outline=(255, 248, 224, 240), width=5)
    # Thin sunlit specular rim highlight
    draw.ellipse([cx - tire_outer + 3, cy - tire_outer + 3, cx + tire_outer - 3, cy + tire_outer - 3],
                 outline=(255, 215, 165, 130), width=4)

    # 32 crossed tangential spokes (realistic 3-cross bicycle lacing!)
    hub_r = R * 0.095
    n_spokes = 32
    for i in range(n_spokes):
        a_rim = 2.0 * math.pi * i / n_spokes
        # Alternate leading/trailing tangent offset
        sign = 1.0 if (i % 2 == 0) else -1.0
        a_hub = a_rim + sign * 0.52
        x0 = cx + hub_r * math.cos(a_hub)
        y0 = cy + hub_r * math.sin(a_hub)
        x1 = cx + rim_inner * math.cos(a_rim)
        y1 = cy + rim_inner * math.sin(a_rim)
        col = (255, 240, 210, 215) if (i % 2 == 0) else (225, 200, 170, 165)
        draw.line([x0, y0, x1, y1], fill=col, width=4)
        # Small brass spoke nipple
        nx = cx + (rim_inner - 8) * math.cos(a_rim)
        ny = cy + (rim_inner - 8) * math.sin(a_rim)
        draw.line([nx, ny, x1, y1], fill=(255, 218, 135, 255), width=7)

    # Valve stem at 0 deg
    draw.line([cx + rim_inner, cy, cx + R * 0.78, cy], fill=(255, 230, 175, 240), width=8)

    # Hub & gear cassette rings
    for rf, col in [
        (0.145, (195, 165, 135, 210)),
        (0.115, (255, 234, 190, 245)),
        (0.068, (110, 88, 82, 245)),
        (0.036, (255, 246, 224, 255)),
    ]:
        r = R * rf
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

    # Small gear teeth around cassette
    for t in range(18):
        a = 2.0 * math.pi * t / 18.0
        tx = cx + R * 0.148 * math.cos(a)
        ty = cy + R * 0.148 * math.sin(a)
        draw.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=(245, 215, 165, 220))

    # Hub flange cutouts
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0
        hx = cx + R * 0.088 * math.cos(a)
        hy = cy + R * 0.088 * math.sin(a)
        draw.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=(45, 36, 44, 220))

    return _downsample(img, 2)


def make_sakura_petal(size=256):
    """
    Translucent, delicately shaded botanical sakura petal with authentic notched tip,
    soft rose-blush base to pearl-ivory edge subsurface gradient, and fine translucent veins.
    Rendered purely with analytic 2D math in NumPy.
    """
    y, x = np.mgrid[-1.1:1.1:complex(0, size), -1.1:1.1:complex(0, size)]
    # Petal oriented vertically: base at y = +0.85, notched tip at y = -0.82
    v = (0.85 - y) / 1.67  # 0 at base, 1 at tip
    v_clamped = np.clip(v, 0.0, 1.0)

    # Organic teardrop width profile widest around v = 0.62
    half_w = 0.62 * np.sin(np.pi * np.power(v_clamped, 0.72)) * (0.72 + 0.38 * v_clamped)
    # Subtle natural asymmetry
    x_shift = x - 0.035 * np.sin(v_clamped * np.pi)

    # Authentic sakura V-notch at the top tip (v near 1, x near 0)
    notch = 0.22 * np.exp(-((x_shift / 0.14) ** 2))
    v_eff = v + notch * np.clip((v - 0.65) / 0.35, 0.0, 1.0)

    # Signed distance approximation
    dx = np.abs(x_shift) - half_w
    dy_top = v_eff - 1.0
    dy_bot = -v
    d_side = np.maximum(dx, np.maximum(dy_top * 0.9, dy_bot * 0.9))
    # Smooth corner blend at tip
    alpha = np.clip(0.5 - d_side * 22.0, 0.0, 1.0)
    alpha *= np.clip((v + 0.03) * 18.0, 0.0, 1.0)
    alpha *= np.clip((1.02 - v_eff) * 18.0, 0.0, 1.0)

    # Soft translucent subsurface coloring: vivid sakura coral-rose base -> delicate blush -> luminous ivory rim
    ang = np.arctan2(x_shift, np.maximum(0.05, 0.95 - y))
    veins = 0.5 + 0.5 * np.cos(ang * 26.0)
    veins = np.power(veins, 2.5) * 0.18 * np.sin(v_clamped * np.pi)

    # Soft edge backlit rim
    edge_glow = np.exp(-np.abs(d_side) * 14.0) * 0.16

    r = np.clip(0.96 + 0.04 * v_clamped + edge_glow * 0.04, 0.0, 1.0)
    g = np.clip(0.36 + 0.44 * np.power(v_clamped, 0.70) - veins * 0.50 + edge_glow * 0.14, 0.0, 1.0)
    b = np.clip(0.54 + 0.32 * np.power(v_clamped, 0.78) - veins * 0.30 + edge_glow * 0.16, 0.0, 1.0)

    # Translucency variation
    a = np.clip(alpha * (0.90 + 0.10 * (1.0 - v_clamped)), 0.0, 1.0)

    rgba = np.stack([r, g, b, a], axis=-1)
    return Image.fromarray((rgba * 255).astype(np.uint8), mode="RGBA")


def make_open_notebook(width=1280, height=760):
    """
    Poetic perspective illustrated open notebook with gently curved ivory pages,
    delicate ruled lines, bookmark ribbon, and fine golden-sepia memory sketches
    (crescent moon, constellation, music notes, tiny bicycle, sakura flower).
    Returns two aligned textures:
      base_img: warm textured paper & soft shaded book binding
      ink_img:  delicate luminous golden-ink memory illustrations that glow progressively!
    """
    SW, SH = width * 2, height * 2
    base = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ink = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    db = ImageDraw.Draw(base)
    di = ImageDraw.Draw(ink)

    cx = SW * 0.50
    top_y = SH * 0.14
    bot_y = SH * 0.84
    half_w_top = SW * 0.34
    half_w_bot = SW * 0.43

    # Hardcover dark vintage linen cover underneath
    cover_pts = [
        (cx - half_w_top * 1.055, top_y - 12),
        (cx + half_w_top * 1.055, top_y - 12),
        (cx + half_w_bot * 1.055, bot_y + 24),
        (cx - half_w_bot * 1.055, bot_y + 24),
    ]
    db.polygon(cover_pts, fill=(84, 62, 56, 255), outline=(145, 114, 92, 255))

    # Stacked page edges (gives tangible book thickness)
    for k in range(7, 0, -1):
        dy = k * 3.5
        dx = k * 2.5
        shade = 212 - k * 8
        pts = [
            (cx - half_w_top - dx, top_y + dy),
            (cx + half_w_top + dx, top_y + dy),
            (cx + half_w_bot + dx, bot_y + dy),
            (cx - half_w_bot - dx, bot_y + dy),
        ]
        db.polygon(pts, fill=(shade, shade - 10, shade - 24, 255))

    # Build smooth curved left & right open pages (gentle convex arch rising from spine!)
    def page_poly(side):
        # side = -1 (left) or +1 (right)
        top_curve = []
        bot_curve = []
        steps = 40
        for s in range(steps + 1):
            u = s / steps  # 0 at spine, 1 at outer edge
            # Gentle page arch (rises smoothly out of center gutter)
            arch = math.sin(u * math.pi * 0.85) * 32.0 - (1.0 - math.exp(-u * 6.0)) * 8.0
            xt = cx + side * u * half_w_top
            yt = top_y - arch * 0.72
            xb = cx + side * u * half_w_bot
            yb = bot_y - arch
            top_curve.append((xt, yt))
            bot_curve.append((xb, yb))
        return top_curve + list(reversed(bot_curve))

    db.polygon(page_poly(-1), fill=(248, 240, 224, 255))
    db.polygon(page_poly(+1), fill=(252, 245, 232, 255))

    # Soft realistic spine gutter shadow (using NumPy gradient overlay)
    arr = np.array(base, dtype=np.float32)
    yy, xx = np.mgrid[0:SH, 0:SW]
    # Spine shadow near x = cx
    dist_spine = np.abs(xx - cx) / (SW * 0.055)
    spine_mul = 1.0 - 0.32 * np.exp(-dist_spine * dist_spine * 1.8)
    # Slight warm page vignette & subtle paper grain
    rng = np.random.default_rng(42)
    grain = (rng.normal(0.0, 2.8, (SH, SW))).astype(np.float32)
    mask = arr[:, :, 3] > 10
    for c in range(3):
        arr[:, :, c] = np.where(mask, np.clip(arr[:, :, c] * spine_mul + grain, 0, 255), arr[:, :, c])
    base = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    db = ImageDraw.Draw(base)

    # Perspective helper: map page coords (side, u in [0,1], v in [0,1]) -> (x, y)
    def p_pt(side, u, v):
        arch = math.sin(u * math.pi * 0.85) * 32.0 - (1.0 - math.exp(-u * 6.0)) * 8.0
        xt = cx + side * u * half_w_top
        yt = top_y - arch * 0.72
        xb = cx + side * u * half_w_bot
        yb = bot_y - arch
        return (xt + (xb - xt) * v, yt + (yb - yt) * v)

    # Delicate vintage ruled notebook lines on both pages
    for side in (-1, 1):
        for r_idx in range(1, 16):
            v = 0.09 + r_idx * 0.054
            pts = [p_pt(side, 0.06 + 0.88 * (k / 20.0), v) for k in range(21)]
            db.line(pts, fill=(196, 178, 158, 115), width=2)
        # Vertical margin line
        m_pts = [p_pt(side, 0.14, 0.05 + 0.90 * (k / 10.0)) for k in range(11)]
        db.line(m_pts, fill=(215, 168, 152, 95), width=2)

    # Center spine crease & silk ribbon bookmark
    db.line([p_pt(1, 0.0, 0.0), p_pt(1, 0.0, 1.0)], fill=(142, 118, 98, 180), width=4)
    ribbon = [
        (cx - 8, bot_y - 12),
        (cx + 12, bot_y - 12),
        (cx + 38, bot_y + 92),
        (cx + 16, bot_y + 72),
        (cx - 4, bot_y + 102),
    ]
    db.polygon(ribbon, fill=(214, 108, 118, 240))

    # === GOLDEN INK MEMORY ILLUSTRATIONS (drawn onto `ink` layer!) ===
    # Left Page: Delicate music staff + floating eighth notes + handwritten-like cursive waves
    ink_gold = (255, 224, 150, 255)
    ink_warm = (240, 192, 128, 220)
    # 5-line curved musical staff across upper-left page
    for s_line in range(5):
        v0 = 0.22 + s_line * 0.028
        pts = [p_pt(-1, 0.14 + 0.74 * (k / 24.0), v0 + 0.015 * math.sin(k * 0.35)) for k in range(25)]
        di.line(pts, fill=ink_warm, width=3)

    # Musical notes along the staff
    note_positions = [(0.24, 0.25), (0.36, 0.31), (0.48, 0.22), (0.60, 0.28), (0.72, 0.20), (0.81, 0.26)]
    for nu, nv in note_positions:
        nx, ny = p_pt(-1, nu, nv)
        di.ellipse([nx - 12, ny - 9, nx + 12, ny + 9], fill=ink_gold)
        di.line([nx + 10, ny, nx + 10, ny - 54], fill=ink_gold, width=4)
        # Flag
        di.line([nx + 10, ny - 54, nx + 28, ny - 40], fill=ink_gold, width=4)

    # Poetic faint cursive handwriting squiggles on lower-left page
    for line_i in range(5):
        v_base = 0.54 + line_i * 0.072
        u_end = 0.78 if line_i < 4 else 0.52
        pts = []
        for k in range(60):
            u = 0.16 + (u_end - 0.16) * (k / 59.0)
            wiggle = 0.009 * math.sin(k * 0.9 + line_i * 1.7) + 0.004 * math.cos(k * 2.1)
            pts.append(p_pt(-1, u, v_base + wiggle))
        di.line(pts, fill=(245, 205, 145, 185), width=3)

    # Right Page: Grand Celestial Constellation & Crescent Moon (Kaguya motif!) + Starry Horizon
    # Crescent Moon in upper right
    mcx, mcy = p_pt(+1, 0.54, 0.34)
    mr = 92
    # Draw crescent via outline arc + soft fill
    moon_pts_outer = [(mcx + mr * math.cos(a), mcy + mr * math.sin(a))
                      for a in np.linspace(-math.pi * 0.75, math.pi * 0.75, 40)]
    moon_pts_inner = [(mcx + 34 + mr * 0.82 * math.cos(a), mcy - 8 + mr * 0.82 * math.sin(a))
                      for a in np.linspace(math.pi * 0.65, -math.pi * 0.65, 40)]
    di.polygon(moon_pts_outer + moon_pts_inner, fill=ink_gold)

    # Orbital ring around the crescent moon sketch
    orb_pts = []
    for k in range(65):
        a = 2.0 * math.pi * k / 64.0
        u = 0.54 + 0.28 * math.cos(a)
        v = 0.36 + 0.16 * math.sin(a)
        orb_pts.append(p_pt(+1, u, v))
    di.line(orb_pts, fill=(255, 228, 168, 165), width=3)

    # Constellation stars & connecting lines
    stars_uv = [
        (0.22, 0.22), (0.34, 0.18), (0.42, 0.28),
        (0.74, 0.20), (0.82, 0.36), (0.76, 0.54),
        (0.56, 0.64), (0.36, 0.60), (0.24, 0.74),
        (0.46, 0.78), (0.70, 0.76),
    ]
    star_xy = [p_pt(+1, u, v) for (u, v) in stars_uv]
    edges = [(0, 1), (1, 2), (2, 7), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (6, 10)]
    for i0, i1 in edges:
        di.line([star_xy[i0], star_xy[i1]], fill=(255, 224, 155, 160), width=2)
    for sx, sy in star_xy:
        # 4-point sparkle star
        di.line([sx - 14, sy, sx + 14, sy], fill=ink_gold, width=3)
        di.line([sx, sy - 14, sx, sy + 14], fill=ink_gold, width=3)
        di.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(255, 250, 230, 255))

    return _downsample(base, 2), _downsample(ink, 2)


def make_distant_silhouette(width=512, height=768):
    """
    Graceful anime-proportioned backlit walking silhouette seen from behind
    (for '焦がれてやまなかった誰かの背が　遠くにいっても').
    Soft flowing hair & gentle coat/skirt hem with warm sunlit rim-light edge.
    """
    S = 2
    SW, SH = width * S, height * S
    mask = Image.new("L", (SW, SH), 0)
    dm = ImageDraw.Draw(mask)
    cx = SW * 0.50

    # Head + softly flowing anime long hair (slightly swaying right in breeze)
    head_y = SH * 0.19
    head_r = SW * 0.082
    dm.ellipse([cx - head_r, head_y - head_r, cx + head_r, head_y + head_r], fill=255)

    # Flowing hair volume trailing down past shoulders
    hair_pts = [
        (cx - head_r * 1.02, head_y - head_r * 0.2),
        (cx - head_r * 1.25, head_y + head_r * 1.2),
        (cx - head_r * 1.38, head_y + head_r * 2.55),
        (cx - head_r * 0.65, head_y + head_r * 2.85),
        (cx + head_r * 0.15, head_y + head_r * 2.60),
        (cx + head_r * 1.05, head_y + head_r * 2.95),
        (cx + head_r * 1.65, head_y + head_r * 2.15),
        (cx + head_r * 1.25, head_y + head_r * 0.9),
        (cx + head_r * 0.98, head_y - head_r * 0.25),
    ]
    dm.polygon(hair_pts, fill=255)

    # Neck & slender shoulders + flowing coat/dress silhouette
    neck_w = SW * 0.028
    dm.rectangle([cx - neck_w, head_y + head_r * 0.7, cx + neck_w, SH * 0.28], fill=255)

    body_pts = [
        (cx - SW * 0.105, SH * 0.285),  # left shoulder
        (cx + SW * 0.105, SH * 0.285),  # right shoulder
        (cx + SW * 0.135, SH * 0.45),   # right sleeve/arm
        (cx + SW * 0.115, SH * 0.50),
        (cx + SW * 0.185, SH * 0.73),   # flowing coat hem right (breeze)
        (cx + SW * 0.04,  SH * 0.76),
        (cx - SW * 0.06,  SH * 0.745),
        (cx - SW * 0.165, SH * 0.72),   # flowing coat hem left
        (cx - SW * 0.115, SH * 0.48),
        (cx - SW * 0.135, SH * 0.43),   # left sleeve
    ]
    dm.polygon(body_pts, fill=255)

    # Slender legs in gentle forward stride
    # Left leg (back step)
    dm.polygon([
        (cx - SW * 0.072, SH * 0.72),
        (cx - SW * 0.025, SH * 0.72),
        (cx - SW * 0.042, SH * 0.92),
        (cx - SW * 0.075, SH * 0.92),
    ], fill=255)
    # Right leg (forward step)
    dm.polygon([
        (cx + SW * 0.015, SH * 0.72),
        (cx + SW * 0.062, SH * 0.72),
        (cx + SW * 0.080, SH * 0.90),
        (cx + SW * 0.048, SH * 0.90),
    ], fill=255)

    # Slightly soften mask to remove polygon corners, then threshold smoothly for clean organic anime curves
    soft = mask.filter(ImageFilter.GaussianBlur(radius=6.0))
    m_arr = np.array(soft, dtype=np.float32) / 255.0
    alpha = np.clip((m_arr - 0.38) / 0.22, 0.0, 1.0)

    # Compute warm golden sunlit rim-light along silhouette edge!
    eroded = np.array(mask.filter(ImageFilter.GaussianBlur(radius=14.0)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - np.clip((eroded - 0.55) / 0.25, 0.0, 1.0), 0.0, 1.0)
    # Slightly stronger rim on top/sides (backlit by sunset/dawn horizon!)
    yy = np.linspace(0.0, 1.0, SH)[:, None]
    rim *= (1.15 - 0.45 * yy)

    # Interior dark atmospheric blue-plum silhouette + luminous amber-peach rim
    r = np.clip(0.11 + rim * 0.92, 0.0, 1.0)
    g = np.clip(0.10 + rim * 0.72, 0.0, 1.0)
    b = np.clip(0.18 + rim * 0.52, 0.0, 1.0)

    rgba = np.stack([r, g, b, alpha], axis=-1)
    img = Image.fromarray((rgba * 255).astype(np.uint8), mode="RGBA")
    return _downsample(img, S)


def make_music_note_sprite(size=128):
    """Crisp luminous eighth-note sprite for GPU particle system."""
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = S * 0.45, S * 0.70
    # Tilted oval note head
    d.ellipse([cx - 34, cy - 24, cx + 34, cy + 24], fill=(255, 252, 240, 255))
    # Stem
    d.rectangle([cx + 22, cy - 120, cx + 34, cy], fill=(255, 252, 240, 255))
    # Flowing curved flag
    pts = [
        (cx + 30, cy - 120),
        (cx + 78, cy - 88),
        (cx + 86, cy - 42),
        (cx + 66, cy - 26),
        (cx + 64, cy - 64),
        (cx + 30, cy - 92),
    ]
    d.polygon(pts, fill=(255, 246, 224, 255))
    # Soft outer halo
    glow = img.filter(ImageFilter.GaussianBlur(radius=10))
    out = Image.alpha_composite(glow, img)
    return _downsample(out, 2)


def make_star_sparkle_sprite(size=128):
    """4-point anime lens sparkle star sprite."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)]
    r = np.sqrt(x * x + y * y)
    core = np.exp(-r * r * 14.0)
    h_ray = np.exp(-np.abs(y) * 26.0) * np.exp(-np.abs(x) * 3.4)
    v_ray = np.exp(-np.abs(x) * 26.0) * np.exp(-np.abs(y) * 3.4)
    diag = np.exp(-np.abs(x - y) * 24.0) * np.exp(-r * 6.0) * 0.35 + \
           np.exp(-np.abs(x + y) * 24.0) * np.exp(-r * 6.0) * 0.35
    val = np.clip(core + 0.85 * (h_ray + v_ray) + diag, 0.0, 1.0)
    # Soft warm-white core, delicate pearl edge
    rgba = np.stack([
        np.ones_like(val),
        np.clip(0.95 + 0.05 * core, 0, 1),
        np.clip(0.88 + 0.12 * core, 0, 1),
        val
    ], axis=-1)
    return Image.fromarray((rgba * 255).astype(np.uint8), mode="RGBA")


def make_lantern_sprite(size=128):
    """Warm glowing Japanese/Kaguya floating sky-lantern orb sprite."""
    y, x = np.mgrid[-1.0:1.0:complex(0, size), -1.0:1.0:complex(0, size)]
    # Rounded lantern silhouette slightly taller than wide
    rx = x / 0.38
    ry = (y + 0.04) / 0.48
    # Tapered bottom
    taper = 1.0 + 0.18 * np.clip(ry, 0.0, 1.0)
    d = np.sqrt((rx * taper) ** 2 + ry ** 2)
    body = np.clip((1.0 - d) * 8.0, 0.0, 1.0)
    # Bright inner flame glow near lower center
    flame = np.exp(-((x / 0.18) ** 2 + ((y - 0.12) / 0.22) ** 2))
    # Wide ambient golden halo
    halo = np.exp(-(x * x + y * y) * 3.8) * 0.55

    alpha = np.clip(np.maximum(body * 0.95, halo), 0.0, 1.0)
    r = np.ones_like(alpha)
    g = np.clip(0.62 + 0.36 * flame + 0.14 * body, 0, 1)
    b = np.clip(0.28 + 0.55 * flame * flame, 0, 1)
    rgba = np.stack([r, g, b, alpha], axis=-1)
    return Image.fromarray((rgba * 255).astype(np.uint8), mode="RGBA")


def build_all_assets():
    """Generates all procedural textures as RGBA PIL Images (fast: ~1.5s total)."""
    nb_base, nb_ink = make_open_notebook(1280, 760)
    return {
        "astrolabe_outer": make_astrolabe_ring(1024, 0),
        "astrolabe_inner": make_astrolabe_ring(1024, 1),
        "bicycle_wheel": make_bicycle_wheel(1024),
        "sakura_petal": make_sakura_petal(256),
        "notebook_base": nb_base,
        "notebook_ink": nb_ink,
        "silhouette": make_distant_silhouette(512, 768),
        "note_sprite": make_music_note_sprite(128),
        "star_sprite": make_star_sparkle_sprite(128),
        "lantern_sprite": make_lantern_sprite(128),
    }
