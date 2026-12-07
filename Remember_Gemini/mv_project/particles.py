"""
GPU-Instanced 3D Atmospheric Particle System in ModernGL.
Renders 1,000+ rich, crisp, sprite-textured particles in linear HDR space:
  - Sunlit dust motes (Scenes 0, 1, 10)
  - Tumbling 3D backlit sakura petals with pitch/roll flutter (Scenes 5, 9, 10)
  - Sparkling starlight embers & shooting glints (Scenes 2, 3, 8, 9)
  - Musical eighth-notes (Scenes 6, 7, 9)
  - Floating warm Kaguya sky-lanterns (Scene 7, early Scene 8)
"""
import numpy as np
import moderngl

PARTICLE_VS = """
#version 330
in vec2 in_quad;      // [-1..1, -1..1]
in vec4 in_seed0;     // (x0, y0, z0, speed)
in vec4 in_seed1;     // (phase, size, rotSpd, kind)

out vec2  v_uv;
out vec4  v_col;
out float v_sprite;

uniform float u_time;
uniform float u_aspect;
uniform float u_mode;     // 0=dust, 1=tears/stars, 2=starstream, 3=rain/prism, 4=sakura, 5=notes, 6=lanterns, 7=ascent, 8=finale
uniform float u_energy;
uniform float u_beat;
uniform float u_prog;

const float TAU = 6.28318530718;

void main() {
    float x0 = in_seed0.x;
    float y0 = in_seed0.y;
    float z0 = in_seed0.z;  // depth 0.2..1.0 (larger = closer)
    float spd = in_seed0.w;
    float ph  = in_seed1.x;
    float sz  = in_seed1.y;
    float rsp = in_seed1.z;
    float knd = in_seed1.w;

    float t = u_time;
    vec2 pos = vec2(x0, y0);
    float rot = ph * TAU + t * rsp;
    float scaleX = sz * (0.45 + 0.95 * z0);
    float scaleY = scaleX;
    float alpha = 0.0;
    vec3 col = vec3(1.0);
    float sprite = 1.0; // 0=petal, 1=star/dust, 2=lantern, 3=note

    int m = int(floor(u_mode + 0.5));

    if (m == 0) {
        // Warm golden sunlit dust motes drifting lazily across diagonal window sunbeams
        pos.x = fract(x0 + t * (0.015 + 0.018 * z0) + sin(t * 0.4 + ph * 6.0) * 0.03) * 2.2 - 1.1;
        pos.y = fract(y0 - t * (0.008 + 0.010 * z0) + cos(t * 0.5 + ph * 9.0) * 0.03) * 2.2 - 1.1;
        scaleX *= 0.48;
        scaleY = scaleX;
        float tw = 0.45 + 0.55 * sin(t * 2.1 + ph * 20.0);
        col = mix(vec3(1.25, 0.96, 0.62), vec3(1.45, 1.24, 0.92), knd);
        alpha = tw * (0.35 + 0.35 * z0) * (0.75 + 0.35 * u_energy);
        sprite = (knd > 0.93 && u_prog > 0.3) ? 0.0 : 1.0; // rare petal hint
        if (sprite < 0.5) {
            scaleX *= 2.2;
            scaleY = scaleX * (0.45 + 0.55 * abs(cos(t * 1.8 + ph * 10.0)));
            col = vec3(1.15, 0.88, 0.92);
        }
    } else if (m == 1) {
        // Scene 2: Twilight drifting stardust + falling silver-blue tear glints
        bool isDrop = (knd > 0.68);
        if (isDrop) {
            pos.x = (x0 * 2.0 - 1.0) + sin(t * 0.7 + ph * 5.0) * 0.02;
            pos.y = 1.15 - fract(y0 + t * (0.14 + 0.16 * z0)) * 2.3;
            scaleX *= 0.32;
            scaleY = scaleX * 2.6;
            rot = 0.0;
            col = vec3(0.75, 0.92, 1.38);
            alpha = 0.55 * z0 * smoothstep(0.25, 0.55, u_prog);
            sprite = 1.0;
        } else {
            pos.x = fract(x0 + t * 0.014 * z0) * 2.2 - 1.1;
            pos.y = fract(y0 + sin(t * 0.5 + ph * 8.0) * 0.04 + t * 0.012) * 2.2 - 1.1;
            scaleX *= 0.42;
            scaleY = scaleX;
            col = mix(vec3(1.25, 0.98, 0.68), vec3(0.78, 0.90, 1.35), knd);
            alpha = (0.35 + 0.65 * sin(t * 2.4 + ph * 16.0) * 0.5 + 0.3) * 0.55;
            sprite = 1.0;
        }
    } else if (m == 2) {
        // Scene 3: Chorus 1 — luminous golden star-sparks & subtle drifting dawn petals!
        pos.x = fract(x0 + t * (0.045 + 0.065 * z0)) * 2.4 - 1.2;
        pos.y = fract(y0 + t * (0.015 + 0.022 * z0) + sin(t * 1.1 + ph * 10.0) * 0.06) * 2.2 - 1.1;
        if (knd > 0.78) {
            sprite = 0.0; // occasional backlit golden-rose petal
            scaleX *= 1.15;
            scaleY = scaleX * (0.35 + 0.65 * abs(cos(t * 2.2 + ph * 12.0)));
            col = vec3(1.25, 0.96, 0.92);
            alpha = 0.68 * z0;
        } else {
            sprite = 1.0;
            scaleX *= 0.55 * (1.0 + 0.35 * u_beat);
            scaleY = scaleX;
            col = mix(vec3(1.40, 1.08, 0.70), vec3(1.05, 0.96, 1.40), knd);
            alpha = (0.45 + 0.55 * sin(t * 3.0 + ph * 18.0)) * 0.62 * z0;
        }
    } else if (m == 3) {
        // Scene 4: Raindrop bokeh transitioning to sunlit pastel prism sparkles!
        float clr = smoothstep(0.42, 0.82, u_prog);
        pos.x = fract(x0 + t * mix(-0.04, 0.025, clr) * z0) * 2.2 - 1.1;
        pos.y = fract(y0 + t * mix(-0.35, 0.035, clr) * (0.5 + z0)) * 2.2 - 1.1;
        scaleX *= mix(0.28, 0.52, clr);
        scaleY = scaleX * mix(3.2, 1.0, clr);
        rot = mix(0.14, rot, clr);
        vec3 rainC = vec3(0.76, 0.88, 1.15);
        vec3 prismC = mix(vec3(1.25, 1.08, 0.78), vec3(0.85, 1.18, 1.38), knd);
        col = mix(rainC, prismC, clr);
        alpha = (0.45 + 0.45 * z0) * 0.58;
        sprite = 1.0;
    } else if (m == 4) {
        // Scene 5: Dazzling summer breeze full of 3D tumbling sakura petals & sun-sparkles!
        float petalBoost = smoothstep(0.22, 0.58, u_prog);
        bool isPetal = (knd < (0.35 + 0.45 * petalBoost));
        float wind = 0.11 + 0.10 * z0;
        pos.x = fract(x0 + t * wind) * 2.4 - 1.2;
        pos.y = fract(y0 - t * (0.045 + 0.04 * z0) + sin(t * 1.8 + ph * 12.0) * 0.09) * 2.3 - 1.15;
        if (isPetal) {
            sprite = 0.0;
            scaleX *= 1.45;
            // Realistic 3D tumbling flutter via foreshortened Y scale!
            scaleY = scaleX * (0.28 + 0.72 * abs(cos(t * (2.6 + rsp) + ph * 14.0)));
            rot = t * (rsp * 1.4) + ph * TAU;
            col = mix(vec3(1.18, 0.86, 0.94), vec3(1.32, 1.12, 1.14), knd);
            alpha = (0.55 + 0.45 * z0) * 0.88;
        } else {
            sprite = 1.0;
            scaleX *= 0.48 * (1.0 + 0.25 * u_beat);
            scaleY = scaleX;
            col = vec3(1.42, 1.24, 0.92);
            alpha = 0.55 * z0;
        }
    } else if (m == 5) {
        // Scene 6: Interlude — dancing luminous musical eighth-notes & iridescent star-sparks!
        float ang = ph * TAU + t * (0.22 + 0.25 * z0);
        float rad = 0.25 + 0.75 * fract(y0 + t * 0.04 * z0);
        pos.x = cos(ang) * rad * 1.25;
        pos.y = sin(ang) * rad * 0.78;
        if (knd > 0.62) {
            sprite = 3.0; // Musical eighth note!
            scaleX *= 1.15 * (1.0 + 0.28 * u_beat);
            scaleY = scaleX;
            rot = sin(t * 2.4 + ph * 9.0) * 0.28;
            col = mix(vec3(1.35, 1.05, 0.75), vec3(0.85, 1.15, 1.45), fract(knd * 3.1));
            alpha = 0.78 * z0;
        } else {
            sprite = 1.0;
            scaleX *= 0.55 * (1.0 + 0.35 * u_beat);
            scaleY = scaleX;
            col = mix(vec3(1.25, 0.82, 1.35), vec3(0.75, 1.25, 1.45), knd);
            alpha = 0.68 * z0;
        }
    } else if (m == 6) {
        // Scene 7: Bridge — Serene rising golden Kaguya sky-lanterns & glowing musical notes!
        float lalala = smoothstep(0.66, 0.96, u_prog);
        bool isLantern = (knd < (0.30 + 0.35 * lalala));
        bool isNote    = (!isLantern && knd > 0.78);
        pos.x = (x0 * 2.1 - 1.05) + sin(t * (0.45 + 0.2 * z0) + ph * 10.0) * 0.06;
        pos.y = fract(y0 + t * (0.032 + 0.045 * z0)) * 2.3 - 1.15;
        if (isLantern) {
            sprite = 2.0;
            scaleX *= (0.95 + 0.65 * z0);
            scaleY = scaleX * 1.15;
            rot = sin(t * 0.9 + ph * 7.0) * 0.12;
            col = mix(vec3(1.35, 0.85, 0.45), vec3(1.45, 1.08, 0.68), knd);
            alpha = (0.55 + 0.45 * lalala) * (0.45 + 0.55 * z0);
        } else if (isNote) {
            sprite = 3.0;
            scaleX *= 0.85;
            scaleY = scaleX;
            rot = sin(t * 1.8 + ph * 8.0) * 0.22;
            col = vec3(1.42, 1.02, 0.88);
            alpha = 0.62 * z0;
        } else {
            sprite = 1.0;
            scaleX *= 0.42;
            scaleY = scaleX;
            col = vec3(1.35, 1.05, 0.85);
            alpha = 0.45 * z0;
        }
    } else if (m == 7) {
        // Scene 8: Vertical Sky Ascent — stars rushing smoothly downward as we climb!
        pos.x = (x0 * 2.2 - 1.1) + sin(t * 0.6 + ph * 6.0) * 0.03;
        pos.y = 1.15 - fract(y0 + t * (0.12 + 0.22 * z0)) * 2.3;
        scaleX *= 0.46;
        scaleY = scaleX * (1.4 + 1.8 * z0);
        rot = 0.0;
        col = mix(vec3(0.88, 1.02, 1.45), vec3(1.42, 1.18, 0.82), knd);
        alpha = (0.45 + 0.55 * z0) * 0.72;
        sprite = 1.0;
    } else {
        // Scene 9 (m == 8): GRAND APOTHEOSIS FINALE — Sakura petals + golden stars + musical notes!
        pos.x = fract(x0 + t * (0.065 + 0.085 * z0)) * 2.4 - 1.2;
        pos.y = fract(y0 + t * (0.025 + 0.030 * z0) + sin(t * 1.5 + ph * 11.0) * 0.08) * 2.3 - 1.15;
        if (knd < 0.42) {
            sprite = 0.0; // Backlit golden-blush sakura petals!
            scaleX *= 1.42;
            scaleY = scaleX * (0.30 + 0.70 * abs(cos(t * 2.6 + ph * 14.0)));
            col = mix(vec3(1.32, 0.96, 1.02), vec3(1.45, 1.22, 0.98), knd * 2.0);
            alpha = 0.85 * z0;
        } else if (knd > 0.86) {
            sprite = 3.0; // Floating golden melody notes!
            scaleX *= 0.95 * (1.0 + 0.25 * u_beat);
            scaleY = scaleX;
            rot = sin(t * 2.0 + ph * 8.0) * 0.22;
            col = vec3(1.45, 1.20, 0.82);
            alpha = 0.72 * z0;
        } else {
            sprite = 1.0; // Sparkling dawn stardust!
            scaleX *= 0.58 * (1.0 + 0.35 * u_beat);
            scaleY = scaleX;
            col = mix(vec3(1.45, 1.16, 0.78), vec3(0.95, 1.12, 1.48), knd);
            alpha = (0.5 + 0.5 * sin(t * 3.2 + ph * 20.0)) * 0.75 * z0;
        }
    }

    // Rotate & scale instanced quad
    float c = cos(rot), s = sin(rot);
    vec2 qv = vec2(in_quad.x * scaleX, in_quad.y * scaleY);
    vec2 rv = vec2(c * qv.x - s * qv.y, s * qv.x + c * qv.y);
    rv.x /= u_aspect;

    gl_Position = vec4(pos + rv, 0.0, 1.0);
    v_uv = in_quad * 0.5 + 0.5;
    v_col = vec4(col, alpha);
    v_sprite = sprite;
}
"""

