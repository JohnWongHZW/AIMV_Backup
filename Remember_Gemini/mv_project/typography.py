"""
Cinema-grade Bilingual Japanese + Chinese Kinetic Typography Engine.
Uses NotoSerifSC-VF.ttf (variable weights Light/Regular/Medium/SemiBold) + AnthropicSerif / Georgia
for official Japanese Anime MV / Sony Music editorial typography!
Supports:
  - Opening Title Card ("Remember" + artist/work credits)
  - Closing End Card ("Remember" + songwriter/composer/arranger credits)
  - 7 Dynamic Editorial Lyric Layouts (lower-third, left/right asymmetric,
    widescreen chorus glow, intimate center, and vertical Japanese 縦書き!)
  - Soft optical dark backlight halo for 100% legibility over bright clouds & dark night
  - GPU focus-blur reveal, light-shimmer sweep, and smooth cross-dissolve
"""
import os
import math
import numpy as np
import moderngl
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from timeline import LYRICS, WIDTH, HEIGHT, smoothstep

def _pick_font(candidates):
    for p in candidates:
        if p and os.path.exists(p):
            return p
    raise FileNotFoundError(f"No usable font found among: {candidates}")


_WIN_FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
_USER_FONTS = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")

FONT_SERIF_VF = _pick_font([
    os.environ.get("MV_FONT_SERIF"),
    os.path.join(_WIN_FONTS, "NotoSerifSC-VF.ttf"),
    os.path.join(_WIN_FONTS, "STSONG.TTF"),
    os.path.join(_WIN_FONTS, "simsun.ttc"),
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
])
FONT_SANS_VF = _pick_font([
    os.environ.get("MV_FONT_SANS"),
    os.path.join(_WIN_FONTS, "NotoSansSC-VF.ttf"),
    os.path.join(_WIN_FONTS, "msyh.ttc"),
    FONT_SERIF_VF,
])
FONT_LATIN = _pick_font([
    os.environ.get("MV_FONT_LATIN"),
    os.path.join(_USER_FONTS, "AnthropicSerif-Regular.ttf"),
    os.path.join(_WIN_FONTS, "georgia.ttf"),
    os.path.join(_WIN_FONTS, "times.ttf"),
    FONT_SERIF_VF,
])


def _load_vf(path, size, weight_name="Regular"):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_name(weight_name)
    except Exception:
        pass
    return f


def _measure_tracked(draw, text, font, tracking):
    if not text:
        return 0, 0
    total_w = 0
    max_h = 0
    for idx, ch in enumerate(text):
        bb = draw.textbbox((0, 0), ch, font=font)
        cw = bb[2] - bb[0]
        if ch in (" ", "\u3000"):
            cw = int(font.size * (0.42 if ch == " " else 0.78))
        ch_h = bb[3] - bb[1]
        total_w += cw + (tracking if idx < len(text) - 1 else 0)
        if ch_h > max_h:
            max_h = ch_h
    return total_w, max_h


def _draw_tracked_text(draw, x, y, text, font, fill, tracking):
    cur_x = x
    for ch in text:
        if ch in (" ", "\u3000"):
            cur_x += int(font.size * (0.42 if ch == " " else 0.78)) + tracking
            continue
        draw.text((cur_x, y), ch, font=font, fill=fill)
        bb = draw.textbbox((0, 0), ch, font=font)
        cur_x += (bb[2] - bb[0]) + tracking


