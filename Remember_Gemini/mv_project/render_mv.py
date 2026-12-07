"""
Master 1080p 24fps GPU Music Video Renderer for:
  "Remember" — yuigot / 月見ヤチヨ (cv. 早見沙織) / 超かぐや姫！

100% procedural code & GLSL shaders via ModernGL + Pillow + NumPy + FFmpeg.
Zero AI image generation, zero external visual assets.

Usage:
  python render_mv.py --keyframes          # Render 20 keyframe PNGs + contact sheet (~3-5s)
  python render_mv.py --clip 48 56         # Render short test clip (48s..56s) with audio
  python render_mv.py --full               # Render full 3m52s 1080p24 MV MP4
"""
import os
import sys
import time
import argparse
import subprocess
import numpy as np
import moderngl
from PIL import Image

from timeline import AudioTimeline, WIDTH, HEIGHT, FPS, AUDIO_PATH, OUT_VIDEO_PATH
from art_assets import build_all_assets
from postfx import PostFXPipeline, FULLSCREEN_VS
from particles import ParticleRenderer
from typography import LyricTextureManager
from world_shaders_a import (
    WORLD_0_ROOM_NOTEBOOK,
    WORLD_1_TWILIGHT_TEARS,
    WORLD_2_CELESTIAL_DAWN,
    WORLD_3_RAIN_RAINBOW,
)
from world_shaders_b import (
    WORLD_4_BICYCLE_BLOOM,
    WORLD_5_PRISM_INTERLUDE,
    WORLD_6_HEARTBEAT_ASCENT,
)

WORLD_SOURCES = [
    ("world_0_room_notebook",    WORLD_0_ROOM_NOTEBOOK),
    ("world_1_twilight_tears",   WORLD_1_TWILIGHT_TEARS),
    ("world_2_celestial_dawn",   WORLD_2_CELESTIAL_DAWN),
    ("world_3_rain_rainbow",     WORLD_3_RAIN_RAINBOW),
    ("world_4_bicycle_bloom",    WORLD_4_BICYCLE_BLOOM),
    ("world_5_prism_interlude",  WORLD_5_PRISM_INTERLUDE),
    ("world_6_heartbeat_ascent", WORLD_6_HEARTBEAT_ASCENT),
]

PREVIEW_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview_frames")


