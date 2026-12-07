#version 330
uniform vec2 uRes;
uniform float uT;
uniform float uL;
uniform float uBass;
uniform float uEnv;
uniform float uHigh;
uniform float uKick;
uniform float uBeat;
uniform vec4 uP0;
uniform vec4 uP1;
uniform vec4 uP2;
uniform vec4 uP3;
out vec4 fragColor;

#define PI 3.14159265359
#define TAU 6.28318530718

float sat(float x){ return clamp(x, 0.0, 1.0); }
vec3 sat3(vec3 x){ return clamp(x, 0.0, 1.0); }
float hash11(float p){ p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }
float hash21(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec2 hash22(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy); }
float noise(vec2 p){
    vec2 i = floor(p); vec2 f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash21(i), b = hash21(i + vec2(1.0, 0.0)), c = hash21(i + vec2(0.0, 1.0)), d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
float fbm(vec2 p){
    float s = 0.0, a = 0.5; mat2 m = mat2(1.6, 1.2, -1.2, 1.6);
    for (int i = 0; i < 5; i++){ s += a * noise(p); p = m * p + vec2(3.1, 1.7); a *= 0.5; }
    return s;
}
float fbm3(vec2 p){
    float s = 0.0, a = 0.5; mat2 m = mat2(1.6, 1.2, -1.2, 1.6);
    for (int i = 0; i < 3; i++){ s += a * noise(p); p = m * p + vec2(3.1, 1.7); a *= 0.5; }
    return s / 0.875;
}
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
float ease(float x){ x = sat(x); return x * x * (3.0 - 2.0 * x); }
float ease2(float x){ x = sat(x); return x * x * x * (x * (x * 6.0 - 15.0) + 10.0); }
float easeOut(float x){ x = sat(x); return 1.0 - pow(1.0 - x, 3.0); }
float easeIn(float x){ x = sat(x); return x * x * x; }
float easeOutBack(float x){ x = sat(x); float c1 = 1.70158; float c3 = c1 + 1.0; return 1.0 + c3 * pow(x - 1.0, 3.0) + c1 * pow(x - 1.0, 2.0); }
float range(float t, float a, float b){ return sat((t - a) / (b - a)); }
float win(float t, float a, float b, float fi, float fo){ return smoothstep(a, a + fi, t) * (1.0 - smoothstep(b - fo, b, t)); }
vec2 P(){ return (gl_FragCoord.xy - 0.5 * uRes) / uRes.y; }
float PX(){ return 1.0 / uRes.y; }
float sdSeg(vec2 p, vec2 a, vec2 b){ vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h); }
float sdBox(vec2 p, vec2 b){ vec2 d = abs(p) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
float sdEll(vec2 p, vec2 r){ float k0 = length(p / r); float k1 = length(p / (r * r)); return k0 * (k0 - 1.0) / max(k1, 1e-5); }
float dot2(vec2 v){ return dot(v, v); }
float sdHeart(vec2 p){
    p.x = abs(p.x);
    if (p.y + p.x > 1.0) return sqrt(dot2(p - vec2(0.25, 0.75))) - sqrt(2.0) / 4.0;
    return sqrt(min(dot2(p - vec2(0.0, 1.0)), dot2(p - 0.5 * max(p.x + p.y, 0.0)))) * sign(p.x - p.y);
}
float sdStar5(vec2 p, float r, float rf){
    const vec2 k1 = vec2(0.809016994375, -0.587785252292);
    const vec2 k2 = vec2(-0.809016994375, -0.587785252292);
    p.x = abs(p.x);
    p -= 2.0 * max(dot(k1, p), 0.0) * k1;
    p -= 2.0 * max(dot(k2, p), 0.0) * k2;
    p.x = abs(p.x);
    p.y -= r;
    vec2 ba = rf * vec2(-k1.y, k1.x) - vec2(0.0, 1.0);
    float h = clamp(dot(p, ba) / dot(ba, ba), 0.0, r);
    return length(p - ba * h) * sign(p.y * ba.x - p.x * ba.y);
}
// antialiased fill of signed distance d (world units), with pixel size pw
float fillAA(float d, float pw){ return smoothstep(pw, -pw, d); }
float glow(float d, float k){ return exp(-max(d, 0.0) * k); }
vec3 hsv2rgb(vec3 c){ vec3 p = abs(fract(c.xxx + vec3(0.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0); return c.z * mix(vec3(1.0), sat3(p - 1.0), c.y); }

// ---------- stars / particles ----------
float starField(vec2 p, float scale, float density, float seed){
    vec2 g = p * scale; vec2 id = floor(g); vec2 f = fract(g) - 0.5;
    float h = hash21(id + seed * 13.7);
    if (h > density) return 0.0;
    vec2 o = (hash22(id + seed * 1.7) - 0.5) * 0.7;
    float d = length(f - o) * (uRes.y / scale);
    float br = pow(hash11(h * 91.7 + seed), 3.0) * 0.9 + 0.1;
    float tw = 0.65 + 0.35 * sin(uT * (1.0 + 4.0 * hash11(h * 13.1)) + h * 80.0);
    return (exp(-d * d * 0.55) + 0.12 * br * exp(-d * 0.6)) * br * tw;
}
vec3 bokehLayer(vec2 p, float scale, vec2 drift, float dens, vec3 c1, vec3 c2, float seed){
    vec2 g = p * scale + drift; vec2 id = floor(g); vec2 f = fract(g) - 0.5;
    float h = hash21(id + seed * 17.0);
    if (h > dens) return vec3(0.0);
    vec2 o = (hash22(id + seed) - 0.5) * 0.25;
    float r = 0.12 + 0.24 * hash11(h * 53.0 + seed);
    float d = length(f - o);
    float e = 0.035;
    float disk = smoothstep(r, r - e, d);
    float ring = disk - smoothstep(r - e, r - 0.09, d);
    float a = (disk * 0.5 + ring * 0.4) * (0.35 + 0.65 * hash11(h * 91.0));
    float tw = 0.7 + 0.3 * sin(uT * (0.5 + hash11(h * 13.0)) + h * 20.0);
    return mix(c1, c2, hash11(h * 31.0)) * a * tw;
}
float motes(vec2 p, float scale, float t, float seed){
    vec2 g = p * scale + vec2(sin(t * 0.13 + seed) * 0.6, t * 0.09); vec2 id = floor(g); vec2 f = fract(g) - 0.5;
    float h = hash21(id + seed * 7.0);
    if (h > 0.4) return 0.0;
    vec2 o = (hash22(id + seed) - 0.5) * 0.5 + 0.15 * vec2(sin(t * 0.7 + h * 40.0), cos(t * 0.5 + h * 30.0));
    float d = length(f - o) * (uRes.y / scale);
    float r = 0.8 + 2.6 * hash11(h * 17.0);
    float tw = 0.45 + 0.55 * sin(t * (1.0 + 2.0 * hash11(h * 5.0)) + h * 60.0);
    return max(tw, 0.0) * (smoothstep(r + 1.0, r - 1.0, d) * 0.3 + exp(-d * d / (r * r * 0.5)) * 0.7);
}

// ---------- paper / watercolor ----------
vec3 paperTex(vec2 q){
    float f = fbm(q * 6.0);
    float g = noise(q * vec2(260.0, 70.0));
    float s = hash21(floor(q * 1100.0));
    vec3 c = vec3(0.95, 0.915, 0.84);
    c *= 0.91 + 0.09 * f;
    c -= 0.018 * g + 0.008 * s;
    return c;
}
float wcBlob(vec2 q, vec2 c, float r, float seed, out float edge){
    float n = fbm(q * 2.5 + seed) * 0.7 + fbm(q * 9.0 + seed * 3.0) * 0.22;
    float d = length(q - c) / max(r, 1e-4) - (0.45 + n * 0.8);
    float cov = smoothstep(0.03, -0.03, d);
    edge = cov * smoothstep(-0.22, 0.0, d);
    return cov;
}
vec3 pigment(vec3 base, vec3 pig, float cov, float edge, float amt, float gran){
    float k = amt * (cov * (0.72 + 0.1 * gran) + edge * 0.45);
    return base * mix(vec3(1.0), pig, clamp(k, 0.0, 1.0));
}
float noteGlyph(vec2 v){
    float d = sdEll(rot(0.35) * v, vec2(0.0115, 0.0082));
    d = min(d, sdSeg(v, vec2(0.0098, 0.002), vec2(0.0098, 0.046)) - 0.0013);
    d = min(d, sdSeg(v, vec2(0.0098, 0.046), vec2(0.023, 0.029)) - 0.0016);
    return d;
}
