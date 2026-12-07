import subprocess, numpy as np, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
def _find(ext, env):
    import glob as _g
    if os.environ.get(env): return os.environ[env]
    for d in (ROOT, os.path.join(ROOT, "media"), os.path.dirname(ROOT)):
        fs = sorted(_g.glob(os.path.join(d, "*" + ext)))
        if fs: return fs[0]
    raise SystemExit(f"找不到 {ext} 文件：请放到 media/ 目录或设置环境变量 {env}")

SRC = _find(".flac", "MV_AUDIO")
SR = 22050
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
hop = 110  # ~200 Hz
win = 1024
n = (len(x) - win) // hop
idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
fr = x[idx] * np.hanning(win).astype(np.float32)
spec = np.abs(np.fft.rfft(fr, axis=1))
freqs = np.fft.rfftfreq(win, 1 / SR)
ls = np.log1p(spec * 20)
flux = np.maximum(0, np.diff(ls, axis=0, prepend=ls[:1])).sum(1)
lowm = freqs < 160
lflux = np.maximum(0, np.diff(ls[:, lowm], axis=0, prepend=ls[:1, lowm])).sum(1)
rate = SR / hop
def hp(a, k=int(rate)):
    return a - np.convolve(a, np.ones(k) / k, mode="same")
on = np.maximum(hp(flux), 0)
# tempo via autocorrelation
seg = on[int(10 * rate):int(130 * rate)]
seg = seg - seg.mean()
ac = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
lags = np.arange(len(ac))
bpms = 60 * rate / np.maximum(lags, 1)
m = (bpms > 70) & (bpms < 190)
best = lags[m][np.argmax(ac[m])]
# parabolic refine
y0, y1, y2 = ac[best - 1], ac[best], ac[best + 1]
off = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
period = (best + off) / rate
bpm = 60 / period
# fine search bpm & phase on whole song
times = np.arange(len(on)) / rate
best_score = -1
for b in np.linspace(bpm - 1.0, bpm + 1.0, 201):
    per = 60 / b
    for ph in np.linspace(0, per, 60, endpoint=False):
        bt = np.arange(ph, times[-1], per)
        ii = np.clip((bt * rate).astype(int), 0, len(on) - 1)
        s = on[ii].sum()
        if s > best_score:
            best_score, bb, bp = s, b, ph
print("autocorr bpm", bpm, "refined", bb, "phase", bp)
# kicks from low flux
lo = np.maximum(hp(lflux), 0)
thr = np.percentile(lo, 97)
kicks = []
last = -1
for i in range(1, len(lo) - 1):
    if lo[i] > thr and lo[i] >= lo[i - 1] and lo[i] >= lo[i + 1] and (i - last) / rate > 0.2:
        kicks.append(i / rate); last = i
print("kicks", len(kicks))
json.dump({"bpm": float(bb), "phase": float(bp), "kicks": kicks},
          open(os.path.join(ROOT, "beat.json"), "w"))
