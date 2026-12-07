"""
World Shaders A (Worlds 0, 1, 2, 3) — Upgraded Theatrical Anime Cinema Pass:
  World 0: Sunlit Nostalgic Room, Open Notebook, Cozy Pancake Plate & Glowing Piano (Scenes 0, 1, 10)
  World 1: Twilight Storybook, Golden Calligraphy & Crystalline Teardrop Lake (Scene 2)
  World 2: Celestial Sunset-to-Dawn Shinkai Cloud Sea, Mirror Ocean & Astrolabe (Scenes 3 & 9)
  World 3: Rain-Washed Promenade, Backlit Silhouette & Organic Puddle Double Rainbow (Scene 4)
"""
from shaders_common import COMMON_GLSL

# ==============================================================================
# WORLD 0: SUNLIT NOSTALGIC ROOM, OPEN NOTEBOOK, PIANO & COZY PANCAKES
# ==============================================================================
WORLD_0_ROOM_NOTEBOOK = COMMON_GLSL + r"""
uniform sampler2D u_tex_nb_base;
uniform sampler2D u_tex_nb_ink;
uniform sampler2D u_tex_petal;

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

    bool isIntro = (u_variant < 0.5);
    bool isOutro = (u_variant > 1.5);

    float camZoom = isIntro ? mix(1.06, 1.00, u_prog) :
                    isOutro ? mix(0.96, 1.03, u_prog) :
                              mix(1.00, 0.94, u_prog);
    vec2 camOff = vec2(sin(u_time * 0.25) * 0.014, cos(u_time * 0.19) * 0.010);
    vec2 q = (uv - 0.5) * camZoom + 0.5 + camOff;

    // 1. Rich Golden-Hour Room Backdrop & Softly Backlit Afternoon/Morning Window
    vec3 skyWarm = isOutro ? vec3(1.12, 0.88, 0.64) : vec3(1.18, 0.78, 0.44);
    vec3 skyTop  = isOutro ? vec3(0.42, 0.66, 0.96) : vec3(0.46, 0.44, 0.72);
    // Warm cozy shadowed room wall (rich chestnut-sepia gradient)
    vec3 wallCol = mix(vec3(0.18, 0.12, 0.14), vec3(0.46, 0.32, 0.26), smoothstep(0.98, 0.18, q.x));
    wallCol += vec3(0.42, 0.26, 0.16) * smoothstep(0.70, 0.10, length(q - vec2(0.22, 0.78)));

    float winMask = smoothstep(0.55, 0.50, q.x) * smoothstep(0.32, 0.37, q.y);
    float outCloud = fbm4(q * vec2(3.8, 5.2) + vec2(u_time * 0.025, 0.0));
    vec3 outSky = mix(skyWarm, skyTop, smoothstep(0.34, 0.98, q.y));
    outSky += vec3(0.35, 0.25, 0.18) * smoothstep(0.44, 0.76, outCloud);
    float sunD = length((q - vec2(0.14, 0.80)) * vec2(aspect, 1.0));
    outSky += vec3(1.25, 0.88, 0.48) * exp(-sunD * 2.8);

    // Crisp vintage wooden window frame mullions
    float mullV = smoothstep(0.016, 0.008, abs(q.x - 0.28)) * winMask;
    float mullH = smoothstep(0.018, 0.009, abs(q.y - 0.63)) * winMask;
    float winEdge = smoothstep(0.024, 0.010, abs(q.x - 0.525)) * smoothstep(0.31, 0.35, q.y)
                  + smoothstep(0.024, 0.010, abs(q.y - 0.34)) * smoothstep(0.54, 0.50, q.x);
    vec3 col = mix(wallCol, outSky, winMask);
    col = mix(col, vec3(0.14, 0.09, 0.09), clamp(mullV + mullH + winEdge, 0.0, 1.0) * 0.90);

    // Swaying sheer cream lace curtain softly catching golden sunlight
    float sway = sin(u_time * 0.72 + q.y * 4.5) * 0.020 + sin(u_time * 1.25 - q.y * 2.5) * 0.008;
    float curtEdge = 0.23 + 0.10 * (1.0 - q.y) + sway;
    float curtMask = smoothstep(curtEdge + 0.04, curtEdge - 0.05, q.x) * smoothstep(0.28, 0.36, q.y);
    float folds = 0.5 + 0.5 * sin((q.x - sway * 1.4) * 56.0 + sin(q.y * 6.0) * 1.2);
    vec3 curtCol = mix(vec3(0.76, 0.62, 0.52), vec3(1.16, 0.98, 0.78), pow(folds, 1.5));
    col = mix(col, curtCol, curtMask * (0.45 + 0.20 * folds));

    // 2. Warm Rich Walnut Wooden Desk Surface (y < 0.44)
    float deskMask = smoothstep(0.44, 0.415, q.y);
    float py = max(0.02, 0.45 - q.y);
    vec2 deskUV = vec2((q.x - 0.5) / (py * 1.6 + 0.35), 0.32 / (py + 0.08));
    float grain = fbm4(vec2(deskUV.x * 1.8, deskUV.y * 16.0));
    float plank = smoothstep(0.02, 0.06, abs(fract(deskUV.y * 0.9) - 0.5));
    vec3 wood = mix(vec3(0.16, 0.09, 0.07), vec3(0.38, 0.22, 0.14), grain) * (0.82 + 0.18 * plank);
    // Warm golden diagonal window sunlight patch cast across the wooden desk!
    float deskSun = smoothstep(0.78, 0.08, abs((q.x - 0.46) - (0.42 - q.y) * 0.92));
    float mullShadow = 1.0 - 0.42 * smoothstep(0.045, 0.012, abs(q.x - 0.46 - (0.42 - q.y) * 0.85));
    wood *= (0.62 + 1.15 * deskSun * mullShadow);
    wood += vec3(0.24, 0.15, 0.08) * deskSun * pow(max(0.0, 1.0 - py * 2.2), 2.0);
    col = mix(col, wood, deskMask);

    // 3. Cozy Ceramic Plate with Warm Golden Stacked Pancakes on Right Side of Desk (Scene 1!)
    if (!isIntro && !isOutro) {
        float plateVis = smoothstep(0.28, 0.48, u_prog) * 0.95;
        if (plateVis > 0.01) {
            vec2 pc = vec2(0.835, 0.285);
            vec2 dp = (q - pc) * vec2(aspect, 1.0);
            // Contact shadow on desk
            float sh = exp(-dot(dp * vec2(6.5, 22.0), dp * vec2(6.5, 22.0)));
            col *= (1.0 - sh * 0.45 * plateVis);
            // Cream porcelain saucer (perspective ellipse)
            float plateD = length(dp * vec2(1.0, 3.2));
            float plateM = smoothstep(0.135, 0.125, plateD);
            float plateRim = smoothstep(0.118, 0.105, plateD);
            vec3 plateCol = mix(vec3(0.96, 0.90, 0.84), vec3(0.82, 0.74, 0.68), plateRim * 0.5);
            col = mix(col, plateCol, plateM * plateVis);
            // Two fluffy golden-brown pancakes stacked with melting butter pat!
            for (int st = 0; st < 2; st++) {
                vec2 pOff = dp - vec2(0.0, 0.015 + float(st) * 0.022);
                float sideM = smoothstep(0.082, 0.075, abs(pOff.x)) * smoothstep(0.016, 0.010, abs(pOff.y));
                float topD  = length((pOff - vec2(0.0, 0.010)) * vec2(1.0, 3.1));
                float topM  = smoothstep(0.084, 0.078, topD);
                vec3 rimCake = vec3(0.88, 0.68, 0.42);
                vec3 topCake = mix(vec3(0.72, 0.42, 0.20), vec3(0.88, 0.56, 0.26), smoothstep(0.08, 0.0, topD));
                col = mix(col, rimCake, sideM * plateVis);
                col = mix(col, topCake, topM * plateVis);
            }
            // Melting golden butter square & warm honey gleam on top!
            vec2 bp = dp - vec2(0.0, 0.052);
            float butter = smoothstep(0.022, 0.016, max(abs(bp.x), abs(bp.y) * 1.9));
            col = mix(col, vec3(1.18, 0.96, 0.52), butter * plateVis);
        }
    }

    // 4. Open Illustrated Notebook resting in warm sunlight on the desk!
    float nbVis = isIntro ? smoothstep(0.28, 0.92, u_prog) * 0.88 : 1.0;
    vec2 nbCenter = isOutro ? vec2(0.50, 0.255) : vec2(0.47, 0.245);
    vec2 nbSize   = isOutro ? vec2(0.58, 0.46)  : vec2(0.53, 0.42);
    vec2 nbUV = (q - nbCenter) / nbSize + 0.5;
    vec2 nbSample = vec2(nbUV.x, 1.0 - nbUV.y);
    if (nbSample.x > 0.0 && nbSample.x < 1.0 && nbSample.y > 0.0 && nbSample.y < 1.0) {
        vec4 nbBase = texture(u_tex_nb_base, nbSample);
        vec4 nbInk  = texture(u_tex_nb_ink, nbSample);
        // Subtle warm golden-hour gradient across the open paper pages
        float pageLight = 0.72 + 0.34 * smoothstep(0.95, 0.08, nbUV.x + nbUV.y * 0.30);
        vec3 paperCol = nbBase.rgb * vec3(0.96, 0.89, 0.78) * pageLight;
        // Crisp warm-sepia ink sketches visible on the page, awakening with golden shimmer!
        float inkSweep = smoothstep(nbUV.x - 0.22, nbUV.x + 0.14, isOutro ? 1.5 : (isIntro ? 0.35 : u_prog * 1.45));
        float inkGlow = (isOutro ? 0.92 : (isIntro ? 0.12 : 0.72)) * inkSweep * (0.75 + 0.40 * u_vocal + 0.22 * u_beat);
        paperCol = mix(paperCol, vec3(0.30, 0.20, 0.15), nbInk.a * 0.72);
        paperCol += vec3(1.25, 0.86, 0.42) * nbInk.a * inkGlow * 1.15;
        col = mix(col, paperCol, nbBase.a * nbVis);
    }

    // 5. Outro Special Callback: Single Vivid Translucent Sakura Petal Gently Landing on Right Page!
    if (isOutro) {
        float land = smoothstep(0.16, 0.58, u_prog);
        vec2 pPos = mix(vec2(0.76, 0.76), vec2(0.58, 0.27), land * land * (3.0 - 2.0 * land));
        pPos.x += sin(u_time * 1.7) * 0.04 * (1.0 - land);
        float pAng = mix(-0.85, 0.34, land) + sin(u_time * 1.1) * 0.10 * (1.0 - land);
        vec2 dp = (q - pPos) * vec2(aspect, 1.0);
        dp = rot2(pAng) * dp;
        // Soft shadow on paper right beneath petal once landed
        float sh = exp(-dot((dp - vec2(0.008, -0.010)) * 22.0, (dp - vec2(0.008, -0.010)) * 22.0)) * land;
        col *= (1.0 - sh * 0.28);
        vec2 ptUV = dp / 0.115 + 0.5;
        if (ptUV.x > 0.0 && ptUV.x < 1.0 && ptUV.y > 0.0 && ptUV.y < 1.0) {
            vec4 pet = texture(u_tex_petal, vec2(ptUV.x, 1.0 - ptUV.y));
            vec3 petCol = pet.rgb * (1.05 + 0.22 * u_vocal);
            col = mix(col, petCol, pet.a * smoothstep(0.08, 0.22, u_prog));
        }
        float pGlow = exp(-length((q - pPos) * vec2(aspect, 1.0)) * 10.0) * land * (0.35 + 0.20 * sin(u_time * 2.0));
        col += vec3(1.05, 0.65, 0.76) * pGlow;
    }

    // 6. Ethereal Floating Translucent Piano Keys ("たどたどしいピアノ", Scene 1 only!)
    float pianoAlpha = (!isIntro && !isOutro)
        ? smoothstep(0.28, 0.44, u_prog) * (1.0 - smoothstep(0.88, 1.00, u_prog))
        : 0.0;
    if (pianoAlpha > 0.01) {
        vec2 kp = q - vec2(0.55, 0.58);
        kp = rot2(-0.08) * kp;
        float inStrip = smoothstep(0.36, 0.33, abs(kp.x)) * smoothstep(0.082, 0.068, abs(kp.y));
        float keyCoord = (kp.x + 0.35) / 0.70 * 24.0;
        float kId = floor(keyCoord);
        float kFrac = fract(keyCoord);
        float kSpec = sampleSpec(clamp(kId / 24.0 * 0.85 + 0.06, 0.0, 1.0));
        float noteHit = smoothstep(0.30, 0.78, kSpec) * (0.65 + 0.35 * sin(u_time * 3.5 + kId * 1.7));

        float whiteKey = smoothstep(0.04, 0.09, kFrac) * smoothstep(0.96, 0.91, kFrac);
        float oct = mod(kId, 7.0);
        bool hasBlack = (oct == 0.0 || oct == 1.0 || oct == 3.0 || oct == 4.0 || oct == 5.0);
        float blackMask = 0.0;
        if (hasBlack && kp.y > -0.008 && kp.y < 0.072 && kFrac > 0.68) blackMask = 1.0;
        float octPrev = mod(kId - 1.0 + 7.0, 7.0);
        bool hasBlackL = (octPrev == 0.0 || octPrev == 1.0 || octPrev == 3.0 || octPrev == 4.0 || octPrev == 5.0);
        if (hasBlackL && kp.y > -0.008 && kp.y < 0.072 && kFrac < 0.28) blackMask = 1.0;

        vec3 keyCol = mix(vec3(0.96, 0.90, 0.82), vec3(1.38, 0.92, 0.42), noteHit);
        keyCol = mix(keyCol, vec3(0.16, 0.11, 0.16) + vec3(0.92, 0.56, 0.26) * noteHit, blackMask);
        col = mix(col, keyCol, inStrip * whiteKey * pianoAlpha * mix(0.55, 0.82, blackMask));
        col += vec3(1.25, 0.86, 0.42) * inStrip * whiteKey * noteHit * pianoAlpha * 0.55;

        // Rising golden melody light-columns above struck keys
        if (kp.y > 0.04 && abs(kp.x) < 0.35) {
            float colFade = exp(-(kp.y - 0.04) * 6.5) * smoothstep(0.35, 0.28, abs(kp.x));
            float colBar = smoothstep(0.15, 0.45, kFrac) * smoothstep(0.85, 0.55, kFrac);
            col += vec3(1.28, 0.88, 0.46) * colFade * colBar * noteHit * pianoAlpha * 0.72;
        }
    }

    // 7. Curling Warm Honey-Amber Steam Wisps Rising Off the Pancakes!
    float steamVis = (!isIntro && !isOutro) ? smoothstep(0.34, 0.52, u_prog) * (1.0 - smoothstep(0.88, 1.0, u_prog)) : 0.0;
    if (steamVis > 0.01) {
        vec2 sp = q - vec2(0.835, 0.33);
        float sMask = smoothstep(0.18, 0.01, abs(sp.x)) * smoothstep(-0.01, 0.08, sp.y) * smoothstep(0.48, 0.12, sp.y);
        float w1 = sin(sp.y * 18.0 - u_time * 1.45 + fbm4(sp * 6.0 - vec2(0.0, u_time * 0.55)) * 3.0);
        float wisp = exp(-pow(sp.x * 16.0 - w1 * 0.55, 2.0)) * 0.75 +
                     exp(-pow((sp.x + 0.028) * 18.0 + w1 * 0.45, 2.0)) * 0.55;
        col += vec3(1.18, 0.90, 0.62) * wisp * sMask * steamVis * 0.42;
    }

    // 8. Diagonal Volumetric Golden-Hour God-Rays Streaming Through Window
    vec2 rayOrigin = vec2(0.10, 0.88);
    vec2 rv = q - rayOrigin;
    float ang = atan(rv.y, rv.x);
    float dist = length(rv);
    float rayPattern = 0.5 + 0.5 * sin(ang * 19.0 + sin(u_time * 0.45) * 0.5);
    rayPattern *= 0.55 + 0.45 * sin(ang * 37.0 - u_time * 0.25);
    float rayCone = smoothstep(-1.45, -0.95, ang) * smoothstep(-0.08, -0.45, ang);
    float rayDecay = exp(-dist * 1.55);
    vec3 rayCol = isOutro ? vec3(1.18, 0.94, 0.62) : vec3(1.18, 0.84, 0.46);
    col += rayCol * rayPattern * rayCone * rayDecay * (0.28 + 0.12 * u_energy + 0.06 * u_beat);

    // 9. Soft Warm Bokeh Dust Discs
    for (int i = 0; i < 8; i++) {
        float fi = float(i);
        vec2 bp = vec2(
            fract(hash11(fi * 13.7) + u_time * (0.012 + 0.008 * hash11(fi * 5.1))),
            fract(hash11(fi * 29.3) + sin(u_time * 0.35 + fi) * 0.04 + u_time * 0.009)
        );
        float br = mix(0.022, 0.065, hash11(fi * 7.9));
        float bd = length((uv - bp) * vec2(aspect, 1.0));
        float disc = smoothstep(br, br * 0.55, bd) * (0.7 + 0.3 * smoothstep(br * 0.5, br * 0.9, bd));
        col += vec3(1.12, 0.84, 0.52) * disc * 0.13 * (0.65 + 0.35 * sin(u_time * 1.2 + fi * 2.1));
    }

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

# ==============================================================================
# WORLD 1: TWILIGHT STORYBOOK, GOLDEN CALLIGRAPHY & CRYSTALLINE TEARDROP LAKE
# ==============================================================================
WORLD_1_TWILIGHT_TEARS = COMMON_GLSL + r"""
void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

    float horizon = mix(0.36, 0.41, smoothstep(0.25, 0.85, u_prog));
    float camSway = sin(u_time * 0.35) * 0.015;
    vec2 q = vec2(uv.x + camSway, uv.y);
    bool isWater = (q.y < horizon);

    float skyY = isWater ? (horizon + (horizon - q.y) * 1.15) : q.y;
    vec2 skyP = vec2((q.x - 0.5) * aspect, skyY - horizon);

    vec2 rippleDisp = vec2(0.0);
    float rippleSpec = 0.0;
    if (isWater) {
        float depth = max(0.022, horizon - q.y);
        vec2 lakeXZ = vec2((q.x - 0.5) * aspect / (depth * 1.65), 0.38 / depth);
        float tearIntensity = smoothstep(0.26, 0.52, u_prog);
        for (int i = 0; i < 7; i++) {
            float fi = float(i);
            float period = 3.2 + hash11(fi * 11.3) * 1.8;
            float age = mod(u_local_t + fi * 1.37, period);
            vec2 center = vec2(
                (hash11(fi * 7.1 + floor((u_local_t + fi * 1.37) / period)) - 0.5) * 2.2,
                1.2 + hash11(fi * 19.7) * 3.8
            );
            float dist = length(lakeXZ - center);
            float radius = age * 0.95;
            float env = exp(-abs(dist - radius) * 5.8) * exp(-age * 0.95) * tearIntensity;
            float wave = sin((dist - radius) * 28.0) * env;
            vec2 dir = normalize(lakeXZ - center + vec2(1e-4));
            rippleDisp += dir * wave * 0.026;
            rippleSpec += max(0.0, wave) * env * 1.5;
        }
        float breeze = fbm4(lakeXZ * vec2(2.5, 8.0) + vec2(u_time * 0.35, -u_time * 0.15));
        rippleDisp += vec2(breeze - 0.5) * 0.012;
    }

    vec2 evalP = skyP + rippleDisp;
    float evalY = clamp(horizon + evalP.y, 0.0, 1.15);

    // 1. Deep, Velvety Makoto Shinkai Twilight Sky (Indigo Zenith -> Plum -> Coral-Peach Dusk!)
    float duskShift = smoothstep(0.0, 0.85, u_prog);
    vec3 zenCol  = mix(vec3(0.05, 0.07, 0.22), vec3(0.02, 0.04, 0.15), duskShift);
    vec3 midCol  = mix(vec3(0.22, 0.16, 0.38), vec3(0.12, 0.14, 0.34), duskShift);
    vec3 horCol  = mix(vec3(0.92, 0.44, 0.38), vec3(0.68, 0.36, 0.46), duskShift);
    vec3 lowGlow = mix(vec3(1.12, 0.68, 0.42), vec3(0.84, 0.52, 0.54), duskShift);

    float hGrad = clamp((evalY - horizon) / (1.0 - horizon), 0.0, 1.0);
    vec3 sky = mix(horCol, midCol, smoothstep(0.0, 0.40, hGrad));
    sky = mix(sky, zenCol, smoothstep(0.30, 0.95, hGrad));
    sky += lowGlow * exp(-hGrad * 9.5) * 0.45;

    // 2. Twinkling Evening Stars
    float starMask = smoothstep(0.18, 0.68, hGrad);
    sky += starLayer(evalP + vec2(0.0, u_time * 0.002), 8.5, 0.55, u_time, 1.15) * starMask;
    sky += starLayer(evalP * 1.4 - vec2(u_time * 0.003, 0.0), 14.0, 0.48, u_time, 0.72) * starMask;

    // 3. Luminous Crescent Kaguya Moon
    vec2 moonPos = vec2(0.34, 0.34);
    sky += renderMoon(evalP, moonPos, 0.092, 0.72, vec3(1.08, 0.98, 0.84), vec3(0.62, 0.72, 1.08));

    // 4. Layered Painterly Dusk Clouds with Rose-Silver Rim Light
    vec2 cUV = vec2(evalP.x * 1.65 - u_time * 0.025, evalP.y * 3.8);
    float cd = cloudDensity(cUV, u_time * 0.55);
    float cMask = smoothstep(0.46, 0.76, cd) * smoothstep(0.04, 0.24, hGrad) * smoothstep(0.88, 0.45, hGrad);
    float cRim = smoothstep(0.42, 0.56, cd) * (1.0 - smoothstep(0.56, 0.72, cd));
    vec3 cloudBody = mix(vec3(0.11, 0.10, 0.22), vec3(0.46, 0.28, 0.38), exp(-hGrad * 3.5));
    vec3 cloudLit  = mix(vec3(1.05, 0.62, 0.48), vec3(0.70, 0.78, 1.08), smoothstep(0.25, 0.70, hGrad));
    sky = mix(sky, cloudBody, cMask * 0.82);
    sky += cloudLit * cRim * 0.50 * smoothstep(0.03, 0.18, hGrad);

    // 5. Flowing Calligraphic Golden Ink-Light Ribbons ("あやふやな物語歩こうとして")
    for (int r = 0; r < 3; r++) {
        float fr = float(r);
        float yCurve = 0.22 + fr * 0.08 + 0.09 * sin(evalP.x * (2.6 + fr * 0.7) + u_time * (0.65 + fr * 0.18) + fr * 2.0);
        yCurve += 0.03 * sin(evalP.x * 6.5 - u_time * 1.1) * (0.4 + 0.8 * u_vocal);
        float dRib = abs(evalP.y - yCurve);
        float core = exp(-dRib * 125.0);
        float glow = exp(-dRib * 22.0);
        float fadeX = smoothstep(1.05, 0.35, abs(evalP.x));
        vec3 ribCol = mix(vec3(1.18, 0.84, 0.50), vec3(0.68, 0.82, 1.18), fr * 0.44);
        sky += ribCol * (core * 0.88 + glow * 0.18) * fadeX * (0.55 + 0.55 * u_vocal);
    }

    // 6. Layered Mountain Peaks & Delicate Pinpoint Distant Shoreline Lights!
    float ridgeFar = 0.055 + 0.038 * fbm4(vec2(evalP.x * 2.4 + 1.5, 0.5)) + 0.022 * sin(evalP.x * 3.2 - 0.8);
    float ridgeNear = 0.026 + 0.022 * fbm4(vec2(evalP.x * 4.5 + 8.0, 1.5)) + 0.012 * cos(evalP.x * 5.2 + 1.4);
    float farMask  = smoothstep(ridgeFar + 0.004, ridgeFar - 0.004, evalP.y) * step(-0.005, evalP.y);
    float nearMask = smoothstep(ridgeNear + 0.003, ridgeNear - 0.003, evalP.y) * step(-0.005, evalP.y);
    sky = mix(sky, vec3(0.11, 0.11, 0.22), farMask * 0.88);
    sky = mix(sky, vec3(0.05, 0.06, 0.13), nearMask);

    // Delicate pinpoint twinkling harbor lights along shoreline (tiny crisp bokeh dots, NOT blocks!)
    vec2 lightGrid = vec2(evalP.x * 54.0, evalP.y * 54.0);
    vec2 lid = floor(lightGrid);
    vec2 lgv = fract(lightGrid) - 0.5;
    if (lid.y == 0.0) {
        vec2 lrnd = hash22(lid + 11.7);
        if (lrnd.x > 0.55) {
            vec2 loff = vec2((lrnd.x - 0.5) * 0.6, (lrnd.y - 0.5) * 0.42 - 0.18);
            float ld = length(lgv - loff);
            float dotL = exp(-ld * ld * 52.0);
            float tw = 0.72 + 0.28 * sin(u_time * 3.0 + lrnd.y * 30.0);
            vec3 lc = mix(vec3(1.40, 0.92, 0.45), vec3(1.15, 0.72, 0.52), lrnd.y);
            sky += lc * dotL * tw * 1.15;
        }
    }

    // 7. Lake Water Shading & Shimmering Concentric Ripple Highlights
    vec3 col = sky;
    if (isWater) {
        float depth = max(0.001, horizon - q.y);
        float fresnel = mix(0.88, 0.48, smoothstep(0.0, 0.36, depth));
        vec3 deepWater = vec3(0.03, 0.05, 0.14);
        col = mix(deepWater, sky * 0.84, fresnel);
        col += vec3(0.82, 0.92, 1.32) * rippleSpec * 0.72;
        float moonTrack = exp(-abs(q.x - (0.5 + moonPos.x / aspect) + rippleDisp.x * 2.2) * 16.0);
        col += vec3(1.05, 0.94, 0.78) * moonTrack * (0.24 + 0.52 * abs(rippleDisp.y) * 34.0);
    } else {
        // 8. Falling Crystalline Teardrops in Sky
        float dropVis = smoothstep(0.32, 0.52, u_prog) * (1.0 - smoothstep(0.92, 1.0, u_prog));
        if (dropVis > 0.01) {
            for (int i = 0; i < 6; i++) {
                float fi = float(i);
                float spd = 0.24 + hash11(fi * 9.1) * 0.14;
                float cy = 1.08 - fract(u_local_t * spd + hash11(fi * 3.7)) * 0.76;
                float cx = 0.16 + hash11(fi * 17.3 + floor(u_local_t * spd + hash11(fi * 3.7))) * 0.68;
                vec2 dp = (q - vec2(cx, cy)) * vec2(aspect, 1.0);
                float rad = 0.011 + 0.005 * hash11(fi * 23.0);
                float stretch = mix(1.0, 2.2, smoothstep(0.0, rad * 2.0, dp.y));
                float d = length(vec2(dp.x * stretch, dp.y * 0.62));
                float body = smoothstep(rad, rad * 0.45, d);
                float rim  = smoothstep(rad * 1.1, rad * 0.7, d) * (1.0 - smoothstep(rad * 0.65, rad * 0.25, d));
                float spec = exp(-length(dp - vec2(-rad * 0.25, -rad * 0.25)) / (rad * 0.35));
                float trail = exp(-abs(dp.x) * 260.0) * smoothstep(0.0, 0.09, dp.y) * smoothstep(0.14, 0.02, dp.y);
                col += vec3(0.68, 0.88, 1.32) * (body * 0.35 + rim * 1.0 + trail * 0.42) * dropVis;
                col += vec3(1.40, 1.32, 1.20) * spec * 1.15 * dropVis;
            }
        }
        // 9. Dramatic Hero Glowing Teardrop Suspended Right Before Chorus 1!
        float heroT = smoothstep(0.90, 0.975, u_prog);
        if (heroT > 0.005) {
            vec2 hc = vec2(0.0, 0.06);
            vec2 dp = p - hc;
            float rad = mix(0.024, 0.046, heroT) * (1.0 + 0.14 * u_beat);
            float stretch = mix(1.0, 1.9, smoothstep(0.0, rad * 2.0, dp.y));
            float d = length(vec2(dp.x * stretch, dp.y * 0.68));
            float crystal = smoothstep(rad, rad * 0.5, d);
            float halo = exp(-length(dp) * 9.5);
            float flare = exp(-abs(dp.y) * 58.0) * exp(-abs(dp.x) * 4.5);
            col += mix(vec3(0.80, 0.94, 1.38), vec3(1.38, 0.98, 0.62), heroT) * (crystal * 1.25 + halo * 1.05 + flare * 0.85) * heroT;
        }
    }

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