PARTICLE_FS = """
#version 330
in vec2  v_uv;
in vec4  v_col;
in float v_sprite;
out vec4 fragColor;

uniform sampler2D u_tex_petal;
uniform sampler2D u_tex_star;
uniform sampler2D u_tex_lantern;
uniform sampler2D u_tex_note;

void main() {
    vec2 uv = vec2(v_uv.x, 1.0 - v_uv.y);
    vec4 s;
    if (v_sprite < 0.5) {
        s = texture(u_tex_petal, uv);
    } else if (v_sprite < 1.5) {
        s = texture(u_tex_star, uv);
    } else if (v_sprite < 2.5) {
        s = texture(u_tex_lantern, uv);
    } else {
        s = texture(u_tex_note, uv);
    }
    float a = s.a * v_col.a;
    if (a < 0.003) discard;
    // Output premultiplied HDR color for silky additive+alpha composite
    fragColor = vec4(s.rgb * v_col.rgb * a, a);
}
"""


class ParticleRenderer:
    def __init__(self, ctx: moderngl.Context, tex_petal, tex_star, tex_lantern, tex_note, count=360):
        self.ctx = ctx
        self.count = count
        self.tex_petal = tex_petal
        self.tex_star = tex_star
        self.tex_lantern = tex_lantern
        self.tex_note = tex_note

        self.prog = ctx.program(vertex_shader=PARTICLE_VS, fragment_shader=PARTICLE_FS)

        # Base quad (triangle strip)
        quad = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype="f4")
        self.vbo_quad = ctx.buffer(quad)

        # Deterministic artistic particle distribution
        rng = np.random.default_rng(2026)
        seed0 = np.zeros((count, 4), dtype="f4")
        seed1 = np.zeros((count, 4), dtype="f4")
        seed0[:, 0] = rng.uniform(0.0, 1.0, count)          # x0
        seed0[:, 1] = rng.uniform(0.0, 1.0, count)          # y0
        seed0[:, 2] = np.power(rng.uniform(0.15, 1.0, count), 1.3)  # depth z
        seed0[:, 3] = rng.uniform(0.5, 1.5, count)          # speed
        seed1[:, 0] = rng.uniform(0.0, 1.0, count)          # phase
        seed1[:, 1] = rng.uniform(0.016, 0.044, count)      # base size
        seed1[:, 2] = rng.uniform(-1.4, 1.4, count)         # rot speed
        seed1[:, 3] = rng.uniform(0.0, 1.0, count)          # kind selector

        self.vbo_s0 = ctx.buffer(seed0.tobytes())
        self.vbo_s1 = ctx.buffer(seed1.tobytes())

        self.vao = ctx.vertex_array(
            self.prog,
            [
                (self.vbo_quad, "2f", "in_quad"),
                (self.vbo_s0, "4f/i", "in_seed0"),
                (self.vbo_s1, "4f/i", "in_seed1"),
            ],
        )

    def render(self, target_fbo, width, height, time_s, scene_idx, prog, energy, beat):
        # Map scene_idx (0..10) -> particle mode (0..8)
        mode_map = {
            0: 0,  # Intro dust motes
            1: 0,  # Room dust motes
            2: 1,  # Twilight tears & stars
            3: 2,  # Chorus 1 golden starstream
            4: 3,  # Rain -> Rainbow prism
            5: 4,  # Bicycle -> Sakura bloom petals!
            6: 5,  # Interlude musical notes & sparkles
            7: 6,  # Bridge sky-lanterns & notes
            8: 7,  # Vertical sky ascent star streaks
            9: 8,  # Grand Finale petals + stars + notes!
            10: 0, # Morning Outro golden dust + rare sakura petal
        }
        mode = mode_map.get(scene_idx, 0)

        target_fbo.use()
        target_fbo.viewport = (0, 0, width, height)
        self.ctx.clear(0.0, 0.0, 0.0, 0.0)
        self.ctx.enable(moderngl.BLEND)
        # Premultiplied additive-friendly blend
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA)

        self.tex_petal.use(0)
        self.tex_star.use(1)
        self.tex_lantern.use(2)
        self.tex_note.use(3)

        p = self.prog
        for k, v in [
            ("u_tex_petal", 0), ("u_tex_star", 1), ("u_tex_lantern", 2), ("u_tex_note", 3),
            ("u_time", float(time_s)), ("u_aspect", float(width) / float(height)),
            ("u_mode", float(mode)), ("u_energy", float(energy)),
            ("u_beat", float(beat)), ("u_prog", float(prog)),
        ]:
            if k in p:
                p[k].value = v

        self.vao.render(moderngl.TRIANGLE_STRIP, instances=self.count)
        self.ctx.disable(moderngl.BLEND)
