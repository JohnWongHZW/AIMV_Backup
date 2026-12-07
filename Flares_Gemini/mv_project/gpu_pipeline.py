"""ModernGL GPU pipeline:
- Pass 1 (480x270): 13-mode procedural Bayer-dithered pixel-art world GLSL shader
    Mode  0: Scepter δ-me13 Boot Terminal
    Mode  1: Solar Eclipse & Scorched Okhema Sky
    Mode  2: Corrupted Black-Tide Catacomb & Lightning Storm
    Mode  3: Cyber-Neural Mindscape & Coreflame Implosion
    Mode  4: Colossal Blazing Sun & Volcanic Solar Flares
    Mode  5: 3D Warforge Matrix Chessboard & Astrolabe Sky
    Mode  6: Hyper-Speed 3D Solar-Ring Warp Tunnel
    Mode  7: Shattered Glass Astral Night & Mirror Ocean
    Mode  8: New Dawn Sunrise (Aedes Elysiae Epilogue)
    Mode  9: Aedes Elysiae Golden Sky (Sunny -> Black Tide Burn transition!)
    Mode 10: Scepter δ-me13 / Irontomb Black-Gold Neuron Monolith Core
    Mode 11: Lord Ravager Zephyro Monochrome White-Hole vs Black-Void Storm
    Mode 12: Deep-Space Spiral Galaxy & Cosmic Nebulae (Icarus Meteor & Nanook!)
- Pass 2 (480x270): Crisp sprite composite + Sakuga impact + glitch + vertical gravity flip
- Pass 3 (240x135): Multi-pass separable phosphor solar bloom
- Pass 4 (1920x1080): Exact 4x GL_NEAREST upscale + chromatic + bloom + CRT + 2x crisp HUD
"""
import numpy as np
import moderngl

PW, PH = 480, 270
OUT_W, OUT_H = 1920, 1080

FULLSCREEN_VS = """
#version 330
in vec2 in_pos;
out vec2 uv;
void main() {
    uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

WORLD_FS = """
#version 330
in vec2 uv;
out vec4 fragColor;

uniform float u_time;
uniform int   u_mode;
uniform float u_energy;
uniform float u_kick;
uniform float u_snare;
uniform float u_p1;
uniform float u_p2;
uniform float u_p3;
uniform vec2  u_cam;

float bayer4(vec2 px) {
    ivec2 p = ivec2(mod(px, 4.0));
    int idx = p.y * 4 + p.x;
    const float m[16] = float[16](
         0.0,  8.0,  2.0, 10.0,
        12.0,  4,   14.0,  6.0,
         3.0, 11.0,  1.0,  9.0,
        15.0,  7.0, 13.0,  5.0
    );
    return (m[idx] + 0.5) / 16.0;
}

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
    for (int i = 0; i < 4; i++) {
        v += a * vnoise(p);
        p = rot * p * 2.05 + vec2(13.1, 7.7);
        a *= 0.5;
    }
    return v;
}

vec3 rampSolar(float v, float b) {
    const vec3 c0 = vec3(0.024, 0.016, 0.052);
    const vec3 c1 = vec3(0.095, 0.042, 0.145);
    const vec3 c2 = vec3(0.360, 0.050, 0.115);
    const vec3 c3 = vec3(0.760, 0.165, 0.105);
    const vec3 c4 = vec3(0.950, 0.480, 0.080);
    const vec3 c5 = vec3(1.000, 0.800, 0.210);
    const vec3 c6 = vec3(1.000, 0.985, 0.860);
    float s = clamp(v, 0.0, 0.999) * 6.0;
    int i = int(floor(s));
    int idx = i + ((fract(s) > b) ? 1 : 0);
    if (idx <= 0) return c0;
    if (idx == 1) return c1;
    if (idx == 2) return c2;
    if (idx == 3) return c3;
    if (idx == 4) return c4;
    if (idx == 5) return c5;
    return c6;
}

vec3 rampAstral(float v, float b) {
    const vec3 c0 = vec3(0.016, 0.024, 0.068);
    const vec3 c1 = vec3(0.036, 0.072, 0.165);
    const vec3 c2 = vec3(0.075, 0.180, 0.320);
    const vec3 c3 = vec3(0.145, 0.440, 0.640);
    const vec3 c4 = vec3(0.420, 0.840, 0.960);
    const vec3 c5 = vec3(0.880, 0.980, 1.000);
    float s = clamp(v, 0.0, 0.999) * 5.0;
    int i = int(floor(s));
    int idx = i + ((fract(s) > b) ? 1 : 0);
    if (idx <= 0) return c0;
    if (idx == 1) return c1;
    if (idx == 2) return c2;
    if (idx == 3) return c3;
    if (idx == 4) return c4;
    return c5;
}

