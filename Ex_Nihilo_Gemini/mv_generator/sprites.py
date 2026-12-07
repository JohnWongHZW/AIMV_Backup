"""
Hand-crafted Digital Pixel-Art Sprites & Articulated Character Rigs
for 《无中生有 Ex Nihilo》 MV.

All sprites are pure-code indexed pixel bitmaps with hue-shifted shading and
crisp 1px dark-plum outlines, paired with procedural secondary motion
(flowing silver hair chains, billowing checkered ribbons, beat bounce, baton trails).
"""
import math
import numpy as np
from pixel_core import (
    blit_sprite, draw_line, draw_circle, draw_diamond, draw_star4,
    draw_rect, draw_dither_glow, draw_ribbon_trail, draw_filled_tri, put_pixel
)


def _parse_sprite(rows, cmap):
    """Convert ASCII pixel art list of strings + color map into (H, W, 4) uint8 RGBA."""
    h = len(rows)
    w = max(len(r) for r in rows)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap:
                r, g, b = cmap[ch]
                arr[y, x, 0] = r
                arr[y, x, 1] = g
                arr[y, x, 2] = b
                arr[y, x, 3] = 255
    return arr


def _add_outline(sprite, out_rgb=(24, 10, 38)):
    """Add crisp 1px 4-connected outline around opaque sprite pixels (pads by 1px)."""
    sh, sw, _ = sprite.shape
    out = np.zeros((sh + 2, sw + 2, 4), dtype=np.uint8)
    out[1:-1, 1:-1] = sprite
    alpha = out[:, :, 3] > 128
    # Find transparent pixels adjacent to opaque
    neigh = np.zeros_like(alpha)
    neigh[1:, :] |= alpha[:-1, :]
    neigh[:-1, :] |= alpha[1:, :]
    neigh[:, 1:] |= alpha[:, :-1]
    neigh[:, :-1] |= alpha[:, 1:]
    border = neigh & (~alpha)
    out[border, 0] = out_rgb[0]
    out[border, 1] = out_rgb[1]
    out[border, 2] = out_rgb[2]
    out[border, 3] = 255
    return out


# Shared rich hue-shifted pixel palette lookup for sprites
CMAP = {
    "K": (24, 10, 38),     # Deep plum outline
    "D": (54, 24, 78),     # Dark violet shadow
    "V": (122, 46, 168),   # Royal violet
    "P": (182, 134, 214),  # Soft lavender hair shadow
    "L": (222, 214, 236),  # Cool silver midtone
    "W": (254, 250, 248),  # Pure porcelain white
    "S": (255, 224, 208),  # Warm anime skin
    "s": (236, 182, 174),  # Skin blush/shadow
    "B": (255, 132, 162),  # Cheek blush pink
    "R": (226, 32, 68),    # Elation crimson
    "r": (146, 18, 48),    # Deep ruby shadow
    "H": (255, 96, 126),   # Bright scarlet highlight
    "G": (255, 208, 92),   # Starlight gold
    "g": (212, 136, 46),   # Burnished gold shadow
    "Y": (255, 246, 176),  # Bright lemon highlight
    "C": (62, 234, 255),   # Electric cyber cyan
    "c": (28, 132, 198),   # Deep cyan shadow
    "M": (255, 76, 174),   # Hot neon magenta
    "m": (168, 34, 118),   # Deep magenta shadow
    "E": (96, 252, 188),   # Mint emerald
    "T": (196, 148, 112),  # Warm wood/puppet tone
    "t": (128, 86, 68),    # Wood shadow
    "N": (84, 82, 108),    # Neutral silver-gray (monochrome puppet)
    "n": (46, 42, 66),     # Dark slate gray
    "Q": (148, 146, 174),  # Light monochrome gray
    "O": (255, 138, 62),   # Warm fire orange
}


# ---------------------------------------------------------------------------
# 1. ELATION COMEDY MASK (24x22) - Iconic smiling & winking theatrical mask!
# ---------------------------------------------------------------------------
_MASK_SMILE_ROWS = [
    ".........GG..GG.........",
    "........GYG..GYG........",
    ".......KGRRKKRRGK.......",
    ".....KKGWWWWWWWWGKK.....",
    "....KWWWWWWWWWWWWWWK....",
    "...KWWLLWWWWWWWWLLWWK...",
    "..KWWLWWWWWWWWWWWWLWWK..",
    "..KWWWWWKKWWWWKKWWWWWK..",
    ".KWWWWWKKKKWWKKKKWWWWWK.",
    ".KWWWWKKWWKWWKWWKKWWWWK.",
    ".KWWWWWWRWWWWWWWRWWWWWK.",
    ".KWWLLWRRRWWWWRRRWLLWWK.",
    "..KWWLWWRWWWWWWWRWLWWK..",
    "..KWWLLWWWWWWWWWWLLWWK..",
    "...KWLLWKKWWWWKKWLLWK...",
    "...KWWLLWKKKKKKWLLWWK...",
    "....KWWLLWWKKWWLLWWK....",
    ".....KWWWLLLLLLWWWK.....",
    "......KKWWWWWWWWKK......",
    "........KKKKKKKK........",
]

