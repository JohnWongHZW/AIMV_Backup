"""
World Shaders B (Worlds 4, 5, 6) — Upgraded Theatrical Anime Cinema Pass:
  World 4: Sunlit Spinning Bicycle -> Watered Vivid Sakura Blossom -> Dazzling Shinkai Summer Sky (Scene 5)
  World 5: yuigot Kaguya Prism Cathedral, 3D Audio Musical Staves & Lunar Phase Crown (Scene 6)
  World 6: Deep Midnight Gem-Heart Sanctuary (Scene 7) -> Vertical Cloudbreak Ascent & Textured Super-Moon (Scene 8)
"""
from shaders_common import COMMON_GLSL

# ==============================================================================
# WORLD 4: BICYCLE SPOKES -> WATERED VIVID SAKURA BLOOM -> DAZZLING SUMMER SKY
# ==============================================================================
WORLD_4_BICYCLE_BLOOM = COMMON_GLSL + r"""
uniform sampler2D u_tex_bicycle;
uniform sampler2D u_tex_petal;

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

    float bikeVis   = (1.0 - smoothstep(0.24, 0.36, u_prog));
    float flowerIn  = smoothstep(0.24, 0.35, u_prog);
    float flowerOut = 1.0 - smoothstep(0.56, 0.72, u_prog);
    float flowerVis = flowerIn * flowerOut;
    float skyOpen   = smoothstep(0.48, 0.76, u_prog);

    float horizon = mix(0.30, 0.14, skyOpen);
    vec2 q = vec2(uv.x, uv.y);

    // 1. Deep Vibrant Makoto Shinkai Summer Cobalt-Cerulean Sky!
    float h = clamp((q.y - horizon) / max(0.01, 1.0 - horizon), 0.0, 1.2);
    vec3 zenBlue = mix(vec3(0.06, 0.26, 0.74), vec3(0.04, 0.22, 0.72), skyOpen);
    vec3 midCyan = mix(vec3(0.24, 0.58, 0.92), vec3(0.20, 0.58, 0.96), skyOpen);
    vec3 horGold = mix(vec3(0.92, 0.88, 0.80), vec3(1.06, 0.96, 0.82), skyOpen);

    vec3 col = mix(horGold, midCyan, smoothstep(0.0, 0.38, h));
    col = mix(col, zenBlue, smoothstep(0.30, 0.96, h));

    // Blazing Summer Sun + Optical Lens Flare in Upper-Right Sky
    vec2 sunP = vec2(mix(0.52, 0.40, skyOpen), mix(0.30, 0.32, skyOpen));
    float sunD = length(p - sunP);
    col += vec3(1.48, 1.22, 0.84) * (exp(-sunD * 5.2) * 1.05 + exp(-sunD * 1.75) * 0.36);
    col += vec3(1.75, 1.60, 1.32) * smoothstep(0.056, 0.015, sunD);

    // Anime optical lens-flare rings
    vec2 axis = -sunP;
    for (int f = 1; f <= 4; f++) {
        float ff = float(f);
        vec2 fp = sunP + axis * (ff * 0.45);
        float fr = 0.032 + 0.018 * mod(ff, 2.0);
        float fd = length(p - fp);
        float ring = smoothstep(fr, fr * 0.72, fd) * (0.35 + 0.65 * smoothstep(fr * 0.45, fr * 0.92, fd));
        vec3 fCol = spectralRainbow(fract(ff * 0.27 + 0.15));
        col += fCol * ring * (0.12 + 0.16 * skyOpen) * (0.85 + 0.22 * u_beat);
    }

    // 2. Sculpted Colossal Sunlit Shinkai Cumulonimbus Clouds (parting cleanly behind the sakura blossom!)
    vec2 cUV = vec2(p.x * 1.55 - u_cum_e * 0.06, (q.y - horizon) * 2.6);
    float cd = cloudDensity(cUV, u_time * 0.35);
    // Keep center sky slightly clearer during Act B so the coral-pink sakura blossom pops dramatically against cobalt blue!
    float centerClear = 1.0 - flowerVis * 0.70 * exp(-p.x * p.x * 4.5);
    float towerShape = (exp(-pow((p.x + 0.56) * 1.75, 2.0)) * 0.66 +
                        exp(-pow((p.x - 0.58) * 1.85, 2.0)) * 0.58 +
                        0.26 * skyOpen) * centerClear;
    float cBand = smoothstep(-0.02, 0.08, q.y - horizon) * smoothstep(towerShape + 0.16, towerShape - 0.08, q.y - horizon);
    float cMask = smoothstep(0.42, 0.66, cd * cBand * 1.78);
    vec2 toSun = normalize(sunP - p);
    float dLit = cloudDensity(cUV + toSun * 0.16, u_time * 0.35);
    float shade = clamp((cd - dLit) * 4.2 + 0.48 + (q.y - horizon) * 0.45, 0.0, 1.0);
    vec3 cShad = vec3(0.28, 0.40, 0.68);
    vec3 cLit  = vec3(1.30, 1.24, 1.18);
    vec3 cCol  = mix(cShad, cLit, smoothstep(0.20, 0.84, shade));
    col = mix(col, cCol, cMask * 0.94);

    // 3. Coastal Summer Rolling Emerald Hills & Sparkling Turquoise Sea
    float hill1 = horizon + 0.045 * sin(p.x * 2.6 + u_local_t * 0.45) + 0.020 * fbm4(vec2(p.x * 4.0 + u_local_t * 0.4, 1.0));
    float hill2 = horizon - 0.038 + 0.036 * sin(p.x * 3.8 + u_local_t * 0.85 + 2.0);
    float seaMask = smoothstep(horizon + 0.01, horizon - 0.005, q.y) * smoothstep(hill2 - 0.02, hill2 + 0.02, q.y);
    vec3 seaCol = mix(vec3(0.08, 0.36, 0.68), vec3(0.26, 0.66, 0.88), smoothstep(0.0, 0.12, horizon - q.y));
    float seaGlint = pow(vnoise(vec2(p.x * 42.0, q.y * 85.0 - u_time * 3.0)), 6.0);
    col = mix(col, seaCol + vec3(1.25, 1.18, 0.92) * seaGlint, seaMask);

    float hMask1 = smoothstep(hill1 + 0.005, hill1 - 0.005, q.y);
    float hMask2 = smoothstep(hill2 + 0.005, hill2 - 0.005, q.y);
    float grassTex1 = fbm4(vec2(p.x * 10.0 + u_local_t * 0.8, q.y * 18.0));
    float grassTex2 = fbm4(vec2(p.x * 16.0 + u_local_t * 1.5, q.y * 26.0));
    vec3 hillCol1 = mix(vec3(0.12, 0.34, 0.30), vec3(0.26, 0.52, 0.38), grassTex1) + vec3(0.12, 0.14, 0.04) * smoothstep(0.03, 0.0, hill1 - q.y);
    vec3 hillCol2 = mix(vec3(0.07, 0.22, 0.20), vec3(0.16, 0.38, 0.28), grassTex2);
    col = mix(col, hillCol1, hMask1 * (1.0 - skyOpen * 0.65));
    col = mix(col, hillCol2, hMask2 * (1.0 - skyOpen * 0.75));

    // Sweeping sunlit wind-streaks
    for (int w = 0; w < 3; w++) {
        float fw = float(w);
        float wy = 0.05 + fw * 0.16 - 0.12 + 0.05 * sin(p.x * 2.4 - u_time * 2.2 + fw * 2.0);
        float wd = abs(p.y - wy);
        float dash = smoothstep(0.25, 0.85, sin(p.x * 3.5 - u_time * 4.5 + fw * 3.1));
        col += vec3(1.20, 1.18, 1.12) * exp(-wd * 95.0) * dash * 0.28 * (0.6 + 0.4 * skyOpen);
    }

    // 4. ACT A: Close-up Artistic Spinning Golden Bicycle Wheel ("壊れてしまったら直そう　自転車を")
    if (bikeVis > 0.005) {
        float slideOut = smoothstep(0.22, 0.36, u_prog);
        vec2 wCenter = vec2(-0.34 - slideOut * 0.58, -0.06);
        float wRadius = 0.54;
        float spinAngle = u_local_t * 2.6 + smoothstep(0.05, 0.22, u_prog) * u_local_t * 1.4;
        vec2 wp = (p - wCenter) / wRadius;
        vec2 wRot = rot2(-spinAngle) * wp;
        vec2 wUV = wRot * 0.5 + 0.5;
        if (wUV.x > 0.0 && wUV.x < 1.0 && wUV.y > 0.0 && wUV.y < 1.0) {
            vec4 wh = texture(u_tex_bicycle, vec2(wUV.x, 1.0 - wUV.y));
            float spokeGlint = pow(max(0.0, sin(atan(wRot.y, wRot.x) * 16.0 + u_time * 4.0)), 6.0);
            vec3 whCol = wh.rgb * vec3(1.06, 0.96, 0.84) + vec3(1.38, 1.10, 0.68) * spokeGlint * 0.42;
            col = mix(col, whCol, wh.a * bikeVis);
        }
        // Sleek vintage dark-emerald/gold bicycle fork & seatstay extending cleanly past frame edge!
        float dFork = sdSegment(p, wCenter, wCenter + vec2(0.26, 0.72));
        float dStay = sdSegment(p, wCenter, wCenter + vec2(0.88, 0.16));
        float frameMask = smoothstep(0.014, 0.007, min(dFork, dStay));
        col = mix(col, vec3(0.16, 0.22, 0.26), frameMask * bikeVis * 0.90);
        // Specular metallic highlight along fork edge
        float forkHi = smoothstep(0.006, 0.001, abs(dFork - 0.006));
        col += vec3(1.15, 0.96, 0.72) * forkHi * bikeVis * 0.35;
        float hubD = length(p - wCenter);
        col += vec3(1.38, 1.08, 0.65) * exp(-hubD * 14.0) * bikeVis * (0.50 + 0.32 * u_beat);
    }

    // 5. ACT B: Watered Unfurling Vivid 5-Petal Sakura Blossom ("萎れてしまったら水やろう　花びら")
    if (flowerVis > 0.005) {
        float bloom = smoothstep(0.24, 0.42, u_prog);
        vec2 fCenter = vec2(mix(0.06, 0.0, bloom), mix(-0.02, 0.05, bloom));
        // Graceful botanical sakura branch & dark emerald stem
        vec2 stemBase = fCenter + vec2(-0.22, -0.58);
        vec2 stemMid  = fCenter + vec2(-0.08, -0.24);
        float dStem = min(sdSegment(p, stemBase, stemMid), sdSegment(p, stemMid, fCenter));
        col = mix(col, vec3(0.16, 0.28, 0.22), smoothstep(0.011, 0.005, dStem) * flowerVis * 0.94);

        // Sparkling cyan-ivory arcing water droplets pouring onto the blossom!
        float waterArc = smoothstep(0.24, 0.30, u_prog) * (1.0 - smoothstep(0.44, 0.52, u_prog));
        if (waterArc > 0.01) {
            for (int d = 0; d < 8; d++) {
                float fd = float(d);
                float dt = fract(u_local_t * 0.95 + fd * 0.125);
                vec2 dp = mix(vec2(0.54, 0.38), fCenter + vec2(0.025 * sin(fd * 2.2), 0.02), dt);
                dp.y += sin(dt * PI) * 0.20;
                float dist = length(p - dp);
                float drop = smoothstep(0.018, 0.006, dist);
                float halo = exp(-dist * 38.0);
                col += vec3(0.75, 1.08, 1.48) * (drop * 1.45 + halo * 0.72) * waterArc * sin(dt * PI);
            }
        }

        // Compose 5 individually-animated vivid coral-blush sakura petals!
        float rotBase = u_time * 0.16 + bloom * 0.45;
        float petalScale = mix(0.24, 0.38, bloom) * (1.0 + 0.035 * u_beat);
        float radialPush = mix(0.085, 0.175, bloom);

        for (int k = 0; k < 5; k++) {
            float fk = float(k);
            float targetAng = rotBase + fk * TAU / 5.0;
            float droopAng  = -PI * 0.5 + (fk - 2.0) * 0.30;
            float ang = mix(droopAng, targetAng, bloom);

            vec2 dir = vec2(cos(ang), sin(ang));
            vec2 petCenter = fCenter + dir * radialPush;
            vec2 rel = p - petCenter;
            vec2 loc = rot2(-(ang - PI * 0.5)) * rel;
            vec2 pUV = loc / petalScale + 0.5;
            if (pUV.x > 0.0 && pUV.x < 1.0 && pUV.y > 0.0 && pUV.y < 1.0) {
                vec4 pet = texture(u_tex_petal, vec2(pUV.x, 1.0 - pUV.y));
                vec3 pTint = mix(vec3(0.74, 0.56, 0.68), vec3(1.08, 0.94, 0.98), bloom);
                vec3 pCol = pet.rgb * pTint * (0.94 + 0.18 * u_vocal);
                col = mix(col, pCol, pet.a * flowerVis * 0.96);
            }
        }

        // Crisp dark rose calyx center + glowing golden sakura stamens!
        float cDist = length(p - fCenter);
        col = mix(col, vec3(0.76, 0.24, 0.38), smoothstep(0.048, 0.015, cDist) * flowerVis * (0.6 + 0.4 * bloom));
        col += vec3(1.45, 1.12, 0.50) * exp(-cDist * 18.0) * flowerVis * (0.35 + 0.72 * bloom);
        for (int s = 0; s < 12; s++) {
            float sa = float(s) * TAU / 12.0 + rotBase;
            float sr = mix(0.035, 0.085, bloom);
            vec2 tip = fCenter + vec2(cos(sa), sin(sa)) * sr;
            float dFil = sdSegment(p, fCenter, tip);
            col += vec3(1.35, 1.05, 0.60) * smoothstep(0.004, 0.001, dFil) * flowerVis * bloom * 0.75;
            col += vec3(1.55, 1.22, 0.48) * smoothstep(0.010, 0.003, length(p - tip)) * flowerVis * bloom;
        }
    }

    // 6. Volumetric Sunbeams in Act C
    if (skyOpen > 0.01) {
        vec2 rv = p - sunP;
        float ra = atan(rv.y, rv.x);
        float rays = (0.5 + 0.5 * sin(ra * 16.0 + u_time * 0.35)) *
                     (0.5 + 0.5 * sin(ra * 29.0 - u_time * 0.22));
        col += vec3(1.32, 1.14, 0.82) * rays * exp(-sunD * 1.25) * skyOpen * (0.30 + 0.16 * u_energy);
    }

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

# ==============================================================================
# WORLD 5: YUIGOT KAGUYA PRISM CATHEDRAL, 3D AUDIO MUSICAL STAVES & LUNAR CROWN
# ==============================================================================
WORLD_5_PRISM_INTERLUDE = COMMON_GLSL + r"""
uniform sampler2D u_tex_astro_inner;

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

    float zoom = 1.0 - 0.08 * sin(u_local_t * 0.7) - 0.035 * u_beat;
    vec2 q = rot2(sin(u_local_t * 0.45) * 0.07) * (p * zoom);

    // 1. Deep Cosmic Indigo-Violet Jewel-Box Backdrop + Iridescent Aurora Veils
    vec3 bgTop = vec3(0.04, 0.06, 0.20);
    vec3 bgMid = vec3(0.16, 0.11, 0.34);
    vec3 bgBot = vec3(0.09, 0.16, 0.36);
    vec3 col = mix(bgBot, bgMid, smoothstep(-0.5, 0.15, q.y));
    col = mix(col, bgTop, smoothstep(0.10, 0.60, q.y));

    for (int a = 0; a < 3; a++) {
        float fa = float(a);
        float wave = sin(q.x * (2.5 + fa) + u_time * (0.9 + fa * 0.35) + fbm4(q * 2.5 + fa) * 2.4);
        float band = exp(-abs(q.y - wave * 0.22 + (fa - 1.0) * 0.16) * 8.0);
        vec3 aCol = (a == 0) ? vec3(0.42, 0.88, 1.18) :
                    (a == 1) ? vec3(1.16, 0.52, 0.88) :
                               vec3(1.22, 0.90, 0.52);
        col += aCol * band * (0.26 + 0.24 * u_energy);
    }

    col += starLayer(q + vec2(u_local_t * 0.04, 0.0), 8.5, 0.58, u_time, 1.05);

    // 2. Orbiting Faceted Crystal Prisms Refracting Pastel Spectral Caustics!
    for (int i = 0; i < 7; i++) {
        float fi = float(i);
        float ang = u_local_t * (0.42 + 0.08 * mod(fi, 3.0)) + fi * TAU / 7.0;
        float radX = 0.44 + 0.22 * sin(fi * 2.3 + u_local_t * 0.5);
        float radY = 0.22 + 0.12 * cos(fi * 1.9);
        vec2 cPos = vec2(cos(ang) * radX, sin(ang) * radY);
        vec2 dp = rot2(u_local_t * 0.7 + fi) * (q - cPos);
        float sz = (0.055 + 0.025 * hash11(fi * 9.3)) * (1.0 + 0.16 * u_beat);
        float d = (abs(dp.x) * 1.35 + abs(dp.y) * 0.85) - sz;
        float fill = smoothstep(0.007, -0.005, d);
        float edge = exp(-abs(d) * 140.0);
        float facet = smoothstep(-0.01, 0.01, dp.x) * 0.35 + smoothstep(-0.01, 0.01, dp.y) * 0.25;
        vec3 prismCol = spectralRainbow(fract(fi * 0.17 + u_time * 0.08 + dp.x * 3.0));
        col += prismCol * (fill * (0.26 + facet * 0.36) + edge * 1.30);
        col += vec3(1.38, 1.34, 1.45) * exp(-length(dp - vec2(0.0, sz * 0.7)) * 45.0) * 0.90;
    }

    // 3. Centerpiece Lunar Phase Crown & Rotating Filigree Compass
    vec2 ap = rot2(-u_time * 0.28) * (q / (0.64 * (1.0 + 0.05 * u_beat))) + 0.5;
    if (ap.x > 0.0 && ap.x < 1.0 && ap.y > 0.0 && ap.y < 1.0) {
        vec4 ai = texture(u_tex_astro_inner, ap);
        col += ai.rgb * ai.a * vec3(1.18, 1.02, 1.32) * (0.58 + 0.42 * u_bass);
    }
    for (int m = -2; m <= 2; m++) {
        float fm = float(m);
        vec2 mp = vec2(fm * 0.22, 0.30 - fm * fm * 0.026);
        float mr = mix(0.054, 0.032, abs(fm) * 0.5) * (1.0 + 0.10 * u_beat * (1.0 - abs(fm) * 0.35));
        float phase = abs(fm) * 0.46;
        vec3 mCol = mix(vec3(1.22, 1.12, 0.90), vec3(0.86, 0.94, 1.28), abs(fm) * 0.45);
        col += renderMoon(q, mp, mr, phase, mCol, vec3(0.80, 0.72, 1.24)) * 0.88;
    }

    // 4. Sweeping 3D Luminous 5-Line Musical Staff Ribbons Driven by Live Audio Spectrum!
    float staffWave = 0.12 * sin(q.x * 2.4 - u_time * 1.65) + 0.04 * cos(q.x * 5.2 + u_time * 1.1);
    float specU = clamp((q.x + 0.9) / 1.8, 0.0, 1.0);
    float specVal = sampleSpec(specU);
    float staffCenterY = -0.06 + staffWave + (specVal - 0.35) * 0.065;

    for (int l = -2; l <= 2; l++) {
        float fl = float(l);
        float ly = staffCenterY + fl * 0.026 * (1.0 + 0.22 * sin(q.x * 1.8 + u_time));
        float ld = abs(q.y - ly);
        vec3 lCol = mix(vec3(1.25, 0.98, 0.62), vec3(0.68, 0.94, 1.38), (fl + 2.0) / 4.0);
        col += lCol * (exp(-ld * 155.0) * 0.95 + exp(-ld * 26.0) * 0.15) * (0.78 + 0.52 * u_energy);
    }

    for (int n = 0; n < 10; n++) {
        float fn = float(n);
        float nx = -0.82 + fract(fn * 0.10 + u_local_t * 0.12) * 1.64;
        float nSpec = sampleSpec(clamp((nx + 0.9) / 1.8, 0.0, 1.0));
        float lineSlot = floor(hash11(fn * 13.7) * 5.0) - 2.0;
        float ny = -0.06 + 0.12 * sin(nx * 2.4 - u_time * 1.65) + 0.04 * cos(nx * 5.2 + u_time * 1.1)
                 + (nSpec - 0.35) * 0.065 + lineSlot * 0.026;
        float nd = length(q - vec2(nx, ny));
        float orb = exp(-nd * 64.0) * (1.0 + 1.15 * nSpec) + exp(-nd * 18.0) * 0.32;
        vec3 nCol = spectralRainbow(fract(fn * 0.14 + u_time * 0.05));
        col += nCol * orb * 1.12;
    }

    float rC = length(q);
    float ringP = fract(u_local_t * 0.72);
    float shock = exp(-abs(rC - ringP * 0.95) * 32.0) * (1.0 - ringP) * u_bass;
    col += vec3(1.12, 0.86, 1.38) * shock * 0.62;

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

