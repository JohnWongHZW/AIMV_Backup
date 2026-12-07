// Scene: sky over the sea. dusk -> night -> dawn. Used for chorus 1 and the finale.
// uP0: phase, horizon, trail, wish   uP1: lanterns, figure, moonAmt, milkyway
// uP2: sunX, sunY, sunAmt, meteor     uP3: moonX, moonY, moonR, camX

vec3 pick3(vec3 a, vec3 b, vec3 c, float ph){ return ph < 1.0 ? mix(a, b, ease(ph)) : mix(b, c, ease(ph - 1.0)); }

float nightW(){ return ease(1.0 - abs(uP0.x - 1.0)); }

vec2 bez(vec2 a, vec2 b, vec2 c, float s){ return mix(mix(a, b, s), mix(b, c, s), s); }

float hillY(float x){
    float hz = uP0.y;
    return hz - 0.33 + 0.25 * exp(-pow((x - 0.55) / 0.42, 2.0)) + 0.004 * sin(x * 37.0) + 0.003 * noise(vec2(x * 120.0, 1.0));
}

vec3 objects(vec2 p, vec3 c){
    float hz = uP0.y;
    // wish orb
    if (uP0.w > 0.001){
        vec2 A = vec2(0.52, hz - 0.08), B = vec2(0.15, hz + 0.3), C = vec2(-0.28, hz + 0.43);
        float pr = uP0.w;
        float dmin = 1e3; float along = 0.0;
        vec2 prev = bez(A, B, C, max(pr - 0.55, 0.0));
        for (int k = 1; k <= 16; k++){
            float s = mix(max(pr - 0.55, 0.0), pr, float(k) / 16.0);
            vec2 cur = bez(A, B, C, s);
            float d = sdSeg(p, prev, cur);
            if (d < dmin){ dmin = d; along = float(k) / 16.0; }
            prev = cur;
        }
        vec2 head = bez(A, B, C, pr);
        float fade = 1.0 - smoothstep(0.9, 1.0, pr);
        c += vec3(1.0, 0.82, 0.55) * (exp(-dmin * 320.0) * 0.7 + exp(-dmin * 60.0) * 0.18) * along * fade;
        float hd = length(p - head);
        c += vec3(1.0, 0.9, 0.7) * (exp(-hd * 80.0) * 1.2 + exp(-hd * 18.0) * 0.25) * fade;
        float star = smoothstep(0.85, 1.0, pr) * (1.0 - range(uT, 73.5, 77.0));
        vec2 sv = rot(uT * 0.2) * (p - C);
        float rays = exp(-abs(sv.x) * 500.0) * exp(-abs(sv.y) * 14.0) + exp(-abs(sv.y) * 500.0) * exp(-abs(sv.x) * 14.0);
        float sdd = length(p - C);
        c += vec3(1.0, 0.92, 0.75) * star * (rays * 0.9 + exp(-sdd * 60.0) * 1.3 + exp(-sdd * 9.0) * 0.15) * (0.85 + 0.15 * sin(uT * 5.0));
    }
    // sky lanterns
    if (uP1.x > 0.001){
        for (int i = 0; i < 40; i++){
            float fi = float(i);
            float h1 = hash11(fi * 3.17 + 1.0), h2 = hash11(fi * 7.31 + 2.0), h3 = hash11(fi * 1.93 + 5.0);
            if (h3 > uP1.x) continue;
            float age = uT - (190.6 + h1 * 9.0);
            if (age < 0.0) continue;
            float depth = 0.35 + 0.65 * h2;
            float x0 = (hash11(fi * 4.7 + 9.0) - 0.5) * 1.7;
            if (h3 < 0.15) x0 = 0.45 + (h2 - 0.5) * 0.15;
            float y0 = h3 < 0.15 ? hz - 0.075 : hz + 0.004;
            vec2 pos = vec2(x0 + 0.03 * sin(age * 0.6 + fi) + age * 0.006, y0 + age * 0.032 * depth);
            if (abs(p.x - pos.x) > 0.12 || abs(p.y - pos.y) > 0.12) continue;
            float sz = 0.011 * depth;
            vec2 lv = p - pos;
            float body = sdBox(lv * vec2(1.0, 0.85), vec2(sz * 0.55, sz * 0.6)) - sz * 0.25;
            float flick = 0.85 + 0.15 * sin(uT * 9.0 + fi * 3.0);
            vec3 lc = mix(vec3(1.0, 0.55, 0.2), vec3(1.0, 0.85, 0.55), sat(-lv.y / sz * 0.5 + 0.5));
            float ld = length(lv);
            c = mix(c, lc * 1.4 * flick, smoothstep(PX(), -PX(), body) * depth);
            c += vec3(1.0, 0.6, 0.25) * flick * depth * (exp(-ld / sz * 1.2) * 0.35 + exp(-ld / sz * 0.25) * 0.05);
        }
    }
    return c;
}

