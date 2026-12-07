import os
import glob
import math
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)


def _find_audio():
    if os.environ.get("MV_AUDIO_PATH"):
        return os.environ["MV_AUDIO_PATH"]
    for pat in ("*Remember*.flac", "*Remember*.wav", "*Remember*.mp3", "*.flac", "*.wav", "*.mp3"):
        hits = sorted(glob.glob(os.path.join(ROOT, pat)))
        if hits:
            return hits[0]
    return os.path.join(ROOT, "Remember.flac")


AUDIO_PATH = _find_audio()
FEATURES_PATH = os.path.join(SCRIPT_DIR, "audio_features.npz")
OUT_VIDEO_PATH = os.path.join(ROOT, "Remember_MV_1080p24.mp4")

WIDTH = 1920
HEIGHT = 1080
FPS = 24

# Exact bilingual lyrics synchronized to .lrc timestamps + poetic Chinese reference
# Layout options:
#   "bottom"        - refined lower-third horizontal cinema typography
#   "bottom_left"   - editorial left-aligned lower-third
#   "bottom_right"  - editorial right-aligned lower-third
#   "chorus_center" - elevated widescreen golden-glow chorus typography
#   "vertical_right"- delicate Japanese vertical typography on right margin + subtle CN caption
#   "vertical_left" - delicate Japanese vertical typography on left margin + subtle CN caption
#   "center_soft"   - intimate centered whisper typography (bridge / outro)
LYRICS = [
    # Verse 1A (Notebook & Piano)
    (6.94,  14.95, "埃をかぶったノート　中身なんて覚えていないけど",
                   "已经蒙尘古老的笔记本　虽然不记得内容", "bottom"),
    (15.24, 25.80, "たどたどしいピアノ　ほの甘いパンケーキ　なぜか懐かしい",
                   "总弹卡壳的钢琴　散发微甜气息的松饼　也莫名让人怀恋", "bottom"),

    # Verse 1B (Storybook & Tears)
    (26.57, 32.00, "あやふやな物語歩こうとして",
                   "迈步踏上还模糊不清的故事", "bottom_left"),
    (32.26, 37.70, "何一つ上手には描けなくて",
                   "虽然还未能成功描绘什么东西", "bottom_right"),
    (37.96, 43.00, "涙がこぼれだして気づいてく",
                   "只是察觉到了滴溢而出的泪水", "vertical_right"),
    (43.26, 50.30, "大人になってく今日にいるんだって",
                   "原来自己已经长这么大了啊", "bottom"),

    # Chorus 1 (Sunset to Dawn & Stars)
    (51.13, 56.55, "暮れてく夕日の向こうに朝焼け",
                   "日落西山的尽头便是朝霞", "chorus_center"),
    (56.79, 62.10, "あなたを照らして星はまた巡ってく",
                   "照亮你的星辰也仍在四周盘旋", "chorus_center"),
    (62.33, 67.85, "小さな願いは確かな道標",
                   "渺小的心愿　也是明确的路标", "chorus_center"),
    (68.12, 76.50, "微笑む明日はきっとそばにあるから",
                   "满含微笑的明日也定触手可及", "chorus_center"),

    # Verse 2A (Distant Back & Puddle Rainbow)
    (78.10, 86.40, "焦がれてやまなかった誰かの背が　遠くにいっても",
                   "某人令我憧憬不已的脊背正不断远去", "bottom_left"),
    (86.78, 96.80, "ぬかるむ水たまり乾いていつかは　頭上に虹かかる",
                   "泥泞的水洼渐渐干涸　终有一天头顶上也有彩虹", "bottom"),

    # Verse 2B (Bicycle, Petals, Dazzling Days)
    (97.85, 103.70, "壊れてしまったら直そう　自転車を",
                    "自行车要是坏了　那就再修好就行", "bottom_right"),
    (103.97, 109.40, "萎れてしまったら水やろう　花びら",
                     "花瓣要是枯萎了　那就再浇水便好", "bottom_left"),
    (109.64, 114.95, "あなたの世界はそこでは終わらない",
                     "你的世界　也远远不会在那结束", "vertical_right"),
    (115.21, 122.20, "眩しい日々がどこかで待ってるから",
                     "因为熠熠生辉的时光　还在静候着我们", "chorus_center"),

    # Bridge (Heartbeat Sanctuary)
    (132.38, 137.65, "大切なメロディは流れてるよ",
                     "珍贵无比的旋律正在流淌", "center_soft"),
    (137.95, 143.45, "あなたのハートに",
                     "传递于你的心底", "center_soft"),
    (143.74, 149.00, "鼓動のよう途絶えずにあふれてるよ",
                     "满溢而出的是那宛如心跳又永不终结的心声", "bottom"),
    (149.24, 154.60, "ラララララ…",
                     "啦啦啦啦啦…", "center_soft"),

    # Build-up / Final Pre-Chorus (Looking up at the sky)
    (155.05, 160.45, "憧れた物語歩こうとして",
                     "迈步踏上憧憬已久的故事", "bottom_left"),
    (160.70, 165.80, "何一つ上手には描けなくて",
                     "虽然还未能成功描绘什么东西", "bottom_right"),
    (166.06, 171.55, "それでいい　いいんだって信じてよ",
                     "但也没关系　没关系　去相信吧", "chorus_center"),
    (171.80, 178.90, "独りきり　今　空を見上げても",
                     "独自一人仰望着天空", "vertical_left"),

    # Final Grand Chorus (Apotheosis)
    (179.61, 185.00, "暮れてく夕日の向こうに朝焼け",
                     "日落西山的尽头便是朝霞", "chorus_center"),
    (185.25, 190.65, "あなたを照らして星はまた巡ってく",
                     "照亮你的星辰也仍在四周盘旋", "chorus_center"),
    (190.89, 196.40, "小さな願いは確かな道標",
                     "渺小的心愿　也是明确的路标", "chorus_center"),
    (196.64, 201.90, "微笑む明日は消えたりはしない",
                     "满含微笑的明日也不曾消散", "chorus_center"),
    (202.16, 208.80, "きっとそばにあるから",
                     "也一定触手可及", "center_soft"),

    # Outro Whisper
    (217.75, 226.50, "大切なメロディは流れてるよ",
                     "珍贵无比的旋律正在流淌", "center_soft"),
]