vec3 rampDawn(float v, float b) {
    const vec3 c0 = vec3(0.045, 0.078, 0.190);
    const vec3 c1 = vec3(0.110, 0.200, 0.380);
    const vec3 c2 = vec3(0.320, 0.300, 0.480);
    const vec3 c3 = vec3(0.760, 0.420, 0.340);
    const vec3 c4 = vec3(0.980, 0.690, 0.300);
    const vec3 c5 = vec3(1.000, 0.940, 0.680);
    float s = clamp(v, 0.0, 0.999) * 5.0;
    int i = int(floor(s));
    int idx = i + ((fract(s) > b) ? 1 : 0);
    if (idx <= 0) return c0;
    if (idx == 1) return c1;
    if (idx == 2) return c2;
    if (idx == 3) return c3;
    if (idx == 4) return c4;
    return c5;
}

vec3 rampZephyro(float v, float b) {
    // Stark Lord Ravager monochrome: abyssal ink -> cold slate -> silver -> blinding white-hole!
    const vec3 c0 = vec3(0.015, 0.015, 0.025);
    const vec3 c1 = vec3(0.070, 0.075, 0.110);
    const vec3 c2 = vec3(0.220, 0.235, 0.300);
    const vec3 c3 = vec3(0.560, 0.590, 0.680);
    const vec3 c4 = vec3(0.960, 0.975, 1.000);
    float s = clamp(v, 0.0, 0.999) * 4.0;
    int i = int(floor(s));
    int idx = i + ((fract(s) > b) ? 1 : 0);
    if (idx <= 0) return c0;
    if (idx == 1) return c1;
    if (idx == 2) return c2;
    if (idx == 3) return c3;
    return c4;
}

vec3 rampCosmos(float v, float b) {
    // Deep space purple-indigo -> crimson-violet nebula -> molten stardust gold!
    const vec3 c0 = vec3(0.012, 0.008, 0.028);
    const vec3 c1 = vec3(0.055, 0.025, 0.125);
    const vec3 c2 = vec3(0.185, 0.050, 0.245);
    const vec3 c3 = vec3(0.520, 0.125, 0.255);
    const vec3 c4 = vec3(0.920, 0.460, 0.160);
    const vec3 c5 = vec3(1.000, 0.880, 0.450);
    float s = clamp(v, 0.0, 0.999) * 5.0;
    int i = int(floor(s));
    int idx = i + ((fract(s) > b) ? 1 : 0);
    if (idx <= 0) return c0;
    if (idx == 1) return c1;
    if (idx == 2) return c2;
    if (idx == 3) return c3;
    if (idx == 4) return c4;
    return c5;
}

