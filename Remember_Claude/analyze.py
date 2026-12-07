import subprocess, numpy as np, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
def _find(ext, env):
    import glob as _g
    if os.environ.get(env): return os.environ[env]
    for d in (ROOT, os.path.join(ROOT, "media"), os.path.dirname(ROOT)):
        fs = sorted(_g.glob(os.path.join(d, "*" + ext)))
        if fs: return fs[0]
    raise SystemExit(f"找不到 {ext} 文件：请放到 media/ 目录或设置环境变量 {env}")
import sys
SRC = _find(".flac", "MV_AUDIO")
SR = 22050
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
FPS = 24
hop = SR // FPS  # ~918
n = len(x) // hop
win = 2048
pad = np.pad(x, (win // 2, win))
frames = np.stack([pad[i * hop:i * hop + win] for i in range(n)])
w = np.hanning(win).astype(np.float32)
spec = np.abs(np.fft.rfft(frames * w, axis=1))
freqs = np.fft.rfftfreq(win, 1 / SR)
def band(lo, hi):
    m = (freqs >= lo) & (freqs < hi)
    return np.sqrt((spec[:, m] ** 2).mean(1))
rms = np.sqrt((frames ** 2).mean(1))
bass = band(20, 150); mid = band(150, 2000); high = band(2000, 10000)
logspec = np.log1p(spec * 10)
flux = np.maximum(0, np.diff(logspec, axis=0, prepend=logspec[:1])).sum(1)
def norm(a, p=98):
    a = a / (np.percentile(a, p) + 1e-9)
    return np.clip(a, 0, 1.5)
def smooth(a, k):
    kk = np.ones(k) / k
    return np.convolve(a, kk, mode="same")
out = {"fps": FPS, "n": int(n),
       "rms": norm(rms).round(4).tolist(),
       "bass": norm(bass).round(4).tolist(),
       "mid": norm(mid).round(4).tolist(),
       "high": norm(high).round(4).tolist(),
       "flux": norm(flux - smooth(flux, 24)).round(4).tolist(),
       "env": norm(smooth(rms, 48)).round(4).tolist()}
json.dump(out, open(os.path.join(ROOT, "audio.json"), "w"))
env = np.array(out["env"])
for s in range(0, int(n / FPS), 2):
    seg = slice(s * FPS, (s + 2) * FPS)
    e = env[seg].mean(); b = np.array(out["bass"])[seg].mean(); h = np.array(out["high"])[seg].mean()
    print(f"{s:4d}s {s//60}:{s%60:02d} env {e:.2f} {'#'*int(e*40):40s} bass {b:.2f} high {h:.2f}")