vec3 above(vec2 p, float refl){
    float ph = uP0.x; float hz = uP0.y;
    float h = p.y - hz;
    float nw = nightW();
    vec3 lo = pick3(vec3(1.0, 0.60, 0.32), vec3(0.10, 0.10, 0.24), vec3(1.0, 0.80, 0.60), ph);
    vec3 mi = pick3(vec3(0.86, 0.42, 0.50), vec3(0.035, 0.055, 0.15), vec3(0.86, 0.64, 0.74), ph);
    vec3 tp = pick3(vec3(0.15, 0.15, 0.40), vec3(0.010, 0.016, 0.055), vec3(0.24, 0.38, 0.70), ph);
    vec3 c = mix(lo, mi, smoothstep(0.0, 0.22, h));
    c = mix(c, tp, smoothstep(0.12, 0.8, h));
    vec2 sp = uP2.xy;
    vec3 sunC = pick3(vec3(1.0, 0.55, 0.25), vec3(1.0, 0.5, 0.3), vec3(1.0, 0.75, 0.45), ph);
    float sd = length((p - sp) * vec2(0.7, 1.0));
    c += sunC * uP2.z * (0.55 * exp(-sd * 5.0) + 0.25 * exp(-sd * 1.6));
    c += lo * 0.22 * exp(-abs(h) * 16.0) * (1.0 - 0.5 * nw);
    vec2 sp2 = p + vec2(uP3.w, 0.0);

    // stars, milky way, trails
    float sw = nw * smoothstep(0.0, 0.18, h);
    if (sw > 0.001){
        float s = starField(sp2, 90.0, 0.22, 1.0) + starField(sp2, 160.0, 0.16, 2.0) * 0.8 + starField(sp2, 45.0, 0.07, 3.0) * 1.4;
        if (uP1.w > 0.001){
            vec2 mw = rot(-0.6) * (sp2 - vec2(0.1, 0.22));
            float band = exp(-mw.y * mw.y * 16.0);
            float neb = fbm(mw * vec2(2.0, 5.0) + 1.0);
            float dl = smoothstep(0.45, 0.72, fbm(mw * vec2(3.0, 9.0) + 4.0));
            c += (vec3(0.3, 0.28, 0.55) * neb + vec3(0.6, 0.42, 0.5) * neb * neb) * band * uP1.w * 0.6 * (1.0 - dl * 0.75) * sw;
            if (refl < 0.5) s += starField(sp2, 260.0, 0.6 * band, 5.0) * band * uP1.w * 1.3;
        }
        c += vec3(0.9, 0.93, 1.0) * s * sw;
        if (uP0.z > 0.001 && refl < 0.5){
            vec2 pole = vec2(0.42, 0.40);
            vec2 v = p - pole; float r = length(v); float a = atan(v.y, v.x);
            float ringW = 0.0042; float ri = floor(r / ringW);
            float fr = (fract(r / ringW) - 0.5) * ringW;
            float wgt = exp(-fr * fr / 1.4e-6);
            vec3 tr = vec3(0.0);
            float hh = hash11(ri * 0.731 + 3.0);
            if (hh < 0.6){
                float a0 = hash11(ri * 1.37) * TAU + uT * 0.07;
                float len = uP0.z * (0.5 + 0.9 * hash11(ri * 2.1));
                float da = mod(a0 - a, TAU);
                if (da < len){
                    vec3 tint = mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.85, 0.7), hash11(ri * 9.1));
                    tr += tint * wgt * (1.0 - da / len * 0.75) * (0.25 + 0.75 * hash11(ri * 5.3));
                }
            }
            c += tr * sw * 1.1;
        }
    }
    // moon
    if (uP1.z > 0.001){
        vec2 mc = uP3.xy; float mr = uP3.z;
        vec2 mv = (p - mc) / mr; float md = length(mv);
        float disk = smoothstep(1.0 + 1.5 * PX() / mr, 1.0 - 1.5 * PX() / mr, md);
        float maria = fbm(mv * 2.2 + 3.0); float crat = fbm(mv * 8.0);
        vec3 mcol = vec3(1.0, 0.97, 0.88) * (0.74 + 0.26 * smoothstep(0.38, 0.62, maria)) - 0.07 * crat;
        mcol *= 0.78 + 0.22 * sqrt(max(0.0, 1.0 - md * md));
        float vis = uP1.z * smoothstep(-0.005, 0.01, h);
        c += vec3(0.7, 0.78, 1.0) * vis * (0.32 * exp(-max(md - 1.0, 0.0) * 2.2) * step(1.0, md) + 0.10 * exp(-md * 0.45));
        c += vec3(0.7, 0.75, 1.0) * vis * 0.04 * exp(-pow((md - 3.4) * 2.5, 2.0));
        c = mix(c, mcol * 1.15, disk * vis);
    }
    // sun disk
    float sdisk = smoothstep(0.052, 0.047, length(p - sp));
    c = mix(c, vec3(1.0, 0.93, 0.78) * 1.7, sdisk * uP2.z);
    // clouds
    {
        vec2 cq = vec2(sp2.x * 1.2 + uT * 0.012, h * 4.5);
        float cd = fbm(cq + vec2(0.0, 2.0));
        float band = smoothstep(0.03, 0.12, h) * smoothstep(0.6, 0.28, h);
        float cl = smoothstep(0.52, 0.78, cd) * band;
        if (cl > 0.001){
            vec2 lightP = uP1.z > 0.5 && nw > 0.5 ? uP3.xy : sp;
            vec2 toS = normalize(lightP - p + vec2(1e-4));
            float cd2 = fbm(cq + vec2(0.0, 2.0) + vec2(toS.x * 1.2, toS.y * 4.5) * 0.04);
            float lit = sat((cd - cd2) * 8.0 + 0.5);
            vec3 cLit = pick3(vec3(1.0, 0.62, 0.42), vec3(0.22, 0.25, 0.42), vec3(1.0, 0.84, 0.78), ph);
            vec3 cSh = pick3(vec3(0.42, 0.2, 0.34), vec3(0.025, 0.035, 0.08), vec3(0.62, 0.52, 0.68), ph);
            vec3 ccol = mix(cSh, cLit, lit);
            ccol += sunC * uP2.z * 0.5 * exp(-sd * 4.0);
            c = mix(c, ccol, cl * 0.88);
        }
    }
    // distant mountains
    for (int i = 0; i < 2; i++){
        float fi = float(i);
        float side = smoothstep(0.08, 0.55, abs(sp2.x - 0.05 - fi * 0.1));
        float rh = hz + (0.012 + 0.07 * (fbm(vec2(sp2.x * (2.0 + fi), fi * 7.0)) - 0.25)) * side * (1.0 - fi * 0.35);
        if (p.y < rh && h > -0.001){
            vec3 sil = pick3(vec3(0.32, 0.16, 0.26), vec3(0.02, 0.025, 0.05), vec3(0.45, 0.36, 0.5), ph);
            c = mix(c, mix(lo, sil, 0.55 + 0.3 * fi), 0.92);
        }
    }
    if (refl > 0.5) c = objects(p, c);
    // meteors
    if (uP2.w > 0.001 && refl < 0.5){
        for (int i = 0; i < 4; i++){
            float fi = float(i);
            float per = 2.3 + fi * 0.7;
            float tt = uT + fi * 1.3;
            float cyc = floor(tt / per); float ph2 = fract(tt / per) * per;
            if (ph2 > 0.7) continue;
            vec2 st = vec2(-0.6 + 1.4 * hash11(cyc * 3.1 + fi), 0.25 + 0.2 * hash11(cyc * 5.7 + fi));
            vec2 dir = normalize(vec2(-0.85, -0.5));
            vec2 head = st + dir * ph2 * 0.6;
            vec2 tail = head - dir * 0.18;
            float d = sdSeg(p, head, tail);
            float along = sat(dot(p - tail, dir) / 0.18);
            float life = sin(ph2 / 0.7 * PI);
            c += vec3(0.85, 0.9, 1.0) * exp(-d * 1500.0) * along * life * uP2.w * 1.2;
            c += vec3(0.7, 0.8, 1.0) * exp(-d * 250.0) * along * life * uP2.w * 0.15;
        }
    }
    return c;
}

