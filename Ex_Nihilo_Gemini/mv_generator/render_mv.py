"""
Master Renderer & Preview Generator for 《无中生有 Ex Nihilo》 Digital Pixel MV.
Usage:
  python render_mv.py --preview            # Render 16-frame contact sheet + sprite sheet
  python render_mv.py --render --fps 30    # Full parallel render to 1920x1080 MP4 w/ audio
  python render_mv.py --render --fps 60    # Ultra-smooth 60fps 1920x1080 MP4 w/ audio
"""
import os
import sys
import time
import shutil
import argparse
import subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_analyzer import analyze_audio, parse_lrc
from pixel_core import W, H
from sprites import SPRITES, draw_magician, draw_marionette
from scenes import render_frame

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MP3 = os.path.join(WORKSPACE, "HOYO-MiX,當山みれい - 无中生有 Ex Nihilo.mp3")
DEFAULT_LRC = os.path.join(WORKSPACE, "HOYO-MiX,當山みれい - 无中生有 Ex Nihilo.lrc")
DEFAULT_OUT = os.path.join(WORKSPACE, "无中生有 Ex Nihilo - Digital Pixel MV.mp4")


def render_preview(out_dir, mp3_path=DEFAULT_MP3, lrc_path=DEFAULT_LRC):
    os.makedirs(out_dir, exist_ok=True)
    print("Analyzing audio & parsing LRC...")
    intro_cr, outro_cr, lyrics = parse_lrc(lrc_path)
    audio = analyze_audio(mp3_path, fps=30)

    # 1. Sprite & Character Showcase Sheet
    spr_buf = np.full((H, W, 3), [18, 10, 34], dtype=np.uint8)
    from pixel_core import blit_sprite
    draw_magician(spr_buf, 75, 110, 1.2, 0.7, scale=1.8, pose="dance")
    draw_magician(spr_buf, 175, 110, 2.5, 0.5, scale=1.8, pose="cast", expr="wink")
    draw_marionette(spr_buf, 285, 110, 1.0, 0.4, scale=1.8, awake=0.0, strings_alpha=1.0)
    draw_marionette(spr_buf, 395, 110, 1.8, 0.8, scale=1.8, awake=1.0, strings_alpha=0.0)
    prop_keys = [
        "mask_smile", "mask_wink", "card_diamond", "card_heart", "card_spade", "card_back",
        "cupcake", "macaron_pink", "macaron_cyan", "star_candy", "trumpet", "saxophone",
        "crown", "chess_queen", "butterfly_open", "music_note"
    ]
    for idx, k in enumerate(prop_keys):
        px = 26 + (idx % 8) * 58
        py = 198 + (idx // 8) * 46
        blit_sprite(spr_buf, SPRITES[k], px, py, scale_x=1.5, scale_y=1.5)
    Image.fromarray(spr_buf).resize((W * 3, H * 3), Image.NEAREST).save(
        os.path.join(out_dir, "sprite_showcase.png")
    )

    # 2. 16 Iconic Keyframes across all 13 Acts!
    sample_times = [
        6.2,    # Act 01: Title Genesis
        14.5,   # Act 02: Carnival Express Mode-7 Surfing
        26.5,   # Act 03A: Waking to Fire
        33.2,   # Act 03B: Diagonal Rainbow Paint Wave
        44.8,   # Act 04: Sugar Sky & Reversed Clock
        55.2,   # Act 05A: Ba Ee Ya Pop-Art Split-Screen
        64.2,   # Act 05B: IT'S TIME TO LIGHT UP!
        77.5,   # Act 06: Chorus 1 Spiral Galaxy & Fireworks
        86.5,   # Act 07: Elation_OS Brass Symphony
        101.8,  # Act 08: Velvet Theater & Hanging Marionette
        112.5,  # Act 09: 3D Raycasted Vortex Tunnel
        130.6,  # Act 10: Awakened Marionette & Star Collision Shatter
        151.0,  # Act 11A: 16-Bit Cyber-Parade Rooftop Run
        160.2,  # Act 11B: The Silent Breath (Genesis Orb)
        171.5,  # Act 12A: Grand Sky-Castle & Cosmic Carousel
        186.5,  # Act 12B: Prismatic Aurora Hyper-Finale
        202.0,  # Act 13A: Theatrical Bow Curtain Call
        210.0,  # Act 13B: Closed Velvet Curtain Credits Roll
    ]

    buf = np.zeros((H, W, 3), dtype=np.uint8)
    thumbs = []
    t0 = time.perf_counter()
    for idx, ts in enumerate(sample_times):
        f_idx = min(audio["n_frames"] - 1, int(ts * 30))
        render_frame(buf, f_idx, audio, lyrics, intro_cr, outro_cr)
        im = Image.fromarray(buf.copy())
        thumbs.append((ts, im))
        # Also save a few individual 2x frames for close inspection
        if idx in (0, 1, 3, 7, 9, 11, 14, 15, 16):
            im.resize((W * 2, H * 2), Image.NEAREST).save(
                os.path.join(out_dir, f"key_{idx:02d}_{int(ts)}s.png")
            )
    dt = time.perf_counter() - t0
    print(f"Rendered {len(sample_times)} preview frames (incl. JIT warmup) in {dt:.2f}s")

    # Save 3x6 Contact Sheet (1440 x 1620)
    cols, rows = 3, 6
    sheet = Image.new("RGB", (W * cols, H * rows), (0, 0, 0))
    for i, (_, im) in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im, (c * W, r * H))
    sheet_path = os.path.join(out_dir, "contact_sheet_18.png")
    sheet.save(sheet_path)
    print(f"Saved preview contact sheet -> {sheet_path}")

    # Benchmark pure steady-state render FPS across 60 frames
    t_b0 = time.perf_counter()
    for k in range(60):
        render_frame(buf, 2200 + k, audio, lyrics, intro_cr, outro_cr)
    t_b1 = time.perf_counter()
    print(f"Steady-state single-process render speed: {60.0 / (t_b1 - t_b0):.1f} fps")


