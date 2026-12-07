"""
Crisp 1-bit Digital Pixel Typography & Kinetic Lyric Engine.
Uses Windows embedded bitmap pixel fonts (SimSun 12/16px for crisp CJK/JP,
Consolas Bold 12/14px for punchy arcade English, YaHei Bold 1-bit for giant titles)
with Numba-fast outlined/gradient/karaoke blitting onto the 480x270 canvas!
"""
import math
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont


FONT_PATHS = {
    "cjk_12": ("C:/Windows/Fonts/simsun.ttc", 12),
    "cjk_16": ("C:/Windows/Fonts/simsun.ttc", 16),
    "en_11":  ("C:/Windows/Fonts/consolab.ttf", 11),
    "en_12":  ("C:/Windows/Fonts/consolab.ttf", 12),
    "en_14":  ("C:/Windows/Fonts/consolab.ttf", 14),
    "en_18":  ("C:/Windows/Fonts/consolab.ttf", 18),
    "en_22":  ("C:/Windows/Fonts/consolab.ttf", 22),
    "title_cn": ("C:/Windows/Fonts/msyhbd.ttc", 30),
    "title_en": ("C:/Windows/Fonts/consolab.ttf", 16),
}

_FONT_CACHE = {}
_MASK_CACHE = {}


def _get_font(style):
    if style not in _FONT_CACHE:
        path, size = FONT_PATHS[style]
        _FONT_CACHE[style] = ImageFont.truetype(path, size)
    return _FONT_CACHE[style]


def get_text_mask(text, style="en_12"):
    """Render 1-bit crisp pixel mask (H, W) uint8 {0, 1} for exact text."""
    key = (style, text)
    if key in _MASK_CACHE:
        return _MASK_CACHE[key]
    font = _get_font(style)
    # Measure bounds generously
    tmp = Image.new("1", (1, 1), 0)
    d0 = ImageDraw.Draw(tmp)
    d0.fontmode = "1"
    bbox = d0.textbbox((0, 0), text, font=font)
    tw = max(1, bbox[2] - bbox[0] + 2)
    th = max(1, bbox[3] - bbox[1] + 2)
    img = Image.new("1", (tw, th), 0)
    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    draw.text((-bbox[0] + 1, -bbox[1] + 1), text, font=font, fill=1)
    mask = np.array(img, dtype=np.uint8)
    _MASK_CACHE[key] = mask
    return mask


@njit(cache=True)
def blit_text_mask(
    buf, mask, x0, y0,
    top_r, top_g, top_b,
    bot_r, bot_g, bot_b,
    out_r=16, out_g=6, out_b=28,
    shd_r=8, shd_g=3, shd_b=16,
    karaoke_x=-1,
    kar_r=255, kar_g=244, kar_b=150,
    wave_amp=0.0, wave_phase=0.0,
    scale=1, reveal_x=9999,
    alpha=1.0
):
    """
    Blit crisp 1-bit text mask with:
    - 1px dark pixel outline + 2px arcade drop shadow
    - Vertical 2-tone pixel gradient fill
    - Optional horizontal karaoke sweep highlight (pixels left of karaoke_x glow!)
    - Optional per-column retro wave motion
    - Optional integer scaling (1x, 2x)
    """
    mh, mw = mask.shape
    h, w, _ = buf.shape
    if alpha <= 0.02:
        return

    # Pass 1: Drop shadow (+2, +2) and 1px 4-way outline
    for my in range(mh):
        for mx in range(mw):
            if mask[my, mx] == 0 or mx > reveal_x:
                continue
            wy = int(round(math.sin(mx * 0.14 + wave_phase) * wave_amp)) if wave_amp > 0.01 else 0
            bx = x0 + mx * scale
            by = y0 + my * scale + wy

            # Drop shadow
            for sy in range(scale):
                py = by + sy + 2
                if 0 <= py < h:
                    for sx in range(scale):
                        px = bx + sx + 2
                        if 0 <= px < w:
                            if alpha >= 0.99:
                                buf[py, px, 0] = shd_r
                                buf[py, px, 1] = shd_g
                                buf[py, px, 2] = shd_b
                            else:
                                ia = 1.0 - alpha * 0.85
                                buf[py, px, 0] = int(buf[py, px, 0] * ia + shd_r * alpha * 0.85)
                                buf[py, px, 1] = int(buf[py, px, 1] * ia + shd_g * alpha * 0.85)
                                buf[py, px, 2] = int(buf[py, px, 2] * ia + shd_b * alpha * 0.85)

            # 1px outline around pixel
            for oy in range(-1, scale + 1):
                py = by + oy
                if 0 <= py < h:
                    for ox in range(-1, scale + 1):
                        px = bx + ox
                        if 0 <= px < w:
                            if alpha >= 0.99:
                                buf[py, px, 0] = out_r
                                buf[py, px, 1] = out_g
                                buf[py, px, 2] = out_b
                            else:
                                ia = 1.0 - alpha
                                buf[py, px, 0] = int(buf[py, px, 0] * ia + out_r * alpha)
                                buf[py, px, 1] = int(buf[py, px, 1] * ia + out_g * alpha)
                                buf[py, px, 2] = int(buf[py, px, 2] * ia + out_b * alpha)

    # Pass 2: Main crisp gradient / karaoke foreground pixels
    inv_mh = 1.0 / max(1.0, float(mh - 1))
    for my in range(mh):
        t = my * inv_mh
        fr = int(top_r * (1.0 - t) + bot_r * t)
        fg = int(top_g * (1.0 - t) + bot_g * t)
        fb = int(top_b * (1.0 - t) + bot_b * t)
        for mx in range(mw):
            if mask[my, mx] == 0 or mx > reveal_x:
                continue
            wy = int(round(math.sin(mx * 0.14 + wave_phase) * wave_amp)) if wave_amp > 0.01 else 0
            bx = x0 + mx * scale
            by = y0 + my * scale + wy

            if karaoke_x >= 0 and mx <= karaoke_x:
                # Swept karaoke gold-white highlight + bright leading edge spark
                if karaoke_x - mx <= 4:
                    cr, cg, cb = 255, 255, 255
                else:
                    cr = int(kar_r * (1.0 - t * 0.25) + 255 * (t * 0.25))
                    cg = int(kar_g * (1.0 - t * 0.25) + 210 * (t * 0.25))
                    cb = int(kar_b * (1.0 - t * 0.25) + 120 * (t * 0.25))
            else:
                cr, cg, cb = fr, fg, fb

            for sy in range(scale):
                py = by + sy
                if 0 <= py < h:
                    for sx in range(scale):
                        px = bx + sx
                        if 0 <= px < w:
                            if alpha >= 0.99:
                                buf[py, px, 0] = cr
                                buf[py, px, 1] = cg
                                buf[py, px, 2] = cb
                            else:
                                ia = 1.0 - alpha
                                buf[py, px, 0] = int(buf[py, px, 0] * ia + cr * alpha)
                                buf[py, px, 1] = int(buf[py, px, 1] * ia + cg * alpha)
                                buf[py, px, 2] = int(buf[py, px, 2] * ia + cb * alpha)