float figureD(vec2 u, float t){
    // standing girl, looking up, long hair and skirt in the wind (local units, height ~0.17)
    float wind = sin(t * 1.7) * 0.5 + sin(t * 2.9) * 0.3;
    float d = sdSeg(u, vec2(-0.008, 0.075), vec2(-0.01, 0.0)) - 0.0055;
    d = min(d, sdSeg(u, vec2(0.008, 0.075), vec2(0.011, 0.0)) - 0.0055);
    float sy = sat((u.y - 0.068) / 0.05);
    float hw = mix(0.036, 0.017, sy);
    float fl = 0.006 * wind * (1.0 - sy) + 0.003 * sin(t * 4.0 + u.y * 60.0) * (1.0 - sy);
    d = min(d, max(abs(u.x + fl) - hw, abs(u.y - 0.093) - 0.025));
    d = min(d, sdSeg(u, vec2(0.0, 0.112), vec2(0.0, 0.138)) - 0.014);
    d = min(d, sdSeg(u, vec2(-0.016, 0.134), vec2(-0.024, 0.098)) - 0.0042);
    d = min(d, sdSeg(u, vec2(0.016, 0.134), vec2(0.026, 0.1)) - 0.0042);
    vec2 hc = vec2(0.002, 0.158);
    d = min(d, length(u - hc) - 0.0135);
    // hair flowing to the left
    vec2 hu = u - vec2(-0.006, 0.12);
    float hy = sat((0.04 - hu.y) / 0.06);
    float hx = -0.012 - 0.02 * hy * (0.6 + 0.4 * wind);
    float hair = sdSeg(u, hc + vec2(-0.004, 0.0), vec2(hx - 0.006, 0.098)) - mix(0.013, 0.006, hy);
    d = min(d, hair);
    return d;
}