# ==============================================================================
# WORLD 2: CELESTIAL SUNSET-TO-DAWN SHINKAI CLOUD SEA, MIRROR OCEAN & ASTROLABE
# ==============================================================================
WORLD_2_CELESTIAL_DAWN = COMMON_GLSL + r"""
uniform sampler2D u_tex_astro_outer;
uniform sampler2D u_tex_astro_inner;

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;
    bool isFinale = (u_variant > 0.5);

    float camRoll = sin(u_time * 0.28) * 0.020;
    vec2 p = (uv - 0.5) * vec2(aspect, 1.0);
    p = rot2(camRoll) * p;
    vec2 q = p / vec2(aspect, 1.0) + 0.5;

    float dawn = smoothstep(0.05, 0.85, u_prog);
    float horizon = isFinale ? 0.34 : 0.35;
    horizon += sin(u_time * 0.30) * 0.010;

    bool isOcean = (q.y < horizon);
    float sy = isOcean ? (horizon + (horizon - q.y) * 1.06) : q.y;

    vec2 waveOff = vec2(0.0);
    float waveSparkle = 0.0;
    if (isOcean) {
        float depth = max(0.014, horizon - q.y);
        float zDist = 0.45 / depth;
        vec2 oceanUV = vec2((q.x - 0.5) * aspect * (0.4 + zDist * 0.65), zDist - u_cum_e * 1.45);
        float w1 = fbm4(oceanUV * vec2(2.4, 5.2));
        float w2 = vnoise(oceanUV * vec2(11.0, 26.0) + vec2(0.0, u_time * 2.0));
        waveOff = vec2((w1 - 0.5) * 0.042, (w2 - 0.5) * 0.016) * smoothstep(0.0, 0.14, depth);
        waveSparkle = pow(max(0.0, w2), 5.5) * smoothstep(0.0, 0.06, depth);
    }

    vec2 sp = vec2((q.x - 0.5) * aspect, sy - horizon) + waveOff;
    float h = clamp(sp.y / (1.0 - horizon), 0.0, 1.25);

    // 1. Richly Saturated Makoto Shinkai Sunset-to-Dawn Sky!
    // Left/Sunset: deep ultramarine -> crimson-magenta -> molten tangerine-gold
    // Right/Dawn: crystal cobalt-cerulean -> soft lavender-rose -> luminous peach-gold!
    float horizGrad = clamp(q.x * 0.70 + dawn * 0.52 - 0.18, 0.0, 1.0);
    vec3 zenSunset = vec3(0.04, 0.07, 0.26);
    vec3 midSunset = vec3(0.56, 0.18, 0.38);
    vec3 horSunset = vec3(1.22, 0.42, 0.18);

    vec3 zenDawn   = vec3(0.06, 0.19, 0.52);
    vec3 midDawn   = vec3(0.64, 0.34, 0.54);
    vec3 horDawn   = vec3(1.26, 0.72, 0.38);

    vec3 zenCol = mix(zenSunset, zenDawn, horizGrad);
    vec3 midCol = mix(midSunset, midDawn, horizGrad);
    vec3 horCol = mix(horSunset, horDawn, horizGrad);

    vec3 sky = mix(horCol, midCol, smoothstep(0.0, 0.32, h));
    sky = mix(sky, zenCol, smoothstep(0.24, 0.90, h));

    // Luminous Dawn Sun Corona peeking along the horizon!
    vec2 sunPos = vec2(mix(-0.26, 0.10, dawn), mix(0.022, 0.075, dawn));
    float sunDist = length(sp - sunPos);
    vec3 sunCol = mix(vec3(1.38, 0.62, 0.24), vec3(1.45, 0.98, 0.56), dawn);
    sky += sunCol * (exp(-sunDist * 5.2) * 0.95 + exp(-sunDist * 1.75) * 0.34);
    sky += vec3(1.65, 1.32, 0.92) * smoothstep(0.048, 0.014, sunDist);

    // 2. Crisp Sparkling Starfield & Shooting Stars ("星はまた巡ってく / 道標")
    float starVis = smoothstep(0.16, 0.66, h) * (isFinale ? 1.25 : 1.05);
    vec2 rotStars = rot2(u_local_t * 0.015) * (sp - vec2(0.0, 0.30));
    sky += starLayer(rotStars, 7.5, 0.55, u_time, 1.25) * starVis;
    sky += starLayer(rotStars * 1.6 + 3.1, 13.0, 0.50, u_time, 0.80) * starVis;

    for (int s = 0; s < 3; s++) {
        float fs = float(s);
        vec2 stStart = vec2(-0.75 + fs * 0.55, 0.58 - fs * 0.07);
        vec2 stDir   = normalize(vec2(0.85, -0.34));
        sky += shootingStar(sp, stStart, stDir, u_local_t * (0.22 + fs * 0.07) + fs * 0.37, 0.0026) * 1.25;
    }

    // 3. Textured Luminous Kaguya Moon in Upper Sky
    vec2 moonPos = isFinale ? vec2(0.0, 0.36) : vec2(0.32, 0.36);
    float moonR  = isFinale ? 0.135 : 0.098;
    float moonPhase = isFinale ? 0.0 : mix(0.62, 0.22, dawn);
    sky += renderMoon(sp, moonPos, moonR, moonPhase,
                      vec3(1.10, 1.00, 0.84), vec3(0.75, 0.72, 1.18)) * (1.0 + 0.14 * u_beat);

    // 4. Ornate Counter-Rotating Antique-Gold Celestial Astrolabe!
    vec2 astCenter = moonPos;
    float astScale = isFinale ? 0.60 : 0.46;
    float astPulse = 1.0 + 0.022 * u_beat;
    vec2 ap = (sp - astCenter) / (astScale * astPulse);
    vec2 apOut = rot2(u_time * 0.095) * ap + 0.5;
    vec2 apIn  = rot2(-u_time * 0.145) * ap + 0.5;
    float astGlow = (isFinale ? 1.12 : 0.88) * (0.85 + 0.32 * u_vocal + 0.18 * u_beat);
    if (apOut.x > 0.0 && apOut.x < 1.0 && apOut.y > 0.0 && apOut.y < 1.0) {
        vec4 ao = texture(u_tex_astro_outer, apOut);
        sky += ao.rgb * ao.a * vec3(1.28, 0.98, 0.58) * astGlow;
    }
    if (apIn.x > 0.0 && apIn.x < 1.0 && apIn.y > 0.0 && apIn.y < 1.0) {
        vec4 ai = texture(u_tex_astro_inner, apIn);
        sky += ai.rgb * ai.a * vec3(1.18, 1.04, 0.80) * astGlow * 0.90;
    }

    // 5. Finale Extra: Delicate Prismatic Rainbow Halo & Sweeping Melody Light-Ribbons
    if (isFinale) {
        float haloR = length(sp - moonPos);
        float rbRing = exp(-pow((haloR - 0.38) / 0.042, 2.0));
        vec3 rbCol = spectralRainbow(clamp((haloR - 0.32) / 0.12, 0.0, 1.0));
        sky += rbCol * rbRing * 0.38 * smoothstep(0.05, 0.22, h);

        for (int k = 0; k < 2; k++) {
            float fk = float(k);
            float ry = 0.18 + fk * 0.12 + 0.065 * sin(sp.x * 2.8 + u_time * 0.95 + fk * 2.4)
                     + 0.022 * cos(sp.x * 7.0 - u_time * 1.6) * u_vocal;
            float rd = abs(sp.y - ry);
            vec3 rCol = (k == 0) ? vec3(1.32, 0.94, 0.52) : vec3(0.76, 0.92, 1.38);
            sky += rCol * (exp(-rd * 105.0) * 0.85 + exp(-rd * 20.0) * 0.16) * (0.55 + 0.50 * u_vocal);
        }
    }

    // 6. Sculpted Multi-Tiered Makoto Shinkai Painted Cumulus Clouds!
    // Layer A: High sweeping translucent rose-gold cirrus ribbons
    vec2 cirUV = vec2(sp.x * 1.5 - u_cum_e * 0.05, sp.y * 5.8);
    float cir = fbm6(cirUV + vec2(fbm4(cirUV * 1.5) * 0.55));
    float cirMask = smoothstep(0.52, 0.78, cir) * smoothstep(0.28, 0.56, h) * smoothstep(0.95, 0.62, h);
    vec3 cirCol = mix(vec3(1.08, 0.58, 0.56), vec3(1.22, 0.90, 0.70), horizGrad);
    sky = mix(sky, cirCol, cirMask * 0.44);

    // Layer B: Painterly Multi-Tiered Makoto Shinkai Cumulus Clouds (Zero spotty noise, clean horizon!)
    vec2 cScale = vec2(sp.x * 2.1 - u_cum_e * 0.06, sp.y * 3.6);
    float fBase = fbm6(cScale);
    float fFine = fbm4(cScale * 2.4 + vec2(4.2, 1.7));

    // Parting valley around sunPos.x so sunrise/sunset blazes dramatically between sculpted cloud towers!
    float gap = smoothstep(0.06, 0.58, abs(sp.x - sunPos.x * 0.5));
    // Billowing cauliflower top ridge silhouette
    float ridgeProfile = 0.02 + 0.24 * gap + 0.14 * (fBase - 0.35) + 0.045 * (fFine - 0.45);
    float belowRidge = smoothstep(ridgeProfile + 0.025, ridgeProfile - 0.022, sp.y);
    float aboveHor   = smoothstep(-0.02, 0.005, sp.y);
    float cumSolid   = belowRidge * aboveHor * smoothstep(0.18, 0.42, fBase + 0.25 * gap);

    // Painterly directional Shinkai volumetric shading:
    //   - Deep violet-plum shadow at cloud base
    //   - Warm rose-apricot glow through the billowing middle
    //   - Molten peach-gold sunlit crown along the upper ridge & sunward slopes!
    float relH = clamp(sp.y / max(0.06, ridgeProfile), 0.0, 1.0);
    float sunFacing = exp(-sunDist * 1.65) * 0.55;
    float crownRim = smoothstep(0.68, 0.98, relH) + smoothstep(0.032, 0.0, abs(sp.y - ridgeProfile)) * 0.65;
    float puffGrad = clamp(relH * 0.72 + (fFine - 0.45) * 0.38 + sunFacing * 0.42, 0.0, 1.0);

    vec3 cShadow = mix(vec3(0.22, 0.14, 0.36), vec3(0.26, 0.22, 0.44), dawn);
    vec3 cMid    = mix(vec3(0.84, 0.38, 0.48), vec3(0.94, 0.58, 0.62), dawn);
    vec3 cBright = mix(vec3(1.40, 0.82, 0.48), vec3(1.44, 1.08, 0.74), dawn);

    vec3 cumCol = mix(cShadow, cMid, smoothstep(0.12, 0.62, puffGrad));
    cumCol = mix(cumCol, cBright, smoothstep(0.56, 0.96, puffGrad + crownRim * 0.35));

    // Soft atmospheric horizon mist blending cloud base seamlessly into the golden horizon!
    float baseMist = exp(-max(0.0, sp.y) * 16.0);
    cumCol = mix(cumCol, mix(horCol * 0.85, cBright * 0.78, 0.5), baseMist * 0.55);

    sky = mix(sky, cumCol, cumSolid * 0.94);
    // Crisp incandescent silver-gold Mie scattering rim right along top cloud silhouette!
    float rimLine = exp(-pow((sp.y - ridgeProfile) / 0.014, 2.0)) * aboveHor * (0.45 + 0.85 * exp(-sunDist * 1.2));
    sky += cBright * rimLine * 0.88;

    // 7. Volumetric Radial God-Rays Streaming from Dawn Sun!
    vec2 rv = sp - sunPos;
    float rAng = atan(rv.y, rv.x);
    float rays = (0.5 + 0.5 * sin(rAng * 14.0 + u_time * 0.25)) *
                 (0.5 + 0.5 * sin(rAng * 27.0 - u_time * 0.18));
    float rayMask = exp(-sunDist * 1.45) * smoothstep(-0.01, 0.08, sp.y);
    sky += sunCol * rays * rayMask * (isFinale ? 0.32 : 0.24) * (0.85 + 0.22 * u_energy);

    // 8. Mirror Ocean Composite with Razor-Clean Horizon & Sparkling Wave Path
    vec3 col = sky;
    if (isOcean) {
        float depth = max(0.001, horizon - q.y);
        float fresnel = mix(0.92, 0.48, smoothstep(0.0, 0.34, depth));
        vec3 deepSea = mix(vec3(0.04, 0.06, 0.18), vec3(0.05, 0.11, 0.26), dawn);
        col = mix(deepSea, sky * 0.88, fresnel);
        float sunCorridor = exp(-abs(sp.x - sunPos.x) * mix(18.0, 6.0, smoothstep(0.0, 0.35, depth)));
        col += sunCol * sunCorridor * (0.28 + 1.40 * waveSparkle);
        float moonCorridor = exp(-abs(sp.x - moonPos.x) * 11.0);
        col += vec3(0.88, 0.92, 1.28) * moonCorridor * waveSparkle * 0.85;
        // Delicate razor-thin golden horizon gleam (NOT a thick flat bar!)
        col += horCol * exp(-depth * 140.0) * 0.32;
    }

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""

# ==============================================================================
# WORLD 3: RAIN-WASHED PROMENADE, DISTANT SILHOUETTE & PUDDLE DOUBLE RAINBOW
# ==============================================================================
WORLD_3_RAIN_RAINBOW = COMMON_GLSL + r"""
uniform sampler2D u_tex_silhouette;