class LyricTextureManager:
    def __init__(self, ctx):
        self.ctx = ctx
        self.tex = ctx.texture((WIDTH, HEIGHT), 4, dtype="f1")
        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex.repeat_x = False
        self.tex.repeat_y = False

        self._cache = {}
        self._current_key = None

        # Pre-load variable font handles
        self.f_jp_verse  = _load_vf(FONT_SERIF_VF, 42, "Regular")
        self.f_jp_chorus = _load_vf(FONT_SERIF_VF, 48, "Medium")
        self.f_jp_vert   = _load_vf(FONT_SERIF_VF, 44, "Regular")
        self.f_cn_verse  = _load_vf(FONT_SERIF_VF, 24, "Light")
        self.f_cn_chorus = _load_vf(FONT_SERIF_VF, 26, "Regular")
        self.f_title_big = _load_vf(FONT_LATIN, 118, "Regular")
        self.f_title_sub = _load_vf(FONT_SERIF_VF, 28, "Light")
        self.f_credit    = _load_vf(FONT_SERIF_VF, 22, "ExtraLight")

        # Initialize blank texture
        self._upload_key("BLANK")

    def _finalize_with_halo(self, fg_img, shadow_radius=12, shadow_alpha=185):
        """
        Builds a delicate dark atmospheric shadow/halo behind luminous ivory text
        so every character stays razor-legible over dazzling Shinkai clouds AND starry night!
        """
        alpha = fg_img.split()[3]
        # Soft dark twilight-sepia drop halo
        halo_a = alpha.filter(ImageFilter.GaussianBlur(radius=shadow_radius))
        halo_arr = np.array(halo_a, dtype=np.float32)
        halo_arr = np.clip(halo_arr * (shadow_alpha / 255.0) * 1.45, 0, 255).astype(np.uint8)
        halo = Image.new("RGBA", fg_img.size, (16, 14, 24, 0))
        halo.putalpha(Image.fromarray(halo_arr, mode="L"))

        # Subtle warm tight inner glow around bright glyphs
        glow_a = alpha.filter(ImageFilter.GaussianBlur(radius=4))
        glow_arr = np.clip(np.array(glow_a, dtype=np.float32) * 0.45, 0, 255).astype(np.uint8)
        glow = Image.new("RGBA", fg_img.size, (255, 242, 220, 0))
        glow.putalpha(Image.fromarray(glow_arr, mode="L"))

        out = Image.alpha_composite(halo, glow)
        out = Image.alpha_composite(out, fg_img)
        return out

    def _render_card(self, key):
        if key == "BLANK":
            return Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))

        img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        if key == "TITLE_OPEN":
            # Poetic anime film opening title card
            title = "Remember"
            tw, _ = _measure_tracked(d, title, self.f_title_big, 16)
            tx = (WIDTH - tw) // 2
            ty = HEIGHT // 2 - 125
            _draw_tracked_text(d, tx, ty, title, self.f_title_big, (255, 250, 242, 255), 16)

            # Delicate thin golden-ivory horizontal divider with center diamond
            ly = ty + 148
            d.line([(WIDTH // 2 - 210, ly), (WIDTH // 2 - 14, ly)], fill=(255, 232, 192, 190), width=2)
            d.line([(WIDTH // 2 + 14, ly), (WIDTH // 2 + 210, ly)], fill=(255, 232, 192, 190), width=2)
            d.polygon([
                (WIDTH // 2, ly - 5), (WIDTH // 2 + 5, ly),
                (WIDTH // 2, ly + 5), (WIDTH // 2 - 5, ly)
            ], fill=(255, 238, 200, 235))

            sub = "月見ヤチヨ (cv. 早見沙織)   ·   yuigot   ·   超かぐや姫！"
            sw, _ = _measure_tracked(d, sub, self.f_title_sub, 4)
            _draw_tracked_text(d, (WIDTH - sw) // 2, ly + 26, sub, self.f_title_sub, (252, 244, 234, 235), 4)

            cred = "作词  真崎エリカ    /    作曲  yuigot    /    编曲  是"
            cw, _ = _measure_tracked(d, cred, self.f_credit, 4)
            _draw_tracked_text(d, (WIDTH - cw) // 2, ly + 74, cred, self.f_credit, (242, 234, 224, 195), 4)
            return self._finalize_with_halo(img, shadow_radius=16, shadow_alpha=190)

        if key == "TITLE_CLOSE":
            title = "Remember"
            tw, _ = _measure_tracked(d, title, self.f_title_big, 18)
            tx = (WIDTH - tw) // 2
            ty = HEIGHT // 2 - 110
            _draw_tracked_text(d, tx, ty, title, self.f_title_big, (255, 249, 240, 255), 18)

            ly = ty + 146
            d.line([(WIDTH // 2 - 170, ly), (WIDTH // 2 + 170, ly)], fill=(255, 232, 192, 175), width=2)

            sub = "月見ヤチヨ (cv. 早見沙織)   ·   yuigot"
            sw, _ = _measure_tracked(d, sub, self.f_title_sub, 5)
            _draw_tracked_text(d, (WIDTH - sw) // 2, ly + 26, sub, self.f_title_sub, (250, 242, 232, 225), 5)

            cred = "Lyrics: 真崎エリカ    ·    Music: yuigot    ·    Arrangement: 是"
            cw, _ = _measure_tracked(d, cred, self.f_credit, 3)
            _draw_tracked_text(d, (WIDTH - cw) // 2, ly + 72, cred, self.f_credit, (238, 230, 220, 185), 3)
            return self._finalize_with_halo(img, shadow_radius=16, shadow_alpha=200)

        # Lyric line rendering
        idx = int(key.split("_")[1])
        _, _, jp, cn, layout = LYRICS[idx]

        jp_col = (255, 252, 246, 255)
        cn_col = (248, 244, 238, 242)
        accent = (255, 224, 165, 210)

        if layout in ("vertical_right", "vertical_left"):
            # Authentic Japanese vertical editorial typography (縦書き) on left/right golden margin!
            vx = WIDTH - 190 if layout == "vertical_right" else 160
            # Measure vertical height
            step_y = 52
            chars = list(jp)
            total_h = len(chars) * step_y
            start_y = max(120, (HEIGHT - total_h) // 2 - 20)

            # Thin delicate vertical gold hairline beside the Japanese column
            line_x = vx + 58 if layout == "vertical_right" else vx - 26
            d.line([(line_x, start_y - 16), (line_x, start_y + total_h + 12)], fill=accent, width=2)
            # Small diamond ornament at top of vertical hairline
            d.polygon([
                (line_x, start_y - 24), (line_x + 4, start_y - 20),
                (line_x, start_y - 16), (line_x - 4, start_y - 20)
            ], fill=accent)

            for i_ch, ch in enumerate(chars):
                if ch in (" ", "\u3000"):
                    continue
                cy = start_y + i_ch * step_y
                bb = d.textbbox((0, 0), ch, font=self.f_jp_vert)
                cw = bb[2] - bb[0]
                d.text((vx + (44 - cw) // 2, cy), ch, font=self.f_jp_vert, fill=jp_col)

            # Subtle clean horizontal Chinese translation anchored cleanly at bottom center
            cw_cn, _ = _measure_tracked(d, cn, self.f_cn_verse, 4)
            _draw_tracked_text(d, (WIDTH - cw_cn) // 2, HEIGHT - 108, cn, self.f_cn_verse, cn_col, 4)
            return self._finalize_with_halo(img, shadow_radius=13, shadow_alpha=195)

        if layout == "chorus_center":
            jp_w, _ = _measure_tracked(d, jp, self.f_jp_chorus, 8)
            cn_w, _ = _measure_tracked(d, cn, self.f_cn_chorus, 5)
            # Slightly elevated grand cinema lower-third
            y_jp = HEIGHT - 205
            _draw_tracked_text(d, (WIDTH - jp_w) // 2, y_jp, jp, self.f_jp_chorus, jp_col, 8)
            # Delicate thin accent line between JP and CN
            line_w = min(280, max(120, jp_w // 3))
            ly = y_jp + 68
            d.line([(WIDTH // 2 - line_w // 2, ly), (WIDTH // 2 + line_w // 2, ly)], fill=accent, width=2)
            _draw_tracked_text(d, (WIDTH - cn_w) // 2, ly + 15, cn, self.f_cn_chorus, cn_col, 5)
            return self._finalize_with_halo(img, shadow_radius=14, shadow_alpha=205)

        if layout == "center_soft":
            jp_w, _ = _measure_tracked(d, jp, self.f_jp_chorus, 9)
            cn_w, _ = _measure_tracked(d, cn, self.f_cn_chorus, 5)
            # Poetic serene lower-mid center (doesn't cover center heart/moon!)
            y_jp = HEIGHT - 220
            _draw_tracked_text(d, (WIDTH - jp_w) // 2, y_jp, jp, self.f_jp_chorus, jp_col, 9)
            _draw_tracked_text(d, (WIDTH - cn_w) // 2, y_jp + 74, cn, self.f_cn_chorus, cn_col, 5)
            return self._finalize_with_halo(img, shadow_radius=15, shadow_alpha=200)

        if layout == "bottom_left":
            x0 = 135
            y_jp = HEIGHT - 188
            d.line([(x0 - 22, y_jp + 6), (x0 - 22, y_jp + 96)], fill=accent, width=2)
            _draw_tracked_text(d, x0, y_jp, jp, self.f_jp_verse, jp_col, 6)
            _draw_tracked_text(d, x0 + 2, y_jp + 64, cn, self.f_cn_verse, cn_col, 4)
            return self._finalize_with_halo(img, shadow_radius=12, shadow_alpha=195)

        if layout == "bottom_right":
            jp_w, _ = _measure_tracked(d, jp, self.f_jp_verse, 6)
            cn_w, _ = _measure_tracked(d, cn, self.f_cn_verse, 4)
            rx = WIDTH - 135
            y_jp = HEIGHT - 188
            d.line([(rx + 22, y_jp + 6), (rx + 22, y_jp + 96)], fill=accent, width=2)
            _draw_tracked_text(d, rx - jp_w, y_jp, jp, self.f_jp_verse, jp_col, 6)
            _draw_tracked_text(d, rx - cn_w, y_jp + 64, cn, self.f_cn_verse, cn_col, 4)
            return self._finalize_with_halo(img, shadow_radius=12, shadow_alpha=195)

        # Default "bottom": clean balanced widescreen cinema lower-third
        jp_w, _ = _measure_tracked(d, jp, self.f_jp_verse, 6)
        cn_w, _ = _measure_tracked(d, cn, self.f_cn_verse, 4)
        y_jp = HEIGHT - 182
        _draw_tracked_text(d, (WIDTH - jp_w) // 2, y_jp, jp, self.f_jp_verse, jp_col, 6)
        _draw_tracked_text(d, (WIDTH - cn_w) // 2, y_jp + 64, cn, self.f_cn_verse, cn_col, 4)
        return self._finalize_with_halo(img, shadow_radius=12, shadow_alpha=195)

    def _upload_key(self, key):
        if key == self._current_key:
            return
        if key not in self._cache:
            img = self._render_card(key)
            # Flip vertically for OpenGL texture bottom-up UV space
            img_gl = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            self._cache[key] = img_gl.tobytes()
        self.tex.write(self._cache[key])
        self._current_key = key

    def update_for_time(self, t):
        """
        Determines active card/lyric at time `t`, uploads texture if changed,
        and returns (alpha, focus_blur, shimmer_sweep_x).
        """
        # Opening Title Card (0.85s - 6.35s)
        if 0.85 <= t <= 6.35:
            self._upload_key("TITLE_OPEN")
            fin  = smoothstep(0.85, 2.05, t)
            fout = 1.0 - smoothstep(5.25, 6.35, t)
            alpha = fin * fout
            blur = (1.0 - fin) * 2.2 + (1.0 - fout) * 1.4
            sweep = (t - 1.2) / 3.8
            return alpha, blur, sweep

        # Closing End Card (225.2s - 231.9s)
        if 225.20 <= t <= 232.00:
            self._upload_key("TITLE_CLOSE")
            fin  = smoothstep(225.20, 227.00, t)
            fout = 1.0 - smoothstep(230.20, 231.95, t)
            alpha = fin * fout
            blur = (1.0 - fin) * 2.0 + (1.0 - fout) * 1.2
            sweep = (t - 225.5) / 4.5
            return alpha, blur, sweep

        # Check active lyric entry
        for idx, (ts, te, _, _, _) in enumerate(LYRICS):
            if (ts - 0.15) <= t <= (te + 0.15):
                self._upload_key(f"LYRIC_{idx}")
                fin  = smoothstep(ts - 0.15, ts + 0.42, t)
                fout = 1.0 - smoothstep(te - 0.45, te + 0.15, t)
                alpha = fin * fout
                blur = (1.0 - fin) * 1.85 + (1.0 - fout) * 1.35
                sweep = (t - ts) / max(1.0, (te - ts) * 0.72)
                return alpha, blur, sweep

        return 0.0, 0.0, -1.0
