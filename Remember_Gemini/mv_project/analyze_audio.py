import os
import re
import glob
import json
import subprocess
import numpy as np
from scipy.signal import butter, filtfilt, find_peaks
from scipy.ndimage import gaussian_filter1d

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)


def _find_media(patterns, env_key, default_name):
    if os.environ.get(env_key):
        return os.environ[env_key]
    for pat in patterns:
        hits = sorted(glob.glob(os.path.join(ROOT, pat)))
        if hits:
            return hits[0]
    return os.path.join(ROOT, default_name)


AUDIO_PATH = _find_media(
    ["*Remember*.flac", "*Remember*.wav", "*Remember*.mp3", "*.flac", "*.wav", "*.mp3"],
    "MV_AUDIO_PATH",
    "Remember.flac",
)
LRC_PATH = _find_media(
    ["*Remember*.lrc", "*.lrc"],
    "MV_LRC_PATH",
    "Remember.lrc",
)
OUT_NPZ = os.path.join(SCRIPT_DIR, "audio_features.npz")

FPS = 24
SR = 44100


def load_audio_ffmpeg(path, sr=44100):
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", path,
        "-vn", "-ac", "1", "-ar", str(sr),
        "-f", "f32le", "pipe:1"
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    audio = np.frombuffer(proc.stdout, dtype=np.float32)
    return audio


def parse_lrc(path):
    if not path or not os.path.exists(path):
        return []
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            m = re.match(r"\[(\d+):(\d+)[:.](\d+)\](.*)", raw)
            if m:
                mm, ss, cs, txt = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4).strip()
                t = mm * 60.0 + ss + cs / 100.0
                lines.append((t, txt))
    return lines


