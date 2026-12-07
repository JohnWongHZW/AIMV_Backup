"""34-Shot HSR 3.4 Pixel-Digital Storyboard for 《耀斑》(Flares of the Blazing Sun).
Integrates canonical Amphoreus / Phainon (Khaslana) lore & easter eggs across every 3-6 second beat:
- Scepter δ-me13, NEIKOS496, PhiLia093, 33,550,336 (5th Perfect Number binary!)
- Aedes Elysiae burning wheat fields & Cyrene pink-gold memory petals
- Okhema & Titan Kephale holding the Dawn Device
- Aglaea Golden Threads, Mydei Lion Crest, Castorice Violet Butterflies, Tribbie Century Gate, Anaxa Astrolabe
- Flame Reaver (盗火行者) Mirror Duel & Cracked Lunar Mask Identity Reveal!
- Icarus Rising + Physically Inverted Gravity ("fallin' higher")
- Lord Ravager Zephyro Monochrome White-Hole/Black-Void Storm Duel & Mountain of Swords (万剑冢)
- Galactic Icarus Solar-Meteor Charge across Deep-Space Spiral Galaxies
- Nanook, Aeon of Destruction + Diagonal Cheek Slash + Single Drop of Golden Aeon Blood!
- Aedes Elysiae Golden Wheat Dawn + Astral Express (星穹列车) + Deliverer Transfer to Trailblazer!
"""
import math
import numpy as np

from pixel_primitives import (
    PW, PH, PAL, new_canvas, px_poly, px_line, px_circle, px_rect,
    px_dither_poly, alpha_blit, add_blit, px_glow_dot, px_star_flare
)
from pixel_hero import (
    draw_dawnmaker, draw_slash_arc, draw_phainon_full,
    draw_phainon_portrait, draw_eye_cutin, draw_reaching_hand
)
from pixel_world import (
    draw_marble_column, draw_aqueduct_parallax, draw_falling_heavens,
    draw_broken_face_statue, draw_shadow_beast, draw_skeleton_knight,
    draw_death_parade, draw_coreflames_3d, draw_cosmic_chains,
    draw_glass_shards, draw_divine_eye, draw_outro_hilltop, draw_sagging_chain,
    draw_embers, draw_speed_lines, draw_shockwave_ring, draw_digital_rain_columns
)
from lore_scenes import (
    LORE_PAL, draw_aedes_elysiae_wheat, draw_okhema_kephale,
    draw_flame_reaver, draw_mask_shatter_reveal,
    draw_aglaea_threads, draw_mydei_lion_crest, draw_castorice_butterflies,
    draw_tribbie_gate, draw_anaxa_astrolabe, draw_cyrene_memory_shard,
    draw_zephyro, draw_zephyro_void_slashes, draw_mountain_of_swords,
    draw_galactic_icarus_meteor, draw_nanook_bust, draw_nanook_cheek_blood_closeup,
    draw_astral_express
)
from lyrics_data import FALL_HIT_TIMES


def _clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else float(x))


def _smoothstep(a, b, x):
    u = _clamp01((x - a) / max(1e-6, b - a))
    return u * u * (3.0 - 2.0 * u)


def _pulse_after(t, t_event, dur=0.45):
    if t < t_event or t > t_event + dur:
        return 0.0
    return math.exp(-(t - t_event) / (dur * 0.35))


