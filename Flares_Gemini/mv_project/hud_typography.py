"""Crisp 960x540 -> 2x GPU NEAREST 1080p Pixel-Digital HUD, Scepter δ-me13 Telemetry,
Lore Easter Eggs, Kinetic Bilingual Lyrics & Credits.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lyrics_data import get_active_lyric, INTRO_CREDITS, OUTRO_CREDITS, FALL_HIT_TIMES

HW, HH = 960, 540
FONT_DIR = r"C:\Windows\Fonts"


def _load_font(candidates, size):
    for name in candidates:
        p = os.path.join(FONT_DIR, name)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


class TypographyHUD:
    def __init__(self):
        self.f_hud = _load_font(["consolab.ttf", "CascadiaMono.ttf", "arialbd.ttf"], 12)
        self.f_hud_sm = _load_font(["consola.ttf", "consolab.ttf"], 10)
        self.f_hud_zh = _load_font(["msyhbd.ttc", "simhei.ttf"], 12)
        self.f_boot = _load_font(["consolab.ttf", "CascadiaMono.ttf"], 13)

        self.f_en_sub = _load_font(["consolab.ttf", "arialbd.ttf"], 17)
        self.f_zh_sub = _load_font(["msyhbd.ttc", "simhei.ttf"], 19)

        self.f_title_zh = _load_font(["STZHONGS.TTF", "simhei.ttf", "msyhbd.ttc"], 104)
        self.f_title_en = _load_font(["consolab.ttf", "arialbd.ttf"], 18)
        self.f_climax_zh = _load_font(["simhei.ttf", "msyhbd.ttc"], 62)
        self.f_climax_en = _load_font(["impact.ttf", "consolab.ttf"], 32)

        self.f_cred_title = _load_font(["STZHONGS.TTF", "simhei.ttf", "msyhbd.ttc"], 28)
        self.f_cred_role = _load_font(["msyhbd.ttc", "simhei.ttf"], 12)
        self.f_cred_body = _load_font(["msyhbd.ttc", "simhei.ttf"], 15)
        self.f_intro_cred = _load_font(["msyhbd.ttc", "simhei.ttf"], 13)

    @staticmethod
    def _pixel_text(draw, xy, text, font, fill, shadow=(6, 4, 14, 245), offset=2, outline=False, anchor=None):
        x, y = int(round(xy[0])), int(round(xy[1]))
        if outline:
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                draw.text((x + dx, y + dy), text, font=font, fill=shadow, anchor=anchor)
        elif shadow is not None:
            draw.text((x + offset, y + offset), text, font=font, fill=shadow, anchor=anchor)
        draw.text((x, y), text, font=font, fill=fill, anchor=anchor)

    @staticmethod
    def _glitch_scramble(text: str, progress: float, seed: int) -> str:
        if progress >= 0.14 or not text:
            return text
        frac = progress / 0.14
        n = len(text)
        reveal = int(n * frac)
        chars = "0123456789ABCDEF#/$%"
        out = []
        for i, ch in enumerate(text):
            if i < reveal or ch in " ,.!~()（）：":
                out.append(ch)
            elif i < reveal + 4:
                out.append(chars[(i * 7 + seed * 13) % len(chars)])
            else:
                out.append(" ")
        return "".join(out)

    def _draw_corner_hud(self, draw, t, act_name, spec16, cycle_text, hud_alpha=1.0,
                         accent=(255, 204, 52), lore_tag=""):
        if hud_alpha <= 0.02:
            return
        a = int(228 * hud_alpha)
        a_dim = int(152 * hud_alpha)
        ac = (accent[0], accent[1], accent[2], a)
        ac_dim = (accent[0], accent[1], accent[2], a_dim)
        bg_box = (8, 5, 16, int(175 * hud_alpha))

        m, L = 18, 22
        for (x0, y0, sx, sy) in ((m, m, 1, 1), (HW - m, m, -1, 1), (m, HH - m, 1, -1), (HW - m, HH - m, -1, -1)):
            draw.line([(x0, y0), (x0 + sx * L, y0)], fill=ac_dim, width=2)
            draw.line([(x0, y0), (x0, y0 + sy * L)], fill=ac_dim, width=2)

        # Top-Left: Scepter δ-me13 Cycle Telemetry + Timecode
        draw.rectangle([28, 22, 294, 56], fill=bg_box)
        draw.rectangle([28, 22, 31, 56], fill=ac)
        blink = (int(t * 2.5) % 2) == 0
        rec_col = (255, 58, 72, a) if blink else (120, 20, 32, a_dim)
        draw.rectangle([38, 28, 45, 35], fill=rec_col)

        mm, ss, ff = int(t // 60), int(t % 60), int((t - int(t)) * 24)
        tc = f"{mm:02d}:{ss:02d}:{ff:02d}  //  NEIKOS496"
        self._pixel_text(draw, (52, 26), cycle_text, self.f_hud, ac, offset=1)
        self._pixel_text(draw, (38, 41), tc, self.f_hud_sm, (215, 222, 236, a_dim), offset=1)

        # Optional Lore Easter Egg Sub-Badge below Top-Left HUD!
        if lore_tag:
            tw = min(380, len(lore_tag) * 9 + 26)
            draw.rectangle([28, 60, 28 + tw, 79], fill=(10, 6, 20, int(185 * hud_alpha)))
            draw.rectangle([28, 60, 31, 79], fill=(255, 118, 64, a))
            self._pixel_text(draw, (38, 63), lore_tag, self.f_hud_zh, (255, 232, 168, a), offset=1)

        # Top-Right: Act Label + Live 16-Bar Pixel Spectrum Equalizer
        draw.rectangle([HW - 262, 22, HW - 28, 56], fill=bg_box)
        draw.rectangle([HW - 31, 22, HW - 28, 56], fill=ac)
        self._pixel_text(draw, (HW - 38, 26), act_name, self.f_hud, ac, offset=1, anchor="ra")

        bar_x0 = HW - 252
        bar_y_bot = 51
        for i in range(16):
            h = max(2, int(spec16[i] * 14.0))
            bx = bar_x0 + i * 13
            for seg in range(0, h, 3):
                c_bar = (255, 246, 175, a) if seg > 9 else ac
                draw.rectangle([bx, bar_y_bot - seg - 2, bx + 9, bar_y_bot - seg], fill=c_bar)

    def _draw_boot_terminal(self, draw, t, kick):
        """Shot S01 (0.0s - 4.35s): Scepter δ-me13 boot + 33,550,336 5th Perfect Number Binary Easter Egg!"""
        if t >= 4.35:
            return
        fade = 1.0 if t < 3.85 else max(0.0, (4.35 - t) / 0.5)
        a = int(245 * fade)
        lines = [
            (0.15, "AMP-OS v3.4 // SCEPTER δ-me13 [EXOMYTH ENGINE]", (112, 226, 255)),
            (0.75, "ENTITY: NEIKOS496 [KHASLANA]  |  ANCHOR: PhiLia093 [CYRENE]", (255, 206, 232)),
            (1.40, "CYCLE: 33,550,336 == 0b1111111111111000000000000 [PERFECT #5]", (255, 204, 52)),
            (2.15, "COREFLAMES: 12/12  |  IRONTOMB CONVERGENCE: 99.9%", (255, 118, 42)),
            (2.85, "ALERT // BLACK TIDE DETECTED @ AEDES ELYSIAE", (255, 68, 72)),
            (3.35, ">> OVERRIDE: FOR THE SUN IS SET TO DIE <<", (255, 252, 235)),
        ]
        y = 104
        for t0, msg, col in lines:
            if t >= t0:
                dt = t - t0
                n_chars = min(len(msg), int(dt * 62) + 1)
                shown = msg[:n_chars] + ("_" if n_chars < len(msg) else "")
                self._pixel_text(draw, (74, y), shown, self.f_boot, (*col, a), offset=2)
            y += 24

        if 0.3 <= t <= 4.3:
            ca = int(230 * min(1.0, (t - 0.3) * 1.8, (4.3 - t) * 2.2))
            cy = 430
            for cred in INTRO_CREDITS:
                self._pixel_text(draw, (HW // 2, cy), cred, self.f_intro_cred, (236, 224, 200, ca),
                                 shadow=(6, 4, 12, ca), offset=1, anchor="ma")
                cy += 20

    def _draw_title_card(self, draw, t, kick):
        """Shot S03 (7.85s - 12.6s): Monumental burning pixel calligraphy '耀 斑' over Okhema & Kephale!"""
        if not (7.85 <= t <= 12.65):
            return
        dt = t - 7.85
        fade_out = 1.0 if t < 11.7 else max(0.0, (12.65 - t) / 0.95)
        a = int(255 * fade_out)
        if a <= 4:
            return

        jitter_x = int(math.sin(t * 90.0) * max(0.0, 1.0 - dt * 2.8) * 12)
        jitter_y = int(math.cos(t * 76.0) * max(0.0, 1.0 - dt * 2.8) * 7)
        cx, cy = HW // 2 + jitter_x, 182 + jitter_y

        self._pixel_text(draw, (cx - 4, cy + 2), "耀 斑", self.f_title_zh, (220, 32, 64, int(a * 0.82)), shadow=None, anchor="mm")
        self._pixel_text(draw, (cx + 4, cy - 2), "耀 斑", self.f_title_zh, (64, 215, 255, int(a * 0.55)), shadow=None, anchor="mm")
        self._pixel_text(draw, (cx, cy), "耀 斑", self.f_title_zh, (255, 240, 148, a),
                         shadow=(12, 6, 20, a), outline=True, anchor="mm")
        if dt < 1.1 or kick > 0.65:
            draw.rectangle([cx - 210, cy - 4, cx + 210, cy - 1], fill=(255, 253, 236, int(a * 0.85)))

        sub_y = cy + 68
        draw.line([(cx - 205, sub_y - 12), (cx + 205, sub_y - 12)], fill=(255, 190, 48, int(a * 0.88)), width=2)
        self._pixel_text(draw, (cx, sub_y), "FLARES OF THE BLAZING SUN  //  PHAINON",
                         self.f_title_en, (255, 218, 102, a), shadow=(8, 4, 14, a), outline=True, anchor="mm")
        self._pixel_text(draw, (cx, sub_y + 24), "HOYO-MiX  ×  YMIR   |   CYCLE #33,550,336",
                         self.f_hud, (235, 232, 240, int(a * 0.92)), shadow=(8, 4, 14, a), outline=True, anchor="mm")

    def _draw_lyrics(self, draw, t, kick, snare):
        active = get_active_lyric(t)
        if active is None:
            return
        (t0, t1, en, zh, style), prog, elapsed, rem = active
        frame_seed = int(t * 24)

        fin_dur = 0.05 if style in ("impact", "climax", "fall_hit", "chorus") else 0.14
        fin = min(1.0, elapsed / fin_dur)
        fout = min(1.0, rem / 0.15)
        alpha = max(0.0, min(fin, fout))
        a = int(255 * alpha)
        if a <= 4:
            return

        if style == "fall_hit":
            hit_idx = 0
            for idx, ht in enumerate(FALL_HIT_TIMES):
                if t >= ht - 0.05:
                    hit_idx = idx
            bounce = math.exp(-elapsed * 8.5) * 14.0
            jx = int(math.sin(t * 95.0) * bounce)
            jy = int(math.cos(t * 82.0) * bounce * 0.6)
            # Carefully placed so Hit 1 & 2 (Nanook Cheek Scar & Blood Drop!) stay 100% unobstructed in center!
            if hit_idx in (0, 1):
                cy = 468 + jy
            elif hit_idx == 7:
                cy = 250 + jy
            else:
                cy = (432 if hit_idx % 2 == 0 else 138) + jy
            cx = HW // 2 + jx

            rh = 38 if hit_idx in (0, 1) else 48
            draw.rectangle([0, cy - rh, HW, cy + rh + 2], fill=(10, 4, 18, int(175 * alpha)))
            draw.line([(0, cy - rh), (HW, cy - rh)], fill=(255, 204, 52, int(235 * alpha)), width=2)
            draw.line([(0, cy + rh + 2), (HW, cy + rh + 2)], fill=(255, 204, 52, int(235 * alpha)), width=2)

            self._pixel_text(draw, (cx - 4, cy - 11), zh, self.f_climax_zh, (240, 32, 68, int(a * 0.85)), shadow=None, anchor="mm")
            self._pixel_text(draw, (cx + 4, cy - 11), zh, self.f_climax_zh, (255, 160, 24, int(a * 0.75)), shadow=None, anchor="mm")
            self._pixel_text(draw, (cx, cy - 11), zh, self.f_climax_zh, (255, 252, 224, a),
                             shadow=(8, 4, 16, a), outline=True, anchor="mm")
            self._pixel_text(draw, (cx, cy + 30), f"//  {en}  //", self.f_climax_en, (255, 208, 68, a),
                             shadow=(8, 4, 16, a), outline=True, anchor="mm")
            return

        if style == "whisper":
            cy = 446
            jx = int(math.sin(t * 36.0) * 1.5)
            self._pixel_text(draw, (HW // 2 + jx, cy - 12), en.upper(), self.f_en_sub,
                             (168, 238, 255, a), shadow=(6, 8, 20, a), outline=True, anchor="mm")
            if zh:
                self._pixel_text(draw, (HW // 2 - jx, cy + 16), f"[  {zh}  ]", self.f_zh_sub,
                                 (255, 228, 138, a), shadow=(6, 8, 20, a), outline=True, anchor="mm")
            return

        if style == "glass":
            cy = 454
            w_bar = int(280 * min(1.0, elapsed * 2.5))
            draw.line([(HW // 2 - w_bar, cy + 2), (HW // 2 + w_bar, cy + 2)], fill=(236, 152, 210, int(145 * alpha)), width=1)
            self._pixel_text(draw, (HW // 2, cy - 14), en, self.f_en_sub,
                             (232, 248, 255, a), shadow=(6, 10, 24, a), outline=True, anchor="mm")
            if zh:
                self._pixel_text(draw, (HW // 2, cy + 20), zh, self.f_zh_sub,
                                 (255, 228, 175, a), shadow=(6, 10, 24, a), outline=True, anchor="mm")
            return

        is_hot = style in ("chorus", "impact", "climax")
        pop_y = int(math.exp(-elapsed * 14.0) * 8.0) if is_hot else 0
        cy = 456 + pop_y

        en_show = self._glitch_scramble(en, prog, frame_seed) if style == "glitch" else en
        zh_show = zh

        plate_a = int((228 if is_hot else 212) * alpha)
        plate_w = min(840, max(len(en) * 11 + 84, len(zh) * 22 + 94))
        x0, x1 = HW // 2 - plate_w // 2, HW // 2 + plate_w // 2
        y0, y1 = cy - 30, cy + (34 if zh_show else 14)
        draw.rectangle([x0, y0, x1, y1], fill=(8, 4, 16, plate_a))

        border_col = (255, 204, 52, a) if is_hot else (232, 68, 44, a)
        if style == "climax":
            border_col = (255, 244, 156, a)
        draw.rectangle([x0, y0, x0 + 4, y1], fill=border_col)
        draw.rectangle([x1 - 4, y0, x1, y1], fill=border_col)
        draw.line([(x0, y0), (x1, y0)], fill=(border_col[0], border_col[1], border_col[2], int(a * 0.45)), width=1)
        draw.line([(x0, y1), (x1, y1)], fill=(border_col[0], border_col[1], border_col[2], int(a * 0.45)), width=1)
        draw.line([(x0, y0), (x0 + 32, y0)], fill=border_col, width=2)
        draw.line([(x1 - 32, y1), (x1, y1)], fill=border_col, width=2)

        en_col = (255, 250, 224, a) if is_hot else (240, 242, 252, a)
        zh_col = (255, 212, 72, a) if style != "climax" else (255, 244, 152, a)

        if style == "impact":
            self._pixel_text(draw, (HW // 2 - 2, cy - 12), en_show, self.f_en_sub, (220, 32, 64, int(a * 0.85)), shadow=None, anchor="mm")
        self._pixel_text(draw, (HW // 2, cy - 12), en_show, self.f_en_sub, en_col,
                         shadow=(6, 4, 12, a), outline=True, anchor="mm")
        if zh_show:
            self._pixel_text(draw, (HW // 2, cy + 16), zh_show, self.f_zh_sub, zh_col,
                             shadow=(6, 4, 12, a), outline=True, anchor="mm")

    def _draw_outro_credits(self, draw, t):
        """Shot S34 (197.5s - 213.6s): Serene pixel-digital credits + Deliverer Transfer Easter Egg!"""
        if t < 197.5:
            return
        dur = 212.2 - 198.0
        u = (t - 198.0) / dur
        if u < 0:
            return
        cx = 708
        base_y = 550 - u * 625
        fade = min(1.0, (t - 197.5) / 1.5, max(0.0, (213.4 - t) / 1.4))
        a = int(250 * max(0.0, fade))
        if a <= 4:
            return

        y = base_y
        for idx, (role, val) in enumerate(OUTRO_CREDITS):
            if -40 < y < HH + 40:
                if idx == 0:
                    self._pixel_text(draw, (cx, y), role, self.f_cred_title, (255, 240, 156, a),
                                     shadow=(10, 6, 20, a), outline=True, anchor="mm")
                    self._pixel_text(draw, (cx, y + 26), val, self.f_hud, (255, 204, 88, a),
                                     shadow=(10, 6, 20, a), outline=True, anchor="mm")
                    y += 62
                else:
                    self._pixel_text(draw, (cx, y), role, self.f_cred_role, (148, 224, 255, int(a * 0.95)),
                                     shadow=(8, 6, 18, a), outline=True, anchor="mm")
                    self._pixel_text(draw, (cx, y + 18), val, self.f_cred_body, (252, 248, 238, a),
                                     shadow=(8, 6, 18, a), outline=True, anchor="mm")
                    y += 46
            else:
                y += 62 if idx == 0 else 46

        if t > 200.5:
            fa = int(240 * min(1.0, (t - 200.5) / 1.4, max(0.0, (213.4 - t) / 1.4)))
            self._pixel_text(draw, (34, HH - 52), "NEIKOS496 // DELIVERER -> [TRAILBLAZER]",
                             self.f_hud, (255, 206, 232, fa), shadow=(8, 6, 18, fa), outline=True)
            self._pixel_text(draw, (34, HH - 34), "AS I'VE WRITTEN // CYCLE: FREE // 33,550,336 -> DAWN",
                             self.f_hud, (255, 234, 156, fa), shadow=(8, 6, 18, fa), outline=True)

    def render_hud(self, t: float, act_name: str, spec16: np.ndarray, kick: float, snare: float,
                   hud_alpha: float = 1.0, cycle_text: str = "AMP // CYC #33,550,336",
                   accent=(255, 204, 52), lore_tag: str = "") -> np.ndarray:
        img = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        self._draw_corner_hud(draw, t, act_name, spec16, cycle_text, hud_alpha=hud_alpha,
                              accent=accent, lore_tag=lore_tag)
        if t < 4.35:
            self._draw_boot_terminal(draw, t, kick)
        if 7.85 <= t <= 12.65:
            self._draw_title_card(draw, t, kick)
        if t >= 197.5:
            self._draw_outro_credits(draw, t)
        self._draw_lyrics(draw, t, kick, snare)

        return np.array(img, dtype=np.uint8)