void main() {
    vec2 uv = gl_FragCoord.xy / u_res;
    float aspect = u_res.x / u_res.y;

    float clearProg = smoothstep(0.42, 0.88, u_prog);
    float rainAmt   = 1.0 - smoothstep(0.40, 0.72, u_prog);
    float rbVis     = smoothstep(0.48, 0.82, u_prog);

    float horizon = mix(0.46, 0.38, smoothstep(0.45, 0.92, u_prog));
    vec2 q = vec2(uv.x + sin(u_time * 0.25) * 0.008, uv.y);
    bool isGround = (q.y < horizon);

    float sy = isGround ? (horizon + (horizon - q.y) * 1.12) : q.y;
    vec2 sp = vec2((q.x - 0.5) * aspect, sy - horizon);

    // Organic wet irregular puddle pool along the promenade center (NO harsh straight road triangles!)
    vec2 puddleRip = vec2(0.0);
    float puddleMask = 0.0;
    if (isGround) {
        float depth = max(0.014, horizon - q.y);
        vec2 gXZ = vec2((q.x - 0.5) * aspect / (depth * 1.35 + 0.14), 0.42 / depth);
        float pn = fbm4(gXZ * vec2(0.85, 0.55) + vec2(1.4, 0.6));
        float centerEnv = exp(-pow(gXZ.x * 0.58, 2.0));
        puddleMask = smoothstep(0.32, 0.56, pn * (0.45 + 0.85 * centerEnv));
        for (int i = 0; i < 6; i++) {
            float fi = float(i);
            float per = 1.6 + hash11(fi * 7.3) * 1.2;
            float age = mod(u_local_t + fi * 0.83, per);
            vec2 rc = vec2((hash11(fi * 13.1) - 0.5) * 1.1, 1.0 + hash11(fi * 5.9) * 3.2);
            float rd = length(gXZ - rc);
            float ring = sin((rd - age * 0.85) * 32.0) * exp(-abs(rd - age * 0.85) * 7.0) * exp(-age * 1.4);
            puddleRip += normalize(gXZ - rc + 1e-4) * ring * 0.024 * (0.15 + 0.85 * rainAmt);
        }
    }

    vec2 evalSP = sp + puddleRip * puddleMask;
    float evalH = clamp(evalSP.y / (1.0 - horizon), 0.0, 1.2);

    // Rich Slate-Blue Rain Sky -> Freshly Washed Cobalt-Cerulean Post-Rain Sky!
    vec3 rainZen = vec3(0.07, 0.10, 0.22);
    vec3 rainHor = vec3(0.32, 0.36, 0.48);
    vec3 clrZen  = vec3(0.11, 0.34, 0.78);
    vec3 clrMid  = vec3(0.42, 0.68, 0.96);
    vec3 clrHor  = vec3(1.14, 0.88, 0.72);

    vec3 skyRain = mix(rainHor, rainZen, smoothstep(0.0, 0.85, evalH));
    vec3 skyClr  = mix(clrHor, clrMid, smoothstep(0.0, 0.35, evalH));
    skyClr = mix(skyClr, clrZen, smoothstep(0.30, 0.95, evalH));
    vec3 sky = mix(skyRain, skyClr, clearProg);

    // Warm golden mist glow down the misty avenue center!
    float mistD = length(evalSP - vec2(0.0, 0.03));
    sky += mix(vec3(0.86, 0.62, 0.44), vec3(1.26, 0.96, 0.68), clearProg) * exp(-mistD * 2.6) * (0.34 + 0.38 * clearProg);

    // Parting clouds: moody rain clouds -> crisp sunlit white post-rain cumulus!
    float cd = cloudDensity(vec2(evalSP.x * 1.6 - u_time * 0.03, evalSP.y * 3.4), u_time * 0.4);
    float cThr = mix(0.38, 0.55, clearProg);
    float cMask = smoothstep(cThr, cThr + 0.26, cd) * smoothstep(0.04, 0.25, evalH);
    vec3 cCol = mix(vec3(0.15, 0.19, 0.30), vec3(1.12, 1.08, 1.10), clearProg);
    sky = mix(sky, cCol, cMask * mix(0.76, 0.56, clearProg));

    // 2. Vivid Physically-Colored Translucent Double Rainbow Arc! ("頭上に虹かかる")
    if (rbVis > 0.01) {
        vec2 rbCenter = vec2(0.02, -0.09);
        float rbDist = length(evalSP - rbCenter);
        float t1 = (rbDist - 0.575) / 0.075;
        float mask1 = smoothstep(0.0, 0.16, t1) * smoothstep(1.0, 0.84, t1);
        float rbAng = atan(evalSP.y - rbCenter.y, evalSP.x - rbCenter.x);
        float sweep = smoothstep(PI * 0.98 - rbVis * PI * 1.12, PI * 1.08 - rbVis * PI * 1.12, rbAng);
        vec3 rb1 = spectralRainbow(clamp(t1, 0.0, 1.0)) * mask1 * sweep;

        float t2 = 1.0 - (rbDist - 0.695) / 0.056;
        float mask2 = smoothstep(0.0, 0.20, t2) * smoothstep(1.0, 0.80, t2);
        vec3 rb2 = spectralRainbow(clamp(t2, 0.0, 1.0)) * mask2 * sweep * 0.42;

        float aboveHor = smoothstep(0.01, 0.10, evalSP.y);
        sky += (rb1 * 0.88 + rb2 * 0.62) * rbVis * aboveHor * (0.92 + 0.18 * u_vocal);
    }

    // 3. Riverside Foliage & Warm Glowing Streetlamps
    float treeLineL = 0.05 + 0.15 * smoothstep(0.32, 0.02, q.x) + 0.03 * fbm4(vec2(q.x * 16.0, 1.0));
    float treeLineR = 0.05 + 0.15 * smoothstep(0.68, 0.98, q.x) + 0.03 * fbm4(vec2(q.x * 16.0 + 7.0, 1.0));
    float treeH = max(treeLineL, treeLineR);
    if (!isGround) {
        float tMask = smoothstep(treeH + 0.008, treeH - 0.008, sp.y) * smoothstep(0.06, 0.22, abs(q.x - 0.5));
        vec3 treeCol = mix(vec3(0.06, 0.08, 0.15), vec3(0.12, 0.22, 0.24), clearProg);
        sky = mix(sky, treeCol, tMask * 0.94);
    }

    vec3 lampGlow = vec3(0.0);
    for (int i = 0; i < 5; i++) {
        float z = 0.18 + float(i) * 0.22;
        float persp = 1.0 / (z * 3.8 + 0.5);
        float lx = 0.16 * persp + 0.035;
        float ly = 0.25 * persp + 0.015;
        float lr = 0.015 * persp;
        for (int side = -1; side <= 1; side += 2) {
            vec2 lp = vec2(float(side) * lx, ly);
            float d = length(evalSP - lp);
            float orb = exp(-d * d / (lr * lr * 2.0)) * 1.35 + exp(-d / (lr * 5.2)) * 0.38;
            lampGlow += vec3(1.38, 0.88, 0.44) * orb * (1.0 - 0.48 * clearProg);
            if (!isGround) {
                float post = smoothstep(0.0026 * persp + 0.0008, 0.0004, abs(sp.x - lp.x))
                           * step(0.0, sp.y) * step(sp.y, lp.y);
                sky = mix(sky, vec3(0.06, 0.07, 0.12), post * 0.80);
            }
        }
    }
    sky += lampGlow;

    // 4. Backlit Receding Walking Silhouette — Feet Planted Exact-Flush on the Wet Promenade!
    float walkProg = smoothstep(0.0, 0.62, u_prog);
    float figVis   = (1.0 - smoothstep(0.45, 0.68, u_prog));
    if (figVis > 0.005) {
        float figScale = mix(0.24, 0.125, walkProg);
        float bob = abs(sin(u_local_t * 3.4)) * 0.003 * figScale * 4.0;
        // Bottom padding of silhouette texture is ~8% of height -> offset downward so shoes touch horizon cleanly!
        vec2 figFoot = vec2(0.50 + mix(0.018, 0.004, walkProg), horizon - figScale * 0.082 + bob);
        vec2 fp = isGround ? vec2(q.x, horizon + (horizon - q.y) + puddleRip.y * 0.7) : q;
        vec2 fUV = vec2(
            (fp.x - figFoot.x) / (figScale * 0.66 / aspect) + 0.5,
            1.0 - (fp.y - figFoot.y) / figScale
        );
        if (fUV.x > 0.0 && fUV.x < 1.0 && fUV.y > 0.0 && fUV.y < 1.0) {
            vec4 sil = texture(u_tex_silhouette, fUV);
            vec3 figCol = mix(sil.rgb, vec3(0.88, 0.70, 0.60), walkProg * 0.50);
            float reflFade = isGround ? (0.55 * (0.35 + 0.65 * puddleMask)) : 1.0;
            sky = mix(sky, figCol, sil.a * figVis * reflFade);
        }
    }

    // 5. Wet Asphalt & Organic Muddy-to-Glass Mirror Puddle Shading
    vec3 col = sky;
    if (isGround) {
        float depth = max(0.001, horizon - q.y);
        vec2 rUV = vec2((q.x - 0.5) / (depth + 0.15), 0.35 / (depth + 0.04));
        float tex = fbm4(rUV * vec2(8.0, 12.0));
        vec3 asphalt = mix(vec3(0.06, 0.07, 0.12), vec3(0.14, 0.14, 0.18), tex);
        vec3 wetRoad = mix(asphalt, sky * 0.44, 0.35 + 0.22 * exp(-depth * 6.0));
        vec3 muddyTint = mix(vec3(0.74, 0.64, 0.58), vec3(1.0, 1.0, 1.0), clearProg);
        vec3 puddleCol = sky * muddyTint * mix(0.76, 0.96, clearProg);
        col = mix(wetRoad, puddleCol, puddleMask);
    }

    // 6. Diagonal Fine Rain Streaks
    if (rainAmt > 0.01) {
        vec2 rainUV = uv * vec2(aspect * 38.0, 9.0);
        rainUV.x += uv.y * 4.5;
        rainUV.y += u_time * 14.0;
        vec2 rid = floor(rainUV);
        vec2 rgv = fract(rainUV);
        float rRnd = hash21(rid);
        if (rRnd > 0.68) {
            float streak = exp(-abs(rgv.x - 0.5) * 32.0) * smoothstep(0.0, 0.4, rgv.y) * smoothstep(1.0, 0.5, rgv.y);
            col += vec3(0.72, 0.85, 1.05) * streak * rainAmt * 0.28;
        }
    }

    fragColor = vec4(max(col, 0.0), 1.0);
}
"""