class MVRenderer:
    def __init__(self, width=WIDTH, height=HEIGHT):
        self.w = width
        self.h = height
        self.ctx = moderngl.create_standalone_context()
        print(f"OpenGL: {self.ctx.info['GL_RENDERER']} ({self.ctx.info['GL_VERSION']})")

        self.timeline = AudioTimeline()

        t0 = time.time()
        print("Generating procedural anti-aliased art assets...")
        pil_assets = build_all_assets()
        self.textures = {}
        for name, img in pil_assets.items():
            rgba = img.convert("RGBA")
            tex = self.ctx.texture(rgba.size, 4, rgba.tobytes())
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            tex.repeat_x = False
            tex.repeat_y = False
            self.textures[name] = tex
        print(f"  Generated {len(self.textures)} procedural textures in {time.time() - t0:.2f}s")

        # Fullscreen quad VBO
        quad = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype="f4")
        self.vbo = self.ctx.buffer(quad)

        # Compile all 7 world shaders
        self.world_progs = []
        self.world_vaos = []
        for wname, fsrc in WORLD_SOURCES:
            try:
                prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=fsrc)
            except Exception as exc:
                print(f"SHADER COMPILE ERROR in {wname}:\n{exc}")
                raise
            vao = self.ctx.simple_vertex_array(prog, self.vbo, "in_pos")
            self.world_progs.append(prog)
            self.world_vaos.append(vao)
        print(f"  Compiled all {len(self.world_progs)} world shaders cleanly.")

        # Post-processing HDR bloom & ACES composite pipeline
        self.postfx = PostFXPipeline(self.ctx, width, height)

        # GPU-instanced 3D atmospheric particle system
        self.particles = ParticleRenderer(
            self.ctx,
            self.textures["sakura_petal"],
            self.textures["star_sprite"],
            self.textures["lantern_sprite"],
            self.textures["note_sprite"],
            count=380,
        )

        # Bilingual kinetic typography manager
        self.typography = LyricTextureManager(self.ctx)

    def _bind_world_textures(self, world_id, prog):
        def bind(uni_name, tex_key, unit):
            if uni_name in prog:
                self.textures[tex_key].use(unit)
                prog[uni_name].value = unit

        if world_id == 0:
            bind("u_tex_nb_base", "notebook_base", 0)
            bind("u_tex_nb_ink", "notebook_ink", 1)
            bind("u_tex_petal", "sakura_petal", 2)
        elif world_id == 2:
            bind("u_tex_astro_outer", "astrolabe_outer", 0)
            bind("u_tex_astro_inner", "astrolabe_inner", 1)
        elif world_id == 3:
            bind("u_tex_silhouette", "silhouette", 0)
        elif world_id == 4:
            bind("u_tex_bicycle", "bicycle_wheel", 0)
            bind("u_tex_petal", "sakura_petal", 1)
        elif world_id == 5:
            bind("u_tex_astro_inner", "astrolabe_inner", 0)
        elif world_id == 6:
            bind("u_tex_astro_outer", "astrolabe_outer", 0)

    def _render_world(self, world_id, target_fbo, st, local_t, local_prog, variant):
        prog = self.world_progs[world_id]
        vao = self.world_vaos[world_id]
        target_fbo.use()
        target_fbo.viewport = (0, 0, self.w, self.h)

        self._bind_world_textures(world_id, prog)

        def set_u(name, val):
            if name in prog:
                prog[name].value = val

        set_u("u_res", (float(self.w), float(self.h)))
        set_u("u_time", float(st["time"]))
        set_u("u_local_t", float(local_t))
        set_u("u_prog", float(local_prog))
        set_u("u_variant", float(variant))
        set_u("u_energy", float(st["energy"]))
        set_u("u_energy_slow", float(st["energy_slow"]))
        set_u("u_bass", float(st["bass"]))
        set_u("u_vocal", float(st["vocal"]))
        set_u("u_bril", float(st["brilliance"]))
        set_u("u_beat", float(st["beat"]))
        set_u("u_cum_e", float(st["cum_energy"]))
        set_u("u_breath", float(st["breath_in"]))
        if "u_spec" in prog:
            prog["u_spec"].write(st["spectrum"].astype("f4").tobytes())

        vao.render(moderngl.TRIANGLE_STRIP)

    def render_frame(self, frame_idx):
        st = self.timeline.get_frame_state(frame_idx)
        t = st["time"]

        # 1. Render active world into scene_b
        self._render_world(
            st["world_id"],
            self.postfx.fbo_scene_b,
            st,
            st["local_t"],
            st["local_prog"],
            st["variant"],
        )

        # 2. If crossfading from previous world, render outgoing world into scene_a and blend
        bf = st["blend_from"]
        if bf is not None:
            self._render_world(
                bf["world_id"],
                self.postfx.fbo_scene_a,
                st,
                bf["local_t"],
                bf["local_prog"],
                bf["variant"],
            )
            # Warm rose-gold transition bloom tint
            flash_col = (1.0, 0.92, 0.84) if st["scene_idx"] in (3, 9) else (0.96, 0.94, 1.0)
            self.postfx.blend_scenes(st["blend_alpha"], st["flash"], st["breath_in"], flash_col)
            src_tex = self.postfx.tex_blended
        elif st["flash"] > 0.002 or st["breath_in"] > 0.002:
            # Apply dramatic flash/breath envelope cleanly even without crossfade
            self.postfx.blend_scenes(1.0, st["flash"], st["breath_in"], (1.0, 0.93, 0.85))
            src_tex = self.postfx.tex_blended
        else:
            src_tex = self.postfx.tex_scene_b

        # 3. Render GPU-instanced 3D particles into HDR particle layer
        self.particles.render(
            self.postfx.fbo_particles,
            self.w,
            self.h,
            t,
            st["scene_idx"],
            st["local_prog"],
            st["energy"],
            st["beat"],
        )

        # 4. Update kinetic bilingual typography texture & reveal params
        ly_alpha, ly_blur, ly_sweep = self.typography.update_for_time(t)

        # Scene-tailored optical bloom & subtle CA tuning
        s_idx = st["scene_idx"]
        bloom_str = 0.52 if s_idx in (3, 6, 7, 9) else (0.44 if s_idx in (2, 5, 8) else 0.36)
        bloom_thr = 0.78 if s_idx in (3, 6, 7, 9) else 0.85
        ca_str = 1.15 if s_idx in (3, 6, 9) else 0.65

        # 5. Multi-scale HDR Bloom + ACES + Particles + Typography + 24fps Film Grain
        self.postfx.run_bloom_and_composite(
            source_tex=src_tex,
            lyric_tex=self.typography.tex,
            time_s=t,
            beat=st["beat"],
            energy=st["energy"],
            master_fade=st["master_fade"],
            lyric_alpha=ly_alpha,
            lyric_blur=ly_blur,
            lyric_sweep=ly_sweep,
            bloom_threshold=bloom_thr,
            bloom_strength=bloom_str,
            ca_strength=ca_str,
        )

        # Read 8-bit RGB frame from final FBO
        return self.postfx.fbo_final.read(components=3)

    def render_keyframes(self):
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        # 20 rich moments covering every single scene, visual reveal, and typography style!
        sample_times = [
            (3.2,   "01_overture_title"),
            (11.0,  "02_room_notebook"),
            (19.5,  "03_room_piano_pancakes"),
            (31.0,  "04_twilight_storybook"),
            (41.0,  "05_twilight_tears_vertical"),
            (50.6,  "06_pre_chorus_teardrop"),
            (54.0,  "07_chorus1_sunset_astrolabe"),
            (69.5,  "08_chorus1_dawn_stars"),
            (81.5,  "09_rain_silhouette"),
            (93.5,  "10_puddle_double_rainbow"),
            (100.5, "11_bicycle_wheel"),
            (107.0, "12_watered_sakura_bloom"),
            (117.5, "13_summer_sky_petals"),
            (127.0, "14_prism_interlude"),
            (136.0, "15_bridge_heartbeat"),
            (151.5, "16_bridge_lalala_lanterns"),
            (163.0, "17_ascent_clouds"),
            (175.0, "18_ascent_supermoon_aurora"),
            (189.0, "19_finale_apotheosis"),
            (221.0, "20_outro_notebook_petal"),
        ]

        thumbs = []
        t0 = time.time()
        for ts, label in sample_times:
            f_idx = int(round(ts * FPS))
            raw = self.render_frame(f_idx)
            img = Image.frombytes("RGB", (self.w, self.h), raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            out_path = os.path.join(PREVIEW_DIR, f"{label}.png")
            img.save(out_path)
            thumbs.append(img.resize((480, 270), Image.Resampling.LANCZOS))
            print(f"  Rendered {label} (t={ts:.1f}s)")

        # Build 4x5 contact sheet (1920x1350) for instant global visual inspection
        sheet = Image.new("RGB", (480 * 4, 270 * 5))
        for i, th in enumerate(thumbs):
            r, c = divmod(i, 4)
            sheet.paste(th, (c * 480, r * 270))
        sheet_path = os.path.join(PREVIEW_DIR, "contact_sheet.png")
        sheet.save(sheet_path)
        print(f"Rendered {len(sample_times)} keyframes + contact sheet in {time.time() - t0:.2f}s -> {sheet_path}")

    def render_video(self, out_path, start_s=0.0, end_s=None):
        total_dur = self.timeline.duration
        if end_s is None:
            end_s = total_dur
        f_start = max(0, int(round(start_s * FPS)))
        f_end = min(self.timeline.n_frames, int(round(end_s * FPS)))
        n_to_render = f_end - f_start
        print(f"Rendering {n_to_render} frames ({start_s:.2f}s -> {end_s:.2f}s) @ {self.w}x{self.h} {FPS}fps -> {out_path}")

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{self.w}x{self.h}", "-r", str(FPS),
            "-i", "pipe:0",
            "-ss", f"{start_s:.3f}", "-i", AUDIO_PATH,
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", "vflip",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p",
            "-x264-params", "aq-mode=3:deblock=-1,-1",
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-movflags", "+faststart",
            "-shortest",
            out_path,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        try:
            for k, f_idx in enumerate(range(f_start, f_end)):
                raw = self.render_frame(f_idx)
                proc.stdin.write(raw)
                if (k + 1) % 240 == 0 or (k + 1) == n_to_render:
                    el = time.time() - t0
                    fps_cur = (k + 1) / max(0.001, el)
                    eta = (n_to_render - (k + 1)) / max(0.001, fps_cur)
                    pct = 100.0 * (k + 1) / n_to_render
                    print(f"  [{pct:5.1f}%] Frame {k+1}/{n_to_render} ({fps_cur:5.1f} fps, ETA {eta:5.1f}s)", flush=True)
        finally:
            if proc.stdin:
                proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with status {ret}")
        print(f"DONE! Total render+encode time: {time.time() - t0:.1f}s -> {out_path}")

    def release(self):
        self.ctx.release()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyframes", action="store_true", help="Render 20 keyframe PNGs + contact sheet")
    parser.add_argument("--clip", nargs=2, type=float, metavar=("START", "END"), help="Render preview MP4 clip")
    parser.add_argument("--full", action="store_true", help="Render full 1080p24 MV")
    args = parser.parse_args()

    renderer = MVRenderer()
    try:
        if args.keyframes:
            renderer.render_keyframes()
        elif args.clip:
            clip_path = os.path.join(PREVIEW_DIR, f"preview_{int(args.clip[0])}_{int(args.clip[1])}.mp4")
            os.makedirs(PREVIEW_DIR, exist_ok=True)
            renderer.render_video(clip_path, start_s=args.clip[0], end_s=args.clip[1])
        elif args.full:
            renderer.render_video(OUT_VIDEO_PATH)
        else:
            renderer.render_keyframes()
    finally:
        renderer.release()


if __name__ == "__main__":
    main()