_MASK_WINK_ROWS = [
    ".........GG..GG.........",
    "........GYG..GYG........",
    ".......KGRRKKRRGK.......",
    ".....KKGWWWWWWWWGKK.....",
    "....KWWWWWWWWWWWWWWK....",
    "...KWWLLWWWWWWWWLLWWK...",
    "..KWWLWWWWWWWWWWWWLWWK..",
    "..KWWWWWKKWWWWWWWWWWWWK.",
    ".KWWWWWKKKKWWWKKKKWWWWK.",
    ".KWWWWKKWWKWWWWWWKKWWWK.",
    ".KWWWWWWRWWWWWWWRWWWWWK.",
    ".KWWLLWRRRWWWWRRRWLLWWK.",
    "..KWWLWWRWWWWWWWRWLWWK..",
    "..KWWLLWWWWWWWWWWLLWWK..",
    "...KWLLWKKWWWWKKWLLWK...",
    "...KWWLLWKKKKKKWLLWWK...",
    "....KWWLLWWRRWWLLWWK....",
    ".....KWWWLLLLLLWWWK.....",
    "......KKWWWWWWWWKK......",
    "........KKKKKKKK........",
]

# ---------------------------------------------------------------------------
# 2. ORNATE PLAYING CARDS (18x24) - Diamond, Heart, Spade, Club, Checkered Back
# ---------------------------------------------------------------------------
_CARD_DIAMOND_ROWS = [
    ".KKKKKKKKKKKKKKKK.",
    "KGGGGGGGGGGGGGGGGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWRWWWWWWWWWWWGK",
    "KGWRRRWWWWWWWWWWGK",
    "KGWWRWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWRWWWWWWGK",
    "KGWWWWWWRHRWWWWWGK",
    "KGWWWWWRRHHRWWWWGK",
    "KGWWWWRRRHHHRWWWGK",
    "KGWWWRRRRHHHHRWWGK",
    "KGWWWWRRRRRHRWWWGK",
    "KGWWWWWRRRRRWWWWGK",
    "KGWWWWWWRRRWWWWWGK",
    "KGWWWWWWWRWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWRWWGK",
    "KGWWWWWWWWWWRRRWGK",
    "KGWWWWWWWWWWWRWWGK",
    "KGLLLLLLLLLLLLLLGK",
    "KGGGGGGGGGGGGGGGGK",
    ".KKKKKKKKKKKKKKKK.",
]

_CARD_HEART_ROWS = [
    ".KKKKKKKKKKKKKKKK.",
    "KGGGGGGGGGGGGGGGGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWRWRWWWWWWWWWWGK",
    "KGWRRRWWWWWWWWWWGK",
    "KGWWRWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWRRWWWRRWWWGK",
    "KGWWWRHHRWRHHRWWGK",
    "KGWWWRHHHRHHHRWWGK",
    "KGWWWRRRRRRRRRWWGK",
    "KGWWWWRRRRRRRWWWGK",
    "KGWWWWWRRRRRWWWWGK",
    "KGWWWWWWRRRWWWWWGK",
    "KGWWWWWWWRWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWRWWGK",
    "KGWWWWWWWWWWRRRWGK",
    "KGWWWWWWWWWWRWRWGK",
    "KGLLLLLLLLLLLLLLGK",
    "KGGGGGGGGGGGGGGGGK",
    ".KKKKKKKKKKKKKKKK.",
]

_CARD_SPADE_ROWS = [
    ".KKKKKKKKKKKKKKKK.",
    "KGGGGGGGGGGGGGGGGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWDWWWWWWWWWWWGK",
    "KGWDDDWWWWWWWWWWGK",
    "KGWWDWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWDWWWWWWGK",
    "KGWWWWWWDDDWWWWWGK",
    "KGWWWWDDDDDDDWWWGK",
    "KGWWWDDDDDDDDDWWGK",
    "KGWWDDDDDDDDDDDWGK",
    "KGWWDDDDWKWDDDDWGK",
    "KGWWWDDWWKWWDDWWGK",
    "KGWWWWWWKKKWWWWWGK",
    "KGWWWWWKKKKKWWWWGK",
    "KGWWWWWWWWWWWWWWGK",
    "KGWWWWWWWWWWWDWWGK",
    "KGWWWWWWWWWWDDDWGK",
    "KGWWWWWWWWWWWDWWGK",
    "KGLLLLLLLLLLLLLLGK",
    "KGGGGGGGGGGGGGGGGK",
    ".KKKKKKKKKKKKKKKK.",
]

_CARD_BACK_ROWS = [
    ".KKKKKKKKKKKKKKKK.",
    "KGGGGGGGGGGGGGGGGK",
    "KGRRWWWRRWWWRRWWGK",
    "KGRRWWWRRWWWRRWWGK",
    "KGWWRRWWWRRWWWRRGK",
    "KGWWRRWWWRRWWWRRGK",
    "KGRRWWKGGGGKRRWWGK",
    "KGRRWGGRRRRGGWWWGK",
    "KGWWGGRYGGYRGGRRGK",
    "KGWWGRGYGGYGRGRRGK",
    "KGRRGRGYYYYGRGWWGK",
    "KGRRGRGYYYYGRGWWGK",
    "KGWWGRGYGGYGRGRRGK",
    "KGWWGGRYGGYRGGRRGK",
    "KGRRWGGRRRRGGWWWGK",
    "KGRRWWKGGGGKRRWWGK",
    "KGWWRRWWWRRWWWRRGK",
    "KGWWRRWWWRRWWWRRGK",
    "KGRRWWWRRWWWRRWWGK",
    "KGRRWWWRRWWWRRWWGK",
    "KGrrrrrRRRRrrrrrGK",
    "KGGGGGGGGGGGGGGGGK",
    ".KKKKKKKKKKKKKKKK.",
]

