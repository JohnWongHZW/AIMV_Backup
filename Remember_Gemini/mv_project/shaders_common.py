"""
Shared GLSL 330 library routines injected into all world shaders.
Provides smooth gradient/simplex noise, FBM, domain-warped painterly clouds,
physical rainbow spectral curves, starfields, shooting stars, and audio helpers.
"""

COMMON_GLSL = r"""
#version 330

out vec4 fragColor;

uniform vec2  u_res;
uniform float u_time;
uniform float u_local_t;
uniform float u_prog;
uniform float u_variant;
uniform float u_energy;
uniform float u_energy_slow;
uniform float u_bass;
uniform float u_vocal;
uniform float u_bril;
uniform float u_beat;
uniform float u_cum_e;
uniform float u_breath;
uniform float u_spec[32];

const float PI  = 3.14159265359;
const float TAU = 6.28318530718;

mat2 rot2(float a) {
    float c = cos(a), s = sin(a);
    return mat2(c, -s, s, c);
}

float hash11(float p) {
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

// Smooth value noise
float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm4(vec2 p) {
    float v = 0.0, a = 0.5;
    mat2 m = mat2(0.80, -0.60, 0.60, 0.80);
    for (int i = 0; i < 4; i++) {
        v += a * vnoise(p);
        p = m * p * 2.03 + vec2(17.1, 31.7);
        a *= 0.5;
    }
    return v;
}

float fbm6(vec2 p) {
    float v = 0.0, a = 0.5;
    mat2 m = mat2(0.80, -0.60, 0.60, 0.80);
    for (int i = 0; i < 6; i++) {
        v += a * vnoise(p);
        p = m * p * 2.02 + vec2(13.7, 29.3);
        a *= 0.5;
    }
    return v;
}

// Painterly billowing cloud density (billowy puffy cumulus lobes!)
float cloudDensity(vec2 p, float t) {
    vec2 q = vec2(fbm4(p + vec2(t * 0.03, 0.0)),
                  fbm4(p + vec2(5.2, 1.3) - vec2(t * 0.02, 0.0)));
    float n = fbm6(p + 0.85 * q + vec2(t * 0.04, 0.0));
    // Billowy soft ridge shaping
    float billow = 1.0 - abs(vnoise(p * 1.8 + q * 0.6) * 2.0 - 1.0);
    return mix(n, billow * 0.55 + n * 0.55, 0.32);
}

// Crisp twinkling starfield layer
vec3 starLayer(vec2 uv, float scale, float density, float t, float brightness) {
    vec2 gv = fract(uv * scale) - 0.5;
    vec2 id = floor(uv * scale);
    vec2 rnd = hash22(id);
    if (rnd.x > density) return vec3(0.0);
    vec2 offs = (rnd - 0.5) * 0.68;
    float d = length(gv - offs);
    float size = mix(0.014, 0.048, pow(rnd.y, 2.5));
    float core = exp(-d * d / (size * size * 0.45));
    // Subtle 4-point diffraction cross on brightest stars
    float cross_ray = 0.0;
    if (rnd.y > 0.72) {
        vec2 dp = gv - offs;
        cross_ray = exp(-abs(dp.y) * 95.0) * exp(-abs(dp.x) * 9.0) +
                    exp(-abs(dp.x) * 95.0) * exp(-abs(dp.y) * 9.0);
        cross_ray *= 0.42;
    }
    float twinkle = 0.62 + 0.38 * sin(t * (2.2 + rnd.y * 4.5) + rnd.x * 40.0);
    // Natural starlight temperature (warm gold, ivory, pale cyan-blue)
    vec3 starCol = mix(vec3(1.0, 0.84, 0.65), vec3(0.76, 0.90, 1.0), hash21(id + 7.3));
    return starCol * (core + cross_ray) * twinkle * brightness;
}

// Shooting star / meteor streak
vec3 shootingStar(vec2 p, vec2 startP, vec2 dir, float phase, float width) {
    float prog = fract(phase);
    if (prog > 0.42) return vec3(0.0);
    float u = prog / 0.42;
    vec2 head = startP + dir * (u * 1.15);
    vec2 tail = startP + dir * max(0.0, u * 1.15 - 0.28 * sin(u * PI));
    vec2 pa = p - tail, ba = head - tail;
    float h = clamp(dot(pa, ba) / max(1e-5, dot(ba, ba)), 0.0, 1.0);
    float d = length(pa - ba * h);
    float glow = exp(-d / width) * pow(h, 2.2) * sin(u * PI);
    float tip = exp(-length(p - head) / (width * 2.2)) * sin(u * PI) * 1.4;
    return mix(vec3(0.78, 0.90, 1.0), vec3(1.0, 0.94, 0.80), h) * (glow + tip);
}

// Smooth segment distance for glowing lines / constellations
float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / max(1e-5, dot(ba, ba)), 0.0, 1.0);
    return length(pa - ba * h);
}

// Physically inspired pastel spectral rainbow color for t in [0, 1] (violet -> red)
vec3 spectralRainbow(float t) {
    vec3 c = clamp(abs(mod(t * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
    // Soften saturation to delicate anime atmospheric pastel prism
    c = c * c * (3.0 - 2.0 * c);
    return mix(vec3(0.88, 0.92, 1.0), c, 0.78);
}

// Sample smooth audio spectrum for normalized frequency u in [0, 1] (silky interpolated!)
float sampleSpec(float u) {
    float f = clamp(u, 0.0, 1.0) * 31.0;
    int i0 = max(0, int(floor(f)) - 1);
    int i1 = int(floor(f));
    int i2 = min(31, i1 + 1);
    int i3 = min(31, i1 + 2);
    float fr = fract(f);
    // Smooth Catmull-like / cubic-weighted smoothing eliminates any bin kink!
    float a = mix(u_spec[i0], u_spec[i1], 0.5 + 0.5 * fr);
    float b = mix(u_spec[i1], u_spec[i2], fr);
    float c = mix(u_spec[i2], u_spec[i3], 0.5 * fr);
    return a * 0.25 + b * 0.50 + c * 0.25;
}

// Soft glowing crescent or full moon with visible romantic pearl-silver lunar maria!
vec3 renderMoon(vec2 p, vec2 center, float radius, float phaseShift, vec3 moonCol, vec3 haloCol) {
    vec2 d = p - center;
    float r = length(d);
    float disk = smoothstep(radius + 0.003, radius - 0.003, r);
    // Crisp poetic lunar maria seas (visible inside ACES dynamic range without clipping to white!)
    vec2 md = d / max(0.01, radius);
    float mare1 = fbm6(md * 2.4 + vec2(1.6, -0.8));
    float mare2 = fbm4(md * 5.2 - vec2(0.7, 1.8));
    float maria = smoothstep(0.44, 0.70, mare1 * 0.72 + mare2 * 0.28);
    float sphereShade = sqrt(max(0.0, 1.0 - dot(md, md) * 0.45));
    // Cool silver-lavender shadow inside lunar seas vs warm ivory highlands!
    vec3 highland = moonCol * 0.94;
    vec3 seaTint  = moonCol * vec3(0.56, 0.62, 0.76);
    vec3 discCol  = mix(highland, seaTint, maria * 0.85) * mix(0.78, 1.04, sphereShade);
    float shadow = 1.0;
    if (phaseShift > 0.001) {
        vec2 sc = center + vec2(radius * 0.58 * phaseShift, radius * 0.22 * phaseShift);
        float sr = length(p - sc);
        shadow = smoothstep(radius * 0.87, radius * 0.94, sr);
    }
    float rim = smoothstep(radius * 0.82, radius, r) * disk * 0.42;
    float halo1 = exp(-r / (radius * 1.35)) * 0.46;
    float halo2 = exp(-r / (radius * 3.8)) * 0.20;
    vec3 col = (discCol + moonCol * rim) * (disk * shadow);
    col += haloCol * (halo1 + halo2) * (1.0 - 0.28 * phaseShift);
    col += haloCol * disk * (1.0 - shadow) * 0.10;
    return col;
}

// Premultiplied-style alpha blend helper for texture compositing
vec3 alphaOver(vec3 bg, vec4 fg) {
    return mix(bg, fg.rgb, clamp(fg.a, 0.0, 1.0));
}
"""