# ---------------------------------------------------------------------------
# PARALLEL CHUNK WORKER FOR BLAZING FAST FULL-HD 1920x1080 RENDERING
# ---------------------------------------------------------------------------
def _render_chunk_worker(args):
    chunk_idx, f_start, f_end, fps, chunk_mp4, audio_npz, lrc_path = args
    # Load shared precomputed audio arrays from disk
    data = np.load(audio_npz)
    audio = {k: data[k] for k in data.files}
    audio["n_frames"] = int(audio["n_frames"])
    intro_cr, outro_cr, lyrics = parse_lrc(lrc_path)

    # Pipe crisp 480x270 RGB24 straight to ffmpeg -> exact 4x nearest-neighbor 1920x1080 H.264!
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
        "-i", "-",
        "-vf", "scale=1920:1080:flags=neighbor",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        chunk_mp4
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    buf = np.zeros((H, W, 3), dtype=np.uint8)
    for f in range(f_start, f_end):
        render_frame(buf, f, audio, lyrics, intro_cr, outro_cr)
        proc.stdin.write(buf.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg chunk {chunk_idx} failed with code {ret}")
    return chunk_idx, f_end - f_start


def render_full_mv(fps=24, workers=10, mp3_path=DEFAULT_MP3, lrc_path=DEFAULT_LRC, out_mp4=DEFAULT_OUT):
    t_all = time.perf_counter()
    print(f"=== Rendering Full 1080p Digital Pixel MV @ {fps} FPS ({workers} parallel workers) ===")
    audio = analyze_audio(mp3_path, fps=fps)
    n_frames = audio["n_frames"]
    print(f"Audio duration: {audio['duration']:.2f}s -> {n_frames} frames total.")

    tmp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_build_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    audio_npz = os.path.join(tmp_dir, "audio_features.npz")
    np.savez(
        audio_npz,
        n_frames=np.array(n_frames),
        times=audio["times"],
        rms=audio["rms"],
        bass=audio["bass"],
        mid=audio["mid"],
        high=audio["high"],
        onset=audio["onset"],
        beat_pulse=audio["beat_pulse"],
        spectrum=audio["spectrum"],
        waveform=audio["waveform"],
    )

    # Split into evenly sized chunks
    n_chunks = workers
    chunk_size = (n_frames + n_chunks - 1) // n_chunks
    jobs = []
    chunk_files = []
    for c in range(n_chunks):
        f0 = c * chunk_size
        f1 = min(n_frames, (c + 1) * chunk_size)
        if f0 >= f1:
            continue
        cmp4 = os.path.join(tmp_dir, f"chunk_{c:02d}.mp4")
        chunk_files.append(cmp4)
        jobs.append((c, f0, f1, fps, cmp4, audio_npz, lrc_path))

    done_frames = 0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for cid, cnt in ex.map(_render_chunk_worker, jobs):
            done_frames += cnt
            print(f"  [Chunk {cid:02d} done] {done_frames}/{n_frames} frames ({done_frames*100.0/n_frames:.1f}%)")

    # Concatenate lossless video chunks & mux with original audio (AAC 320k for universal MP4 playback)
    concat_txt = os.path.join(tmp_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as cf:
        for p in chunk_files:
            cf.write(f"file '{p.replace(os.sep, '/')}'\n")

    print("Concatenating chunks & muxing audio into final 1080p MP4...")
    mux_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-i", mp3_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4
    ]
    subprocess.run(mux_cmd, check=True)

    # Cleanup temporary build chunks
    shutil.rmtree(tmp_dir, ignore_errors=True)
    dt_all = time.perf_counter() - t_all
    sz_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"=== COMPLETE! {out_mp4} ({sz_mb:.1f} MB) rendered in {dt_all:.1f}s ===")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Digital Pixel-Art MV Generator for Ex Nihilo")
    ap.add_argument("--preview", action="store_true", help="Render sprite showcase & 18-scene contact sheet")
    ap.add_argument("--preview-dir", type=str, default=os.path.join(WORKSPACE, "preview_out"))
    ap.add_argument("--render", action="store_true", help="Render full 1080p MP4 muxed with audio")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--mp3", type=str, default=DEFAULT_MP3)
    ap.add_argument("--lrc", type=str, default=DEFAULT_LRC)
    ap.add_argument("--out", type=str, default=DEFAULT_OUT)
    args = ap.parse_args()

    if args.render:
        render_full_mv(fps=args.fps, workers=args.workers, mp3_path=args.mp3, lrc_path=args.lrc, out_mp4=args.out)
    else:
        render_preview(args.preview_dir, mp3_path=args.mp3, lrc_path=args.lrc)