void main() {
    vec2 puv = vec2(uv.x, 1.0 - uv.y);
    vec2 px = floor(puv * vec2(480.0, 270.0));
    float b = bayer4(px);
    vec2 aspect = vec2(480.0 / 270.0, 1.0);
    vec2 centered = (puv - 0.5) * aspect;
    float t = u_time;
    vec3 col = vec3(0.02, 0.015, 0.045);

    // MODE 0: SCEPTER δ-me13 BOOT TERMINAL
    if (u_mode == 0) {
        vec2 c = centered - vec2(0.0, -0.02);
        float d = length(c);
        float ang = atan(c.y, c.x);
        float grid = 0.0;
        if (puv.y > 0.58) {
            float py = max(0.015, puv.y - 0.56);
            float z = 0.22 / py;
            float gx = (puv.x - 0.5) * z * 3.8;
            float gz = z - t * 1.6;
            float wire = step(0.46, max(abs(fract(gx) - 0.5), abs(fract(gz) - 0.5)));
            grid = wire * clamp(1.0 - z * 0.09, 0.0, 1.0) * (0.35 + 0.65 * u_p1);
        }
        float pulse = u_kick * 0.12 + u_p2 * 0.25;
        float core = exp(-d * (7.5 - 3.5 * u_p1)) * (0.35 + 0.9 * u_p1 + pulse);
        float ring1 = smoothstep(0.014, 0.0, abs(d - (0.14 + 0.06 * u_p1 + u_kick * 0.04)));
        float ring2 = smoothstep(0.010, 0.0, abs(d - (0.28 + 0.09 * u_p1))) * step(0.0, sin(ang * 12.0 + t * 2.5));
        float ring3 = smoothstep(0.008, 0.0, abs(d - (0.42 + 0.06 * sin(t * 1.5)))) * step(0.3, sin(ang * 24.0 - t * 1.8));
        float val = core * 0.90 + grid * 0.42 + (ring1 * 0.72 + ring2 * 0.45 + ring3 * 0.28) * (0.25 + 0.85 * u_p1);
        float sweep = exp(-abs(puv.y - fract(t * 0.45)) * 28.0) * 0.14;
        col = rampSolar(min(val + sweep, 0.95), b);
    }

    // MODE 1: SOLAR ECLIPSE & SCORCHED OKHEMA SKY
    else if (u_mode == 1) {
        vec2 sunPos = vec2(u_cam.x * 0.18, -0.10 + u_cam.y * 0.12);
        vec2 sc = centered - sunPos;
        float d = length(sc);
        float ang = atan(sc.y, sc.x);
        float cld = fbm(vec2(puv.x * 3.4 + t * 0.16 + u_cam.x * 0.6, puv.y * 4.6 - t * 0.05));
        float horizon = pow(clamp(puv.y * 1.05, 0.0, 1.0), 2.1) * 0.36;
        float flareN = fbm(vec2(ang * 3.2 + t * 0.45, d * 5.2 - t * 1.2));
        float sunR = 0.23 + u_kick * 0.015;
        float corona = exp(-abs(d - sunR) * (15.0 - flareN * 5.0)) * (0.72 + 0.22 * u_energy);
        float halo = exp(-max(0.0, d - sunR) * 5.2) * (0.36 + 0.22 * flareN);
        float rays = pow(max(0.0, 0.5 + 0.5 * sin(ang * 10.0 + t * 0.9 + flareN * 3.0)), 3.5) * exp(-d * 2.8) * 0.18;
        float val = horizon + cld * 0.24 + halo + corona * 0.85 + rays;
        col = rampSolar(min(val, 0.94), b);
        if (d < sunR * 0.94 && u_p1 > 0.1) {
            float inner = smoothstep(sunR * 0.62, sunR * 0.94, d);
            vec3 coreCol = mix(vec3(0.020, 0.012, 0.045), vec3(0.30, 0.05, 0.12), inner * (0.4 + 0.6 * flareN));
            col = mix(col, coreCol, u_p1);
        }
    }

    // MODE 2: CORRUPTED BLACK-TIDE CATACOMB & CRIMSON STORM
    else if (u_mode == 2) {
        float storm = fbm(vec2(puv.x * 4.5 + t * 0.55 + u_cam.x, puv.y * 3.2 - t * 0.2));
        float sky = (1.0 - puv.y) * 0.22 + storm * 0.42;
        float bandId = floor(puv.x * 32.0);
        float bandH = hash21(vec2(bandId, floor(t * 6.0)));
        float glitchCol = step(0.84, bandH) * smoothstep(0.95, 0.1, puv.y) * (0.28 + 0.4 * u_snare);
        float boltX = 0.25 + 0.5 * hash21(vec2(floor(t * 4.0), 9.1));
        float jag = (vnoise(vec2(puv.y * 16.0, floor(t * 12.0))) - 0.5) * 0.14;
        float bolt = smoothstep(0.012, 0.0, abs(puv.x - (boltX + jag))) * step(0.45, u_snare) * step(puv.y, 0.82);
        float val = sky + glitchCol * 0.45 + bolt * 0.95 + u_kick * 0.12;
        col = rampSolar(min(val, 0.95), b);
        if (glitchCol > 0.05) col = mix(col, vec3(0.92, 0.14, 0.45), 0.55);
    }

    // MODE 3: CYBER-NEURAL MINDSCAPE & IMPLOSION
    else if (u_mode == 3) {
        float d = length(centered);
        float ang = atan(centered.y, centered.x);
        float impl = u_p1;
        float rings = smoothstep(0.012, 0.0, abs(fract(d * 6.0 + t * (0.35 + impl * 2.4)) - 0.5) * 0.18);
        float spokes = smoothstep(0.92, 0.99, sin(ang * 16.0 - t * 0.8)) * smoothstep(0.12, 0.65, d);
        float hexGrid = step(0.92, max(abs(sin(puv.x * 48.0)), abs(sin(puv.y * 27.0))));
        float sideGold = smoothstep(-0.18, 0.24, centered.x + sin(puv.y * 9.0 + t * 2.5) * 0.08 + impl * 0.45);
        float energyVal = (rings * 0.42 + spokes * 0.35 + hexGrid * 0.12) * (0.55 + 0.65 * u_energy);
        float sing = exp(-d * (8.0 - 5.0 * impl)) * (0.2 + 1.05 * impl + u_kick * 0.22);
        vec3 cold = rampAstral(energyVal + 0.08 + sing * 0.3, b);
        vec3 hot  = rampSolar(min(energyVal * 1.10 + sing * 0.95, 0.94), b);
        col = mix(cold, hot, sideGold);
    }

    // MODE 4: COLOSSAL BLAZING SUN & VOLCANIC SOLAR FLARES
    else if (u_mode == 4) {
        vec2 sunPos = vec2(u_cam.x * 0.12, 0.06 + u_cam.y * 0.14);
        vec2 sc = centered - sunPos;
        float d = length(sc);
        float ang = atan(sc.y, sc.x);
        float swirl = fbm(vec2(ang * 3.0 + t * 0.55, d * 4.5 - t * 1.45));
        float plasma = fbm(sc * 6.2 + vec2(t * 0.85, -t * 1.15) + swirl * 1.5);
        float sunR = 0.25 + u_p1 * 0.11 + u_kick * 0.025;
        float rays = pow(max(0.0, 0.5 + 0.5 * sin(ang * 14.0 - t * 1.6 + swirl * 2.6)), 3.2) * exp(-max(0.0, d - sunR) * 3.4);
        float sunBody = smoothstep(sunR + 0.05, sunR - 0.08, d);
        float sunRim = exp(-abs(d - sunR) * 18.0) * (0.65 + 0.35 * swirl);
        float coronalLoop = exp(-abs(d - (sunR + 0.13 + 0.07 * sin(ang * 4.0 + t * 2.2))) * 18.0) * (0.48 + 0.42 * swirl);
        float outerGlow = exp(-max(0.0, d - sunR) * 4.2) * (0.38 + 0.28 * plasma);
        float interior = sunBody * (0.36 + 0.44 * plasma);
        float val = outerGlow * 0.72 + rays * (0.36 + 0.24 * u_energy) + coronalLoop * 0.62 + sunRim * 0.75 + interior;
        float star = step(0.992, hash21(floor(px * 0.5))) * smoothstep(0.45, 0.85, d);
        col = rampSolar(min(val + u_kick * 0.05, 0.90), b);
        if (star > 0.5 && val < 0.24) col = vec3(1.0, 0.94, 0.75);
    }

    // MODE 5: 3D WARFORGE MATRIX CHESSBOARD & ASTROLABE SKY
    else if (u_mode == 5) {
        float horizonY = 0.48 + u_cam.y * 0.08;
        if (puv.y > horizonY) {
            float py = max(0.008, puv.y - horizonY);
            float z = 0.26 / py;
            float gx = (puv.x - 0.5) * z * 4.2 + u_cam.x * 2.0;
            float gz = z - t * 5.2;
            float line = step(0.44, max(abs(fract(gx) - 0.5), abs(fract(gz) - 0.5)));
            float checker = mod(floor(gx) + floor(gz), 2.0);
            float wave = exp(-abs(fract(z * 0.18 - t * 1.4) - 0.5) * 9.0) * (0.45 + 0.55 * u_kick);
            float fog = clamp(1.0 - z * 0.065, 0.0, 1.0);
            col = rampSolar(min((line * 0.72 + checker * 0.14 + wave * 0.52) * fog, 0.92), b);
        } else {
            vec2 sc = (puv - vec2(0.5, horizonY)) * aspect;
            float d = length(sc);
            float ang = atan(sc.y, sc.x);
            float r1 = smoothstep(0.012, 0.0, abs(d - 0.34));
            float r2 = smoothstep(0.010, 0.0, abs(d - 0.52)) * step(0.0, sin(ang * 16.0 + t * 1.8));
            float r3 = smoothstep(0.014, 0.0, abs(d - 0.19)) * step(-0.2, sin(ang * 8.0 - t * 2.5));
            float glow = exp(-abs(puv.y - horizonY) * 7.5) * (0.55 + 0.25 * u_energy);
            float n = fbm(sc * 4.0 + vec2(t * 0.3, 0.0)) * 0.25;
            col = rampSolar(min(glow + n + r1 * 0.65 + r2 * 0.48 + r3 * 0.72, 0.92), b);
        }
    }

    // MODE 6: HYPER-SPEED 3D SOLAR-RING WARP TUNNEL
    else if (u_mode == 6) {
        vec2 sc = centered - u_cam * 0.12;
        float d = max(0.035, length(sc));
        float ang = atan(sc.y, sc.x);
        float z = 0.72 / d - t * (3.6 + u_p2 * 2.0);
        float ring = smoothstep(0.14, 0.0, abs(fract(z * 0.65) - 0.5));
        float ribs = smoothstep(0.84, 0.98, cos(ang * 12.0 + z * 0.35));
        float turb = fbm(vec2(ang * 2.5, z * 0.45));
        float coreGlow = exp(-d * 4.5) * (0.78 + 0.25 * u_kick);
        float val = ring * 0.55 + ribs * 0.32 + turb * 0.32 + coreGlow * (1.0 - u_p1 * 0.72);
        val *= smoothstep(0.03, 0.14, d) * 0.72 + 0.32;
        col = rampSolar(min(val, 0.93), b);
        if (u_p1 > 0.3 && d < 0.16) {
            float rim = smoothstep(0.11, 0.16, d);
            col = mix(vec3(0.02, 0.01, 0.04), col, rim);
        }
    }

    // MODE 7: SHATTERED GLASS ASTRAL NIGHT & REFLECTIVE MIRROR OCEAN
    else if (u_mode == 7) {
        float yWater = 0.65;
        bool isWater = (puv.y > yWater);
        vec2 q = puv;
        if (isWater) {
            float dy = puv.y - yWater;
            float rip = sin(dy * 95.0 - t * 3.8 + sin(puv.x * 18.0 + t) * 1.5) * (0.008 + dy * 0.03);
            q.y = yWater - dy * 1.25;
            q.x += rip;
        }
        float neb = fbm(vec2(q.x * 3.2 + t * 0.04, q.y * 3.8));
        float aurora = exp(-abs(q.y - 0.32 - sin(q.x * 5.0 + t * 0.5) * 0.08) * 9.0) * (0.32 + 0.25 * neb);
        float horizonGlow = exp(-abs(puv.y - yWater) * 14.0) * (0.28 + 0.25 * u_p2);
        vec2 starCell = floor(q * vec2(240.0, 135.0));
        float sh = hash21(starCell);
        float twinkle = 0.5 + 0.5 * sin(t * (2.0 + sh * 5.0) + sh * 62.8);
        float star = step(0.992, sh) * twinkle * (1.0 - smoothstep(0.55, 0.65, q.y));
        vec2 mc = (q - vec2(0.76, 0.22)) * aspect;
        float moon = max(0.0, smoothstep(0.085, 0.075, length(mc)) - smoothstep(0.078, 0.068, length(mc - vec2(0.032, -0.015)))) * 0.85;
        float val = 0.07 + neb * 0.22 + aurora + horizonGlow + moon + star * 0.8;
        if (isWater) {
            val *= 0.72;
            val += step(0.86, sin((puv.y - yWater) * 140.0 - t * 4.0)) * 0.08;
        }
        col = rampAstral(val, b);
        // Subtle pink-lavender Cyrene aura tinge when u_p1 > 0
        if (u_p1 > 0.05) {
            float pink = aurora * u_p1 * 0.55;
            col = mix(col, vec3(0.95, 0.55, 0.78), clamp(pink, 0.0, 0.5));
        }
        if (u_p3 > 0.01) {
            vec2 rc = (puv - vec2(0.5, 0.74)) * vec2(1.0, 2.8);
            float rd = length(rc);
            float ripRing = exp(-abs(rd - u_p3 * 0.85) * 32.0) * (1.0 - u_p3 * 0.3);
            float skyCrack = exp(-abs(puv.x - 0.5 - sin(puv.y * 14.0) * 0.03) * 45.0) * step(puv.y, yWater) * smoothstep(0.35, 0.95, u_p3);
            vec3 goldTear = rampSolar(0.65 + ripRing * 0.5 + skyCrack * 0.6, b);
            col = mix(col, goldTear, clamp(ripRing + skyCrack, 0.0, 1.0));
        }
    }

    // MODE 8: NEW DAWN SUNRISE (AEDES ELYSIAE EPILOGUE)
    else if (u_mode == 8) {
        float sunY = 0.76 - u_p1 * 0.20;
        vec2 sc = (puv - vec2(0.64, sunY)) * aspect;
        float d = length(sc);
        float ang = atan(sc.y, sc.x);
        float grad = clamp(puv.y * 0.95, 0.0, 1.0);
        float cld = fbm(vec2(puv.x * 2.8 + t * 0.04, puv.y * 5.0)) * 0.22 * smoothstep(0.05, 0.65, puv.y);
        float sunDisc = smoothstep(0.115, 0.095, d);
        float sunGlow = exp(-d * 3.4) * 0.62;
        float shafts = pow(max(0.0, 0.5 + 0.5 * sin(ang * 12.0 + t * 0.15)), 4.0) * exp(-d * 2.0) * 0.16;
        col = rampDawn(min(grad * 0.52 + cld + sunGlow + shafts + sunDisc * 0.85, 0.96), b);
    }

    // MODE 9: AEDES ELYSIAE SUNNY MEMORY -> BLACK-TIDE CORRUPTION BURN (u_p1: 0=peaceful, 1=burning!)
    else if (u_mode == 9) {
        float burn = clamp(u_p1, 0.0, 1.0);
        float cld = fbm(vec2(puv.x * 3.2 + t * 0.12, puv.y * 4.5));
        float skyV = clamp(puv.y * 0.75 + cld * 0.26, 0.0, 0.95);
        vec3 sunny = rampDawn(skyV + 0.12, b);
        vec3 burnt = rampSolar(clamp(puv.y * 0.65 + cld * 0.35 + u_kick * 0.1, 0.0, 0.88), b);
        // Corruption wipe sweeping across the peaceful sky!
        float mask = smoothstep(0.0, 0.25, burn * 1.25 - (1.0 - puv.x) * 0.35 + (cld - 0.5) * 0.35);
        col = mix(sunny, burnt, mask);
        // Dark Black-Tide pixel static creeping in from top-right
        if (burn > 0.35) {
            float tide = step(0.88 - burn * 0.25, hash21(floor(px * 0.25) + floor(t * 10.0))) * smoothstep(0.55, 0.0, puv.y);
            if (tide > 0.5) col = vec3(0.03, 0.015, 0.06);
        }
    }

    // MODE 10: SCEPTER δ-me13 / IRONTOMB BLACK-GOLD CELESTIAL NEURON CORE
    else if (u_mode == 10) {
        // Towering black-gold architectural server columns + pulsing golden neural bus lines!
        float colIdx = floor((puv.x + u_cam.x * 0.3) * 14.0);
        float colLocal = fract((puv.x + u_cam.x * 0.3) * 14.0);
        float colEdge = smoothstep(0.06, 0.0, abs(colLocal - 0.08)) + smoothstep(0.06, 0.0, abs(colLocal - 0.92));
        float colHeight = 0.22 + 0.55 * hash21(vec2(colIdx, 3.7));
        float inPillar = step(abs(puv.y - 0.5), colHeight * 0.55);

        // Flowing vertical circuit pulses inside the Scepter neuron monoliths!
        float pulseY = fract(puv.y * 4.0 - t * (0.9 + hash21(vec2(colIdx, 9.1)) * 1.5));
        float dataPulse = smoothstep(0.18, 0.0, abs(pulseY - 0.5)) * step(0.35, abs(colLocal - 0.5));
        float emeraldMix = u_p1; // emerald-gold Anaxa astrolabe tint when u_p1 > 0

        float bgGlow = exp(-abs(puv.y - 0.52) * 5.0) * 0.34;
        float val = bgGlow + inPillar * (0.14 + colEdge * 0.55 + dataPulse * 0.55) + u_kick * 0.08;
        col = rampSolar(min(val, 0.88), b);
        if (emeraldMix > 0.1 && dataPulse > 0.2) {
            col = mix(col, vec3(0.18, 0.86, 0.64), emeraldMix * 0.65);
        }
    }

    // MODE 11: LORD RAVAGER ZEPHYRO — MONOCHROME WHITE-HOLE VS BLACK-VOID STORM!
    else if (u_mode == 11) {
        // Diagonal high-velocity white-black storm wind bands & annihilation core!
        vec2 sc = centered - u_cam * 0.1;
        // Rotate 28 degrees for violent slashing wind aesthetic
        mat2 r2 = mat2(0.88, -0.47, 0.47, 0.88);
        vec2 rw = r2 * sc;
        float wind = fbm(vec2(rw.x * 2.2 - t * 3.8, rw.y * 14.0 + t * 0.6));
        float streaks = pow(max(0.0, sin(rw.y * 34.0 + wind * 5.5 - t * 9.0)), 4.0);
        float d = length(sc);
        // Blinding white-hole halo ring with pitch-black annihilation center!
        float whiteRing = exp(-abs(d - (0.28 + u_kick * 0.04)) * 16.0) * 0.95;
        float slashRip = exp(-abs(rw.y - sin(t * 14.0) * 0.18) * 35.0) * (0.4 + 0.6 * u_snare);
        float val = wind * 0.34 + streaks * 0.45 + whiteRing + slashRip;
        // Left-vs-Right split if u_p1 > 0.3 (Gold Phainon vs Monochrome Zephyro!)
        col = rampZephyro(min(val, 0.98), b);
        if (d < 0.22 && u_p2 > 0.2) {
            col = mix(col, vec3(0.012, 0.012, 0.022), smoothstep(0.22, 0.14, d));
        }
        if (u_p1 > 0.15) {
            float goldSide = smoothstep(0.08, -0.25, centered.x - sin(puv.y * 12.0 + t * 6.0) * 0.05);
            vec3 goldCol = rampSolar(min(val * 0.92, 0.92), b);
            col = mix(col, goldCol, goldSide * u_p1);
        }
    }

    // MODE 12: DEEP-SPACE SPIRAL GALAXY & COSMIC NEBULA (ICARUS METEOR & NANOOK!)
    else {
        vec2 sc = centered - vec2(u_cam.x * 0.2, u_cam.y * 0.15);
        // Tilted spiral galaxy disc in deep space!
        vec2 g = vec2(sc.x * 0.85, sc.y * 1.85);
        float gd = length(g);
        float ga = atan(g.y, g.x);
        float spiral = pow(max(0.0, 0.5 + 0.5 * sin(ga * 2.0 + gd * 9.5 - t * 0.75)), 2.2) * exp(-gd * 2.1);
        float galCore = exp(-gd * 5.8) * 0.72;
        float neb = fbm(sc * 3.4 + vec2(t * 0.12, -t * 0.08)) * 0.34;
        // Dense crisp multi-layer starfield!
        vec2 sCell1 = floor((px + vec2(t * 18.0 * u_p1, 0.0)) * 0.5);
        float sh1 = hash21(sCell1);
        float star1 = step(0.988, sh1) * (0.55 + 0.45 * sin(t * 4.0 + sh1 * 50.0));

        float val = neb * 0.65 + spiral * (0.58 + 0.25 * u_p2) + galCore * (0.65 + 0.35 * u_p2) + u_kick * 0.06;
        col = rampCosmos(min(val, 0.92), b);
        if (star1 > 0.2 && val < 0.42) {
            col = (sh1 > 0.994) ? vec3(1.0, 0.92, 0.62) : vec3(0.84, 0.92, 1.0);
        }
    }

    fragColor = vec4(col, 1.0);
}
"""

COMP_480_FS = """
#version 330
in vec2 uv;
out vec4 fragColor;

