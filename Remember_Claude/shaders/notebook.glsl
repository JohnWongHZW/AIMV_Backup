// Scene: dusty notebook in a beam of window light. uP0.x = mode (0 intro, 1 outro)

float writingInk(vec2 q, float margin, float seed){
    float lh = 0.042;
    float row = floor(q.y / lh);
    float yl = (fract(q.y / lh) - 0.5) * lh;
    float rh = hash11(row * 7.13 + seed);
    float lx = q.x - margin;
    float len = 0.22 + 0.38 * rh;
    if (lx < 0.0 || lx > len) return 0.0;
    float gaps = smoothstep(0.28, 0.34, noise(vec2(q.x * 15.0 + rh * 50.0, row * 3.1 + seed)));
    float amp = 0.0055 * (0.45 + 0.9 * noise(vec2(q.x * 50.0, row * 1.7 + seed)));
    float ph = q.x * 230.0 + rh * 30.0;
    float w = sin(ph) * amp + sin(q.x * 97.0 + rh * 11.0) * 0.0018;
    float slope = cos(ph) * 230.0 * amp;
    float d = abs(yl + 0.003 - w) / sqrt(1.0 + slope * slope);
    return smoothstep(0.0017, 0.0005, d) * gaps * smoothstep(len, len - 0.02, lx);
}

float pianoDist(vec2 k, out float blackFill, out float keyIdx){
    float d = abs(sdBox(k, vec2(0.25, 0.085)));
    float kx = (k.x + 0.25) / 0.05;
    float b = floor(kx + 0.5);
    keyIdx = floor(kx);
    blackFill = 0.0;
    float inBlack = 1e3;
    if (b >= 1.0 && b <= 9.0){
        float m = mod(b, 7.0);
        if (m == 1.0 || m == 2.0 || m == 4.0 || m == 5.0 || m == 6.0){
            vec2 c = vec2(b * 0.05 - 0.25, 0.037);
            inBlack = sdBox(k - c, vec2(0.0135, 0.048));
            d = min(d, abs(inBlack));
            blackFill = smoothstep(0.001, -0.001, inBlack);
        }
        if (abs(k.y) < 0.085 && inBlack > 0.0) d = min(d, abs(kx - b) * 0.05);
    }
    return d;
}

float pancakeDist(vec2 k, float t, out float steamA){
    float d = 1e3;
    d = min(d, abs(sdEll(k - vec2(0.0, -0.105), vec2(0.235, 0.052))));
    d = min(d, abs(sdEll(k - vec2(0.0, -0.105), vec2(0.17, 0.034))));
    float th = 0.026;
    for (int i = 0; i < 3; i++){
        float y = -0.098 + float(i) * th;
        vec2 v = k - vec2(0.0, y);
        float e = abs(sdEll(v, vec2(0.15, 0.036)));
        if (v.y > 0.0) e = 1e3;
        d = min(d, e);
    }
    float ytop = -0.098 + 3.0 * th;
    d = min(d, sdSeg(k, vec2(-0.15, -0.098), vec2(-0.15, ytop)));
    d = min(d, sdSeg(k, vec2(0.15, -0.098), vec2(0.15, ytop)));
    vec2 tc = vec2(0.0, ytop);
    d = min(d, abs(sdEll(k - tc, vec2(0.15, 0.036))));
    vec2 bv = rot(0.2) * (k - tc - vec2(0.01, 0.006));
    d = min(d, abs(sdBox(bv, vec2(0.03, 0.012)) - 0.003));
    d = min(d, sdSeg(k, tc + vec2(-0.09, -0.028), tc + vec2(-0.09, -0.062)) - 0.0025);
    d = min(d, sdSeg(k, tc + vec2(0.07, -0.03), tc + vec2(0.07, -0.088)) - 0.003);
    // steam
    steamA = 0.0;
    for (int i = 0; i < 3; i++){
        float x0 = -0.05 + 0.05 * float(i);
        float yy = k.y - (tc.y + 0.05);
        if (yy > 0.0 && yy < 0.15){
            float x = x0 + 0.013 * sin(yy * 42.0 - t * 2.4 + float(i) * 2.0) * (0.4 + yy * 6.0);
            float sd = abs(k.x - x);
            steamA = max(steamA, smoothstep(0.0022, 0.0008, sd) * sin(yy / 0.15 * PI));
        }
    }
    return d;
}

