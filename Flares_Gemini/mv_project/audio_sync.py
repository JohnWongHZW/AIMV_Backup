"""Audio analysis and 24fps beat/spectrum/onset extraction for 《耀斑》 MV."""
import os
import subprocess
import numpy as np
from scipy.signal import stft
from scipy.ndimage import gaussian_filter1d

FPS = 24
SR = 24000
HOP = SR // FPS  # Exact 1000 samples per 24fps frame


def extract_audio_features(flac_path: str, cache_path: str) -> dict:
    if os.path.exists(cache_path):
        data = np.load(cache_path)
        return {k: data[k] for k in data.files}

    cmd = [
        "ffmpeg", "-v", "error",
        "-i", flac_path,
        "-map", "0:a:0",
        "-ac", "1", "-ar", str(SR),
        "-f", "f32le", "-"
    ]
    raw = subprocess.check_output(cmd)
    y = np.frombuffer(raw, dtype=np.float32)
    duration = len(y) / SR
    n_frames = int(np.ceil(duration * FPS))

    # Pad to exact multiple of HOP
    target_len = n_frames * HOP
    if len(y) < target_len:
        y = np.pad(y, (0, target_len - len(y)))

    # STFT aligned to 24fps frames
    f, t_stft, Zxx = stft(y, fs=SR, nperseg=2048, noverlap=2048 - HOP, boundary="zeros")
    mag = np.abs(Zxx)[:, :n_frames]

    def band_energy(lo, hi):
        mask = (f >= lo) & (f < hi)
        if not np.any(mask):
            return np.zeros(n_frames, dtype=np.float32)
        e = np.sqrt(np.mean(mag[mask] ** 2, axis=0)).astype(np.float32)
        p98 = np.percentile(e, 98.5) + 1e-8
        return np.clip(e / p98, 0.0, 1.5)

    sub = band_energy(20, 95)        # Kick & bass drops
    bass = band_energy(95, 280)      # Bass guitar & rhythm chug
    mid = band_energy(280, 2200)     # Vocals & guitars
    high = band_energy(2200, 6500)   # Snare crack & screams
    air = band_energy(6500, 11800)   # Cymbals & shimmer
    rms = band_energy(20, 11800)

    # Smooth energy envelopes
    rms_smooth = gaussian_filter1d(rms, sigma=3.0).astype(np.float32)
    bass_smooth = gaussian_filter1d(sub, sigma=1.8).astype(np.float32)

    # Spectral flux onset detector (transients for camera shake, glitch, flash)
    log_mag = np.log1p(mag * 45.0)
    flux = np.zeros(n_frames, dtype=np.float32)
    flux[1:] = np.mean(np.maximum(0.0, log_mag[:, 1:] - log_mag[:, :-1]), axis=0)
    # Kick flux (low-end punch)
    low_mask = (f >= 25) & (f < 160)
    kick_flux = np.zeros(n_frames, dtype=np.float32)
    kick_flux[1:] = np.mean(np.maximum(0.0, log_mag[low_mask, 1:] - log_mag[low_mask, :-1]), axis=0)
    # Snare/high flux
    hi_mask = (f >= 1800) & (f < 7500)
    snare_flux = np.zeros(n_frames, dtype=np.float32)
    snare_flux[1:] = np.mean(np.maximum(0.0, log_mag[hi_mask, 1:] - log_mag[hi_mask, :-1]), axis=0)

    def norm_impulse(arr, decay=0.68):
        p97 = np.percentile(arr, 97.5) + 1e-8
        x = np.clip(arr / p97, 0.0, 1.5)
        # Fast attack, smooth exponential decay for crisp visual bounce
        out = np.zeros_like(x)
        v = 0.0
        for i in range(len(x)):
            if x[i] > v:
                v = float(x[i])
            else:
                v *= decay
            out[i] = v
        return np.clip(out, 0.0, 1.2).astype(np.float32)

    onset = norm_impulse(flux, decay=0.62)
    kick = norm_impulse(kick_flux, decay=0.65)
    snare = norm_impulse(snare_flux, decay=0.58)

    # 16 logarithmic spectrum bars per frame for pixel digital equalizer
    edges = np.geomspace(35, 11000, 17)
    spec16 = np.zeros((n_frames, 16), dtype=np.float32)
    for b in range(16):
        m = (f >= edges[b]) & (f < edges[b + 1])
        if np.any(m):
            v = np.sqrt(np.mean(mag[m] ** 2, axis=0))
            spec16[:, b] = np.log1p(v * 60.0)
    spec16 /= (np.percentile(spec16, 99.0) + 1e-8)
    spec16 = np.clip(spec16, 0.0, 1.0).astype(np.float32)
    # Temporal smoothing on bars (fast rise, medium fall)
    for b in range(16):
        v = 0.0
        for i in range(n_frames):
            if spec16[i, b] > v:
                v = 0.75 * spec16[i, b] + 0.25 * v
            else:
                v = 0.28 * spec16[i, b] + 0.72 * v
            spec16[i, b] = v

    # Beat grid (146.34 BPM, beat period = 0.410s, anchor at 8.00s drop)
    times = (np.arange(n_frames, dtype=np.float32) / FPS)
    beat_period = 60.0 / 146.3415
    beat_phase = ((times - 8.00) / beat_period) % 1.0
    beat_pulse = np.exp(-beat_phase * 5.5).astype(np.float32)
    # Gate beat_pulse by music energy so quiet sections don't artificially throb
    beat_pulse *= np.clip(rms_smooth * 1.8, 0.05, 1.0)

    # 64-sample waveform strip per frame for digital oscilloscope
    wave64 = np.zeros((n_frames, 64), dtype=np.float32)
    for i in range(n_frames):
        seg = y[i * HOP:(i + 1) * HOP]
        idx = np.linspace(0, len(seg) - 1, 64).astype(int)
        wave64[i] = seg[idx]

    feats = {
        "n_frames": np.array(n_frames, dtype=np.int32),
        "duration": np.array(duration, dtype=np.float32),
        "times": times,
        "sub": sub,
        "bass": bass,
        "mid": mid,
        "high": high,
        "air": air,
        "rms": rms,
        "rms_smooth": rms_smooth,
        "bass_smooth": bass_smooth,
        "onset": onset,
        "kick": kick,
        "snare": snare,
        "beat_phase": beat_phase.astype(np.float32),
        "beat_pulse": beat_pulse,
        "spec16": spec16,
        "wave64": wave64,
    }
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    np.savez_compressed(cache_path, **feats)
    return feats


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    feats = extract_audio_features(
        os.path.join(root, "耀斑 - HOYO-MiX,YMIR.flac"),
        os.path.join(root, "mv_project", "cache", "audio_features.npz"),
    )
    print(f"Extracted {int(feats['n_frames'])} frames ({float(feats['duration']):.3f}s)")
    print("Peak kick:", feats["kick"].max(), "Peak onset:", feats["onset"].max())
