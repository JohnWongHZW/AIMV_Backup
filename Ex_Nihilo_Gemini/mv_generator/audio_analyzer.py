"""
Audio & Lyrics Analyzer for 《无中生有 Ex Nihilo》 Digital Pixel MV.
Extracts synchronized per-frame acoustic envelopes, 32-band FFT spectrum,
live oscilloscope waveform, beat grid, and parsed LRC lyrics + credits.
"""
import os
import re
import json
import subprocess
import numpy as np


BPM = 135.70
BEAT_PERIOD = 60.0 / BPM  # 0.44215s

# Official Chinese subtitle alignment (1-to-1 with the 42 non-empty timed lines in LRC)
ZH_LYRICS_BY_INDEX = [
    "我随焰火醒来，",                        # 00:23.203
    "静悄悄的世界，缺一点点光怪。",            # 00:25.283
    "抓起一把缤纷",                          # 00:30.219
    "覆过阴影，将漆黑涂成纯白。",              # 00:32.307
    "烤出一片甜梦，",                        # 00:37.107
    "再下场糖雨，把凝重的世界化开。",          # 00:39.427
    "我们活在此刻，",                        # 00:44.252
    "就当明日不愿到来。",                    # 00:46.531
    "",                                     # 00:51.235 Ba ee ya ee ba ba ee ya ee
    "",                                     # 00:54.571 Ba ee ya ee yeah~
    "",                                     # 00:58.235 Ba ee ya ee ba ba ee ya ee
    "",                                     # 01:00.170 Ba ee ya~
    "时刻已到，点亮舞台！",                  # 01:03.371 It's time to light up!
    "今夜天翻地覆？无碍！",                  # 01:05.259
    "只想放飞自我，嗨到天外！",              # 01:08.627
    "音量拉满，让奇迹跟上节拍！",            # 01:12.331
    "这次永不散场，光芒闪遍星海！",          # 01:16.123
    "",                                     # 01:22.923 Oh~oh~
    "",                                     # 01:24.658 Oh~yeah~yeah
    "向着暮光施咒，",                        # 01:33.819
    "拉开丝绒帷幕，让传说登台。",            # 01:35.971
    "我们欢愉人生，",                        # 01:40.779
    "就当明日不愿到来。",                    # 01:43.123
    "",                                     # 01:47.699 Ba ee ya ee ba ba ee ya ee
    "",                                     # 01:51.090 Ba ee ya ee yeah~
    "",                                     # 01:54.555 Ba ee ya ee ba ba ee ya ee
    "",                                     # 01:58.190 Ba ee ya~
    "时刻已到，点亮舞台！",                  # 01:59.785 It's time to light up!
    "一举一动，将神奇化作光彩，",            # 02:01.825
    "牵起我的手，让木偶也活起来！",          # 02:05.150
    "群星相撞，在夜幕中炸开，",              # 02:08.814
    "愿笑声不息，欢愉不死！",                # 02:12.542
    "",                                     # 02:19.463 Oh~oh~
    "欢愉永不落幕！",                        # 02:21.430 The Elation never dies
    "今夜天翻地覆？无碍！",                  # 02:44.113
    "只想放飞自我，嗨到天外！",              # 02:47.577
    "音量拉满，让奇迹跟上节拍！",            # 02:51.273
    "这次永不散场，光芒闪遍星海~",           # 02:54.865
    "一举一动，将奇迹化作光彩，",            # 02:58.948
    "牵起我的手，让木偶也活起来！",          # 03:01.601
    "群星相撞，在夜幕中炸开，",              # 03:05.321
    "愿笑声不息，欢愉永在！",                # 03:09.089
]