# Scene definitions: (name, world_id, start_s, end_s, xfade_in_s, style_mode)
# World IDs map to our 7 dedicated high-craft GLSL world shaders:
#   0: room_notebook     (Scene 0 Overture, Scene 1 Nostalgic Room, Scene 10 Morning Outro)
#   1: twilight_tears    (Scene 2 Storybook Dusk & Teardrop Mirror Lake)
#   2: celestial_dawn    (Scene 3 Chorus 1 Sunset->Dawn Astrolabe, Scene 9 Final Apotheosis)
#   3: rain_rainbow      (Scene 4 Rain-Washed Promenade, Distant Silhouette & Puddle Rainbow)
#   4: bicycle_bloom     (Scene 5 Spinning Bicycle Spokes, Unfurling Sakura Petals & Summer Sky)
#   5: prism_interlude   (Scene 6 Kaguya Prism Cathedral & 3D Audio Musical Staves)
#   6: heartbeat_ascent  (Scene 7 Heartbeat Sanctuary Bridge, Scene 8 Vertical Sky Ascent)
SCENES = [
    # (scene_idx, world_id, t_start, t_end, xfade_in, variant)
    (0, 0,   0.00,   7.10, 0.00, 0.0),   # Overture: waking warm sunlit room & title
    (1, 0,   7.10,  26.40, 1.50, 1.0),   # Verse 1A: dusty notebook, stumbling piano, sweet pancakes
    (2, 1,  26.40,  51.13, 2.20, 0.0),   # Verse 1B: twilight storybook pages & falling tear-ripples
    (3, 2,  51.13,  77.60, 0.65, 0.0),   # Chorus 1: dramatic sunset->dawn cloud sea & astrolabe
    (4, 3,  77.60,  97.50, 2.00, 0.0),   # Verse 2A: rainy promenade, distant back & puddle rainbow
    (5, 4,  97.50, 122.50, 1.80, 0.0),   # Verse 2B: bicycle wheel -> watered sakura -> dazzling summer sky
    (6, 5, 122.50, 132.50, 1.30, 0.0),   # Interlude: yuigot Kaguya crystal prism & musical starstream
    (7, 6, 132.50, 155.10, 1.40, 0.0),   # Bridge: intimate midnight heartbeat core & sky-lanterns
    (8, 6, 155.10, 179.61, 1.80, 1.0),   # Final Build-up: vertical ascent through clouds to Super-Moon
    (9, 2, 179.61, 207.50, 0.55, 1.0),   # Final Grand Chorus: Apotheosis — all motifs united in dawn glory
    (10, 0, 207.50, 232.65, 2.80, 2.0),  # Outro: return to glowing morning notebook + pressed sakura petal
]


def smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def smootherstep(edge0, edge1, x):
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