# ---------------------------------------------------------------------------
# 3. SWEET ILLUSION PROPS (Macaron, Cupcake, Star Candy, Butterfly)
# ---------------------------------------------------------------------------
_MACARON_PINK_ROWS = [
    "....KKKKKKKKKK....",
    "..KKMMMMMMMMMMKK..",
    ".KMMHHHHHHHHHHMMK.",
    "KMMHHWWMMMMMMMMMMK",
    "KMMMMMMMMMMMMMMMMK",
    "KmmmmmmmmmmmmmmmmK",
    "KWWWWWWWWWWWWWWWWK",
    "KYYYYYYYYYYYYYYYYK",
    "KmmmmmmmmmmmmmmmmK",
    "KMMMMMMMMMMMMMMMMK",
    ".KmmMMMMMMMMMMmmK.",
    "..KKmmmmmmmmmmKK..",
    "....KKKKKKKKKK....",
]

_MACARON_CYAN_ROWS = [
    "....KKKKKKKKKK....",
    "..KKCCCCCCCCCCKK..",
    ".KCCWWCCCCCCCCCCK.",
    "KCCWWCCCCCCCCCCCCK",
    "KCCCCCCCCCCCCCCCCK",
    "KccccccccccccccccK",
    "KWWWWWWWWWWWWWWWWK",
    "KMMMMMMMMMMMMMMMMK",
    "KccccccccccccccccK",
    "KCCCCCCCCCCCCCCCCK",
    ".KccCCCCCCCCCCccK.",
    "..KKccccccccccKK..",
    "....KKKKKKKKKK....",
]

_CUPCAKE_ROWS = [
    ".......KKK........",
    "......KRHRK.......",
    "......KRRRK.......",
    ".....KKWWWKK......",
    "....KWWYWWWWK.....",
    "...KWWWWWWMMMK....",
    "..KMMWWWWMMMMMK...",
    ".KMMMHHMMMMMMMMK..",
    "KMMMMMMCCMMMMMMMK.",
    "KmmMMMMMMMMMMMMmmK",
    ".KKWWWWWWWWWWWWKK.",
    "..KGWGWGWGWGWGWK..",
    "..KGWGWGWGWGWGWK..",
    "...KGgGgGgGgGgK...",
    "...KGgGgGgGgGgK...",
    "....KggggggggK....",
    ".....KKKKKKKK.....",
]

_STAR_CANDY_ROWS = [
    ".....KKK.....",
    "....KYYYK....",
    "....KYYYK....",
    ".KKKYYWYYKKK.",
    "KYYYYWWYYYYYK",
    ".KKYYYYYYYKK.",
    "..KYYGGYYYK..",
    "..KGGYYGGYK..",
    ".KGGGKKGGGK..",
    ".KKK....KKK..",
]

_BUTTERFLY_OPEN_ROWS = [
    ".KKK......KKK.",
    "KGYGK....KGYGK",
    "KGGYGK..KGYGGK",
    "KRRGGKKKKGGRRK",
    ".KRRGKKWWKGRK.",
    "..KKGGKKGGKK..",
    "..KGGYKKYGGK..",
    "...KKK..KKK...",
]

_BUTTERFLY_CLOSED_ROWS = [
    "....KK..KK....",
    "...KGYKKYGK...",
    "...KGGKKGGK...",
    "...KRRKKRRK...",
    "....KKWWKK....",
    "....KGKKGK....",
    ".....KKKK.....",
]

# ---------------------------------------------------------------------------
# 4. BRASS INSTRUMENTS & MUSIC NOTES (Act 7)
# ---------------------------------------------------------------------------
_TRUMPET_ROWS = [
    ".................KKK....",
    "................KGYGK...",
    "...............KGYGGK...",
    "........K.K.K.KGGYGGGK..",
    ".KK....KGKGKGKGGYYGGGGK.",
    "KGYKKKKKKKKKKGGYYYGGGGGK",
    "KGGGGGGGGGGGGGGYYYGGGGGK",
    "KggggggggggggggGGGgggggK",
    ".KK....KgggggKggggggggK.",
    "........KKKKK..KgggggK..",
    "................KgggK...",
    ".................KKK....",
]

_SAXOPHONE_ROWS = [
    ".KKKKK.............",
    "KDKGYGKK...........",
    ".KKKGYGGK..........",
    "....KKGGGK.........",
    "......KGGGK........",
    "......KGYGK........",
    ".......KGGGK.......",
    ".......KGYGK..KKKK.",
    "........KGGGK.KYYYK",
    "........KGYGKKGYGGK",
    "........KGGgKKGYGGK",
    "........KGGgKGGYGK.",
    "........KGGgKGGgK..",
    "........KGGgKGGgK..",
    ".........KGGGGgK...",
    ".........KGGGGgK...",
    "..........KgggK....",
    "...........KKK.....",
]

_MUSIC_NOTE_ROWS = [
    ".....KKKKKKK",
    "....KCCCCCCK",
    "....KCWWWWCK",
    "....KCKKKKCK",
    "....KCK..KCK",
    "....KCK..KCK",
    "..KKKCKKKKCK",
    ".KCCCCKCCCCK",
    ".KCWWCKCWWCK",
    "..KKKK..KKKK",
]

# ---------------------------------------------------------------------------
# 5. CHESS MONOLITH & CROWN & LANTERN (Acts 3, 8, 12)
# ---------------------------------------------------------------------------
_CROWN_ROWS = [
    ".......KK.......",
    "..KK..KGYK..KK..",
    ".KGYK.KGRK.KGYK.",
    ".KGGKKGYYGKKGGK.",
    "..KGGGYRRGYGGK..",
    "..KGGGGYYGGGGK..",
    "..KggGGggGGggK..",
    "..KKKKKKKKKKKK..",
]