uniform sampler2D u_world;
uniform sampler2D u_sprites;
uniform float u_time;
uniform float u_glitch;
uniform float u_impact_frame;
uniform float u_flash;
uniform vec2  u_shake;
uniform float u_zoom;
uniform float u_fade;
uniform float u_invert_y;  // 1.0 = physically upside-down gravity ("fallin' higher"!)

float hash11(float p) {
    return fract(sin(p * 127.1 + 311.7) * 43758.5453);
}

void main() {
    vec2 base_uv = uv;
    if (u_invert_y > 0.5) {
        base_uv.y = 1.0 - base_uv.y;
    }
    vec2 p = (base_uv - 0.5) / max(0.5, u_zoom) + 0.5 + u_shake;

    if (u_glitch > 0.01) {
        float rowBlock = floor(p.y * 28.0);
        float rnd = hash11(rowBlock + floor(u_time * 24.0) * 17.3);
        if (rnd > (1.0 - u_glitch * 0.48)) {
            float shift = (hash11(rowBlock * 3.1 + floor(u_time * 24.0)) - 0.5) * 0.11 * u_glitch;
            p.x = fract(p.x + shift);
        }
    }

    vec2 p_snap = (floor(p * vec2(480.0, 270.0)) + 0.5) / vec2(480.0, 270.0);
    vec2 sp_uv = vec2(p_snap.x, 1.0 - p_snap.y);

    vec3 bg = texture(u_world, p_snap).rgb;
    vec4 sp = texture(u_sprites, sp_uv);
    vec3 col = mix(bg, sp.rgb, sp.a);

    if (u_impact_frame > 0.05) {
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        vec3 inkGold = (lum > 0.36) ? vec3(1.0, 0.86, 0.30) : vec3(0.02, 0.01, 0.035);
        if (lum > 0.76) inkGold = vec3(1.0, 0.99, 0.92);
        col = mix(col, inkGold, u_impact_frame);
    }

    col = mix(col, vec3(1.0, 0.97, 0.84), clamp(u_flash, 0.0, 1.0));
    col *= clamp(u_fade, 0.0, 1.0);

    fragColor = vec4(col, 1.0);
}
"""

BLOOM_EXTRACT_FS = """
#version 330
in vec2 uv;
out vec4 fragColor;
uniform sampler2D u_src;
void main() {
    vec3 c = texture(u_src, uv).rgb;
    float lum = max(c.r, max(c.g, c.b));
    float w = smoothstep(0.68, 0.99, lum);
    fragColor = vec4(c * w, 1.0);
}
"""

BLUR_FS = """
#version 330
in vec2 uv;
out vec4 fragColor;
uniform sampler2D u_src;
uniform vec2 u_dir;
void main() {
    const float w[5] = float[5](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
    vec3 acc = texture(u_src, uv).rgb * w[0];
    for (int i = 1; i < 5; i++) {
        acc += texture(u_src, uv + u_dir * float(i)).rgb * w[i];
        acc += texture(u_src, uv - u_dir * float(i)).rgb * w[i];
    }
    fragColor = vec4(acc, 1.0);
}
"""

FINAL_1080_FS = """
#version 330
in vec2 uv;
out vec4 fragColor;

uniform sampler2D u_pixel;
uniform sampler2D u_bloom;
uniform sampler2D u_hud;
uniform float u_chroma;
uniform float u_bloom_amt;
uniform float u_crt_amt;

void main() {
    vec2 ca = vec2(u_chroma * 0.0055, 0.0);
    float r = texture(u_pixel, uv + ca).r;
    float g = texture(u_pixel, uv).g;
    float b = texture(u_pixel, uv - ca).b;
    vec3 col = vec3(r, g, b);

    vec3 bloom = texture(u_bloom, uv).rgb;
    col += bloom * u_bloom_amt;

    float py1080 = uv.y * 1080.0;
    float px1080 = uv.x * 1920.0;
    float subY = fract(py1080 * 0.25);
    float subX = fract(px1080 * 0.25);
    float scanline = 1.0 - u_crt_amt * 0.11 * smoothstep(0.68, 0.98, subY);
    float pixelGrid = 1.0 - u_crt_amt * 0.045 * smoothstep(0.78, 0.98, subX);
    col *= scanline * pixelGrid;

    vec2 vc = (uv - 0.5) * vec2(1.15, 1.0);
    float vig = 1.0 - dot(vc, vc) * 0.30;
    col *= clamp(vig, 0.64, 1.0);

    vec2 hud_uv = vec2(uv.x, 1.0 - uv.y);
    vec4 hud = texture(u_hud, hud_uv);
    col = mix(col, hud.rgb, hud.a);

    col = col / (1.0 + col * 0.14);
    col = pow(clamp(col, 0.0, 1.0), vec3(0.96));

    fragColor = vec4(col, 1.0);
}
"""


class GPURenderer:
    def __init__(self):
        self.ctx = moderngl.create_standalone_context()
        self.vbo = self.ctx.buffer(np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype="f4"))

        self.prog_world = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=WORLD_FS)
        self.prog_comp = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=COMP_480_FS)
        self.prog_extract = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLOOM_EXTRACT_FS)
        self.prog_blur = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLUR_FS)
        self.prog_final = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=FINAL_1080_FS)

        self.vao_world = self.ctx.simple_vertex_array(self.prog_world, self.vbo, "in_pos")
        self.vao_comp = self.ctx.simple_vertex_array(self.prog_comp, self.vbo, "in_pos")
        self.vao_extract = self.ctx.simple_vertex_array(self.prog_extract, self.vbo, "in_pos")
        self.vao_blur = self.ctx.simple_vertex_array(self.prog_blur, self.vbo, "in_pos")
        self.vao_final = self.ctx.simple_vertex_array(self.prog_final, self.vbo, "in_pos")

        self.tex_world = self.ctx.texture((PW, PH), 4)
        self.tex_world.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.fbo_world = self.ctx.framebuffer([self.tex_world])

        self.tex_sprites = self.ctx.texture((PW, PH), 4)
        self.tex_sprites.filter = (moderngl.NEAREST, moderngl.NEAREST)

        self.tex_pixel = self.ctx.texture((PW, PH), 4)
        self.tex_pixel.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.fbo_pixel = self.ctx.framebuffer([self.tex_pixel])

        bw, bh = PW // 2, PH // 2
        self.tex_bloom_a = self.ctx.texture((bw, bh), 4)
        self.tex_bloom_a.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_bloom_a.repeat_x = False
        self.tex_bloom_a.repeat_y = False
        self.fbo_bloom_a = self.ctx.framebuffer([self.tex_bloom_a])

        self.tex_bloom_b = self.ctx.texture((bw, bh), 4)
        self.tex_bloom_b.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_bloom_b.repeat_x = False
        self.tex_bloom_b.repeat_y = False
        self.fbo_bloom_b = self.ctx.framebuffer([self.tex_bloom_b])

        self.tex_hud = self.ctx.texture((OUT_W // 2, OUT_H // 2), 4)
        self.tex_hud.filter = (moderngl.NEAREST, moderngl.NEAREST)

        self.fbo_out = self.ctx.simple_framebuffer((OUT_W, OUT_H), components=3)

        self.prog_comp["u_world"].value = 0
        self.prog_comp["u_sprites"].value = 1
        self.prog_extract["u_src"].value = 2
        self.prog_blur["u_src"].value = 3
        self.prog_final["u_pixel"].value = 2
        self.prog_final["u_bloom"].value = 4
        self.prog_final["u_hud"].value = 5

    def render_frame(self, t: float, mode: int, sprites_rgba: np.ndarray, hud_rgba: np.ndarray,
                     energy: float = 0.5, kick: float = 0.0, snare: float = 0.0,
                     p1: float = 0.0, p2: float = 0.0, p3: float = 0.0,
                     cam=(0.0, 0.0), glitch: float = 0.0, impact_frame: float = 0.0,
                     flash: float = 0.0, shake=(0.0, 0.0), zoom: float = 1.0,
                     chroma: float = 0.15, bloom_amt: float = 0.45, crt_amt: float = 0.80,
                     fade: float = 1.0, invert_y: float = 0.0) -> bytes:
        self.fbo_world.use()
        self.ctx.viewport = (0, 0, PW, PH)
        self.prog_world["u_time"].value = float(t)
        self.prog_world["u_mode"].value = int(mode)
        self.prog_world["u_energy"].value = float(energy)
        self.prog_world["u_kick"].value = float(kick)
        self.prog_world["u_snare"].value = float(snare)
        self.prog_world["u_p1"].value = float(p1)
        self.prog_world["u_p2"].value = float(p2)
        self.prog_world["u_p3"].value = float(p3)
        self.prog_world["u_cam"].value = (float(cam[0]), float(cam[1]))
        self.vao_world.render(moderngl.TRIANGLE_STRIP)

        self.tex_sprites.write(sprites_rgba.tobytes())
        self.fbo_pixel.use()
        self.ctx.viewport = (0, 0, PW, PH)
        self.tex_world.use(0)
        self.tex_sprites.use(1)
        self.prog_comp["u_time"].value = float(t)
        self.prog_comp["u_glitch"].value = float(glitch)
        self.prog_comp["u_impact_frame"].value = float(impact_frame)
        self.prog_comp["u_flash"].value = float(flash)
        self.prog_comp["u_shake"].value = (float(shake[0]), float(shake[1]))
        self.prog_comp["u_zoom"].value = float(zoom)
        self.prog_comp["u_fade"].value = float(fade)
        self.prog_comp["u_invert_y"].value = float(invert_y)
        self.vao_comp.render(moderngl.TRIANGLE_STRIP)

        bw, bh = PW // 2, PH // 2
        self.fbo_bloom_a.use()
        self.ctx.viewport = (0, 0, bw, bh)
        self.tex_pixel.use(2)
        self.vao_extract.render(moderngl.TRIANGLE_STRIP)

        for radius in (1.35, 2.85):
            self.fbo_bloom_b.use()
            self.tex_bloom_a.use(3)
            self.prog_blur["u_dir"].value = (radius / bw, 0.0)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)

            self.fbo_bloom_a.use()
            self.tex_bloom_b.use(3)
            self.prog_blur["u_dir"].value = (0.0, radius / bh)
            self.vao_blur.render(moderngl.TRIANGLE_STRIP)

        self.tex_hud.write(hud_rgba.tobytes())
        self.fbo_out.use()
        self.ctx.viewport = (0, 0, OUT_W, OUT_H)
        self.tex_pixel.use(2)
        self.tex_bloom_a.use(4)
        self.tex_hud.use(5)
        self.prog_final["u_chroma"].value = float(chroma)
        self.prog_final["u_bloom_amt"].value = float(bloom_amt)
        self.prog_final["u_crt_amt"].value = float(crt_amt)
        self.vao_final.render(moderngl.TRIANGLE_STRIP)

        raw = self.fbo_out.read(components=3)
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((OUT_H, OUT_W, 3))
        return np.ascontiguousarray(arr[::-1]).tobytes()

    def close(self):
        self.ctx.release()