def parse_lrc(lrc_path):
    """Parse JSON credit entries and [mm:ss.xxx] timed bilingual lyrics."""
    intro_credits = []
    outro_credits = []
    lyrics = []

    with open(lrc_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    raw_timed = []
    for line in lines:
        if line.startswith("{"):
            try:
                obj = json.loads(line)
                t_sec = obj.get("t", 0) / 1000.0
                text = "".join(c.get("tx", "") for c in obj.get("c", []))
                if t_sec < 10.0:
                    intro_credits.append((t_sec, text))
                else:
                    outro_credits.append((t_sec, text))
            except Exception:
                pass
        else:
            m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", line)
            if m:
                t_sec = int(m.group(1)) * 60.0 + float(m.group(2))
                txt = m.group(3).strip()
                raw_timed.append((t_sec, txt))

    # Build bilingual lyric segments (start, end, en_text, zh_text) skipping blank spacers
    non_empty_idx = 0
    for i, (t0, txt) in enumerate(raw_timed):
        if not txt:
            continue
        if i + 1 < len(raw_timed):
            t1 = min(raw_timed[i + 1][0], t0 + 5.2)
            if t1 - t0 < 0.8:
                t1 = t0 + 1.5
        else:
            t1 = t0 + 5.0
        zh = ZH_LYRICS_BY_INDEX[non_empty_idx] if non_empty_idx < len(ZH_LYRICS_BY_INDEX) else ""
        non_empty_idx += 1
        lyrics.append((t0, t1, txt, zh))

    return intro_credits, outro_credits, lyrics


def analyze_audio(mp3_path, fps=30):
    """Decode audio via ffmpeg and compute frame-accurate musical features."""
    sr = 22050
    cmd = [
        "ffmpeg", "-v", "error", "-i", mp3_path,
        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "1", "-ar", str(sr), "-"
    ]
    raw = subprocess.check_output(cmd)
    y = np.frombuffer(raw, dtype=np.float32)
    duration = len(y) / sr
    n_frames = int(np.ceil(duration * fps))

    n_fft = 1024
    win = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)

    sub_mask = (freqs >= 25) & (freqs < 95)
    bass_mask = (freqs >= 40) & (freqs < 180)
    mid_mask = (freqs >= 180) & (freqs < 2200)
    high_mask = (freqs >= 2200) & (freqs < 9500)

    # 32 log-spaced spectrum bands from 40Hz to 10000Hz
    band_edges = np.geomspace(40.0, 10000.0, 33)
    band_masks = [(freqs >= band_edges[b]) & (freqs < band_edges[b + 1]) for b in range(32)]

    rms = np.zeros(n_frames, dtype=np.float32)
    sub = np.zeros(n_frames, dtype=np.float32)
    bass = np.zeros(n_frames, dtype=np.float32)
    mid = np.zeros(n_frames, dtype=np.float32)
    high = np.zeros(n_frames, dtype=np.float32)
    flux = np.zeros(n_frames, dtype=np.float32)
    spectrum = np.zeros((n_frames, 32), dtype=np.float32)
    waveform = np.zeros((n_frames, 64), dtype=np.float32)

    prev_mag = np.zeros(len(freqs), dtype=np.float32)
    hop = sr / float(fps)

    for i in range(n_frames):
        center = int(i * hop)
        s0 = max(0, center - n_fft // 2)
        chunk = y[s0:s0 + n_fft]
        if len(chunk) < n_fft:
            chunk = np.pad(chunk, (0, n_fft - len(chunk)))

        rms[i] = np.sqrt(np.mean(chunk * chunk))
        mag = np.abs(np.fft.rfft(chunk * win))
        sub[i] = np.mean(mag[sub_mask])
        bass[i] = np.mean(mag[bass_mask])
        mid[i] = np.mean(mag[mid_mask])
        high[i] = np.mean(mag[high_mask])

        diff = mag - prev_mag
        flux[i] = np.sum(diff[diff > 0])
        prev_mag = mag

        for b in range(32):
            m = band_masks[b]
            if np.any(m):
                spectrum[i, b] = np.mean(mag[m])

        # Downsample local 512 samples -> 64 oscilloscope points
        w_chunk = y[center:center + 512]
        if len(w_chunk) < 512:
            w_chunk = np.pad(w_chunk, (0, 512 - len(w_chunk)))
        waveform[i] = w_chunk[::8]

    # Normalize cleanly to [0, 1] using robust 98th percentile
    def norm98(arr):
        p = np.percentile(arr, 98.5) + 1e-6
        return np.clip(arr / p, 0.0, 1.3).astype(np.float32)

    rms_n = norm98(rms)
    sub_n = norm98(sub)
    bass_n = norm98(bass)
    mid_n = norm98(mid)
    high_n = norm98(high)

    # Spectral flux onset + transient punch
    win_len = max(3, int(fps * 0.25))
    local_avg = np.convolve(flux, np.ones(win_len) / win_len, mode="same")
    onset = np.maximum(0.0, flux - local_avg * 1.15)
    onset_n = norm98(onset)

    # Smooth spectrum slightly over time for fluid arcade EQ bars
    spec_max = np.percentile(spectrum, 98.5, axis=0) + 1e-5
    spec_n = np.clip(spectrum / spec_max[None, :], 0.0, 1.2)
    spec_smooth = np.zeros_like(spec_n)
    for i in range(n_frames):
        if i == 0:
            spec_smooth[i] = spec_n[i]
        else:
            # Fast attack, smooth decay
            spec_smooth[i] = np.maximum(spec_n[i], spec_smooth[i - 1] * 0.78)

    # Beat grid synced to BPM = 135.70 + real bass transient boost
    times = np.arange(n_frames, dtype=np.float32) / float(fps)
    # Anchor beat 0 around 8.50s (first massive downbeat hit!)
    beat_float = (times - 8.50) / BEAT_PERIOD
    beat_phase = (beat_float % 1.0).astype(np.float32)
    # Sharp exponential decay pulse on every beat, modulated by actual rms so silent breaks stay calm!
    grid_pulse = np.exp(-beat_phase * 5.5)
    # Blend musical grid pulse with real kick/onset impulse
    beat_pulse = np.clip(
        (grid_pulse * 0.65 + onset_n * 0.55) * np.clip(rms_n * 1.4, 0.0, 1.0),
        0.0, 1.2
    ).astype(np.float32)

    # Smooth low-pass energy for slow camera sway & breathing
    k = max(3, int(fps * 0.4))
    energy_smooth = np.convolve(rms_n, np.ones(k) / k, mode="same").astype(np.float32)

    return {
        "duration": float(duration),
        "fps": int(fps),
        "n_frames": int(n_frames),
        "times": times,
        "rms": rms_n,
        "energy_smooth": energy_smooth,
        "sub": sub_n,
        "bass": bass_n,
        "mid": mid_n,
        "high": high_n,
        "onset": onset_n,
        "beat_phase": beat_phase,
        "beat_float": beat_float.astype(np.float32),
        "beat_pulse": beat_pulse,
        "spectrum": spec_smooth.astype(np.float32),
        "waveform": waveform.astype(np.float32),
    }


def get_active_lyric(lyrics, t):
    """Return (en_text, zh_text, progress_0_1, elapsed, remaining) or None."""
    for t0, t1, en_txt, zh_txt in lyrics:
        if t0 - 0.08 <= t <= t1 + 0.15:
            prog = np.clip((t - t0) / max(0.2, (t1 - t0)), 0.0, 1.0)
            return en_txt, zh_txt, float(prog), float(t - t0), float(t1 - t)
    return None