def draw_pixel_text(
    buf, text, cx, cy, style="en_12",
    top_col=(255, 250, 235), bot_col=(255, 206, 130),
    outline=(18, 8, 32), shadow=(8, 4, 16),
    align="center", karaoke_prog=-1.0,
    wave_amp=0.0, wave_phase=0.0, scale=1, reveal_prog=1.0, alpha=1.0
):
    if not text or alpha <= 0.02:
        return
    mask = get_text_mask(text, style)
    mh, mw = mask.shape
    disp_w = mw * scale
    disp_h = mh * scale
    if align == "center":
        x0 = int(cx - disp_w // 2)
    elif align == "right":
        x0 = int(cx - disp_w)
    else:
        x0 = int(cx)
    y0 = int(cy - disp_h // 2)
    kar_x = int(mw * karaoke_prog) if karaoke_prog >= 0.0 else -1
    rev_x = int(mw * reveal_prog) if reveal_prog < 0.999 else 9999
    blit_text_mask(
        buf, mask, x0, y0,
        top_col[0], top_col[1], top_col[2],
        bot_col[0], bot_col[1], bot_col[2],
        outline[0], outline[1], outline[2],
        shadow[0], shadow[1], shadow[2],
        kar_x, 255, 236, 128,
        wave_amp, wave_phase, scale, rev_x, alpha
    )


def draw_lyric_bar(buf, en_text, zh_text, prog, elapsed, remaining, t, beat_pulse, accent=(255, 86, 146)):
    """
    Signature Bilingual Digital-Theater Pixel Lyric Stage Bar at bottom of screen.
    - When Chinese translation is present: crisp 2-line layout (12px 1-bit SimSun Chinese
      top line with radiant gold karaoke sweep + 11px pixel English bottom line).
    - When English-only scat vocal (e.g. 'Ba ee ya ee~'): compact 1-line layout.
    """
    if not en_text and not zh_text:
        return
    fade_in = min(1.0, max(0.0, (elapsed + 0.08) / 0.18))
    fade_out = min(1.0, max(0.0, (remaining + 0.15) / 0.22))
    alpha = min(fade_in, fade_out)
    if alpha <= 0.03:
        return

    from pixel_core import draw_rect, draw_diamond
    slide_y = int((1.0 - fade_in) * 6)
    has_zh = bool(zh_text and zh_text.strip())

    if has_zh:
        en_style = "en_11"
        zh_style = "cjk_12"
        mw_en = get_text_mask(en_text, en_style).shape[1] if en_text else 0
        mw_zh = get_text_mask(zh_text, zh_style).shape[1]
        mw = max(mw_en, mw_zh)

        pad_x = 16
        x0 = max(6, 240 - mw // 2 - pad_x)
        x1 = min(474, 240 + mw // 2 + pad_x)
        y_zh = 237 + slide_y
        y_en = 253 + slide_y
        y0 = y_zh - 9
        y1 = y_en + 8

        draw_rect(buf, x0, y0, x1, y1, 14, 7, 26, 0.76 * alpha)
        if alpha > 0.4:
            draw_rect(buf, x0 + 2, y0, x1 - 2, y0 + 1, accent[0], accent[1], accent[2], 0.88 * alpha)
            draw_rect(buf, x0 + 2, y1 - 1, x1 - 2, y1, 255, 212, 118, 0.70 * alpha)
            mid_y = (y0 + y1) // 2
            d_sz = 2 + (1 if beat_pulse > 0.55 else 0)
            draw_diamond(buf, x0 + 7, mid_y, d_sz, d_sz, accent[0], accent[1], accent[2])
            draw_diamond(buf, x1 - 7, mid_y, d_sz, d_sz, 255, 220, 128)

        # Primary Chinese pixel lyric (top row, crisp 12px SimSun dot-matrix + golden karaoke sweep!)
        draw_pixel_text(
            buf, zh_text, 240, y_zh, style=zh_style,
            top_col=(255, 252, 242), bot_col=(232, 212, 246),
            outline=(14, 6, 26), shadow=(6, 3, 14),
            karaoke_prog=prog,
            wave_amp=0.55 if beat_pulse > 0.50 else 0.0,
            wave_phase=t * 9.0,
            alpha=alpha
        )
        # Secondary English original lyric (bottom row, crisp pixel Consolas + synced karaoke sweep!)
        if en_text:
            draw_pixel_text(
                buf, en_text, 240, y_en, style=en_style,
                top_col=(186, 228, 255), bot_col=(136, 174, 222),
                outline=(14, 6, 26), shadow=(6, 3, 14),
                karaoke_prog=prog,
                alpha=alpha * 0.94
            )
    else:
        style = "en_11" if len(en_text) > 46 else "en_12"
        mw = get_text_mask(en_text, style).shape[1]
        cy = 248 + slide_y
        pad_x = 14
        x0 = max(6, 240 - mw // 2 - pad_x)
        x1 = min(474, 240 + mw // 2 + pad_x)
        y0 = cy - 10
        y1 = cy + 10

        draw_rect(buf, x0, y0, x1, y1, 14, 7, 26, 0.72 * alpha)
        if alpha > 0.4:
            draw_rect(buf, x0 + 2, y0, x1 - 2, y0 + 1, accent[0], accent[1], accent[2], 0.85 * alpha)
            draw_rect(buf, x0 + 2, y1 - 1, x1 - 2, y1, 255, 212, 118, 0.65 * alpha)
            d_sz = 2 + (1 if beat_pulse > 0.55 else 0)
            draw_diamond(buf, x0 + 6, cy, d_sz, d_sz, accent[0], accent[1], accent[2])
            draw_diamond(buf, x1 - 6, cy, d_sz, d_sz, 255, 220, 128)

        draw_pixel_text(
            buf, en_text, 240, cy, style=style,
            top_col=(246, 244, 255), bot_col=(188, 198, 232),
            outline=(14, 6, 26), shadow=(6, 3, 14),
            karaoke_prog=prog,
            wave_amp=0.65 if beat_pulse > 0.45 else 0.0,
            wave_phase=t * 9.0,
            alpha=alpha
        )


def draw_digital_hud(buf, t, act_code, act_title, spectrum, beat_pulse, alpha=1.0, y_off=0):
    """
    Tasteful, crisp retro-digital pixel overlay in top corners:
    - Top-left: blinking REC/PLAY pixel dot + ACT tag
    - Top-right: crisp mm:ss.ff timecode + tiny 10-bar live pixel EQ
    """
    if alpha <= 0.05:
        return
    from pixel_core import draw_rect
    # Top-left tiny badge
    blink = (int(t * 3.5) & 1) == 0
    if blink:
        draw_rect(buf, 10, 9 + y_off, 14, 13 + y_off, 255, 58, 106, alpha)
    else:
        draw_rect(buf, 10, 9 + y_off, 14, 13 + y_off, 120, 28, 58, alpha)
    draw_pixel_text(
        buf, f"{act_code} // {act_title}", 18, 11 + y_off, style="en_11",
        top_col=(255, 236, 178), bot_col=(224, 180, 120),
        align="left", alpha=alpha * 0.88
    )

    # Top-right timecode + mini pixel spectrum bars
    mins = int(t // 60)
    secs = int(t % 60)
    cs = int((t % 1.0) * 100)
    tc = f"{mins:02d}:{secs:02d}.{cs:02d}"
    draw_pixel_text(
        buf, tc, 434, 11 + y_off, style="en_11",
        top_col=(170, 242, 255), bot_col=(92, 184, 230),
        align="right", alpha=alpha * 0.85
    )
    # 10 tiny crisp pixel audio bars on far top-right
    for b in range(10):
        val = float(spectrum[min(31, b * 3 + 1)])
        bh = max(1, min(9, int(val * 9.5)))
        bx = 440 + b * 3
        col_r = 255 if bh >= 7 else (255 if bh >= 4 else 72)
        col_g = 72 if bh >= 7 else (210 if bh >= 4 else 235)
        col_b = 132 if bh >= 7 else (112 if bh >= 4 else 255)
        draw_rect(buf, bx, 15 + y_off - bh, bx + 2, 15 + y_off, col_r, col_g, col_b, alpha * 0.9)