void main(){
    vec2 p = P();
    float hz = uP0.y;
    float ph = uP0.x;
    vec3 col;
    if (p.y >= hz){
        col = above(p, 0.0);
    } else {
        float dz = hz - p.y;
        float z = 0.06 / max(dz, 0.0005);
        vec2 wq = vec2((p.x + uP3.w) * z * 2.2, z * 3.2 + uT * 0.22);
        float wv = fbm3(wq * vec2(1.0, 2.0)) - 0.5;
        vec2 rp = vec2(p.x + wv * 0.08 * dz, hz + dz * (1.0 + wv * 0.35));
        col = above(rp, 1.0) * vec3(0.72, 0.76, 0.86);
        vec3 sunC = pick3(vec3(1.0, 0.55, 0.25), vec3(1.0, 0.5, 0.3), vec3(1.0, 0.78, 0.5), ph);
        float spark = pow(noise(vec2(p.x * 90.0 + wv * 10.0, z * 30.0 + uT * 1.5)), 7.0);
        float gx = p.x - uP2.x;
        col += sunC * spark * 3.0 * exp(-gx * gx / (0.002 + dz * dz * 0.6)) * uP2.z * smoothstep(-0.06, 0.02, uP2.y - hz);
        if (uP1.z > 0.001){
            float mx = p.x - uP3.x;
            col += vec3(0.8, 0.85, 1.0) * spark * 2.0 * exp(-mx * mx / (0.0015 + dz * dz * 0.5)) * uP1.z * nightW();
        }
        col *= mix(1.0, 0.6, smoothstep(0.0, 0.45, dz));
        col += pick3(vec3(1.0, 0.6, 0.35), vec3(0.08, 0.08, 0.2), vec3(1.0, 0.8, 0.6), ph) * 0.12 * exp(-dz * 40.0);
    }
    // foreground hill with grass
    float hy = hillY(p.x);
    float grassN = noise(vec2(p.x * 260.0, 0.0));
    float blade = hy + 0.006 * grassN * grassN + 0.004 * pow(abs(sin(p.x * 410.0 + sin(p.x * 31.0) * 3.0 + uT * 1.2 * 0.0)), 6.0);
    vec3 sil = pick3(vec3(0.12, 0.06, 0.09), vec3(0.008, 0.01, 0.022), vec3(0.17, 0.12, 0.18), ph);
    vec3 rimC = pick3(vec3(1.0, 0.55, 0.35), vec3(0.25, 0.3, 0.55), vec3(1.0, 0.75, 0.6), ph);
    if (p.y < blade + 0.003){
        float m = smoothstep(blade + PX(), blade - PX(), p.y);
        float rim = exp(-(blade - p.y) * 70.0) * 0.35;
        vec3 hc = sil + rimC * rim + sil * 0.5 * fbm(p * vec2(40.0, 10.0));
        col = mix(col, hc, m);
    }
    // girl on the hill
    if (uP1.y > 0.001){
        float fx = 0.47;
        float fy = hillY(fx) - 0.004;
        float s = 0.78;
        vec2 u = (p - vec2(fx, fy)) / s;
        float d = figureD(u, uT) * s;
        float m = smoothstep(PX(), -PX(), d) * uP1.y;
        float rim = smoothstep(-0.004, 0.0, d);
        vec3 fc = sil * 0.9 + rimC * rim * 0.45;
        col = mix(col, fc, m);
        col += rimC * 0.06 * exp(-max(d, 0.0) * 200.0) * uP1.y;
    }
    col = objects(p, col);
    fragColor = vec4(col, 1.0);
}