_CHESS_QUEEN_ROWS = [
    "......KK......",
    "..KK.KGYK.KK..",
    ".KGYKKGGKKGYK.",
    "..KGGYGGYGGK..",
    "...KGGGGGGK...",
    "....KggggK....",
    "...KGGYYGGK...",
    "....KGGGGK....",
    "....KGGgGK....",
    "...KGGYYGGK...",
    "...KGGGGGGK...",
    "..KGGYYYYGGK..",
    "..KggggggggK..",
    ".KGGGGGGGGGGK.",
    ".KKKKKKKKKKKK.",
]

# ---------------------------------------------------------------------------
# 6. MAGICIAN CHARACTER HEAD SPRITES (24x24) — 4 Vivid Anime-Pixel Expressions!
#    Silver-white flowing hair, crimson-gold crown, expressive purple-gold eyes!
# ---------------------------------------------------------------------------
def _make_magician_head(expr="smile"):
    # Expressive anime-pixel eyes with specular white catchlights & soft blush!
    if expr == "smile":
        eye_row1 = "...KPLWWSKWVSSVWKSWWLPK..."
        eye_row2 = "...KPLWSSKMVSSVMKSSWLPK..."
        eye_row3 = "...KPLWSSBSWWWWBSWWLPK...."
        mouth    = "....KPLWSSSKRRKSSSWLPK...."
    elif expr == "wink":
        eye_row1 = "...KPLWWSKWVSSKKSSWWLPK..."
        eye_row2 = "...KPLWSSKMVSSSKKSSWLPK..."
        eye_row3 = "...KPLWSSBSWWWWBSWWLPK...."
        mouth    = "....KPLWSSSKHRKSSSWLPK...."
    elif expr == "sing":
        eye_row1 = "...KPLWWSKWVSSVWKSWWLPK..."
        eye_row2 = "...KPLWSSKMVSSVMKSSWLPK..."
        eye_row3 = "...KPLWSSBSKRRKBSWWLPK...."
        mouth    = "....KPLWSSSKHHKSSSWLPK...."
    else:  # serene / closed eyes
        eye_row1 = "...KPLWWSSSSSSSSSSWWLPK..."
        eye_row2 = "...KPLWSSKKSSSSKKSSWLPK..."
        eye_row3 = "...KPLWSSBSWWWWBSWWLPK...."
        mouth    = "....KPLWSSSSKKSSSSWLPK...."

    rows = [
        "...........KK.............",
        ".......KK.KGYK.KK.........",
        "......KGYKKGRKKGYK........",
        "......KGGKGRRGKGGK........",
        ".....KKKGGGGGGGGKKK.......",
        "....KWWLLWWWWWWLLWWK......",
        "...KWWLLWWWWWWWWLLWWK.....",
        "..KWWLWWWWWWWWWWWWLWWK....",
        "..KWLWWWRWWWWWWRWWWLWK....",
        ".KWWLWWWRRWWWWRRWWWLWWK...",
        ".KPLWWWWWWLLWWLLWWWWLPK...",
        ".KPLWWWSWWSSWWSSWWWSLPK...",
        "..KPLWWSSSSSSSSSSSSWLPK...",
        eye_row1,
        eye_row2,
        eye_row3,
        mouth,
        "....KPLWWSSSSSSSSWWLPK....",
        ".....KPLWWWRKKRWWWLPK.....",
        "......KKPWWWRRWWWPKK......",
    ]
    return _parse_sprite(rows, CMAP)


# ---------------------------------------------------------------------------
# 7. MARIONETTE CHARACTER HEAD SPRITES — Monochrome Puppet vs Awakened Star!
# ---------------------------------------------------------------------------
_PUPPET_HEAD_MONO = _parse_sprite([
    ".....KKKKKKKKKK.....",
    "...KKQQQQQQQQQQKK...",
    "..KQQNNQQQQQQNNQQK..",
    ".KQQNQQQQQQQQQQNQQK.",
    ".KQNQQQKKQQKKQQQNQK.",
    ".KQNQQKGGKKGGKQQNQK.",
    ".KQNQQQKKQQKKQQQNQK.",
    ".KQNQQQQQQQQQQQQNQK.",
    "..KQNQQQKKKKQQQNQK..",
    "...KQQNQQQQQQNQQK...",
    "....KKQNNNNNNQKK....",
    ".....KnnKKKKnnK.....",
], CMAP)

_PUPPET_HEAD_AWAKE = _parse_sprite([
    ".......KKGGKK.......",
    ".....KKCWWWWCKK.....",
    "...KKCCWWWWWWCCKK...",
    "..KCCWWCWWWWCWWCCK..",
    ".KCCWWWWWWWWWWWWCCK.",
    ".KCCWWKWKWWKWKWWCCK.",
    ".KCCWWKGYKKGYKWWCCK.",
    ".KCCWWBWWWWWWBWWCCK.",
    "..KCWWWKRRRRKWWWCK..",
    "...KCCWWWWWWWWCCK...",
    "....KKCGGGGGGCKK....",
    ".....KRRKKKKRRK.....",
], CMAP)