def compose_frame(frame_idx: int, feats: dict):
    """Build complete scene descriptor & 480x270 sprite layer for one 24fps frame."""
    t = float(feats["times"][frame_idx])
    dur = float(feats["duration"])
    energy = float(feats["rms_smooth"][frame_idx])
    kick = float(feats["kick"][frame_idx])
    snare = float(feats["snare"][frame_idx])

    canvas = new_canvas(PW, PH)

    cfg = {
        "mode": 0,
        "p1": 0.0,
        "p2": 0.0,
        "p3": 0.0,
        "cam": (0.0, 0.0),
        "glitch": 0.0,
        "impact_frame": 0.0,
        "flash": 0.0,
        "shake": (0.0, 0.0),
        "zoom": 1.0,
        "chroma": 0.14,
        "bloom_amt": 0.42,
        "crt_amt": 0.78,
        "fade": 1.0,
        "invert_y": 0.0,
        "act_name": "SCEPTER δ-me13",
        "hud_alpha": 0.85,
        "cycle_text": "AMP // CYC #33,550,336",
        "accent": (255, 204, 52),
        "lore_tag": "",
    }

    def add_shake(strength):
        if strength <= 0.001:
            return
        sx = math.sin(frame_idx * 19.7 + 1.3) * strength / PW
        sy = math.cos(frame_idx * 23.1 + 2.7) * strength / PH
        cfg["shake"] = (cfg["shake"][0] + sx, cfg["shake"][1] + sy)

    # =======================================================================
    # S01 (0.00s - 4.35s): SCEPTER δ-me13 BOOT & PERFECT NUMBER 33,550,336
    # =======================================================================
    if t < 4.35:
        u = _clamp01(t / 4.35)
        cfg["mode"] = 0
        cfg["p1"] = u * 0.75
        cfg["p2"] = max(_pulse_after(t, 1.5, 0.45), _pulse_after(t, 3.0, 0.45), _pulse_after(t, 4.0, 0.4))
        cfg["act_name"] = "PROLOGUE // SCEPTER δ-me13"
        cfg["cycle_text"] = "AMP // CYC #33,550,335" if t < 1.8 else "AMP // CYC #33,550,336"
        cfg["accent"] = (112, 226, 255) if t < 2.8 else (255, 204, 52)
        cfg["hud_alpha"] = _smoothstep(0.2, 1.2, t) * 0.85
        cfg["fade"] = _smoothstep(0.0, 0.65, t)
        cfg["crt_amt"] = 1.0

        draw_digital_rain_columns(canvas, t, count=22, color=PAL["cyan_mid"] if t < 2.8 else PAL["gold_mid"], intensity=0.52)
        r_core = 3.0 + u * 6.0 + cfg["p2"] * 7.0
        px_glow_dot(canvas, 240, 130, r_core, r_core * 3.6, PAL["white_hot"], PAL["gold_hi"] if t > 2.4 else PAL["cyan_hi"])
        px_star_flare(canvas, 240, 130, 14 + u * 36 + cfg["p2"] * 30, 14 + u * 22, PAL["gold_mid"], PAL["white_hot"])

    # =======================================================================
    # S02 (4.35s - 7.85s): AEDES ELYSIAE WHEAT MEMORY -> BLACK TIDE BURN!
    # =======================================================================
    elif t < 7.85:
        burn = _smoothstep(4.9, 7.6, t)
        cfg["mode"] = 9  # Aedes Elysiae Golden Sky -> Black Tide Burn!
        cfg["p1"] = burn
        cfg["act_name"] = "MEM // AEDES ELYSIAE"
        cfg["lore_tag"] = "LOC // AEDES ELYSIAE [哀丽秘榭] · PhiLia093"
        cfg["accent"] = (255, 206, 232) if burn < 0.45 else (255, 92, 62)

        draw_aedes_elysiae_wheat(canvas, t, burn=burn, show_windmill=True, show_petals=True, y_base=186)
        # Distant small silhouette of young Phainon looking back at the burning village!
        draw_phainon_full(canvas, 132, 204, scale=0.88, pose="stand_back", t=t, flip=1.0,
                          sword_fire=burn * 0.4, wind=1.0 + burn * 2.0)
        if burn > 0.3:
            draw_embers(canvas, t, count=int(130 * burn), speed_x=-70.0, speed_y=-42.0, palette="solar", intensity=burn)
        if t > 6.95:
            g = (t - 6.95) / 0.90
            cfg["glitch"] = g * 0.95
            cfg["chroma"] = 0.25 + g * 1.5
            cfg["zoom"] = 1.0 + g * 0.14
            add_shake(g * 6.0)

    # =======================================================================
    # S03 (7.85s - 12.65s): OKHEMA WIDE SHOT & TITAN KEPHALE + TITLE《耀斑》
    # =======================================================================
    elif t < 12.65:
        u = _clamp01((t - 7.85) / 4.8)
        cfg["mode"] = 1
        cfg["p1"] = 0.72
        cfg["cam"] = (0.0, -0.25 + u * 0.25)
        cfg["act_name"] = "ACT 01 // OKHEMA DAWN"
        cfg["lore_tag"] = "LOC // OKHEMA · TITAN KEPHALE [黎明机器]"
        cfg["flash"] = _pulse_after(t, 7.85, 0.50) * 0.92
        cfg["chroma"] = 0.20 + kick * 0.4 + _pulse_after(t, 7.85, 0.5) * 1.2
        cfg["zoom"] = 1.0 + u * 0.08 + kick * 0.025
        add_shake(kick * 2.5 + _pulse_after(t, 7.85, 0.4) * 6.5)

        draw_okhema_kephale(canvas, t, crack=u)
        draw_embers(canvas, t, count=145, speed_x=-26.0, speed_y=-50.0, palette="solar", intensity=0.95)
        draw_shockwave_ring(canvas, 240, 80, t - 7.85, max_r=260.0)

    # =======================================================================
    # S04 (12.65s - 14.614s): DRUM PAUSE — WIDESCREEN EYE IGNITION CUT-IN!
    # =======================================================================
    elif t < 14.614:
        ig = _smoothstep(12.85, 14.2, t)
        cfg["mode"] = 1
        cfg["p1"] = 0.95
        cfg["act_name"] = "ACT 01 // AWAKENING"
        cfg["lore_tag"] = "SIGNAL // NEIKOS496 AWAKENED"
        cfg["chroma"] = 0.35 + ig * 0.65
        cfg["glitch"] = 0.48 if t > 14.32 else 0.0
        # Flanking columns + kneeling chained hero behind the dramatic eye cut-in!
        draw_marble_column(canvas, 46, 258, width=28, height=220, broken=False, rim_side=1)
        draw_marble_column(canvas, 434, 258, width=28, height=220, broken=False, rim_side=-1)
        draw_sagging_chain(canvas, (52, 168), (236, 208), sag=14.0, links=16, col=PAL["ash_light"])
        draw_sagging_chain(canvas, (428, 174), (244, 208), sag=14.0, links=16, col=PAL["ash_light"])
        draw_phainon_full(canvas, 240, 234, scale=1.42, pose="kneel_chains", t=t, flip=1.0, sword_fire=0.5 + ig * 0.5, eye_glow=ig)
        draw_eye_cutin(canvas, cy=135, strip_h=84, t=t, ignition=ig, tilt=8.0)

    # =======================================================================
    # S05 (14.614s - 17.95s): BREAKING SHACKLES IN SCEPTER MONOLITH HALL
    # =======================================================================
    elif t < 17.950:
        bp = _clamp01((t - 15.0) / 1.4)
        cfg["mode"] = 10  # Scepter Black-Gold Neuron Core!
        cfg["act_name"] = "ACT 02 // SHACKLE BREACH"
        cfg["lore_tag"] = "EVENT // BREAKING ETERNAL RECURRENCE"
        cfg["flash"] = _pulse_after(t, 15.05, 0.35) * 0.72
        cfg["chroma"] = 0.22 + kick * 0.4
        cfg["zoom"] = 1.0 + kick * 0.03
        add_shake(kick * 3.0 + _pulse_after(t, 15.05, 0.4) * 7.0)

        px_rect(canvas, 0, 224, PW, PH, PAL["void"])
        px_line(canvas, (0, 224), (PW, 224), PAL["gold_hi"], 2)
        draw_phainon_full(canvas, 210, 224, scale=1.55, pose="slash" if bp > 0.06 else "kneel_chains",
                          t=t, flip=1.0, sword_fire=1.0, slash_phase=bp, wind=2.0)
        draw_cosmic_chains(canvas, t, break_progress=bp, num_chains=2)
        if 0.08 < bp < 0.55:
            draw_slash_arc(canvas, 230, 174, 96, -1.7, 1.1, thickness=20.0)
        draw_shockwave_ring(canvas, 225, 175, t - 15.05, max_r=225.0)
        draw_embers(canvas, t, count=145, speed_x=-75.0, speed_y=-42.0, palette="solar", intensity=1.0)

    # =======================================================================
    # S06 (17.95s - 21.095s): SIDE-SCROLLING CHARGE & AGLAEA'S GOLDEN THREADS!
    # =======================================================================
    elif t < 21.095:
        u = _clamp01((t - 17.950) / 3.145)
        cfg["mode"] = 1
        cfg["p1"] = 0.65
        cfg["act_name"] = "ACT 02 // GOLDEN THREADS"
        cfg["lore_tag"] = "HEIR // AGLAEA [阿格莱雅 · 黄金织线]"
        cfg["chroma"] = 0.18 + kick * 0.35
        cfg["zoom"] = 1.0 + kick * 0.025
        add_shake(kick * 2.4)

        scroll_x = (t - 17.950) * 175.0
        draw_aqueduct_parallax(canvas, scroll_x, y_ground=220, t=t, fire_glow=0.9, theme="solar")
        draw_aglaea_threads(canvas, t, snap_prog=u * 1.15)
        px = 130 + u * 85.0
        draw_phainon_full(canvas, px, 220, scale=1.45, pose="run", t=t, flip=1.0, sword_fire=1.05, wind=2.6)
        if snare > 0.55:
            draw_speed_lines(canvas, px + 35, 170, t, count=26, color=PAL["gold_hi"], intensity=snare)
        draw_embers(canvas, t, count=160, speed_x=-115.0, speed_y=-25.0, palette="solar", intensity=1.0)

    # =======================================================================
    # S07 (21.095s - 25.30s): "BURNING IT ALL, HEAVENS LET THEM FALL!"
    # =======================================================================
    elif t < 25.30:
        fp = _clamp01((t - 21.15) / 4.0)
        cfg["mode"] = 1
        cfg["p1"] = 0.45
        cfg["cam"] = (0.0, -0.35)
        cfg["act_name"] = "ACT 02 // FALLING HEAVENS"
        cfg["lore_tag"] = "EVENT // BURN THE FALSE PARADISE"
        cfg["chroma"] = 0.22 + kick * 0.4
        add_shake(kick * 3.0)

        draw_falling_heavens(canvas, t, fall_progress=fp)
        draw_aqueduct_parallax(canvas, (t - 21.1) * 90.0, y_ground=234, t=t, fire_glow=1.0, theme="solar")
        sp = ((t - 21.1) * 0.85) % 1.0
        draw_phainon_full(canvas, 114, 234, scale=1.55, pose="slash", t=t, flip=1.0,
                          flame_wings=1, wing_spread=0.7, sword_fire=1.15, slash_phase=sp, wind=2.5)
        if 0.22 < sp < 0.65:
            draw_slash_arc(canvas, 145, 180, 96, -1.9, 0.9, thickness=20.0)
        draw_embers(canvas, t, count=195, speed_x=-65.0, speed_y=90.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S08 (25.30s - 27.654s): "~ HAHA" — 3-BEAT MANIACAL GLITCH STROBE MONTAGE!
    # =======================================================================
    elif t < 27.654:
        sub_cut = int((t - 25.30) / 0.78) % 3
        cfg["act_name"] = "ACT 02 // CORRUPTION STROBE"
        cfg["glitch"] = 0.55 + 0.35 * abs(math.sin(t * 28.0))
        cfg["chroma"] = 0.75 + snare * 0.6
        add_shake(5.0)
        if sub_cut == 0:
            cfg["mode"] = 9
            cfg["p1"] = 0.92
            cfg["lore_tag"] = "MEM_ERR // AEDES ELYSIAE BURNING"
            draw_aedes_elysiae_wheat(canvas, t, burn=0.95, show_windmill=True, show_petals=True)
        elif sub_cut == 1:
            cfg["mode"] = 2
            cfg["lore_tag"] = "WARN // SHADOW SIGNATURE DETECTED"
            draw_mask_shatter_reveal(canvas, 240, 136, scale=1.15, t=t, crack_prog=0.06)
        else:
            cfg["mode"] = 1
            cfg["p1"] = 0.9
            cfg["lore_tag"] = "ERR // CYCLE 33,550,336 LOOPING"
            draw_okhema_kephale(canvas, t, crack=1.0)

    # =======================================================================
    # S09 (27.654s - 30.989s): BITTER ASHES & CRUMBLING BROKEN FACES
    # =======================================================================
    elif t < 30.989:
        crack = _smoothstep(27.7, 30.9, t)
        cfg["mode"] = 2
        cfg["act_name"] = "ACT 03 // BITTER ASHES"
        cfg["accent"] = (255, 76, 118)
        cfg["lore_tag"] = "EVENT // CRUMBLING TITAN IDOLS"
        cfg["chroma"] = 0.24 + snare * 0.45
        cfg["glitch"] = 0.16 + snare * 0.35
        add_shake(kick * 2.8)

        draw_aqueduct_parallax(canvas, (t - 27.65) * 110.0, y_ground=224, t=t, fire_glow=0.6, theme="corrupt")
        draw_broken_face_statue(canvas, 336, 118, scale=1.42, crack_amt=0.25 + crack * 0.75, t=t)
        draw_broken_face_statue(canvas, 118, 132, scale=0.92, crack_amt=0.45 + crack * 0.55, t=t + 1.1)
        draw_phainon_full(canvas, 170, 224, scale=1.42, pose="run", t=t, flip=1.0, sword_fire=0.95, wind=2.2)
        draw_embers(canvas, t, count=140, speed_x=-90.0, speed_y=-24.0, palette="corrupt", intensity=0.95)

    # =======================================================================
    # S10 (30.989s - 34.142s): PHAINON VS FLAME REAVER (盗火行者) MIRROR DUEL!
    # =======================================================================
    elif t < 34.142:
        cyc = (t - 30.989) * 1.25
        sp = cyc % 1.0
        cfg["mode"] = 2
        cfg["act_name"] = "ACT 03 // FLAME REAVER DUEL"
        cfg["accent"] = (255, 76, 118)
        cfg["lore_tag"] = "BOSS // FLAME REAVER [盗火行者 · 黑厄]"
        cfg["chroma"] = 0.28 + snare * 0.55
        cfg["zoom"] = 1.02 + kick * 0.035
        add_shake(kick * 3.5 + (5.5 if 0.35 < sp < 0.48 else 0.0))

        px_rect(canvas, 0, 222, PW, PH, PAL["void"])
        px_line(canvas, (0, 222), (PW, 222), PAL["crimson"], 2)
        # Dramatic symmetrical mirror clash: Phainon (Left, Gold) vs Flame Reaver (Right, Black-White-Magenta)!
        clash_d = math.sin(sp * math.pi) * 28.0
        draw_phainon_full(canvas, 178 + clash_d, 222, scale=1.52, pose="slash", t=t, flip=1.0,
                          sword_fire=1.15, slash_phase=sp, wind=2.4)
        draw_flame_reaver(canvas, 302 - clash_d, 222, scale=1.54, t=t, flip=-1.0, slash_phase=sp)
        if 0.24 < sp < 0.60:
            draw_slash_arc(canvas, 240, 176, 78, -1.7, 1.0, thickness=18.0)
            px_star_flare(canvas, 240, 176, 54, 54, PAL["mag_hi"], PAL["white_hot"])
            if 0.34 < sp < 0.44:
                cfg["flash"] = 0.42
        draw_embers(canvas, t, count=165, speed_x=0.0, speed_y=-68.0, palette="corrupt", intensity=1.1)

    # =======================================================================
    # S11 (34.142s - 37.80s): "CRUSHING IT ALL, SHADOWS WATCH THEM CRAWL"
    # =======================================================================
    elif t < 37.80:
        u = _clamp01((t - 34.142) / 3.65)
        cfg["mode"] = 2
        cfg["act_name"] = "ACT 03 // SHADOWS CRAWL"
        cfg["accent"] = (255, 76, 118)
        cfg["chroma"] = 0.25 + kick * 0.45
        add_shake(kick * 3.5)

        monolith = [(120, 270), (150, 206), (330, 206), (360, 270)]
        px_poly(canvas, monolith, PAL["void"])
        px_line(canvas, (150, 206), (330, 206), PAL["gold_hi"], 2)
        draw_shadow_beast(canvas, 74, 252, scale=1.18, t=t, flip=1.0, lunge=-0.4)
        draw_shadow_beast(canvas, 406, 252, scale=1.18, t=t, flip=-1.0, lunge=-0.4)
        sp = ((t - 34.142) * 1.1) % 1.0
        draw_phainon_full(canvas, 240, 206, scale=1.66, pose="slash", t=t, flip=1.0,
                          flame_wings=2, wing_spread=0.85, sword_fire=1.2, slash_phase=sp, wind=2.4)
        if 0.25 < sp < 0.62:
            draw_slash_arc(canvas, 240, 165, 118, -2.2, 0.9, thickness=22.0)
        draw_shockwave_ring(canvas, 240, 175, (t - 34.142) % 1.2, max_r=225.0, color=PAL["gold_hi"])
        draw_embers(canvas, t, count=175, speed_x=0.0, speed_y=-80.0, palette="corrupt", intensity=1.1)

    # =======================================================================
    # S12 (37.80s - 40.606s): THE FLAME REAVER MASK SHATTER IDENTITY REVEAL!!
    # =======================================================================
    elif t < 40.606:
        crack_u = _smoothstep(38.1, 40.2, t)
        cfg["mode"] = 3
        cfg["p1"] = crack_u * 0.5
        cfg["act_name"] = "ACT 03 // IDENTITY REVEAL"
        cfg["lore_tag"] = "MATCH 100% // FLAME REAVER == KHASLANA"
        cfg["accent"] = (255, 204, 52)
        cfg["zoom"] = 1.0 + crack_u * 0.14
        cfg["chroma"] = 0.35 + crack_u * 0.75
        cfg["glitch"] = 0.55 if t > 39.7 else 0.12
        if 39.95 < t < 40.18:
            cfg["impact_frame"] = 1.0
            cfg["bloom_amt"] = 0.20
            cfg["chroma"] = 0.22
        add_shake(crack_u * 5.0)

        draw_mask_shatter_reveal(canvas, 240, 134, scale=1.26, t=t, crack_prog=crack_u)
        draw_speed_lines(canvas, 240, 130, t, count=30, color=PAL["gold_hi"], inner_r=95, intensity=crack_u)

    # =======================================================================
    # S13 (40.606s - 44.365s): "CREEPIN' UP MY BRAIN" — NEURAL SPLIT PORTRAIT
    # =======================================================================
    elif t < 44.365:
        u = _clamp01((t - 40.606) / 3.76)
        cfg["mode"] = 3
        cfg["p1"] = 0.1
        cfg["act_name"] = "ACT 04 // NEURAL CORRUPTION"
        cfg["lore_tag"] = "SIGNAL // NEIKOS496 MEMORY OVERLOAD"
        cfg["accent"] = (112, 226, 255)
        cfg["zoom"] = 1.0 + u * 0.08
        cfg["glitch"] = 0.14 if (int(t * 6) % 3 == 0) else 0.03

        draw_digital_rain_columns(canvas, t, count=28, color=PAL["cyan_mid"], intensity=0.72)
        draw_phainon_portrait(canvas, 240, 146, scale=1.18, t=t, rage=0.28 + u * 0.25,
                              digital_split=0.92, gold_veins=0.35 + u * 0.35, flame_rise=0.22)

    # =======================================================================
    # S14 (44.365s - 47.20s): "LEARNIN' FROM MY PAIN" — CHRYSOS HEIRS MEMORY FLASH!
    # =======================================================================
    elif t < 47.20:
        u = _clamp01((t - 44.365) / 2.835)
        cfg["mode"] = 3
        cfg["p1"] = 0.25 + u * 0.3
        cfg["act_name"] = "ACT 04 // CHRYSOS MEMORIES"
        cfg["lore_tag"] = "MEMORY // MYDEI · CASTORICE · TRIBBIE"
        cfg["accent"] = (255, 198, 72)
        cfg["zoom"] = 1.08 + u * 0.06

        # Ghostly Chrysos Heir symbols shimmering in background around Phainon's portrait!
        draw_mydei_lion_crest(canvas, 86, 118, scale=1.05, t=t, alpha=0.82)
        draw_tribbie_gate(canvas, 396, 118, scale=0.95, t=t, alpha=0.82)
        draw_castorice_butterflies(canvas, t, count=14, cx=240, cy=130, spread_x=210, spread_y=105)
        draw_phainon_portrait(canvas, 240, 146, scale=1.18, t=t, rage=0.55 + u * 0.35,
                              digital_split=0.55 * (1.0 - u), gold_veins=0.72 + u * 0.25, flame_rise=0.45 + u * 0.4)

    # =======================================================================
    # S15 (47.20s - 49.742s): COREFLAME SINGULARITY IMPLOSION (3-2-1 DETONATION!)
    # =======================================================================
    elif t < 49.742:
        impl = _clamp01((t - 47.20) / 2.542)
        cfg["mode"] = 3
        cfg["p1"] = 0.5 + impl * 0.5
        cfg["act_name"] = "ACT 04 // COREFLAME IGNITION"
        cfg["lore_tag"] = "COREFLAME // 12/12 CONVERGING"
        cfg["zoom"] = 1.14 + impl * 0.16
        cfg["chroma"] = 0.30 + impl * 1.2
        cfg["glitch"] = impl * 0.55
        add_shake(impl * 7.0)

        draw_phainon_portrait(canvas, 240, 146, scale=1.24 + impl * 0.12, t=t, rage=1.0,
                              digital_split=0.0, gold_veins=1.0, flame_rise=0.9 + impl * 0.6)
        # All 12 Coreflames spiraling rapidly INWARD into his chest!
        draw_coreflames_3d(canvas, 240, 195, rx=165 * (1.0 - impl * 0.88), ry=85 * (1.0 - impl * 0.88), t=t * 4.5, layer="both", scale=1.1)
        draw_speed_lines(canvas, 240, 195, t, count=46, color=PAL["gold_hot"], inner_r=max(14, 115 * (1.0 - impl)), intensity=impl)
        px_glow_dot(canvas, 240, 212, 8 + impl * 18, 30 + impl * 65, PAL["white_hot"], PAL["gold_hi"])
        if t > 49.45:
            cfg["flash"] = (t - 49.45) / 0.30

    # =======================================================================
    # S16 (49.742s - 53.263s): CHORUS 1A — BLAZING SUN ERUPTION OVER OKHEMA!
    # =======================================================================
    elif t < 53.263:
        u = _clamp01((t - 49.742) / 3.52)
        cfg["mode"] = 4
        cfg["p1"] = 0.25 + u * 0.25
        cfg["act_name"] = "ACT 05 // SOLAR FLARE"
        cfg["lore_tag"] = "STATE // BLAZING SUN ERUPTION"
        cfg["bloom_amt"] = 0.48
        cfg["flash"] = _pulse_after(t, 49.742, 0.52) * 0.95
        cfg["zoom"] = 1.02 + kick * 0.045
        cfg["chroma"] = 0.22 + kick * 0.5
        add_shake(kick * 3.8 + _pulse_after(t, 49.742, 0.45) * 8.0)

        # Phainon blasting upward from Okhema's skyline into the blazing sun!
        draw_okhema_kephale(canvas, t, crack=1.0)
        hy = 220 - u * 75.0
        draw_phainon_full(canvas, 240, hy, scale=1.45, pose="ascend", t=t, flip=1.0,
                          flame_wings=2, wing_spread=1.0 + u * 0.3, sword_fire=1.3, halo=0.9, wind=2.6)
        draw_shockwave_ring(canvas, 240, 150, t - 49.742, max_r=270.0)
        draw_embers(canvas, t, count=210, speed_x=0.0, speed_y=-110.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S17 (53.263s - 57.118s): CHORUS 1B — ICARUS FLYING STRAIGHT INTO THE SUN!
    # =======================================================================
    elif t < 57.118:
        u = _clamp01((t - 53.263) / 3.85)
        cfg["mode"] = 4
        cfg["p1"] = 0.48
        cfg["cam"] = (0.0, -0.35 + u * 0.15)
        cfg["act_name"] = "ACT 05 // ICARUS ASCENT"
        cfg["lore_tag"] = "MOTIF // ICARUS · WINGS OF FLAME"
        cfg["bloom_amt"] = 0.48
        cfg["zoom"] = 1.04 + kick * 0.04
        add_shake(kick * 3.2)

        # Low-angle tracking from below: hero soaring diagonally upward toward solar core!
        hx = 155 + u * 165.0
        hy = 212 - u * 48.0
        draw_coreflames_3d(canvas, hx, hy - 36, rx=118, ry=38, t=t * 1.4, layer="back", scale=1.15)
        draw_phainon_full(canvas, hx, hy, scale=1.55, pose="ascend", t=t, flip=1.0,
                          flame_wings=3, wing_spread=1.25 + kick * 0.15, sword_fire=1.35, halo=1.0, wind=3.0)
        draw_coreflames_3d(canvas, hx, hy - 36, rx=118, ry=38, t=t * 1.4, layer="front", scale=1.15)
        draw_speed_lines(canvas, hx, hy - 40, t, count=34, color=PAL["gold_hi"], inner_r=86, intensity=0.75)
        draw_embers(canvas, t, count=200, speed_x=-65.0, speed_y=95.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S18 (57.118s - 59.846s): "WE'RE FALLIN' HIGHER" — PHYSICALLY INVERTED GRAVITY!
    # =======================================================================
    elif t < 59.846:
        u = _clamp01((t - 57.118) / 2.728)
        cfg["mode"] = 1
        cfg["p1"] = 0.6
        cfg["invert_y"] = 1.0  # ENTIRE WORLD FLIPS UPSIDE-DOWN ("FALLIN' HIGHER"!)
        cfg["act_name"] = "ACT 05 // FALLIN' HIGHER"
        cfg["lore_tag"] = "GRAVITY // INVERTED SKY FALL"
        cfg["bloom_amt"] = 0.48
        cfg["zoom"] = 1.05 + u * 0.08 + kick * 0.03
        cfg["chroma"] = 0.30 + kick * 0.45
        add_shake(kick * 3.5)

        # Ruined columns hang upside-down at the TOP while Phainon "falls" into the celestial sky!
        draw_aqueduct_parallax(canvas, (t - 57.1) * 140.0, y_ground=226, t=t, fire_glow=1.0, theme="solar")
        draw_phainon_full(canvas, 240, 155 - u * 25.0, scale=1.52, pose="apotheosis", t=t, flip=1.0,
                          flame_wings=3, wing_spread=1.3, sword_fire=1.35, halo=1.0, wind=3.2)
        draw_coreflames_3d(canvas, 240, 118, rx=135, ry=46, t=t * 1.8, layer="both", scale=1.15)
        draw_embers(canvas, t, count=195, speed_x=0.0, speed_y=110.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S19 (59.846s - 64.933s): "OH OH OH..." — ORBITAL SOLAR-RING CLEAVES!
    # =======================================================================
    elif t < 64.933:
        sp = ((t - 59.846) * 0.95) % 1.0
        cfg["mode"] = 6
        cfg["p1"] = 0.0
        cfg["p2"] = 0.9
        cfg["cam"] = (math.sin(t * 1.8) * 0.35, math.cos(t * 1.4) * 0.25)
        cfg["act_name"] = "ACT 05 // CORONAL SWEEP"
        cfg["bloom_amt"] = 0.48
        cfg["zoom"] = 1.03 + kick * 0.04
        add_shake(kick * 3.6)

        hx = 240 + math.sin(t * 2.2) * 52.0
        draw_phainon_full(canvas, hx, 196, scale=1.60, pose="leap_cleave", t=t,
                          flip=1.0 if int((t - 59.846) * 0.95) % 2 == 0 else -1.0,
                          flame_wings=2, wing_spread=1.2, sword_fire=1.35, halo=1.0, slash_phase=sp, wind=3.0)
        if 0.20 < sp < 0.72:
            draw_slash_arc(canvas, hx, 152, 116, -2.4, 0.85, thickness=24.0)
        draw_shockwave_ring(canvas, hx, 155, (t - 59.846) % 1.64, max_r=230.0)
        draw_embers(canvas, t, count=200, speed_x=-45.0, speed_y=-95.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S20 (64.933s - 68.051s): SCEPTER δ-me13 CORE + ANAXA'S ALCHEMICAL ASTROLABE!
    # =======================================================================
    elif t < 68.051:
        cfg["mode"] = 10  # Black-gold celestial server monoliths + emerald Anaxa pulse!
        cfg["p1"] = 0.85
        cfg["cam"] = ((t - 64.933) * 0.45, 0.0)
        cfg["act_name"] = "ACT 06 // SCEPTER CORE"
        cfg["lore_tag"] = "HEIR // ANAXA [那刻夏 · 炼金星盘] · δ-me13"
        cfg["accent"] = (76, 236, 178)
        cfg["glitch"] = _pulse_after(t, 64.933, 0.4) * 0.85
        add_shake(kick * 2.8)

        draw_anaxa_astrolabe(canvas, 330, 112, scale=1.18, t=t, alpha=0.88)
        px_rect(canvas, 0, 224, PW, PH, PAL["void"])
        px_line(canvas, (0, 224), (PW, 224), LORE_PAL["emer_hi"], 2)
        sp = ((t - 64.933) * 1.1) % 1.0
        draw_phainon_full(canvas, 152, 224, scale=1.50, pose="slash", t=t, flip=1.0,
                          flame_wings=1, wing_spread=0.65, sword_fire=1.15, slash_phase=sp, wind=2.4)
        if 0.25 < sp < 0.65:
            draw_slash_arc(canvas, 185, 176, 94, -1.8, 0.9, thickness=20.0)
        draw_digital_rain_columns(canvas, t, count=24, color=LORE_PAL["emer_hi"], intensity=0.55)

    # =======================================================================
    # S21 (68.051s - 71.301s): WARFORGE SKELETONS + MYDEI LION CREST ALLY FLASH!
    # =======================================================================
    elif t < 71.301:
        cyc = (t - 68.051) * 1.3
        sp = cyc % 1.0
        wave_id = int(cyc)
        cfg["mode"] = 5  # 3D Warforge Matrix Chessboard!
        cfg["act_name"] = "ACT 06 // WARFORGE BATTLE"
        cfg["lore_tag"] = "HEIR // MYDEI [万敌 · 悬锋狮纹] BACK-TO-BACK"
        cfg["accent"] = (255, 102, 58)
        cfg["zoom"] = 1.0 + kick * 0.035
        add_shake(kick * 3.4)

        # Mydei's roaring crimson-gold Lion Crest blazing at Phainon's flank!
        draw_mydei_lion_crest(canvas, 84, 152, scale=1.15, t=t, alpha=0.92)
        hx = 158 + math.sin(t * 4.0) * 12.0
        draw_phainon_full(canvas, hx, 224, scale=1.48, pose="slash", t=t, flip=1.0,
                          flame_wings=1, wing_spread=0.6, sword_fire=1.15, slash_phase=sp, wind=2.3)
        if 0.25 < sp < 0.65:
            draw_slash_arc(canvas, hx + 30, 178, 92, -1.8 if wave_id % 2 == 0 else 1.2,
                           0.95 if wave_id % 2 == 0 else -1.6, thickness=19.0)
        for k in range(3):
            kx = 258 + k * 72 - sp * 55.0
            shatter = _clamp01((sp - 0.38) * 2.2) if k == 0 else 0.0
            draw_skeleton_knight(canvas, kx, 224 - k * 8, scale=1.35 - k * 0.14, t=t, flip=-1.0, shatter=shatter)
        if 69.5 <= t <= 70.5:
            draw_eye_cutin(canvas, cy=82, strip_h=52, t=t, ignition=1.0, tilt=-6.0)
        draw_embers(canvas, t, count=160, speed_x=-115.0, speed_y=-25.0, palette="solar", intensity=1.0)

    # =======================================================================
    # S22 (71.301s - 75.00s): "TERROR IS NEAR" — LORD RAVAGER ZEPHYRO ENTERS!!
    # =======================================================================
    elif t < 75.00:
        u = _clamp01((t - 71.301) / 3.7)
        cfg["mode"] = 11  # STARK MONOCHROME WHITE-HOLE VS BLACK-VOID STORM!
        cfg["p1"] = 0.0   # Pure monochrome dread!
        cfg["p2"] = 1.0   # Pitch-black annihilation core
        cfg["act_name"] = "ACT 06 // LORD RAVAGER"
        cfg["lore_tag"] = "WARNING // LORD RAVAGER: ZEPHYRO [绝灭大君·焚风]"
        cfg["accent"] = (240, 245, 255)
        cfg["bloom_amt"] = 0.40
        cfg["chroma"] = 0.28 + snare * 0.55
        cfg["zoom"] = 1.0 + u * 0.10 + kick * 0.03
        add_shake(kick * 3.6 + snare * 3.0)

        # Towering Zephyro descending through diagonal monochrome void cuts!
        draw_zephyro(canvas, 240, 214 - u * 18.0, scale=1.72, t=t, flip=-1.0, slash_phase=u * 1.4)
        draw_zephyro_void_slashes(canvas, t, intensity=1.15)
        draw_shockwave_ring(canvas, 240, 145, t - 71.301, max_r=260.0, color=LORE_PAL["z_white"])

    # =======================================================================
    # S23 (75.00s - 79.093s): HEAVY GUITAR RIFF — PHAINON VS ZEPHYRO HYPER-DUEL!
    # =======================================================================
    elif t < 79.093:
        cyc = (t - 75.00) * 1.45
        sp = cyc % 1.0
        cfg["mode"] = 11  # Split-screen Gold vs Monochrome White-Black Storm!
        cfg["p1"] = 0.92  # Left side blazing gold Phainon vs Right side monochrome Zephyro!
        cfg["p2"] = 0.5
        cfg["act_name"] = "ACT 06 // FLARE VS VOID"
        cfg["lore_tag"] = "CLASH // PHAINON [GOLD] vs ZEPHYRO [VOID]"
        cfg["accent"] = (255, 216, 88)
        cfg["chroma"] = 0.30 + kick * 0.5
        cfg["zoom"] = 1.02 + kick * 0.045
        add_shake(kick * 4.2 + snare * 3.5)

        clash = math.sin(sp * math.pi) * 38.0
        draw_phainon_full(canvas, 152 + clash, 218, scale=1.52, pose="leap_cleave", t=t, flip=1.0,
                          flame_wings=2, wing_spread=1.15, sword_fire=1.35, slash_phase=sp, wind=3.2)
        draw_zephyro(canvas, 328 - clash, 218, scale=1.56, t=t, flip=-1.0, slash_phase=sp)
        draw_zephyro_void_slashes(canvas, t * 1.4, intensity=1.0)
        if 0.25 < sp < 0.62:
            draw_slash_arc(canvas, 240, 165, 95, -2.0, 0.9, thickness=22.0)
            px_star_flare(canvas, 240, 165, 68, 68, PAL["gold_hi"], PAL["white_hot"])
        if t > 78.6:
            cfg["flash"] = (t - 78.6) / 0.5
        draw_embers(canvas, t, count=195, speed_x=-90.0, speed_y=-45.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S24 (79.093s - 85.839s): CHORUS 2A — BLACK-CORE ECLIPSE COUNTERATTACK!
    # =======================================================================
    elif t < 85.839:
        sp = ((t - 79.093) * 0.9) % 1.0
        cfg["mode"] = 6
        cfg["p1"] = 1.0  # Pitch-black Eclipse Core
        cfg["p2"] = 0.7
        cfg["act_name"] = "ACT 07 // ECLIPSE COUNTER"
        cfg["lore_tag"] = "STATUS // PUSHING BACK THE VOID"
        cfg["bloom_amt"] = 0.48
        cfg["flash"] = _pulse_after(t, 79.093, 0.42) * 0.85
        cfg["zoom"] = 1.03 + kick * 0.045
        add_shake(kick * 3.8)

        hx = 215 + math.sin(t * 2.1) * 48.0
        hy = 198 + math.cos(t * 1.6) * 14.0
        draw_coreflames_3d(canvas, hx, hy - 35, rx=126, ry=42, t=t, layer="back", scale=1.2)
        draw_phainon_full(canvas, hx, hy, scale=1.56, pose="leap_cleave", t=t,
                          flip=1.0 if int((t - 79.093) * 0.9) % 2 == 0 else -1.0,
                          flame_wings=2, wing_spread=1.2, sword_fire=1.35, halo=1.0, slash_phase=sp, wind=2.8)
        if 0.22 < sp < 0.70:
            draw_slash_arc(canvas, hx, hy - 36, 120, -2.4, 0.9, thickness=24.0)
        draw_coreflames_3d(canvas, hx, hy - 35, rx=126, ry=42, t=t, layer="front", scale=1.2)
        draw_embers(canvas, t, count=210, speed_x=-48.0, speed_y=-105.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S25 (85.839s - 92.214s): CHORUS 2B — BREAKING OUT OF AMPHOREUS FIREWALL!
    # =======================================================================
    elif t < 92.214:
        u = _clamp01((t - 85.839) / 6.375)
        cfg["mode"] = 6
        cfg["p1"] = 0.0
        cfg["p2"] = 1.5
        cfg["cam"] = (math.sin(t * 2.3) * 0.3, math.cos(t * 1.9) * 0.22)
        cfg["act_name"] = "ACT 07 // FIREWALL BREACH"
        cfg["lore_tag"] = "BREACH // EXITING SCEPTER δ-me13 SIMULATION"
        cfg["bloom_amt"] = 0.48
        cfg["zoom"] = 1.04 + u * 0.12 + kick * 0.04
        cfg["glitch"] = 0.35 if (89.0 < t < 90.0) else 0.0
        add_shake(kick * 4.0)

        draw_cosmic_chains(canvas, t, break_progress=_clamp01((t - 88.2) / 1.5), num_chains=3)
        draw_phainon_full(canvas, 240, 186, scale=1.42, pose="ascend", t=t, flip=1.0,
                          flame_wings=3, wing_spread=1.3, sword_fire=1.4, halo=1.0, wind=3.4)
        draw_speed_lines(canvas, 240, 135, t, count=48, color=PAL["gold_hot"], inner_r=64, intensity=0.95)
        draw_embers(canvas, t, count=220, speed_x=0.0, speed_y=-120.0, palette="solar", intensity=1.2)

    # =======================================================================
    # S26 (92.214s - 105.50s): "WATCHIN' IT BURN!" x3 — ZEPHYRO STRIKE -> MOUNTAIN OF SWORDS (万剑冢)!
    # =======================================================================
    elif t < 105.50:
        cfg["act_name"] = "ACT 07 // MOUNTAIN OF SWORDS"
        cfg["bloom_amt"] = 0.48
        impact_times = (92.214, 95.55, 98.822, 102.054)
        is_imp = any(0.0 <= (t - it) <= 0.19 for it in impact_times)
        if is_imp:
            cfg["impact_frame"] = 1.0
            cfg["bloom_amt"] = 0.18
            cfg["chroma"] = 0.22
        else:
            cfg["chroma"] = 0.28 + kick * 0.45
        add_shake(kick * 4.0 + (7.5 if is_imp else 0.0))

        # 92.21s - 98.82s: Brutal Sakuga clash with Zephyro -> battered portrait!
        if t < 95.55:
            cfg["mode"] = 11
            cfg["p1"] = 0.75
            cfg["lore_tag"] = "CLASH // ZEPHYRO OVERDRIVE"
            draw_zephyro(canvas, 315, 206, scale=1.58, t=t, flip=-1.0, slash_phase=0.45)
            draw_phainon_full(canvas, 170, 206, scale=1.56, pose="leap_cleave", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.3, sword_fire=1.4, halo=1.0, slash_phase=0.5, wind=3.2)
            draw_zephyro_void_slashes(canvas, t * 1.8, intensity=1.2)
            draw_slash_arc(canvas, 240, 150, 128, -2.5, 0.85, thickness=26.0)
        elif t < 98.822:
            cfg["mode"] = 4
            cfg["p1"] = 0.55
            cfg["lore_tag"] = "STATUS // UNYIELDING DEFIANCE"
            draw_phainon_portrait(canvas, 240, 146, scale=1.26, t=t, rage=1.0,
                                  digital_split=0.0, gold_veins=1.0, flame_rise=1.25)
            draw_speed_lines(canvas, 240, 135, t, count=42, color=PAL["gold_hot"], inner_r=80, intensity=0.9)
        else:
            # 98.82s - 105.50s: FALLEN ONTO THE MOUNTAIN OF SWORDS (万剑冢) & RISING AGAIN!
            rise_u = _smoothstep(101.2, 104.5, t)
            cfg["mode"] = 1
            cfg["p1"] = 0.92
            cfg["lore_tag"] = "LOC // MOUNTAIN OF FALLEN BLADES [万剑冢]"
            draw_mountain_of_swords(canvas, t, hero_rise=rise_u)
            if t > 104.8:
                u_end = (t - 104.8) / 0.70
                cfg["glitch"] = u_end
                cfg["fade"] = 1.0 - u_end * 0.85

        for it in impact_times:
            draw_shockwave_ring(canvas, 240, 135, t - it, max_r=260.0)
        draw_embers(canvas, t, count=210, speed_x=-35.0, speed_y=-110.0, palette="solar", intensity=1.15)

    # =======================================================================
    # S27 (105.50s - 123.813s): SHATTERED GLASS MEMORY SEA + CYRENE (PhiLia093) SHARD!
    # =======================================================================
    elif t < 123.813:
        cfg["mode"] = 7  # Deep Astral Night & Mirror Ocean!
        cfg["p1"] = _smoothstep(116.0, 123.5, t)  # Gentle Cyrene pink-lavender aurora tint!
        cfg["p2"] = _smoothstep(118.0, 123.5, t) * 0.5
        cfg["act_name"] = "ACT 08 // SHATTERED GLASS"
        cfg["accent"] = (255, 206, 232)
        cfg["hud_alpha"] = max(0.0, 1.0 - (t - 105.5) * 0.5) if t < 108.0 else 0.0
        cfg["bloom_amt"] = 0.58
        cfg["chroma"] = 0.05
        cfg["crt_amt"] = 0.52
        cfg["fade"] = _smoothstep(105.5, 107.2, t)

        draw_glass_shards(canvas, t, y_water=176, shard_count=26, glow_warmth=0.35)
        draw_embers(canvas, t, count=90, speed_x=7.0, speed_y=15.0, palette="glass", intensity=0.75)

        # 118.2s - 123.81s: Backlit hand reaches up toward CYRENE'S PINK-GOLD MEMORY SHARD (PhiLia093)!
        if t >= 117.8:
            rise = _smoothstep(117.8, 120.4, t)
            draw_reaching_hand(canvas, 240, 285 - rise * 108.0, scale=1.20, t=t)
            draw_cyrene_memory_shard(canvas, 240, 88, scale=1.15 * rise, t=t)

    # =======================================================================
    # S28 (123.813s - 131.133s): CASTORICE VIOLET BUTTERFLIES & DEATH PARADE!
    # =======================================================================
    elif t < 131.133:
        cfg["mode"] = 7
        cfg["p1"] = 0.45
        cfg["p2"] = 0.55
        cfg["hud_alpha"] = 0.0
        cfg["bloom_amt"] = 0.58
        cfg["chroma"] = 0.05
        cfg["crt_amt"] = 0.52

        draw_glass_shards(canvas, t, y_water=176, shard_count=22, glow_warmth=0.6)
        # Castorice's luminous amethyst-violet Death Butterflies rising with golden fireflies!
        draw_castorice_butterflies(canvas, t, count=18, cx=240, cy=115, spread_x=220, spread_y=95)
        draw_embers(canvas, t, count=95, speed_x=10.0, speed_y=-18.0, palette="solar", intensity=0.78)
        # 127.25s ("sound of Death's parading"): solemn Death Phantoms glide across the mirror horizon!
        if t >= 126.5:
            draw_death_parade(canvas, y_horizon=176, t=t, alpha_amt=_smoothstep(126.5, 128.2, t))

    # =======================================================================
    # S29 (131.133s - 140.181s): FLEETING AEDES ELYSIAE MIRAGE -> GOLDEN TEAR SPLITS THE SKY!
    # =======================================================================
    elif t < 140.181:
        cfg["mode"] = 7
        cfg["p2"] = 0.75
        cfg["hud_alpha"] = 0.0
        cfg["bloom_amt"] = 0.60
        cfg["chroma"] = 0.06
        cfg["crt_amt"] = 0.52

        draw_glass_shards(canvas, t, y_water=176, shard_count=18, glow_warmth=0.85)
        draw_death_parade(canvas, y_horizon=176, t=t, alpha_amt=1.0 - _smoothstep(135.5, 137.4, t))
        draw_castorice_butterflies(canvas, t, count=10, cx=240, cy=110, spread_x=190, spread_y=85)

        # Single golden teardrop falls into mirror sea (137.3 - 138.3s) -> ripples & CRACKS THE SKY OPEN!
        if 137.2 <= t <= 138.35:
            du = (t - 137.2) / 1.15
            dy = 24 + du * du * 176.0
            px_glow_dot(canvas, 240, dy, 2.6, 13.0, PAL["white_hot"], PAL["gold_hi"])
            px_line(canvas, (240, max(0, dy - 18)), (240, dy), PAL["gold_hot"], 1)
        if t >= 138.2:
            rip_u = _clamp01((t - 138.2) / 1.98)
            cfg["p3"] = rip_u
            cfg["zoom"] = 1.0 + rip_u * 0.16
            cfg["chroma"] = 0.10 + rip_u * 1.15
            add_shake(rip_u * 5.5)
            if t > 139.85:
                cfg["flash"] = (t - 139.85) / 0.34

    # =======================================================================
    # S30 (140.181s - 150.302s): 33,550,336 BINARY OVERFLOW & 4 COSMIC CHAINS SHATTER!
    # =======================================================================
    elif t < 150.302:
        cfg["act_name"] = "ACT 09 // 33,550,336 OVERFLOW"
        cfg["bloom_amt"] = 0.50
        cfg["zoom"] = 1.03 + kick * 0.05
        cfg["chroma"] = 0.26 + kick * 0.6
        add_shake(kick * 4.5 + snare * 2.5)

        if t < 147.406:
            cfg["mode"] = 4
            cfg["p1"] = 0.62
            cyc_num = int(33550336 * _clamp01((t - 140.181) / 5.8))
            cfg["cycle_text"] = f"AMP // CYC #{cyc_num:010,d}"
            cfg["lore_tag"] = "BIN // 0b1111111111111000000000000 OVERFLOW"
            cfg["flash"] = _pulse_after(t, 140.181, 0.6) * 0.98
            draw_shockwave_ring(canvas, 240, 145, t - 140.181, max_r=280.0)
            draw_coreflames_3d(canvas, 240, 145, rx=135, ry=52, t=t * 1.7, layer="back", scale=1.25, explode=0.12)
            draw_phainon_full(canvas, 240, 198, scale=1.58, pose="apotheosis", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.3, sword_fire=1.45, halo=1.0, wind=3.4)
            draw_coreflames_3d(canvas, 240, 145, rx=135, ry=52, t=t * 1.7, layer="front", scale=1.25, explode=0.12)
        else:
            # 147.41s ("Breakin' the chain!"): ALL 4 COLOSSAL CHAINS EXPLODE APART!
            cfg["mode"] = 6
            cfg["p1"] = 0.0
            cfg["p2"] = 1.6
            cfg["cycle_text"] = "AMP // CYC OVERFLOW [INF]"
            cfg["lore_tag"] = "EVENT // CHAINS OF FATE SHATTERED"
            cfg["accent"] = (255, 244, 156)
            bp = _clamp01((t - 147.55) / 1.75)
            draw_phainon_full(canvas, 240, 196, scale=1.62, pose="apotheosis", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.38, sword_fire=1.5, halo=1.0, wind=3.6)
            draw_cosmic_chains(canvas, t, break_progress=bp, num_chains=4)
            cfg["flash"] = _pulse_after(t, 147.55, 0.42) * 0.85
            draw_shockwave_ring(canvas, 240, 135, t - 147.55, max_r=270.0)
            draw_speed_lines(canvas, 240, 135, t, count=48, color=PAL["gold_hot"], inner_r=70, intensity=0.95)
        draw_embers(canvas, t, count=235, speed_x=-30.0, speed_y=-125.0, palette="solar", intensity=1.2)

    # =======================================================================
    # S31 (150.302s - 160.413s): GALACTIC ICARUS SOLAR-METEOR TEARING THROUGH SPACE!!
    # =======================================================================
    elif t < 160.413:
        u = _clamp01((t - 150.302) / 10.11)
        cfg["mode"] = 12  # EXTREME DEEP-SPACE SPIRAL GALAXY COSMOS!
        cfg["p1"] = 1.4   # Starfield warp speed
        cfg["p2"] = 0.85
        cfg["cam"] = (u * 0.55 - 0.25, -u * 0.25 + 0.1)
        cfg["act_name"] = "ACT 09 // GALACTIC FLARE"
        cfg["cycle_text"] = "AMP // CYC OVERFLOW [INF]"
        cfg["lore_tag"] = "FORM // BLAZING SUN METEOR · PIERCING GALAXIES"
        cfg["accent"] = (255, 244, 156)
        cfg["bloom_amt"] = 0.52
        cfg["zoom"] = 1.02 + kick * 0.04
        cfg["chroma"] = 0.22 + kick * 0.5
        add_shake(kick * 3.8)

        # 150.30s - 157.21s: Colossal blazing sun-comet Phainon smashing straight across spiral galaxies!
        if t < 157.214:
            met_u = _clamp01((t - 150.302) / 6.8)
            draw_galactic_icarus_meteor(canvas, t, prog=met_u)
            draw_embers(canvas, t, count=220, speed_x=-145.0, speed_y=72.0, palette="solar", intensity=1.25)
        else:
            # 157.21s ("Sword in the wind! I strike without damnation!"):
            # Sweeping radiant Dawnmaker cleave ripping open the cosmic veil!
            sp = _clamp01((t - 157.214) / 2.2)
            draw_phainon_full(canvas, 185 + sp * 90.0, 200, scale=1.68, pose="leap_cleave", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.45, sword_fire=1.6, halo=1.0, slash_phase=sp, wind=3.6)
            draw_slash_arc(canvas, 240, 145, 145, -2.55, 0.90, thickness=30.0)
            if 157.21 <= t <= 157.42:
                cfg["impact_frame"] = 1.0
                cfg["bloom_amt"] = 0.18
                cfg["chroma"] = 0.22
            draw_embers(canvas, t, count=230, speed_x=-65.0, speed_y=-110.0, palette="solar", intensity=1.25)

    # =======================================================================
    # S32 (160.413s - 166.714s): "SHATTER THE SKIES! NO FATE, NO KING, NO GOD!"
    # CONFRONTING NANOOK, AEON OF DESTRUCTION!!
    # =======================================================================
    elif t < 166.714:
        u = _clamp01((t - 160.413) / 6.30)
        cleave_t = 163.4
        cfg["mode"] = 12  # Deep Cosmic Heavens behind towering Nanook!
        cfg["p1"] = 0.6
        cfg["p2"] = 1.0
        cfg["act_name"] = "ACT 09 // DEICIDE STRIKE"
        cfg["cycle_text"] = "AMP // CYC OVERFLOW [INF]"
        cfg["lore_tag"] = "ENTITY // AEON OF DESTRUCTION: NANOOK [纳努克]"
        cfg["accent"] = (255, 244, 156)
        cfg["bloom_amt"] = 0.50
        cfg["zoom"] = 1.03 + u * 0.10 + kick * 0.04
        cfg["chroma"] = 0.26 + kick * 0.55
        add_shake(kick * 4.2 + _pulse_after(t, cleave_t, 0.8) * 11.0)

        # Towering impassive Aeon Nanook filling the heavens!
        draw_nanook_bust(canvas, 240, 114, scale=1.08, t=t, scar_prog=_smoothstep(cleave_t, 165.4, t))

        # Tiny blazing golden warrior Phainon rocketing diagonally UP toward Nanook's face!
        leap_u = _clamp01((t - 160.8) / 3.4)
        hx = 78 + leap_u * 295.0
        hy = 242 - math.sin(leap_u * math.pi) * 118.0
        draw_phainon_full(canvas, hx, hy, scale=1.18, pose="leap_cleave", t=t, flip=1.0,
                          flame_wings=3, wing_spread=1.45, sword_fire=1.65, halo=1.0,
                          slash_phase=_clamp01((t - 162.4) / 1.4), wind=3.6)
        if 163.1 <= t <= 164.6:
            draw_slash_arc(canvas, 252, 118, 150, -2.55, 0.72, thickness=30.0)
        if 163.38 <= t <= 163.60:
            cfg["impact_frame"] = 1.0
            cfg["bloom_amt"] = 0.18
            cfg["chroma"] = 0.22
            cfg["flash"] = 0.55
        draw_shockwave_ring(canvas, 255, 116, t - cleave_t, max_r=285.0)
        draw_embers(canvas, t, count=225, speed_x=-30.0, speed_y=-120.0, palette="solar", intensity=1.2)

    # =======================================================================
    # S33 (166.714s - 195.80s): 8x "FALL TO MY NAME!" — 8 COMPLETELY UNIQUE SHOTS!!
    # =======================================================================
    elif t < 195.80:
        hit_idx = 0
        hit_age = 0.0
        for idx, ht in enumerate(FALL_HIT_TIMES):
            if t >= ht:
                hit_idx = idx
                hit_age = t - ht

        cfg["act_name"] = f"CLIMAX // FALL TO MY NAME [{hit_idx + 1}/8]"
        cfg["cycle_text"] = "AMP // CYC OVERFLOW [INF]"
        cfg["accent"] = (255, 244, 156)
        cfg["bloom_amt"] = 0.50
        cfg["zoom"] = 1.03 + math.exp(-hit_age * 6.0) * 0.10 + kick * 0.035
        cfg["chroma"] = 0.26 + math.exp(-hit_age * 5.0) * 1.15
        add_shake(math.exp(-hit_age * 4.5) * 9.5 + kick * 3.5)

        if hit_idx in (0, 2, 3, 5, 7) and hit_age < 0.15:
            cfg["impact_frame"] = 1.0
            cfg["bloom_amt"] = 0.18
            cfg["chroma"] = 0.22
        cfg["flash"] = math.exp(-hit_age * 8.0) * (0.72 if hit_idx not in (1, 6) else 0.18)

        if hit_idx == 0:
            # HIT 1: EXTREME CLOSE-UP ON NANOOK'S CHEEK — BLADE OPENS THE DIAGONAL SCAR!!
            cfg["mode"] = 12
            cfg["p2"] = 0.9
            cfg["lore_tag"] = "STRIKE // EVEN AN AEON CAN BLEED"
            draw_nanook_cheek_blood_closeup(canvas, t, hit_age=min(0.42, hit_age))
            if hit_age < 0.35:
                px_line(canvas, (140, 108), (410, 212), PAL["white_hot"], max(2, int((1.0 - hit_age / 0.35) * 10)))
        elif hit_idx == 1:
            # HIT 2: THE LEGENDARY SINGLE DROP OF GOLDEN AEON BLOOD TRICKLING DOWN NANOOK'S CHEEK!!
            cfg["mode"] = 12
            cfg["p2"] = 0.7
            cfg["zoom"] = 1.06 + hit_age * 0.04
            cfg["lore_tag"] = "STATUS // AEON INTEGRITY -0.0001% [GOLDEN BLOOD]"
            draw_nanook_cheek_blood_closeup(canvas, t, hit_age=0.42 + hit_age * 0.95)
        elif hit_idx == 2:
            # HIT 3: ZEPHYRO MONOCHROME VOID SHATTER — TEARING STRAIGHT THROUGH WHITE-BLACK STORM!
            cfg["mode"] = 11
            cfg["p1"] = 0.85
            cfg["lore_tag"] = "BREACH // SHATTERING THE WHITE-HOLE WIND"
            draw_zephyro_void_slashes(canvas, t * 2.0, intensity=1.2)
            draw_phainon_full(canvas, 240, 198, scale=1.70, pose="leap_cleave", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.45, sword_fire=1.6, halo=1.0,
                              slash_phase=_clamp01(hit_age * 0.75), wind=3.6)
            draw_slash_arc(canvas, 240, 145, 144, -2.6, 0.95, thickness=30.0)
        elif hit_idx == 3:
            # HIT 4: FIERCE ROARING PHAINON CLOSE-UP ENGULFED IN SOLAR FLAMES!
            cfg["mode"] = 4
            cfg["p1"] = 0.85
            cfg["lore_tag"] = "VOICE // \"I BRING YOU DESTRUCTION, NANOOK!\""
            draw_phainon_portrait(canvas, 240, 144, scale=1.32, t=t, rage=1.0,
                                  digital_split=0.0, gold_veins=1.0, flame_rise=1.45)
            draw_speed_lines(canvas, 240, 135, t, count=48, color=PAL["white_hot"], inner_r=82, intensity=1.0)
        elif hit_idx == 4:
            # HIT 5: ALL 12 COREFLAMES + CHRYSOS HEIR CRESTS CONVERGING INTO DAWNMAKER!
            cfg["mode"] = 4
            cfg["p1"] = 0.78
            cfg["lore_tag"] = "RESONANCE // 12 CHRYSOS HEIRS UNITED"
            draw_mydei_lion_crest(canvas, 76, 108, scale=0.88, t=t, alpha=0.85)
            draw_tribbie_gate(canvas, 404, 108, scale=0.88, t=t, alpha=0.85)
            draw_anaxa_astrolabe(canvas, 240, 136, scale=1.45, t=t, alpha=0.72)
            draw_coreflames_3d(canvas, 240, 140, rx=148 - hit_age * 20, ry=62 - hit_age * 8, t=t * 2.4, layer="back", scale=1.35)
            draw_phainon_full(canvas, 240, 200, scale=1.64, pose="apotheosis", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.5, sword_fire=1.6, halo=1.0, wind=3.6)
            draw_coreflames_3d(canvas, 240, 140, rx=148 - hit_age * 20, ry=62 - hit_age * 8, t=t * 2.4, layer="front", scale=1.35)
        elif hit_idx == 5:
            # HIT 6: SCEPTER δ-me13 & DIVINE FATE ENGINE SHATTERING CLEANLY IN TWO!
            cfg["mode"] = 10
            cfg["p1"] = 0.5
            cfg["glitch"] = 0.35 + math.exp(-hit_age * 3.0) * 0.5
            cfg["lore_tag"] = "SYSTEM // SCEPTER δ-me13 CONTAINMENT LOST"
            draw_divine_eye(canvas, 240, 128, scale=1.28, t=t, split_amt=0.45 + hit_age * 0.55)
            draw_cosmic_chains(canvas, t, break_progress=0.45 + hit_age * 0.45, num_chains=4)
        elif hit_idx == 6:
            # HIT 7 ("… my name!"): BREATH-STOPPING QUIET STANDOFF BEFORE TOWERING NANOOK!
            cfg["mode"] = 12
            cfg["p2"] = 0.65
            cfg["bloom_amt"] = 0.56
            cfg["zoom"] = 1.06 + hit_age * 0.05
            cfg["lore_tag"] = "GAZE // THE AEON LOOKS DOWN"
            draw_nanook_bust(canvas, 240, 108, scale=1.12, t=t, scar_prog=1.0)
            draw_phainon_full(canvas, 240, 232, scale=1.18, pose="apotheosis", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.15, sword_fire=1.2, halo=1.0, wind=2.0)
        else:
            # HIT 8 (189.73s - 195.80s): ULTIMATE BLAZING SUN SUPERNOVA WHITEOUT!
            cfg["mode"] = 4
            cfg["p1"] = 0.92 + hit_age * 0.12
            cfg["lore_tag"] = "FINALE // FLARES OF THE BLAZING SUN"
            draw_coreflames_3d(canvas, 240, 138, rx=155, ry=62, t=t * 2.8, layer="back", scale=1.4, explode=hit_age * 0.28)
            draw_phainon_full(canvas, 240, 202, scale=1.74, pose="apotheosis", t=t, flip=1.0,
                              flame_wings=3, wing_spread=1.6, sword_fire=1.8, halo=1.0, wind=4.0)
            draw_coreflames_3d(canvas, 240, 138, rx=155, ry=62, t=t * 2.8, layer="front", scale=1.4, explode=hit_age * 0.28)
            draw_speed_lines(canvas, 240, 135, t, count=56, color=PAL["white_hot"], inner_r=60, intensity=1.0)
            if t > 194.0:
                cfg["flash"] = _clamp01((t - 194.0) / 1.75)

        if hit_idx != 1:
            draw_shockwave_ring(canvas, 240, 135, hit_age, max_r=280.0)
        draw_embers(canvas, t, count=240 if hit_idx not in (1, 6) else 95, speed_x=0.0, speed_y=-130.0, palette="solar", intensity=1.25)

    # =======================================================================
    # S34 (195.80s - 213.69s): EPILOGUE — AEDES ELYSIAE WHEAT DAWN + ASTRAL EXPRESS!!
    # =======================================================================
    else:
        u = _clamp01((t - 195.80) / max(0.1, dur - 195.80))
        cfg["mode"] = 8  # Peaceful Golden-Blue Dawn Sunrise!
        cfg["p1"] = u
        cfg["hud_alpha"] = 0.0
        cfg["bloom_amt"] = 0.56
        cfg["chroma"] = 0.04
        cfg["crt_amt"] = 0.52
        cfg["flash"] = max(0.0, 1.0 - (t - 195.80) / 2.2) ** 2.0
        cfg["fade"] = 1.0 if t < 211.2 else _clamp01((dur - t) / (dur - 211.2))

        # Astral Express (星穹列车) streaking gracefully across the morning dawn sky!
        draw_astral_express(canvas, t, prog=(t - 197.5) / 12.5)
        # Peaceful hilltop with planted Dawnmaker, fluttering scarf & Phainon facing the dawn
        draw_outro_hilltop(canvas, t, sunrise_prog=u)
        # Sunlit swaying golden wheat stalks growing seamlessly out of the hilltop cliff + Cyrene's pink petals!
        draw_aedes_elysiae_wheat(canvas, t, burn=0.0, show_windmill=False, show_petals=True, y_base=226, draw_hills=False)
        draw_embers(canvas, t, count=75, speed_x=14.0, speed_y=-20.0, palette="solar", intensity=0.68)

    return canvas, cfg
