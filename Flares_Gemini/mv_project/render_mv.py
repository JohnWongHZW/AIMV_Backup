"""Main renderer for 《耀斑》(Flares of the Blazing Sun) 1080p 24fps Pixel-Digital MV.
Usage:
  python mv_project/render_mv.py --preview   # Render 27 1080p keyframes (3 contact sheets)
  python mv_project/render_mv.py --full      # Render complete 5129-frame 1080p 24fps MP4 with audio
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from audio_sync import extract_audio_features, FPS
from gpu_pipeline import GPURenderer, OUT_W, OUT_H
from hud_typography import TypographyHUD
from storyboard import compose_frame

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAC_PATH = os.path.join(ROOT_DIR, "耀斑 - HOYO-MiX,YMIR.flac")
CACHE_PATH = os.path.join(ROOT_DIR, "mv_project", "cache", "audio_features.npz")
PREVIEW_DIR = os.path.join(ROOT_DIR, "mv_project", "previews")
OUT_MP4 = os.path.join(ROOT_DIR, "耀斑_PixelDigital_MV_1080p24fps.mp4")

PREVIEW_SHOTS = [
    # Sheet 1: S01 -> S12
    ("01_s01_boot_bin",        3.2),
    ("02_s02_aedes_burn",      5.8),
    ("03_s03_okhema_kephale",  9.4),
    ("04_s04_eye_cutin",      13.9),
    ("05_s06_aglaea_threads", 19.2),
    ("06_s07_heavens_fall",   23.4),
    ("07_s10_flamereaver",    32.2),
    ("08_s12_mask_reveal",    39.4),
    ("09_s14_chrysos_mem",    45.8),
    # Sheet 2: S15 -> S28
    ("10_s15_coreflames_in",  48.6),
    ("11_s17_icarus_rise",    55.0),
    ("12_s18_invert_gravity", 58.4),
    ("13_s20_scepter_anaxa",  66.4),
    ("14_s21_mydei_warforge", 69.0),
    ("15_s22_zephyro_enter",  72.8),
    ("16_s23_zephyro_duel",   76.8),
    ("17_s26_sword_mountain",102.2),
    ("18_s27_cyrene_shard",  121.6),
    # Sheet 3: S28 -> S34
    ("19_s28_castorice_but", 128.4),
    ("20_s30_chains_break",  148.2),
    ("21_s31_galactic_met",  154.2),
    ("22_s32_nanook_clash",  163.8),
    ("23_s33_hit1_scar",     167.2),
    ("24_s33_hit2_blood",    171.5),
    ("25_s33_hit5_12heirs",  180.6),
    ("26_s33_hit7_gaze",     187.8),
    ("27_s34_dawn_express",  203.2),
]

_W_FEATS = None
_W_HUD = None


def _init_worker(cache_path: str):
    global _W_FEATS, _W_HUD
    data = np.load(cache_path)
    _W_FEATS = {k: data[k] for k in data.files}
    _W_HUD = TypographyHUD()


def _prep_cpu_frame(frame_idx: int):
    t = float(_W_FEATS["times"][frame_idx])
    kick = float(_W_FEATS["kick"][frame_idx])
    snare = float(_W_FEATS["snare"][frame_idx])
    spec16 = _W_FEATS["spec16"][frame_idx]

    sprites_rgba, cfg = compose_frame(frame_idx, _W_FEATS)
    hud_rgba = _W_HUD.render_hud(
        t=t,
        act_name=cfg["act_name"],
        spec16=spec16,
        kick=kick,
        snare=snare,
        hud_alpha=cfg["hud_alpha"],
        cycle_text=cfg["cycle_text"],
        accent=cfg["accent"],
        lore_tag=cfg.get("lore_tag", ""),
    )
    return frame_idx, sprites_rgba, hud_rgba, cfg


def _gpu_finish(frame_idx: int, sprites_rgba, hud_rgba, cfg, feats: dict, gpu: GPURenderer) -> bytes:
    t = float(feats["times"][frame_idx])
    energy = float(feats["rms_smooth"][frame_idx])
    kick = float(feats["kick"][frame_idx])
    snare = float(feats["snare"][frame_idx])
    return gpu.render_frame(
        t=t,
        mode=cfg["mode"],
        sprites_rgba=sprites_rgba,
        hud_rgba=hud_rgba,
        energy=energy,
        kick=kick,
        snare=snare,
        p1=cfg["p1"],
        p2=cfg["p2"],
        p3=cfg["p3"],
        cam=cfg["cam"],
        glitch=cfg["glitch"],
        impact_frame=cfg["impact_frame"],
        flash=cfg["flash"],
        shake=cfg["shake"],
        zoom=cfg["zoom"],
        chroma=cfg["chroma"],
        bloom_amt=cfg["bloom_amt"],
        crt_amt=cfg["crt_amt"],
        fade=cfg["fade"],
        invert_y=cfg.get("invert_y", 0.0),
    )


def render_single_frame(frame_idx: int, feats: dict, gpu: GPURenderer, hud: TypographyHUD) -> bytes:
    t = float(feats["times"][frame_idx])
    kick = float(feats["kick"][frame_idx])
    snare = float(feats["snare"][frame_idx])
    spec16 = feats["spec16"][frame_idx]
    sprites_rgba, cfg = compose_frame(frame_idx, feats)
    hud_rgba = hud.render_hud(
        t=t,
        act_name=cfg["act_name"],
        spec16=spec16,
        kick=kick,
        snare=snare,
        hud_alpha=cfg["hud_alpha"],
        cycle_text=cfg["cycle_text"],
        accent=cfg["accent"],
        lore_tag=cfg.get("lore_tag", ""),
    )
    return _gpu_finish(frame_idx, sprites_rgba, hud_rgba, cfg, feats, gpu)


def run_preview(audio_path: str = FLAC_PATH):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    feats = extract_audio_features(audio_path, CACHE_PATH)
    n_frames = int(feats["n_frames"])
    gpu = GPURenderer()
    hud = TypographyHUD()

    t0 = time.perf_counter()
    render_time = 0.0
    thumbs = []
    for name, sec in PREVIEW_SHOTS:
        fidx = min(n_frames - 1, max(0, int(round(sec * FPS))))
        rt0 = time.perf_counter()
        raw = render_single_frame(fidx, feats, gpu, hud)
        render_time += time.perf_counter() - rt0
        img = Image.frombytes("RGB", (OUT_W, OUT_H), raw)
        out_p = os.path.join(PREVIEW_DIR, f"{name}.png")
        img.save(out_p, compress_level=4)
        thumbs.append((name, img.resize((640, 360), Image.Resampling.LANCZOS)))
        print(f"Saved preview {name} (t={sec:.2f}s, frame={fidx})")

    dt = time.perf_counter() - t0
    print(f"Pure render: {len(PREVIEW_SHOTS)} frames in {render_time:.2f}s ({len(PREVIEW_SHOTS)/render_time:.2f} fps) | total: {dt:.2f}s")

    for sheet_idx in range(3):
        sheet = Image.new("RGB", (1920, 1080), (6, 4, 12))
        chunk = thumbs[sheet_idx * 9:(sheet_idx + 1) * 9]
        for k, (name, th) in enumerate(chunk):
            r, c = divmod(k, 3)
            sheet.paste(th, (c * 640, r * 360))
        sp = os.path.join(PREVIEW_DIR, f"contact_sheet_{sheet_idx + 1}.jpg")
        sheet.save(sp, quality=92)
        print(f"Saved contact sheet: {sp}")

    gpu.close()


def run_full(workers: int = 6, audio_path: str = FLAC_PATH, out_mp4: str = OUT_MP4, crf: int = 15):
    feats = extract_audio_features(audio_path, CACHE_PATH)
    n_frames = int(feats["n_frames"])
    gpu = GPURenderer()

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
        "-i", "-",
        "-i", audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        out_mp4,
    ]
    print(f"Launching 1080p 24fps render ({n_frames} frames, {workers} workers, crf={crf}) -> {out_mp4}", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    t0 = time.perf_counter()
    done = 0
    try:
        batch_size = 48
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(CACHE_PATH,)) as ex:
            for b0 in range(0, n_frames, batch_size):
                b1 = min(n_frames, b0 + batch_size)
                for fidx, sp_rgba, hud_rgba, cfg in ex.map(_prep_cpu_frame, range(b0, b1)):
                    raw = _gpu_finish(fidx, sp_rgba, hud_rgba, cfg, feats, gpu)
                    proc.stdin.write(raw)
                    done += 1
                if done % 240 == 0 or done == n_frames:
                    elapsed = time.perf_counter() - t0
                    fps_eff = done / max(1e-3, elapsed)
                    eta = (n_frames - done) / max(1e-3, fps_eff)
                    print(f"[{done:4d}/{n_frames}] {100.0*done/n_frames:5.1f}% | {fps_eff:5.1f} fps | elapsed {elapsed:5.1f}s | ETA {eta:5.1f}s", flush=True)
    finally:
        proc.stdin.close()
        ret = proc.wait()
        gpu.close()

    if ret != 0:
        raise RuntimeError(f"FFmpeg exited with status {ret}")
    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"SUCCESS! Rendered {out_mp4} ({size_mb:.2f} MB) in {time.perf_counter() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Render 《耀斑》 Pixel-Digital MV (1080p 24fps)")
    ap.add_argument("--preview", action="store_true", help="Render 27 1080p keyframes & 3 contact sheets")
    ap.add_argument("--full", action="store_true", help="Render full 5129-frame 1080p 24fps MP4")
    ap.add_argument("--workers", type=int, default=6, help="Number of CPU worker processes (default: 6)")
    ap.add_argument("--audio", type=str, default=FLAC_PATH, help="Path to source audio file (.flac/.wav/.mp3)")
    ap.add_argument("--out", type=str, default=OUT_MP4, help="Output MP4 path")
    ap.add_argument("--crf", type=int, default=15, help="x264 CRF quality (15=master crisp, 19=web compact)")
    args = ap.parse_args()
    if args.full:
        run_full(workers=args.workers, audio_path=args.audio, out_mp4=args.out, crf=args.crf)
    else:
        run_preview(audio_path=args.audio)