# Build pre-cached sprite dictionary on import
SPRITES = {
    "mask_smile":     _parse_sprite(_MASK_SMILE_ROWS, CMAP),
    "mask_wink":      _parse_sprite(_MASK_WINK_ROWS, CMAP),
    "card_diamond":   _parse_sprite(_CARD_DIAMOND_ROWS, CMAP),
    "card_heart":     _parse_sprite(_CARD_HEART_ROWS, CMAP),
    "card_spade":     _parse_sprite(_CARD_SPADE_ROWS, CMAP),
    "card_back":      _parse_sprite(_CARD_BACK_ROWS, CMAP),
    "macaron_pink":   _parse_sprite(_MACARON_PINK_ROWS, CMAP),
    "macaron_cyan":   _parse_sprite(_MACARON_CYAN_ROWS, CMAP),
    "cupcake":        _parse_sprite(_CUPCAKE_ROWS, CMAP),
    "star_candy":     _parse_sprite(_STAR_CANDY_ROWS, CMAP),
    "butterfly_open": _parse_sprite(_BUTTERFLY_OPEN_ROWS, CMAP),
    "butterfly_shut": _parse_sprite(_BUTTERFLY_CLOSED_ROWS, CMAP),
    "trumpet":        _parse_sprite(_TRUMPET_ROWS, CMAP),
    "saxophone":      _parse_sprite(_SAXOPHONE_ROWS, CMAP),
    "music_note":     _parse_sprite(_MUSIC_NOTE_ROWS, CMAP),
    "crown":          _parse_sprite(_CROWN_ROWS, CMAP),
    "chess_queen":    _parse_sprite(_CHESS_QUEEN_ROWS, CMAP),
    "magician_smile": _make_magician_head("smile"),
    "magician_wink":  _make_magician_head("wink"),
    "magician_sing":  _make_magician_head("sing"),
    "magician_serene": _make_magician_head("serene"),
    "puppet_mono":    _PUPPET_HEAD_MONO,
    "puppet_awake":   _PUPPET_HEAD_AWAKE,
}


# ---------------------------------------------------------------------------
# 3D SPINNING PLAYING CARD HELPER
# ---------------------------------------------------------------------------
def draw_spinning_card(buf, cx, cy, t, phase, scale=1.0, suit_idx=0, tilt=0.0):
    """Draw an ornate pixel playing card spinning smoothly around its Y-axis."""
    ang = t * 2.6 + phase
    cs = math.cos(ang)
    sx = max(0.08, abs(cs)) * scale
    if cs >= 0:
        suits = ("card_diamond", "card_heart", "card_spade")
        spr = SPRITES[suits[suit_idx % 3]]
    else:
        spr = SPRITES["card_back"]
    blit_sprite(buf, spr, cx, cy, scale_x=sx, scale_y=scale, angle=tilt)