class AudioTimeline:
    def __init__(self, npz_path=FEATURES_PATH):
        d = np.load(npz_path)
        self.fps = int(d["fps"])
        self.duration = float(d["duration"])
        self.n_frames = int(d["n_frames"])
        self.bpm = float(d["bpm"])
        self.rms = d["rms"]
        self.sub_bass = d["sub_bass"]
        self.bass = d["bass"]
        self.low_mid = d["low_mid"]
        self.vocal_mid = d["vocal_mid"]
        self.presence = d["presence"]
        self.brilliance = d["brilliance"]
        self.flux = d["flux"]
        self.spectrum_32 = d["spectrum_32"]
        self.energy_smooth = d["energy_smooth"]
        self.energy_slow = d["energy_slow"]
        self.bass_smooth = d["bass_smooth"]
        self.vocal_smooth = d["vocal_smooth"]
        self.bril_smooth = d["bril_smooth"]
        self.beat_pulse = d["beat_pulse"]
        self.cum_energy = d["cum_energy"]

    def get_frame_state(self, frame_idx):
        i = max(0, min(self.n_frames - 1, int(frame_idx)))
        t = frame_idx / float(self.fps)

        # Determine active scene and optional outgoing scene during crossfade
        cur_idx = len(SCENES) - 1
        for idx, (_, _, ts, te, _, _) in enumerate(SCENES):
            if ts <= t < te:
                cur_idx = idx
                break

        s_idx, world_id, ts, te, xfade_in, variant = SCENES[cur_idx]
        local_t = max(0.0, t - ts)
        local_prog = max(0.0, min(1.0, (t - ts) / max(0.001, te - ts)))

        blend_from = None
        blend_alpha = 1.0
        if cur_idx > 0 and xfade_in > 0.0 and local_t < xfade_in:
            prev_s = SCENES[cur_idx - 1]
            # Only crossfade between different world shaders; same-world scenes morph smoothly internally
            if prev_s[1] != world_id:
                blend_alpha = smootherstep(0.0, xfade_in, local_t)
                p_idx, p_wid, p_ts, p_te, _, p_var = prev_s
                blend_from = {
                    "scene_idx": p_idx,
                    "world_id": p_wid,
                    "local_t": t - p_ts,
                    "local_prog": max(0.0, min(1.0, (t - p_ts) / max(0.001, p_te - p_ts))),
                    "variant": p_var,
                }

        # Dramatic musical transition light-flash / bloom envelopes
        # Aligned to the exact audio drops we analyzed!
        flash = 0.0
        # 1.5s opening sunrise swell
        flash += 0.25 * math.exp(-((t - 1.55) / 0.55) ** 2)
        # 51.13s Chorus 1 teardrop-shatter into sunset/dawn
        flash += 0.92 * math.exp(-((t - 51.15) / 0.38) ** 2)
        # 97.5s Rainbow -> Bicycle bright sunlit flare
        flash += 0.35 * math.exp(-((t - 97.60) / 0.45) ** 2)
        # 122.5s Summer sky -> Prism interlude sparkle flash
        flash += 0.45 * math.exp(-((t - 122.55) / 0.35) ** 2)
        # 132.5s Interlude -> Bridge hush soft glow
        flash += 0.38 * math.exp(-((t - 132.50) / 0.50) ** 2)
        # 155.1s Bridge -> Ascent surge
        flash += 0.42 * math.exp(-((t - 155.25) / 0.40) ** 2)
        # 179.61s GRAND APOTHEOSIS SUPERNOVA BLOOM!
        flash += 1.20 * math.exp(-((t - 179.65) / 0.42) ** 2)
        # 207.5s Final Chorus -> Morning Notebook soft golden wash
        flash += 0.35 * math.exp(-((t - 207.50) / 0.85) ** 2)

        # Pre-climax breath-in dim right at 50.5s and 179.0s
        breath_in = 0.0
        breath_in = max(breath_in, math.exp(-((t - 50.55) / 0.38) ** 2) * 0.45)
        breath_in = max(breath_in, math.exp(-((t - 179.05) / 0.42) ** 2) * 0.65)

        # Fade in at start (0.0 -> 1.8s) and fade out at end (228.5s -> 232.2s)
        master_fade = smoothstep(0.0, 1.6, t) * (1.0 - smoothstep(229.2, 232.3, t))

        return {
            "frame": i,
            "time": t,
            "scene_idx": s_idx,
            "world_id": world_id,
            "local_t": local_t,
            "local_prog": local_prog,
            "variant": variant,
            "blend_from": blend_from,
            "blend_alpha": blend_alpha,
            "flash": min(1.3, flash),
            "breath_in": breath_in,
            "master_fade": master_fade,
            "rms": float(self.rms[i]),
            "energy": float(self.energy_smooth[i]),
            "energy_slow": float(self.energy_slow[i]),
            "bass": float(self.bass_smooth[i]),
            "low_mid": float(self.low_mid[i]),
            "vocal": float(self.vocal_smooth[i]),
            "brilliance": float(self.bril_smooth[i]),
            "beat": float(self.beat_pulse[i]),
            "cum_energy": float(self.cum_energy[i]),
            "spectrum": self.spectrum_32[i],
        }
