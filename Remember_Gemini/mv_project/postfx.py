"""
Multi-pass HDR Post-Processing & Scene Compositor in ModernGL.
Includes:
  - Fixed per-FBO viewport management (zero stale buffer ghosting!)
  - Seamless HDR scene transition & organic light-bloom crossfade
  - 4-level Separable Gaussian HDR Bloom ("Pro-Mist" Anime Glow)
  - Subtle audio-reactive edge chromatic aberration
  - Calibrated Cinema Tone Mapping (deep velvety darks + buttery sunlit highlights!)
  - 24fps Dithered Organic Film Grain (zero sky banding)
"""
import numpy as np
import moderngl

FULLSCREEN_VS = """
#version 330
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

BLEND_FS = """
#version 330
in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_tex_a;
uniform sampler2D u_tex_b;
uniform float u_alpha;       // 0 = A, 1 = B
uniform float u_flash;       // dramatic transition bloom wash
uniform float u_breath;      // pre-climax inhale dim/pull
uniform vec3  u_flash_col;

void main() {
    vec2 p = v_uv - 0.5;
    float r = length(p);
    vec2 uv_a = v_uv - p * (u_breath * 0.042);
    vec2 uv_b = v_uv + p * (u_flash * 0.022);

    vec3 a = texture(u_tex_a, clamp(uv_a, 0.001, 0.999)).rgb;
    vec3 b = texture(u_tex_b, clamp(uv_b, 0.001, 0.999)).rgb;

    float lumA = dot(a, vec3(0.299, 0.587, 0.114));
    float lumB = dot(b, vec3(0.299, 0.587, 0.114));
    float w = smoothstep(0.0, 1.0, clamp(u_alpha * 1.12 - 0.06 + (lumB - lumA) * 0.10 * sin(u_alpha * 3.14159), 0.0, 1.0));
    vec3 col = mix(a, b, w);

    // Pre-climax inhale subtle darkening + radial focus
    col *= (1.0 - u_breath * (0.30 + 0.25 * r));

    // Luminous transition flash (soft warm-white/rose-gold overexposure glow)
    float flashGlow = u_flash * (0.62 + 0.42 * exp(-r * r * 3.5));
    col += u_flash_col * flashGlow * 1.15;

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

BRIGHT_EXTRACT_FS = """
#version 330
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_tex;
uniform float u_threshold;

void main() {
    vec3 col = texture(u_tex, v_uv).rgb;
    float br = max(col.r, max(col.g, col.b));
    float knee = 0.35;
    float soft = clamp((br - u_threshold + knee) / (2.0 * knee), 0.0, 1.0);
    soft = soft * soft;
    float contrib = max(soft * knee, br - u_threshold) / max(br, 1e-4);
    vec3 outCol = min(col * contrib, vec3(3.5));
    fragColor = vec4(outCol, 1.0);
}
"""

BLUR_FS = """
#version 330
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_tex;
uniform vec2 u_dir;

void main() {
    vec3 c = texture(u_tex, v_uv).rgb * 0.227027;
    c += (texture(u_tex, clamp(v_uv + u_dir * 1.384615, 0.001, 0.999)).rgb +
          texture(u_tex, clamp(v_uv - u_dir * 1.384615, 0.001, 0.999)).rgb) * 0.316216;
    c += (texture(u_tex, clamp(v_uv + u_dir * 3.230769, 0.001, 0.999)).rgb +
          texture(u_tex, clamp(v_uv - u_dir * 3.230769, 0.001, 0.999)).rgb) * 0.070270;
    fragColor = vec4(c, 1.0);
}
"""

COMPOSITE_FINAL_FS = """
#version 330
in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_scene;
uniform sampler2D u_bloom1;
uniform sampler2D u_bloom2;
uniform sampler2D u_bloom3;
uniform sampler2D u_bloom4;
uniform sampler2D u_particles;
uniform sampler2D u_lyrics;
uniform float u_time;
uniform float u_beat;
uniform float u_energy;
uniform float u_master_fade;
uniform float u_ca_strength;
uniform float u_bloom_strength;
uniform float u_lyric_blur;
uniform float u_lyric_alpha;
uniform float u_lyric_sweep;

vec3 acesFilm(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

float hash13(vec3 p3) {
    p3 = fract(p3 * 0.1031);
    p3 += dot(p3, p3.zyx + 31.32);
    return fract((p3.x + p3.y) * p3.z);
}

void main() {
    vec2 p = v_uv - 0.5;
    float r2 = dot(p, p);

    // Subtle optical lens chromatic aberration at frame periphery
    float ca = u_ca_strength * (0.0004 + 0.0015 * r2) * (1.0 + 0.30 * u_beat);
    vec2 dir = p * ca;
    vec3 sceneCol;
    sceneCol.r = texture(u_scene, clamp(v_uv + dir, 0.0, 1.0)).r;
    sceneCol.g = texture(u_scene, v_uv).g;
    sceneCol.b = texture(u_scene, clamp(v_uv - dir, 0.0, 1.0)).b;

    // Composite GPU 3D particle layer
    vec4 pt = texture(u_particles, v_uv);
    sceneCol = sceneCol * (1.0 - pt.a * 0.58) + pt.rgb;

    // Multi-scale photographic Pro-Mist bloom + delicate warm halation
    vec3 b1 = texture(u_bloom1, v_uv).rgb;
    vec3 b2 = texture(u_bloom2, v_uv).rgb;
    vec3 b3 = texture(u_bloom3, v_uv).rgb;
    vec3 b4 = texture(u_bloom4, v_uv).rgb;
    vec3 bloom = b1 * 0.30 + b2 * 0.32 + b3 * 0.22 + b4 * 0.16;
    vec3 halation = b4 * vec3(1.10, 0.94, 0.92) * 0.14;

    // Rich cinema linear contrast curve!
    // Shaders author colors directly in artistic display-referred intensity;
    // squaring gently into linear HDR space preserves deep velvety nights,
    // saturated sunsets, and luminous sparkling highlights without milky washout!
    vec3 linScene = pow(max(sceneCol, 0.0), vec3(1.55));
    vec3 linBloom = pow(max(bloom + halation, 0.0), vec3(1.25));
    vec3 col = linScene + linBloom * u_bloom_strength * 0.72;

    // ACES Filmic Tone Mapping for buttery anime highlight roll-off
    col = acesFilm(col * 1.18);

    // Subtle filmic gamma & rich vibrant anime color grading
    col = pow(max(col, 0.0), vec3(1.0 / 1.85));
    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    col = mix(vec3(luma), col, 1.14);

    // Gentle atmospheric cinema vignette
    float vig = smoothstep(0.98, 0.28, length(p * vec2(1.15, 1.05)));
    col *= mix(0.76, 1.0, vig);

    // Composite Kinetic Bilingual Typography (with GPU focus-blur reveal & soft light shimmer!)
    if (u_lyric_alpha > 0.002) {
        vec4 ly = vec4(0.0);
        if (u_lyric_blur > 0.05) {
            vec2 px = vec2(1.0 / 1920.0, 1.0 / 1080.0) * u_lyric_blur * 4.0;
            ly += texture(u_lyrics, v_uv) * 0.28;
            ly += texture(u_lyrics, v_uv + vec2( px.x,  0.0)) * 0.12;
            ly += texture(u_lyrics, v_uv + vec2(-px.x,  0.0)) * 0.12;
            ly += texture(u_lyrics, v_uv + vec2( 0.0,  px.y)) * 0.12;
            ly += texture(u_lyrics, v_uv + vec2( 0.0, -px.y)) * 0.12;
            ly += texture(u_lyrics, v_uv + vec2( px.x,  px.y) * 0.85) * 0.06;
            ly += texture(u_lyrics, v_uv + vec2(-px.x,  px.y) * 0.85) * 0.06;
            ly += texture(u_lyrics, v_uv + vec2( px.x, -px.y) * 0.85) * 0.06;
            ly += texture(u_lyrics, v_uv + vec2(-px.x, -px.y) * 0.85) * 0.06;
        } else {
            ly = texture(u_lyrics, v_uv);
        }
        float shimmer = exp(-pow((v_uv.x - u_lyric_sweep) * 5.0, 2.0)) * 0.20;
        vec3 lyCol = ly.rgb + vec3(1.0, 0.94, 0.82) * shimmer * ly.a;
        float a = clamp(ly.a * u_lyric_alpha, 0.0, 1.0);
        col = mix(col, min(lyCol, vec3(1.0)), a);
    }

    // Master opening/closing fade
    col *= u_master_fade;

    // Fine organic 24fps film grain + triangular PDF dither (zero sky banding!)
    float n1 = hash13(vec3(gl_FragCoord.xy, floor(u_time * 24.0)));
    float n2 = hash13(vec3(gl_FragCoord.xy + 19.3, floor(u_time * 24.0) + 7.1));
    float triDither = (n1 + n2 - 1.0);
    col += triDither * (0.0075 + 0.003 * (1.0 - luma));

    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
"""


class PostFXPipeline:
    def __init__(self, ctx: moderngl.Context, width: int, height: int):
        self.ctx = ctx
        self.w = width
        self.h = height

        quad = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype="f4")
        self.vbo = ctx.buffer(quad)

        self.tex_scene_a = self._mk_tex(width, height, "f2")
        self.fbo_scene_a = self._mk_fbo(self.tex_scene_a, width, height)

        self.tex_scene_b = self._mk_tex(width, height, "f2")
        self.fbo_scene_b = self._mk_fbo(self.tex_scene_b, width, height)

        self.tex_blended = self._mk_tex(width, height, "f2")
        self.fbo_blended = self._mk_fbo(self.tex_blended, width, height)

        self.tex_particles = self._mk_tex(width, height, "f2")
        self.fbo_particles = self._mk_fbo(self.tex_particles, width, height)

        # 4-level separable bloom pyramid (each FBO explicitly locked to its own viewport!)
        self.bloom_levels = []
        bw, bh = width // 2, height // 2
        for _ in range(4):
            t1 = self._mk_tex(bw, bh, "f2")
            f1 = self._mk_fbo(t1, bw, bh)
            t2 = self._mk_tex(bw, bh, "f2")
            f2 = self._mk_fbo(t2, bw, bh)
            self.bloom_levels.append((bw, bh, t1, f1, t2, f2))
            bw = max(16, bw // 2)
            bh = max(16, bh // 2)

        self.tex_final = self._mk_tex(width, height, "f1")
        self.fbo_final = self._mk_fbo(self.tex_final, width, height)

        self.prog_blend = ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLEND_FS)
        self.vao_blend = ctx.simple_vertex_array(self.prog_blend, self.vbo, "in_pos")

        self.prog_bright = ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BRIGHT_EXTRACT_FS)
        self.vao_bright = ctx.simple_vertex_array(self.prog_bright, self.vbo, "in_pos")

        self.prog_blur = ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLUR_FS)
        self.vao_blur = ctx.simple_vertex_array(self.prog_blur, self.vbo, "in_pos")

        self.prog_final = ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=COMPOSITE_FINAL_FS)
        self.vao_final = ctx.simple_vertex_array(self.prog_final, self.vbo, "in_pos")

    def _mk_tex(self, w, h, dtype):
        t = self.ctx.texture((w, h), 4, dtype=dtype)
        t.filter = (moderngl.LINEAR, moderngl.LINEAR)
        t.repeat_x = False
        t.repeat_y = False
        return t

    def _mk_fbo(self, tex, w, h):
        fbo = self.ctx.framebuffer([tex])
        fbo.viewport = (0, 0, w, h)
        fbo.clear(0.0, 0.0, 0.0, 1.0)
        return fbo

    def blend_scenes(self, alpha, flash, breath, flash_col=(1.0, 0.94, 0.86)):
        self.fbo_blended.use()
        self.fbo_blended.viewport = (0, 0, self.w, self.h)
        self.tex_scene_a.use(0)
        self.tex_scene_b.use(1)
        self.prog_blend["u_tex_a"].value = 0
        self.prog_blend["u_tex_b"].value = 1
        self.prog_blend["u_alpha"].value = float(alpha)
        self.prog_blend["u_flash"].value = float(flash)
        self.prog_blend["u_breath"].value = float(breath)
        self.prog_blend["u_flash_col"].value = tuple(float(c) for c in flash_col)
        self.vao_blend.render(moderngl.TRIANGLE_STRIP)

    def run_bloom_and_composite(
        self,
        source_tex,
        lyric_tex,
        time_s,
        beat,
        energy,
        master_fade,
        lyric_alpha=0.0,
        lyric_blur=0.0,
        lyric_sweep=-1.0,
        bloom_threshold=0.82,
        bloom_strength=0.45,
        ca_strength=1.0,
    ):
        # 1. Extract bright highlights into bloom level 0 (ALWAYS bind FBO BEFORE setting viewport!)
        bw, bh, t1, f1, t2, f2 = self.bloom_levels[0]
        f1.use()
        f1.viewport = (0, 0, bw, bh)
        source_tex.use(0)
        self.prog_bright["u_tex"].value = 0
        self.prog_bright["u_threshold"].value = float(bloom_threshold)
        self.vao_bright.render(moderngl.TRIANGLE_STRIP)

        # 2. Separable blur cascade cleanly down all 4 pyramid levels
        prev_tex = t1
        for lw, lh, lt1, lf1, lt2, lf2 in self.bloom_levels:
            # Horizontal blur: prev_tex -> lf2
            lf2.use()
            lf2.viewport = (0, 0, lw, lh)
            prev_tex.use(0)
            self.prog_blur["u_tex"].value = 0
            self.prog_blur["u_dir"].value = (1.20 / lw, 0.0)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)
            # Vertical blur: lt2 -> lf1
            lf1.use()
            lf1.viewport = (0, 0, lw, lh)
            lt2.use(0)
            self.prog_blur["u_tex"].value = 0
            self.prog_blur["u_dir"].value = (0.0, 1.20 / lh)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)
            prev_tex = lt1

        # 3. Final HDR composite + ACES + particles + kinetic lyrics + film grain
        self.fbo_final.use()
        self.fbo_final.viewport = (0, 0, self.w, self.h)
        source_tex.use(0)
        self.bloom_levels[0][2].use(1)
        self.bloom_levels[1][2].use(2)
        self.bloom_levels[2][2].use(3)
        self.bloom_levels[3][2].use(4)
        self.tex_particles.use(5)
        lyric_tex.use(6)

        p = self.prog_final
        for k, v in [
            ("u_scene", 0), ("u_bloom1", 1), ("u_bloom2", 2), ("u_bloom3", 3),
            ("u_bloom4", 4), ("u_particles", 5), ("u_lyrics", 6),
            ("u_time", float(time_s)), ("u_beat", float(beat)), ("u_energy", float(energy)),
            ("u_master_fade", float(master_fade)), ("u_ca_strength", float(ca_strength)),
            ("u_bloom_strength", float(bloom_strength)), ("u_lyric_blur", float(lyric_blur)),
            ("u_lyric_alpha", float(lyric_alpha)), ("u_lyric_sweep", float(lyric_sweep)),
        ]:
            if k in p:
                p[k].value = v
        self.vao_final.render(moderngl.TRIANGLE_STRIP)