# ---------------------------------------------------------------------------
# ARTICULATED HERO CHARACTER 1: THE STARLIGHT MAGICIAN (星光魔术师)
# ---------------------------------------------------------------------------
def draw_magician(
    buf, cx, cy, t, beat_pulse=0.0, scale=1.0, facing=1,
    pose="dance", expr="auto", glow=True, tint_mix=0.0, tint_col=(255, 240, 200)
):
    """
    Draw the articulated silver-haired Starlight Magician with:
    - Physically billowing silver pixel hair ribbons (behind body)
    - Checkered crimson-ivory circus dress & layered golden-trimmed cape
    - Expressive animated arms holding the glowing star-wand/baton
    - Beat-synced bounce, lively legs/boots, and auto-blinking/winking eyes!
    poses: 'dance', 'fly', 'cast', 'surf', 'serene', 'bow', 'run'
    """
    s = float(scale)
    f = 1 if facing >= 0 else -1
    # Lively musical bounce
    if pose == "serene":
        bob = math.sin(t * 2.2) * 2.5 * s
    elif pose == "fly":
        bob = math.sin(t * 5.0) * 4.0 * s
    elif pose == "bow":
        bob = 3.0 * s
    else:
        bob = -abs(math.sin(t * 7.1)) * (3.5 + beat_pulse * 2.8) * s

    x = cx
    y = cy + bob

    # Subtle glowing star aura behind character
    if glow:
        draw_dither_glow(buf, x, y - 4 * s, 26 * s + beat_pulse * 6 * s, 255, 76, 132, 0.28)

    # 1. LONG BILLOWING SILVER HAIR TAILS + CRIMSON CHECKERED RIBBONS (Back layer)
    n_pts = 9
    for side in (-1, 1):
        xs = np.zeros(n_pts, dtype=np.float32)
        ys = np.zeros(n_pts, dtype=np.float32)
        ws = np.zeros(n_pts, dtype=np.float32)
        wind = -f * (16.0 if pose in ("fly", "surf", "run") else 7.5)
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            wave = math.sin(t * (6.5 if pose != "serene" else 2.2) - i * 0.72 + side * 1.1)
            xs[i] = x + side * (7.0 + u * 18.0) * s + wind * u * s + wave * 4.5 * u * s
            ys[i] = y - 12.0 * s + u * (24.0 if pose != "fly" else 12.0) * s + math.cos(t * 5.0 - i * 0.6) * 2.5 * u * s
            ws[i] = max(1.0, (3.2 - u * 2.1) * s)
        # Silver-white hair locks with lavender shadow
        draw_ribbon_trail(buf, xs, ys, ws, 248, 244, 255, 198, 184, 224, checkered=True)

    # Flowing checkered crimson-gold waist ribbons
    for side in (-1, 1):
        xs = np.zeros(n_pts, dtype=np.float32)
        ys = np.zeros(n_pts, dtype=np.float32)
        ws = np.zeros(n_pts, dtype=np.float32)
        wind = -f * (22.0 if pose in ("fly", "surf", "run") else 10.0)
        for i in range(n_pts):
            u = i / float(n_pts - 1)
            wave = math.sin(t * 8.0 - i * 0.8 + side * 2.2)
            xs[i] = x + side * (5.0 + u * 14.0) * s + wind * u * s + wave * 5.0 * u * s
            ys[i] = y + 4.0 * s + u * 20.0 * s + math.sin(t * 4.5 - i * 0.5) * 3.0 * u * s
            ws[i] = max(1.0, (2.6 - u * 1.4) * s)
        draw_ribbon_trail(buf, xs, ys, ws, 228, 34, 68, 255, 224, 130, checkered=True)

    # 2. ANIMATED LEGS & CRIMSON-GOLD BOOTS
    hip_y = y + 10.0 * s
    if pose == "run":
        l_ang = math.sin(t * 14.0) * 0.75
        r_ang = -l_ang
    elif pose == "fly":
        l_ang = -0.35 * f + math.sin(t * 5.0) * 0.12
        r_ang = -0.55 * f + math.cos(t * 5.0) * 0.12
    elif pose == "dance":
        l_ang = math.sin(t * 7.1) * 0.42
        r_ang = -math.sin(t * 7.1) * 0.35
    elif pose == "surf":
        l_ang = -0.35
        r_ang = 0.35
    else:
        l_ang = -0.10
        r_ang = 0.10

    for leg_idx, ang in enumerate((l_ang, r_ang)):
        hx = x + (-3.0 if leg_idx == 0 else 3.0) * s
        fx = hx + math.sin(ang) * 11.0 * s
        fy = hip_y + math.cos(ang) * 11.0 * s
        # Outline + white stocking + crimson boot tip
        draw_line(buf, hx, hip_y, fx, fy, 24, 10, 38, max(2, int(4.2 * s)))
        draw_line(buf, hx, hip_y, (hx + fx) * 0.5, (hip_y + fy) * 0.5, 250, 244, 248, max(1, int(2.4 * s)))
        draw_line(buf, (hx + fx) * 0.5, (hip_y + fy) * 0.5, fx, fy, 212, 28, 62, max(2, int(2.8 * s)))
        draw_circle(buf, fx + f * 1.2 * s, fy, max(1.5, 2.2 * s), 255, 210, 100, True, 24, 10, 38)

    # 3. CHECKERED CRIMSON-IVORY LAYERED DRESS & BODICE
    # Skirt flare (layered ruffled triangle + checkered pixel hem!)
    sk_top_y = y + 1.0 * s
    sk_bot_y = y + 13.5 * s
    sk_w = (12.0 + beat_pulse * 1.8) * s
    # Dark outline skirt
    draw_filled_tri(buf, x, sk_top_y - 2 * s, x - sk_w - 1.5 * s, sk_bot_y + 1 * s,
                    x + sk_w + 1.5 * s, sk_bot_y + 1 * s, 24, 10, 38)
    # Main crimson skirt
    draw_filled_tri(buf, x, sk_top_y, x - sk_w, sk_bot_y, x + sk_w, sk_bot_y, 216, 30, 64)
    # White center apron / bodice highlight
    draw_filled_tri(buf, x, sk_top_y + 1 * s, x - sk_w * 0.45, sk_bot_y,
                    x + sk_w * 0.45, sk_bot_y, 252, 246, 244)
    # Gold & crimson hem diamonds along skirt bottom
    for k in range(-3, 4):
        dx = x + k * (sk_w * 0.28)
        col = (255, 212, 102) if (k & 1) == 0 else (146, 18, 48)
        draw_diamond(buf, dx, sk_bot_y - 1.5 * s, max(1.5, 2.2 * s), max(1.5, 2.2 * s), col[0], col[1], col[2])

    # Bodice torso + crimson bow
    draw_rect(buf, x - 4.5 * s, y - 5.0 * s, x + 4.5 * s, y + 3.0 * s, 24, 10, 38)
    draw_rect(buf, x - 3.5 * s, y - 4.0 * s, x + 3.5 * s, y + 2.0 * s, 252, 246, 246)
    draw_diamond(buf, x, y - 2.0 * s, max(1.5, 2.5 * s), max(1.5, 2.5 * s), 228, 34, 68)
    draw_diamond(buf, x, y + 1.5 * s, max(1.2, 2.0 * s), max(1.2, 2.0 * s), 255, 212, 98)

    # 4. ANIMATED ARMS & GLOWING STARLIGHT BATON (wand!)
    sh_y = y - 3.5 * s
    if pose == "cast":
        r_hand_x = x + f * (16.0 + math.sin(t * 10.0) * 3.0) * s
        r_hand_y = y - (14.0 + math.cos(t * 10.0) * 3.0) * s
        l_hand_x = x - f * 12.0 * s
        l_hand_y = y - 1.0 * s
    elif pose == "fly":
        r_hand_x = x + f * 15.0 * s
        r_hand_y = y - 13.0 * s + math.sin(t * 6.0) * 2.5 * s
        l_hand_x = x - f * 13.0 * s
        l_hand_y = y - 5.0 * s
    elif pose == "serene":
        r_hand_x = x + f * 7.0 * s
        r_hand_y = y - 1.0 * s
        l_hand_x = x - f * 7.0 * s
        l_hand_y = y - 1.0 * s
    elif pose == "bow":
        r_hand_x = x + f * 13.0 * s
        r_hand_y = y + 3.0 * s
        l_hand_x = x - f * 11.0 * s
        l_hand_y = y + 1.0 * s
    else:  # dance / surf / run
        r_hand_x = x + f * (13.5 + math.cos(t * 7.1) * 3.5) * s
        r_hand_y = y - (10.5 + math.sin(t * 7.1) * 5.0) * s
        l_hand_x = x - f * (12.0 + math.sin(t * 7.1) * 2.5) * s
        l_hand_y = y - (2.0 + math.cos(t * 7.1) * 3.5) * s

    # Left arm (red sleeve + white cuff)
    draw_line(buf, x - f * 3.5 * s, sh_y, l_hand_x, l_hand_y, 24, 10, 38, max(2, int(3.8 * s)))
    draw_line(buf, x - f * 3.5 * s, sh_y, l_hand_x, l_hand_y, 226, 36, 70, max(1, int(2.0 * s)))
    draw_circle(buf, l_hand_x, l_hand_y, max(1.2, 1.8 * s), 255, 226, 210)

    # Right arm + Striped Elation Star-Baton!
    draw_line(buf, x + f * 3.5 * s, sh_y, r_hand_x, r_hand_y, 24, 10, 38, max(2, int(3.8 * s)))
    draw_line(buf, x + f * 3.5 * s, sh_y, r_hand_x, r_hand_y, 226, 36, 70, max(1, int(2.0 * s)))
    draw_circle(buf, r_hand_x, r_hand_y, max(1.2, 1.8 * s), 255, 226, 210)

    if pose != "serene":
        # Baton rod extending outward from right hand
        ang_b = math.atan2(r_hand_y - sh_y, r_hand_x - x) - f * 0.25
        tip_x = r_hand_x + math.cos(ang_b) * 16.0 * s
        tip_y = r_hand_y + math.sin(ang_b) * 16.0 * s
        draw_line(buf, r_hand_x, r_hand_y, tip_x, tip_y, 24, 10, 38, max(2, int(3.0 * s)))
        draw_line(buf, r_hand_x, r_hand_y, tip_x, tip_y, 255, 248, 244, max(1, int(1.4 * s)))
        # Glowing diamond star head on baton tip!
        draw_dither_glow(buf, tip_x, tip_y, (10.0 + beat_pulse * 6.0) * s, 255, 220, 110, 0.72)
        draw_star4(buf, tip_x, tip_y, int((4.0 + beat_pulse * 2.5) * s), 255, 244, 150)
        draw_diamond(buf, tip_x, tip_y, max(1.5, 2.5 * s), max(1.5, 2.5 * s), 255, 58, 106)

    # 5. EXPRESSIVE HAND-CRAFTED PIXEL HEAD (on top!)
    if expr == "auto":
        cyc = int(t * 1.4) % 9
        if pose == "serene":
            e_key = "magician_serene"
        elif cyc == 7:
            e_key = "magician_wink"
        elif cyc in (2, 5) and beat_pulse > 0.45:
            e_key = "magician_sing"
        else:
            e_key = "magician_smile"
    else:
        e_key = f"magician_{expr}"

    head_tilt = math.sin(t * 3.6) * 0.08 if pose != "bow" else f * 0.22
    blit_sprite(
        buf, SPRITES[e_key], x, y - 13.5 * s,
        scale_x=s, scale_y=s, flip_x=(f < 0), angle=head_tilt,
        tint_r=tint_col[0], tint_g=tint_col[1], tint_b=tint_col[2], tint_mix=tint_mix
    )

    # Return baton tip position so scenes can emit sparkles right from her wand!
    if pose != "serene":
        return float(tip_x), float(tip_y)
    return float(x), float(y - 2.0 * s)