void main(){
    vec2 p = P();
    float t = uT;
    float mode = uP0.x;
    float zoom; vec2 cen; float ang;
    if (mode < 0.5){
        zoom = 1.0 + 0.12 * ease(t / 14.0) + 0.22 * ease(range(t, 14.5, 18.5)) + 1.3 * easeIn(range(t, 23.0, 27.2));
        cen = vec2(0.0);
        cen = mix(cen, vec2(0.2, -0.1), ease(range(t, 14.5, 18.5)));
        cen = mix(cen, vec2(-0.2, -0.1), ease(range(t, 19.0, 22.5)));
        cen = mix(cen, vec2(-0.05, -0.12), ease(range(t, 23.0, 27.0)));
        ang = mix(-0.05, 0.0, ease(t / 20.0));
    } else {
        float u = range(t, 204.0, 231.0);
        zoom = mix(1.4, 0.97, ease2(u));
        cen = mix(vec2(-0.15, -0.1), vec2(0.0, 0.0), ease2(u));
        ang = mix(0.035, -0.02, u);
    }
    vec2 q = rot(ang) * p / zoom + cen;
    float pw = 1.4 * PX() / zoom;

    // desk
    float grain = fbm(vec2(q.x * 3.0, q.y * 38.0 + fbm(q * 4.0) * 4.0));
    vec3 col = mix(vec3(0.20, 0.11, 0.055), vec3(0.37, 0.21, 0.10), grain);
    col *= 0.85 + 0.15 * noise(q * vec2(2.0, 90.0));
    float bookD = sdBox(q - vec2(0.02, -0.025), vec2(0.79, 0.48));
    col *= 0.4 + 0.6 * smoothstep(-0.01, 0.08, bookD);
    float coverD = sdBox(q, vec2(0.785, 0.475)) - 0.008;
    vec3 cover = vec3(0.33, 0.11, 0.09) * (0.8 + 0.2 * fbm(q * 20.0));
    col = mix(col, cover, fillAA(coverD, pw));

    float pageD = sdBox(q, vec2(0.765, 0.455));
    // page block edges
    if (pageD > -0.001 && pageD < 0.012){
        vec3 pe = vec3(0.86, 0.80, 0.68) * (0.85 + 0.15 * sin(pageD * 3600.0));
        col = mix(col, pe, fillAA(pageD - 0.009, pw));
    }
    float drawGl = 0.0;
    vec3 inkGold = vec3(0.60, 0.38, 0.11);
    float lightBoost = 0.0;
    if (pageD < 0.002){
        float ax = abs(q.x);
        vec3 pc = paperTex(q + vec2(q.x > 0.0 ? 3.0 : 0.0, 0.0));
        pc *= vec3(1.0, 0.965, 0.88);
        pc *= 1.0 - 0.09 * smoothstep(0.55, 0.85, fbm(q * 5.0 + 7.0));
        float gut = 1.0 - 0.45 * exp(-ax / 0.035) - 0.12 * exp(-ax / 0.15);
        float edge = 1.0 - 0.12 * smoothstep(0.62, 0.765, ax);
        float bulge = 0.96 + 0.06 * sin(ax / 0.765 * PI);
        pc *= gut * edge * bulge;
        float lh = 0.042;
        float ldist = abs(fract(q.y / lh + 0.5) - 0.5) * lh;
        float lines = smoothstep(0.0013, 0.0004, ldist) * step(abs(q.y), 0.40) * step(ax, 0.73) * step(0.04, ax);
        pc = mix(pc, vec3(0.55, 0.65, 0.82) * pc, lines * 0.45);
        float margin = q.x > 0.0 ? 0.10 : -0.68;
        float md = abs(q.x - margin);
        pc = mix(pc, vec3(0.88, 0.45, 0.45) * pc, smoothstep(0.0015, 0.0005, md) * 0.35 * step(abs(q.y), 0.44));
        // watercolor memories (outro)
        if (mode > 0.5){
            float gr = noise(q * 120.0);
            float e; float c;
            float g1 = easeOut(range(t, 205.0, 213.0));
            c = wcBlob(q, vec2(-0.42, -0.2), 0.32 * g1 + 0.001, 3.0, e); pc = pigment(pc, vec3(1.0, 0.78, 0.6), c, e, 0.6, gr);
            c = wcBlob(q, vec2(0.40, -0.2), 0.34 * g1 + 0.001, 7.0, e); pc = pigment(pc, vec3(0.7, 0.78, 1.0), c, e, 0.6, gr);
            float g2 = easeOut(range(t, 208.0, 217.0));
            c = wcBlob(q, vec2(-0.25, 0.25), 0.28 * g2 + 0.001, 11.0, e); pc = pigment(pc, vec3(1.0, 0.72, 0.82), c, e, 0.45, gr);
            c = wcBlob(q, vec2(0.45, 0.22), 0.26 * g2 + 0.001, 17.0, e); pc = pigment(pc, vec3(0.85, 0.75, 1.0), c, e, 0.45, gr);
        }
        // handwriting
        float wr = 0.0;
        if (q.y > 0.03 && q.y < 0.39) wr = writingInk(q, margin + 0.02, q.x > 0.0 ? 5.0 : 1.0);
        pc = mix(pc, vec3(0.33, 0.24, 0.17), wr * (mode > 0.5 ? 0.62 : 0.42));
        // drawings
        float pr = mode > 0.5 ? 1.0 : range(t, 15.4, 18.4);
        float kr = mode > 0.5 ? 1.0 : range(t, 19.4, 22.6);
        float lineA = 0.0;
        {
            vec2 k = q - vec2(0.38, -0.22);
            float blk, kid;
            float d = pianoDist(k, blk, kid);
            float xn = (k.x + 0.27) / 0.54;
            float vis = smoothstep(0.0, 0.06, pr * 1.12 - xn);
            lineA = max(lineA, fillAA(d - 0.0013, pw) * vis);
            drawGl += glow(d, 220.0) * vis * 0.6;
            pc = mix(pc, inkGold * 0.55, blk * vis * 0.85);
            float press = exp(-fract(uBeat) * 3.5) * (mode > 0.5 ? 0.6 : smoothstep(17.5, 18.5, t));
            float key = floor(hash11(floor(uBeat) * 1.37 + 0.5) * 10.0);
            if (kid == key && abs(k.y) < 0.085 && blk < 0.5) lightBoost += press * 0.9 * vis;
            // pen tip sparkle
            if (mode < 0.5 && pr > 0.0 && pr < 1.0){
                vec2 tip = vec2(-0.27 + pr * 1.12 * 0.54, 0.085 - 0.17 * fract(pr * 7.0));
                drawGl += 2.0 * exp(-length(k - tip) * 90.0);
            }
        }
        float steamA;
        {
            vec2 k = q - vec2(-0.38, -0.2);
            float d = pancakeDist(k, t, steamA);
            float yn = (k.y + 0.16) / 0.42;
            float vis = smoothstep(0.0, 0.06, kr * 1.12 - yn);
            lineA = max(lineA, fillAA(d - 0.0013, pw) * vis);
            drawGl += glow(d, 220.0) * vis * 0.6;
            float sv = (mode > 0.5 ? 1.0 : smoothstep(22.0, 23.5, t));
            lineA = max(lineA, steamA * sv * 0.7);
            if (mode < 0.5 && kr > 0.0 && kr < 1.0){
                vec2 tip = vec2(0.18 * sin(kr * 40.0), -0.16 + kr * 1.12 * 0.42);
                drawGl += 2.0 * exp(-length(k - tip) * 90.0);
            }
        }
        pc = mix(pc, inkGold, lineA * 0.9);
        // dust
        if (mode < 0.5){
            float front = mix(-1.4, 1.4, ease(range(t, 6.9, 13.0)));
            float cleared = smoothstep(front + 0.12, front - 0.12, q.x + (fbm(q * 3.0) - 0.5) * 0.6);
            float dust = 1.0 - cleared;
            float df = fbm(q * 12.0) * 0.6 + fbm(q * 50.0) * 0.4;
            vec3 dustCol = vec3(0.6, 0.58, 0.55) * (0.8 + 0.3 * df);
            pc = mix(pc, dustCol, dust * (0.5 + 0.35 * df));
            pc -= dust * 0.14 * step(0.985, hash21(floor(q * 650.0)));
            lightBoost += 0.0;
        }
        col = mix(col, pc, fillAA(pageD, pw));
    }

    // lighting
    vec2 ld = normalize(vec2(1.0, -0.62));
    vec2 lp = p - vec2(-0.95, 0.6);
    float along = dot(lp, ld);
    float across = dot(lp, vec2(-ld.y, ld.x));
    float beamW = (mode > 0.5 ? 0.5 : 0.34) + along * 0.2;
    float beam = smoothstep(beamW, beamW * 0.3, abs(across));
    vec2 wp = rot(0.55) * (q - vec2(-0.2, 0.1)) * vec2(1.25, 1.45);
    float mull = smoothstep(0.0, 0.09, abs(fract(wp.x) - 0.5) - 0.012) * smoothstep(0.0, 0.09, abs(fract(wp.y) - 0.5) - 0.01);
    mull = mix(1.0, mull, mode > 0.5 ? 0.22 : 0.4);
    float li = mode > 0.5 ? 1.0 : (0.12 + 0.88 * ease(t / 4.5));
    vec3 warm = mode > 0.5 ? vec3(0.78, 0.68, 0.56) : vec3(1.05, 0.78, 0.55);
    vec3 amb = mode > 0.5 ? vec3(0.4, 0.37, 0.39) : vec3(0.17, 0.16, 0.21);
    float lightAmt = beam * mull * li;
    col *= amb + warm * lightAmt * 1.08;
    // gold emission from drawings
    vec3 gcol = vec3(1.0, 0.72, 0.32);
    col += gcol * (drawGl * 0.16 + lightBoost * 0.22) * (0.35 + lightAmt);
    // notes floating from piano
    float na = 0.0;
    for (int i = 0; i < 6; i++){
        float fi = float(i);
        float per = 3.4;
        float tt = t - (mode > 0.5 ? 200.0 : 17.6) - fi * 0.57;
        if (tt < 0.0) continue;
        float ph = fract(tt / per); float cyc = floor(tt / per);
        float hx = hash11(cyc * 13.1 + fi * 7.7);
        vec2 base = vec2(0.38 + (hx - 0.5) * 0.42, -0.12);
        vec2 pos = base + vec2(0.035 * sin(ph * 6.0 + fi), ph * 0.3);
        float a = sin(ph * PI) * (mode < 0.5 ? (1.0 - smoothstep(24.0, 26.0, t)) : 1.0);
        float d = noteGlyph((q - pos) * 0.9);
        na = max(na, fillAA(d, pw) * a);
        col += gcol * glow(d, 160.0) * a * 0.35;
    }
    col = mix(col, vec3(1.0, 0.8, 0.45), na * 0.85);
    // volumetric beam + dust motes
    float streak = 0.6 + 0.4 * noise(vec2(across * 22.0, t * 0.12));
    col += warm * 0.07 * beam * li * streak;
    float m1 = motes(p, 9.0, t, 1.0) + motes(p * 1.4 + 3.0, 9.0, t * 0.8, 2.0) * 0.7;
    col += warm * m1 * beam * li * 0.75;
    if (mode < 0.5){
        float front = mix(-1.4, 1.4, ease(range(t, 6.9, 13.0)));
        float burst = win(t, 6.9, 14.0, 0.5, 2.0);
        col += warm * motes(p * 1.2 + vec2(t * 0.25, 0.0), 14.0, t * 2.0, 5.0) * exp(-abs(q.x - front) * 3.0) * burst * 0.9;
    }
    fragColor = vec4(col, 1.0);
}