def main():
    print("Loading audio via ffmpeg...")
    audio = load_audio_ffmpeg(AUDIO_PATH, SR)
    duration = len(audio) / SR
    n_frames = int(np.ceil(duration * FPS))
    print(f"Duration: {duration:.3f}s, Samples: {len(audio)}, Total frames @ {FPS}fps: {n_frames}")

    hop = SR / FPS
    win_size = 4096
    window = np.hanning(win_size).astype(np.float32)
    freqs = np.fft.rfftfreq(win_size, d=1.0 / SR)

    rms = np.zeros(n_frames, dtype=np.float32)
    sub_bass = np.zeros(n_frames, dtype=np.float32)
    bass = np.zeros(n_frames, dtype=np.float32)
    low_mid = np.zeros(n_frames, dtype=np.float32)
    vocal_mid = np.zeros(n_frames, dtype=np.float32)
    presence = np.zeros(n_frames, dtype=np.float32)
    brilliance = np.zeros(n_frames, dtype=np.float32)
    centroid = np.zeros(n_frames, dtype=np.float32)
    spectrum_32 = np.zeros((n_frames, 32), dtype=np.float32)

    # Log-spaced 32 bands from 30 Hz to 14000 Hz
    band_edges = np.geomspace(30.0, 14000.0, 33)
    band_masks = [(freqs >= band_edges[i]) & (freqs < band_edges[i + 1]) for i in range(32)]

    m_sub = (freqs >= 20) & (freqs < 80)
    m_bass = (freqs >= 80) & (freqs < 250)
    m_lmid = (freqs >= 250) & (freqs < 800)
    m_vmid = (freqs >= 800) & (freqs < 3000)
    m_pres = (freqs >= 3000) & (freqs < 6500)
    m_bril = (freqs >= 6500) & (freqs < 15000)

    prev_mag = None
    flux = np.zeros(n_frames, dtype=np.float32)

    padded = np.pad(audio, (win_size // 2, win_size // 2), mode="constant")
    for i in range(n_frames):
        center = int(round(i * hop)) + win_size // 2
        seg = padded[center - win_size // 2 : center + win_size // 2]
        rms[i] = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        spec = np.abs(np.fft.rfft(seg * window)) / (win_size * 0.5)
        sub_bass[i] = float(np.sqrt(np.mean(spec[m_sub] ** 2) + 1e-12))
        bass[i] = float(np.sqrt(np.mean(spec[m_bass] ** 2) + 1e-12))
        low_mid[i] = float(np.sqrt(np.mean(spec[m_lmid] ** 2) + 1e-12))
        vocal_mid[i] = float(np.sqrt(np.mean(spec[m_vmid] ** 2) + 1e-12))
        presence[i] = float(np.sqrt(np.mean(spec[m_pres] ** 2) + 1e-12))
        brilliance[i] = float(np.sqrt(np.mean(spec[m_bril] ** 2) + 1e-12))

        denom = np.sum(spec) + 1e-9
        centroid[i] = float(np.sum(freqs * spec) / denom)
        for b in range(32):
            if np.any(band_masks[b]):
                spectrum_32[i, b] = float(np.sqrt(np.mean(spec[band_masks[b]] ** 2) + 1e-12))
        if prev_mag is not None:
            diff = np.maximum(spec - prev_mag, 0.0)
            flux[i] = float(np.sum(diff))
        prev_mag = spec

    def norm98(x):
        s = np.percentile(x, 98.5) + 1e-9
        return np.clip(x / s, 0.0, 1.5).astype(np.float32)

    rms_n = norm98(rms)
    sub_n = norm98(sub_bass)
    bass_n = norm98(bass)
    lmid_n = norm98(low_mid)
    vmid_n = norm98(vocal_mid)
    pres_n = norm98(presence)
    bril_n = norm98(brilliance)
    flux_n = norm98(flux)
    spec32_n = np.clip(spectrum_32 / (np.percentile(spectrum_32, 99.0, axis=0, keepdims=True) + 1e-9), 0.0, 1.5).astype(np.float32)

    # Smooth envelopes for graceful camera & lighting motion
    energy_smooth = gaussian_filter1d(rms_n, sigma=6.0).astype(np.float32)
    energy_slow = gaussian_filter1d(rms_n, sigma=24.0).astype(np.float32)
    bass_smooth = gaussian_filter1d(bass_n, sigma=2.0).astype(np.float32)
    vocal_smooth = gaussian_filter1d(vmid_n, sigma=3.0).astype(np.float32)
    bril_smooth = gaussian_filter1d(bril_n, sigma=2.0).astype(np.float32)

    # Beat / onset detection
    # Use high-resolution onset envelope (100 fps) for BPM estimation
    od_sr = 100
    od_hop = SR // od_sr
    od_n = len(audio) // od_hop
    od_env = np.zeros(od_n, dtype=np.float32)
    prev_e = 0.0
    for i in range(od_n):
        seg = audio[i * od_hop : (i + 1) * od_hop]
        e = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        od_env[i] = max(0.0, e - prev_e)
        prev_e = e
    od_env = gaussian_filter1d(od_env, sigma=1.2)
    # Autocorrelation for BPM in [70, 175]
    ac = np.correlate(od_env - np.mean(od_env), od_env - np.mean(od_env), mode="full")
    ac = ac[len(ac) // 2 :]
    lag_min = int(od_sr * 60.0 / 175.0)
    lag_max = int(od_sr * 60.0 / 70.0)
    best_lag = lag_min + int(np.argmax(ac[lag_min:lag_max]))
    bpm = 60.0 * od_sr / best_lag
    print(f"Estimated BPM: {bpm:.2f} (lag={best_lag})")

    # Detect pulse peaks on flux + bass transient
    pulse_raw = np.clip(0.55 * flux_n + 0.45 * np.maximum(0.0, bass_n - np.roll(bass_n, 1)), 0.0, 2.0)
    peaks, props = find_peaks(pulse_raw, distance=max(4, int(FPS * 60.0 / (bpm * 1.4))), prominence=0.12)
    beat_pulse = np.zeros(n_frames, dtype=np.float32)
    for pk in peaks:
        amp = min(1.0, float(pulse_raw[pk]))
        for d in range(14):
            if pk + d < n_frames:
                beat_pulse[pk + d] = max(beat_pulse[pk + d], amp * np.exp(-d * 0.35))

    # Cumulative energy curve for steady-forward travel / star drift acceleration
    cum_energy = np.cumsum(0.35 + 0.65 * energy_smooth) / FPS

    np.savez(
        OUT_NPZ,
        fps=FPS,
        duration=duration,
        n_frames=n_frames,
        bpm=bpm,
        rms=rms_n,
        sub_bass=sub_n,
        bass=bass_n,
        low_mid=lmid_n,
        vocal_mid=vmid_n,
        presence=pres_n,
        brilliance=bril_n,
        flux=flux_n,
        centroid=centroid,
        spectrum_32=spec32_n,
        energy_smooth=energy_smooth,
        energy_slow=energy_slow,
        bass_smooth=bass_smooth,
        vocal_smooth=vocal_smooth,
        bril_smooth=bril_smooth,
        beat_pulse=beat_pulse,
        cum_energy=cum_energy.astype(np.float32),
    )
    print(f"Saved features to {OUT_NPZ}")

    # Print structural map every 4 seconds + aligned lyrics
    lrc = parse_lrc(LRC_PATH)
    print("\n=== SONG ENERGY TIMELINE (every 4s) ===")
    for sec in range(0, int(duration) + 1, 4):
        f0 = min(n_frames - 1, sec * FPS)
        f1 = min(n_frames, (sec + 4) * FPS)
        e_avg = float(np.mean(rms_n[f0:f1]))
        b_avg = float(np.mean(bass_n[f0:f1]))
        v_avg = float(np.mean(vmid_n[f0:f1]))
        br_avg = float(np.mean(bril_n[f0:f1]))
        bar = "#" * int(e_avg * 30)
        ly = [t for (ts, t) in lrc if sec <= ts < sec + 4]
        ly_str = " | ".join(ly) if ly else ""
        print(f"{sec:3d}s ({sec//60}:{sec%60:02d}) E={e_avg:.2f} B={b_avg:.2f} V={v_avg:.2f} H={br_avg:.2f} |{bar:<30s}| {ly_str}")


if __name__ == "__main__":
    main()