# ---------------------------------------------------------------------------
# ARTICULATED HERO CHARACTER 2: THE CLOCKWORK MARIONETTE (发条像素木偶)
# ---------------------------------------------------------------------------
def draw_marionette(
    buf, cx, cy, t, beat_pulse=0.0, scale=1.0, awake=0.0, strings_alpha=1.0, facing=-1
):
    """
    Draw the Clockwork Marionette co-star!
    - awake = 0.0: Monochrome jointed wooden/silver puppet suspended by glowing strings
    - awake = 1.0: Liberated neon Star-Dancer with severed flying sparks & glowing cyan/gold heart!
    """
    s = float(scale)
    f = 1 if facing >= 0 else -1
    sway = math.sin(t * (2.6 if awake < 0.5 else 6.8)) * (4.0 if awake < 0.5 else 2.5) * s
    bob = (math.sin(t * 3.0) * 2.5 if awake < 0.5 else -abs(math.sin(t * 7.1 + 0.5)) * (4.2 + beat_pulse * 2.5)) * s
    x = cx + sway
    y = cy + bob

    # Color interpolation between monochrome puppet & awakened cyan-gold starlight dancer
    a = max(0.0, min(1.0, float(awake)))
    body_r = int(116 * (1 - a) + 56 * a)
    body_g = int(112 * (1 - a) + 224 * a)
    body_b = int(138 * (1 - a) + 255 * a)
    acc_r = int(172 * (1 - a) + 255 * a)
    acc_g = int(166 * (1 - a) + 216 * a)
    acc_b = int(192 * (1 - a) + 96 * a)

    if a > 0.2:
        draw_dither_glow(buf, x, y - 3 * s, (22.0 + beat_pulse * 8.0) * s * a, 62, 234, 255, 0.34 * a)

    # Limb positions
    if a < 0.5:
        # Limp dangling puppet pose
        lhx = x - 11.0 * s + math.sin(t * 2.8) * 2.5 * s
        lhy = y + 3.0 * s + math.cos(t * 2.8) * 2.0 * s
        rhx = x + 11.0 * s + math.cos(t * 2.6) * 2.5 * s
        rhy = y + 2.0 * s + math.sin(t * 2.6) * 2.0 * s
        lfx = x - 4.0 * s + math.sin(t * 2.5) * 3.0 * s
        lfy = y + 21.0 * s
        rfx = x + 4.0 * s + math.cos(t * 2.5) * 3.0 * s
        rfy = y + 21.0 * s
    else:
        # Joyful liberated dancing pose!
        lhx = x - 13.0 * s + math.cos(t * 7.1) * 3.5 * s
        lhy = y - 9.0 * s + math.sin(t * 7.1) * 4.5 * s
        rhx = x + 13.0 * s - math.sin(t * 7.1) * 3.5 * s
        rhy = y - 10.0 * s + math.cos(t * 7.1) * 4.5 * s
        lfx = x - 5.5 * s + math.sin(t * 7.1) * 4.5 * s
        lfy = y + 19.5 * s - abs(math.cos(t * 7.1)) * 3.5 * s
        rfx = x + 5.5 * s - math.sin(t * 7.1) * 4.5 * s
        rfy = y + 19.5 * s - abs(math.sin(t * 7.1)) * 3.5 * s

    # Puppet strings & wooden control cross above (fades / snaps when awake!)
    if strings_alpha > 0.05 and a < 0.92:
        bar_y = y - 40.0 * s
        sr = int(190 * (1 - a) + 255 * a)
        sg = int(186 * (1 - a) + 220 * a)
        sb = int(218 * (1 - a) + 120 * a)
        # Control cross bar
        draw_line(buf, x - 14 * s, bar_y, x + 14 * s, bar_y, 24, 10, 38, 3)
        draw_line(buf, x - 14 * s, bar_y, x + 14 * s, bar_y, 168, 122, 92, 1)
        # Taut pixel strings to head & hands
        draw_line(buf, x, bar_y, x, y - 16 * s, sr, sg, sb, 1)
        draw_line(buf, x - 12 * s, bar_y, lhx, lhy, sr, sg, sb, 1)
        draw_line(buf, x + 12 * s, bar_y, rhx, rhy, sr, sg, sb, 1)

    # Flowing neon star-cape ribbons once awakened!
    if a > 0.35:
        n_pts = 8
        for side in (-1, 1):
            xs = np.zeros(n_pts, dtype=np.float32)
            ys = np.zeros(n_pts, dtype=np.float32)
            ws = np.zeros(n_pts, dtype=np.float32)
            for i in range(n_pts):
                u = i / float(n_pts - 1)
                xs[i] = x + side * (5.0 + u * 18.0) * s + math.sin(t * 7.5 - i * 0.7 + side) * 4.5 * u * s
                ys[i] = y + 1.0 * s + u * 18.0 * s
                ws[i] = max(1.0, (2.4 - u * 1.4) * s)
            draw_ribbon_trail(buf, xs, ys, ws, 62, 234, 255, 255, 212, 102, checkered=True)

    # Jointed pixel limbs (ball-joints!)
    draw_line(buf, x - 3 * s, y + 9 * s, lfx, lfy, 24, 10, 38, max(2, int(3.5 * s)))
    draw_line(buf, x - 3 * s, y + 9 * s, lfx, lfy, body_r, body_g, body_b, max(1, int(1.8 * s)))
    draw_line(buf, x + 3 * s, y + 9 * s, rfx, rfy, 24, 10, 38, max(2, int(3.5 * s)))
    draw_line(buf, x + 3 * s, y + 9 * s, rfx, rfy, body_r, body_g, body_b, max(1, int(1.8 * s)))

    draw_line(buf, x - 4 * s, y - 3 * s, lhx, lhy, 24, 10, 38, max(2, int(3.4 * s)))
    draw_line(buf, x - 4 * s, y - 3 * s, lhx, lhy, body_r, body_g, body_b, max(1, int(1.7 * s)))
    draw_line(buf, x + 4 * s, y - 3 * s, rhx, rhy, 24, 10, 38, max(2, int(3.4 * s)))
    draw_line(buf, x + 4 * s, y - 3 * s, rhx, rhy, body_r, body_g, body_b, max(1, int(1.7 * s)))

    # Glowing ball joints at wrists/ankles
    for jx, jy in ((lhx, lhy), (rhx, rhy), (lfx, lfy), (rfx, rfy)):
        draw_circle(buf, jx, jy, max(1.4, 2.0 * s), acc_r, acc_g, acc_b, True, 24, 10, 38)

    # Jester tunic & ruffled diamond collar
    draw_filled_tri(buf, x, y - 4 * s, x - 9 * s, y + 11 * s, x + 9 * s, y + 11 * s, 24, 10, 38)
    draw_filled_tri(buf, x, y - 2.5 * s, x - 7.5 * s, y + 10 * s, x + 7.5 * s, y + 10 * s, body_r, body_g, body_b)
    # Jester collar points
    for k in (-2, -1, 0, 1, 2):
        draw_diamond(buf, x + k * 3.0 * s, y - 4.0 * s, max(1.3, 2.0 * s), max(1.5, 2.4 * s),
                     acc_r, acc_g, acc_b, 24, 10, 38)
    # Glowing Star Heart on chest!
    if a > 0.15:
        draw_star4(buf, x, y + 2.5 * s, int((3.0 + beat_pulse * 2.0) * s), 255, 246, 160)
    else:
        draw_diamond(buf, x, y + 2.5 * s, max(1.2, 2.0 * s), max(1.2, 2.0 * s), 255, 212, 108)

    # Head sprite (switches to awakened glowing star-head at a >= 0.5)
    head_spr = SPRITES["puppet_awake"] if a >= 0.5 else SPRITES["puppet_mono"]
    head_ang = math.sin(t * 2.6) * (0.18 if a < 0.5 else 0.08)
    blit_sprite(buf, head_spr, x, y - 12.0 * s, scale_x=s, scale_y=s, flip_x=(f < 0), angle=head_ang)

    return float(lhx), float(lhy), float(rhx), float(rhy)