# ==============================================================================
# WORLD 6: HEARTBEAT SANCTUARY (SCENE 7) & VERTICAL SKY ASCENT TO SUPER-MOON (SCENE 8)
# ==============================================================================
WORLD_6_HEARTBEAT_ASCENT = COMMON_GLSL + r"""
uniform sampler2D u_tex_astro_outer;

float sdHeart(vec2 p) {
    p.x = abs(p.x);
    p.y += 0.25;
    if (p.y + p.x > 1.0)
        return sqrt(dot(p - vec2(0.25, 0.75), p - vec2(0.25, 0.75))) - 0.353553;
    float d1 = dot(p - vec2(0.0, 1.0), p - vec2(0.0, 1.0));
    float d2 = dot(p - 0.5 * max(p.x + p.y, 0.0), p - 0.5 * max(p.x + p.y, 0.0));
    return sqrt(min(d1, d2)) * sign(p.x - p.y);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

    bool isAscent = (u_variant > 0.5);

    if (!isAscent) {
        // =====================================================================
        // SCENE 7: DEEP VELVETY MIDNIGHT HEARTBEAT SANCTUARY
        // =====================================================================
        float rC = length(p);
        vec3 col = mix(vec3(0.07, 0.05, 0.17), vec3(0.015, 0.02, 0.075), smoothstep(0.0, 0.85, rC));

        float neb = fbm6(p * 2.2 + vec2(u_time * 0.02, -u_time * 0.015));
        col += vec3(0.22, 0.10, 0.32) * smoothstep(0.36, 0.78, neb) * 0.46;
        col += vec3(0.30, 0.14, 0.22) * exp(-rC * 2.4) * 0.36;
        col += starLayer(p + vec2(0.0, -u_local_t * 0.008), 8.0, 0.58, u_time, 1.05);
        col += starLayer(p * 1.6 + 2.3, 14.0, 0.50, u_time, 0.65);

        float beatCycle = fract(u_local_t * 0.78);
        float lub = exp(-pow((beatCycle - 0.10) / 0.055, 2.0));
        float dub = exp(-pow((beatCycle - 0.26) / 0.068, 2.0)) * 0.72;
        float hb  = clamp(lub + dub + u_vocal * 0.25, 0.0, 1.35);

        float lalala = smoothstep(0.70, 0.96, u_prog);
        vec2 hCenter = vec2(0.0, 0.05 + lalala * 0.07 + sin(u_time * 1.1) * 0.012);
        float hScale = (0.27 + 0.022 * hb) * (1.0 - 0.10 * lalala);
        vec2 hp = (p - hCenter) / hScale;

        // 1. Concentric Golden-Rose Heartbeat Acoustic Ripple Rings
        for (int k = 0; k < 5; k++) {
            float fk = float(k);
            float age = fract(u_local_t * 0.39 + fk * 0.20);
            float rad = 0.08 + age * 1.05;
            float ang = atan(p.y - hCenter.y, p.x - hCenter.x);
            float waveMod = 1.0 + 0.022 * sin(ang * 8.0 + u_time * 2.2) * u_vocal;
            float ringGlow = exp(-abs(length(p - hCenter) * waveMod - rad) * 62.0) * pow(1.0 - age, 1.6);
            vec3 ringCol = mix(vec3(1.36, 0.68, 0.68), vec3(1.25, 0.96, 0.58), age);
            col += ringCol * ringGlow * (0.52 + 0.42 * hb);
        }

        // 2. Flowing Golden Melody Filaments & Gentle Heartbeat Waveform
        for (int s = 0; s < 3; s++) {
            float fs = float(s);
            float freq = 3.2 + fs * 1.4;
            float amp = (0.042 + 0.042 * u_vocal) * exp(-abs(p.x) * 1.15);
            float yLine = hCenter.y - 0.02 + amp * sin(p.x * freq - u_time * (2.1 + fs * 0.4) + fs * 2.0);
            yLine += 0.052 * hb * exp(-pow(p.x * 7.5, 2.0)) * sin(p.x * 38.0);
            float dLine = abs(p.y - yLine);
            vec3 lCol = (s == 0) ? vec3(1.38, 0.90, 0.62) :
                        (s == 1) ? vec3(1.22, 0.64, 0.80) :
                                   vec3(0.76, 0.88, 1.32);
            col += lCol * (exp(-dLine * 130.0) * 0.80 + exp(-dLine * 24.0) * 0.14);
        }

        // 3. Sculpted Ruby-Rose-Gold Faceted Crystal Heart Core (rich gemstone depth, NOT flat white!)
        float dH = sdHeart(hp);
        float inside = smoothstep(0.022, -0.022, dH);
        float rim    = exp(-abs(dH) * 32.0);
        float halo   = exp(-max(0.0, dH) * 4.8);

        // Internal crystalline triangular refraction facets
        float f1 = abs(sin(hp.x * 5.2 + hp.y * 3.4 + 0.4));
        float f2 = abs(cos(hp.x * 3.8 - hp.y * 5.6 - 0.5));
        float crystal = pow(f1 * f2, 1.2);
        float coreDepth = clamp(-dH * 2.4, 0.0, 1.0);

        vec3 rubyDeep = vec3(0.72, 0.16, 0.34);
        vec3 roseMid  = vec3(1.18, 0.44, 0.58);
        vec3 goldCore = vec3(1.48, 0.96, 0.66);
        vec3 heartCol = mix(rubyDeep, roseMid, crystal * 0.85 + 0.15);
        heartCol = mix(heartCol, goldCore, pow(coreDepth, 1.8) * (0.55 + 0.45 * hb));

        col = mix(col, heartCol * (0.85 + 0.32 * hb), inside * 0.92);
        col += vec3(1.52, 1.10, 0.90) * rim * (0.95 + 0.52 * hb);
        col += vec3(1.18, 0.52, 0.64) * halo * (0.34 + 0.25 * hb);

        // Delicate luminous lunar crescent cradling the heart beneath
        vec2 moonP = hCenter + vec2(0.0, -0.04);
        float rM = length(p - moonP);
        float cradle = exp(-abs(rM - 0.28) * 68.0) * smoothstep(0.06, -0.18, p.y - hCenter.y);
        col += vec3(1.32, 1.12, 0.74) * cradle * (0.75 + 0.35 * lalala);

        col += vec3(1.12, 0.80, 0.48) * exp(-length(p - vec2(0.0, -0.35)) * 1.9) * lalala * 0.38;

        fragColor = vec4(max(col, 0.0), 1.0);
    } else {
        // =====================================================================
        // SCENE 8: SOARING VERTICAL ASCENT THROUGH SILVER CLOUDS TO SUPER-MOON!
        // =====================================================================
        float climb = smoothstep(0.0, 1.0, u_prog);
        float cloudBreak = smoothstep(0.28, 0.62, u_prog);
        float moonRise   = smoothstep(0.42, 0.92, u_prog);

        vec2 q = p * (1.0 - 0.10 * climb - 0.06 * u_breath);

        // 1. Deep Starry High-Altitude Night Vault
        vec3 botCol = mix(vec3(0.32, 0.20, 0.42), vec3(0.08, 0.12, 0.30), cloudBreak);
        vec3 midCol = mix(vec3(0.10, 0.11, 0.28), vec3(0.04, 0.07, 0.22), cloudBreak);
        vec3 topCol = vec3(0.015, 0.03, 0.11);

        vec3 col = mix(botCol, midCol, smoothstep(-0.55, 0.05, q.y));
        col = mix(col, topCol, smoothstep(0.0, 0.55, q.y));

        // 2. Vast Sparkling Star Vault
        float starScroll = u_local_t * 0.055;
        col += starLayer(q + vec2(0.0, starScroll), 7.5, 0.62, u_time, 1.25) * (0.48 + 0.72 * cloudBreak);
        col += starLayer(q * 1.55 + vec2(1.7, starScroll * 1.4), 13.5, 0.55, u_time, 0.80) * (0.42 + 0.78 * cloudBreak);

        // 3. Vivid Rippling Celestial Aurora Curtains (Emerald-Teal, Lavender-Rose & Gold!)
        float aurVis = smoothstep(0.30, 0.68, u_prog);
        if (aurVis > 0.01) {
            for (int k = 0; k < 3; k++) {
                float fk = float(k);
                float xWarp = q.x * (2.2 + fk * 0.8) + u_time * (0.35 + fk * 0.12);
                float curtainY = 0.06 + fk * 0.11 + 0.14 * sin(xWarp) + 0.05 * fbm4(vec2(xWarp * 1.6, u_time * 0.25));
                float vertRays = 0.5 + 0.5 * sin(q.x * (26.0 + fk * 9.0) + fbm4(q * 4.0) * 5.0);
                float dist = q.y - curtainY;
                float mask = smoothstep(-0.04, 0.02, dist) * exp(-max(0.0, dist) * 4.8);
                vec3 aCol = (k == 0) ? vec3(0.28, 0.96, 0.82) :
                            (k == 1) ? vec3(0.92, 0.48, 1.15) :
                                       vec3(1.25, 0.90, 0.48);
                col += aCol * mask * (0.48 + 0.52 * vertRays) * aurVis * (0.42 + 0.30 * u_vocal);
            }
        }

        // 4. Giant Textured Pearl-Silver Kaguya Super-Moon Rising Into Center Sky!
        vec2 moonP = vec2(0.0, mix(0.75, 0.08, moonRise));
        float moonR = mix(0.14, 0.20, moonRise) * (1.0 + 0.04 * u_beat + 0.07 * u_breath);
        col += renderMoon(q, moonP, moonR, 0.0,
                          vec3(1.12, 1.04, 0.90), vec3(0.70, 0.82, 1.32)) * smoothstep(0.30, 0.60, u_prog);

        // Awakening Antique-Gold Astrolabe Encircling Super-Moon
        float astroWake = smoothstep(0.54, 0.95, u_prog);
        if (astroWake > 0.01) {
            vec2 ap = rot2(u_time * 0.08) * ((q - moonP) / (0.64 - 0.10 * u_breath)) + 0.5;
            if (ap.x > 0.0 && ap.x < 1.0 && ap.y > 0.0 && ap.y < 1.0) {
                vec4 ao = texture(u_tex_astro_outer, ap);
                col += ao.rgb * ao.a * vec3(1.28, 1.02, 0.68) * astroWake * (0.62 + 0.50 * u_breath);
            }
        }

        // 5. Golden Storybook Constellation Arcs
        float conVis = (1.0 - smoothstep(0.66, 0.92, u_prog)) * smoothstep(0.05, 0.25, u_prog);
        if (conVis > 0.01) {
            vec2 pts[5];
            pts[0] = vec2(-0.55, -0.10 + (0.4 - climb) * 0.6);
            pts[1] = vec2(-0.24,  0.14 + (0.4 - climb) * 0.6);
            pts[2] = vec2( 0.06, -0.02 + (0.4 - climb) * 0.6);
            pts[3] = vec2( 0.34,  0.22 + (0.4 - climb) * 0.6);
            pts[4] = vec2( 0.62,  0.06 + (0.4 - climb) * 0.6);
            for (int k = 0; k < 4; k++) {
                float dSeg = sdSegment(q, pts[k], pts[k + 1]);
                col += vec3(1.32, 1.02, 0.58) * exp(-dSeg * 145.0) * conVis * 0.88;
            }
            for (int k = 0; k < 5; k++) {
                float dPt = length(q - pts[k]);
                col += vec3(1.42, 1.20, 0.84) * (exp(-dPt * 58.0) + exp(-dPt * 16.0) * 0.24) * conVis;
            }
        }

        // 6. Dramatic Silver-Rimmed Night Clouds Rushing Downward Below Us!
        float cloudLayerY = q.y + climb * 1.15 - 0.25;
        vec2 cUV = vec2(q.x * 1.85, cloudLayerY * 2.4);
        float cd = cloudDensity(cUV, u_time * 0.5);
        float cMask = smoothstep(0.42, 0.72, cd) * smoothstep(0.35, -0.35, cloudLayerY);
        float cRim  = smoothstep(0.36, 0.50, cd) * (1.0 - smoothstep(0.50, 0.68, cd)) * smoothstep(0.45, -0.20, cloudLayerY);
        vec3 cBody  = vec3(0.07, 0.09, 0.20);
        vec3 cEdge  = vec3(0.95, 1.02, 1.38);
        col = mix(col, cBody, cMask * (1.0 - cloudBreak * 0.55));
        col += cEdge * cRim * 0.90;

        // 7. Converging Shooting Stars + Pre-Climax Starlight Inhale!
        for (int s = 0; s < 4; s++) {
            float fs = float(s);
            vec2 stStart = vec2(-0.80 + fs * 0.50, 0.52 - mod(fs, 2.0) * 0.18);
            vec2 stDir   = normalize(moonP - stStart);
            col += shootingStar(q, stStart, stDir, u_local_t * (0.28 + fs * 0.06) + fs * 0.27, 0.0026) * 1.18;
        }
        if (u_breath > 0.01) {
            vec2 mv = q - moonP;
            float ma = atan(mv.y, mv.x);
            float md = length(mv);
            float streaks = pow(0.5 + 0.5 * sin(ma * 32.0 + md * 8.0), 6.0);
            col += vec3(1.45, 1.22, 0.88) * streaks * exp(-abs(md - 0.35 * (1.0 - u_breath * 0.4)) * 6.0) * u_breath * 1.25;
        }

        fragColor = vec4(max(col, 0.0), 1.0);
    }
}
"""
