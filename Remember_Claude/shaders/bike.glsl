// Scene: a broken bicycle reassembles itself and rides away. (97.4 - 104.3)

float wheelD(vec2 v, float ang){
    float r = length(v);
    float d = abs(r - 0.15) - 0.0055;
    d = min(d, abs(r - 0.132) - 0.0014);
    d = min(d, r - 0.013);
    float a = atan(v.y, v.x) - ang;
    float n = 16.0;
    float sa = mod(a + PI / n, TAU / n) - PI / n;
    float sd = abs(sin(sa)) * r;
    if (r < 0.133 && r > 0.012) d = min(d, sd - 0.0008);
    return d;
}
float frameD(vec2 v){
    vec2 R = vec2(-0.27, -0.12), BB = vec2(-0.03, -0.11), S = vec2(-0.1, 0.09), H = vec2(0.17, 0.085), Hb = vec2(0.195, 0.03);
    float d = sdSeg(v, R, BB); d = min(d, sdSeg(v, R, S)); d = min(d, sdSeg(v, BB, S));
    d = min(d, sdSeg(v, S, H)); d = min(d, sdSeg(v, BB, Hb)); d = min(d, sdSeg(v, Hb, H));
    return d - 0.0045;
}
float forkD(vec2 v){
    vec2 F = vec2(0.27, -0.12), Hb = vec2(0.195, 0.03), H = vec2(0.17, 0.085);
    float d = sdSeg(v, Hb, F); d = min(d, sdSeg(v, H, vec2(0.155, 0.13)));
    d = min(d, sdSeg(v, vec2(0.155, 0.13), vec2(0.215, 0.14)));
    return d - 0.004;
}
float saddleD(vec2 v){
    float d = sdSeg(v, vec2(-0.1, 0.09), vec2(-0.106, 0.115)) - 0.003;
    d = min(d, sdEll(v - vec2(-0.11, 0.121), vec2(0.04, 0.009)));
    return d;
}
float crankD(vec2 v, float ang){
    vec2 BB = vec2(-0.03, -0.11);
    vec2 w = v - BB;
    float d = abs(length(w) - 0.032) - 0.003;
    vec2 c = vec2(cos(ang), sin(ang)) * 0.05;
    d = min(d, sdSeg(w, vec2(0.0), c) - 0.0035);
    d = min(d, sdSeg(w, vec2(0.0), -c) - 0.0035);
    d = min(d, sdBox(w - c, vec2(0.015, 0.004)));
    d = min(d, sdBox(w + c, vec2(0.015, 0.004)));
    d = min(d, sdSeg(v, BB + vec2(0.0, 0.032), vec2(-0.27, -0.102)) - 0.0012);
    d = min(d, sdSeg(v, BB - vec2(0.0, 0.032), vec2(-0.27, -0.138)) - 0.0012);
    return d;
}

void main(){
    vec2 p = P();
    float t = uT;
    float ride = ease(range(t, 100.9, 102.0));
    float travel = max(0.0, t - 100.9);
    float scroll = travel * travel * 0.12 * (1.0 - ride * 0.0) ;
    scroll = travel < 1.1 ? 0.5 * 0.55 * travel * travel : 0.55 * (travel - 0.55);
    // sky
    vec3 col = mix(vec3(1.0, 0.76, 0.62), vec3(0.42, 0.62, 0.95), smoothstep(-0.25, 0.25, p.y));
    col = mix(col, vec3(0.22, 0.38, 0.8), smoothstep(0.2, 0.55, p.y));
    vec2 sp = vec2(0.55, 0.32);
    col += vec3(1.0, 0.9, 0.7) * (0.5 * exp(-length(p - sp) * 5.0) + 0.2 * exp(-length(p - sp) * 1.5));
    float cd = fbm(vec2(p.x * 1.4 + scroll * 0.25 + t * 0.01, p.y * 3.5) + 2.0);
    col = mix(col, vec3(1.0, 0.97, 0.95), smoothstep(0.58, 0.82, cd) * smoothstep(0.08, 0.32, p.y) * 0.7);
    // far hills
    float fh = -0.13 + 0.06 * fbm(vec2(p.x * 1.3 + scroll * 0.15, 1.0));
    col = mix(col, vec3(0.55, 0.7, 0.78), smoothstep(fh + PX(), fh - PX(), p.y) * 0.9);
    float nh = -0.2 + 0.04 * fbm(vec2(p.x * 2.0 + scroll * 0.4, 4.0));
    col = mix(col, vec3(0.42, 0.66, 0.45), smoothstep(nh + PX(), nh - PX(), p.y));
    // ground
    float gy = -0.272;
    if (p.y < gy){
        vec3 g = vec3(0.35, 0.6, 0.3) * (0.8 + 0.3 * fbm(vec2((p.x + scroll) * 8.0, p.y * 40.0)));
        float streak = smoothstep(0.6, 0.9, noise(vec2((p.x + scroll * 1.6) * 3.0, p.y * 120.0)));
        g += vec3(0.25, 0.3, 0.15) * streak * ride;
        col = mix(col, g, smoothstep(gy + PX(), gy - PX(), p.y));
        col = mix(col, vec3(0.92, 0.85, 0.7), smoothstep(0.004, 0.0, abs(p.y - gy + 0.006)) * 0.6);
    }
    // speed lines
    float sl = smoothstep(0.7, 1.0, noise(vec2((p.x + scroll * 2.5) * 1.2, p.y * 60.0))) * ride;
    col += vec3(1.0) * sl * 0.18 * smoothstep(-0.3, 0.3, p.y);
    // petals
    for (int L = 0; L < 2; L++){
        float fl = float(L);
        vec2 g = (p + vec2(scroll * (0.6 + fl * 0.5) + t * 0.05, -t * 0.03)) * (6.0 + fl * 4.0);
        vec2 id = floor(g); vec2 f = fract(g) - 0.5;
        float h = hash21(id + fl * 9.0);
        if (h < 0.25){
            vec2 o = (hash22(id) - 0.5) * 0.4;
            vec2 v = rot(t * (1.0 + h * 4.0) + h * 20.0) * (f - o);
            float pd = sdEll(v, vec2(0.12, 0.06));
            col = mix(col, vec3(1.0, 0.72, 0.82), smoothstep(0.02, -0.02, pd) * (0.6 + 0.3 * fl));
        }
    }
    // bike
    float bob = 0.004 * sin(t * 13.0) * ride;
    vec2 b = (p - vec2(0.0, bob)) / 1.12 + vec2(0.0, -0.03);
    float wang = -max(0.0, t - 101.0) * 9.0 * ride;
    float d = 1e3; float flash = 0.0; float bright = 0.0;
    for (int i = 0; i < 6; i++){
        float fi = float(i);
        float ts = 98.0 + fi * 0.33;
        float a = easeOutBack(range(t, ts, ts + 1.3));
        float aLin = range(t, ts, ts + 1.3);
        vec2 off; float ro; vec2 cc;
        if (i == 0){ off = vec2(-0.55, 0.32); ro = 1.2; cc = vec2(-0.27, -0.12); }
        else if (i == 1){ off = vec2(0.62, -0.18); ro = -1.5; cc = vec2(0.27, -0.12); }
        else if (i == 2){ off = vec2(0.05, 0.36); ro = 0.6; cc = vec2(0.0, -0.01); }
        else if (i == 3){ off = vec2(0.55, 0.33); ro = -2.0; cc = vec2(0.2, 0.05); }
        else if (i == 4){ off = vec2(-0.5, -0.12); ro = 2.5; cc = vec2(-0.11, 0.11); }
        else { off = vec2(0.32, -0.12); ro = 3.0; cc = vec2(-0.03, -0.11); }
        vec2 drift = 0.015 * vec2(sin(t * 1.3 + fi), cos(t * 1.1 + fi * 2.0)) * (1.0 - aLin);
        vec2 v = rot(-ro * (1.0 - a)) * (b - cc - off * (1.0 - a) - drift) + cc;
        float di;
        if (i == 0) di = wheelD(v - cc, wang);
        else if (i == 1) di = wheelD(v - cc, wang + 0.3);
        else if (i == 2) di = frameD(v);
        else if (i == 3) di = forkD(v);
        else if (i == 4) di = saddleD(v);
        else di = crankD(v, wang * 0.45 + 0.7);
        d = min(d, di);
        float snap = exp(-max(t - ts - 1.0, 0.0) * 5.0) * step(ts + 0.9, t);
        flash += snap * exp(-max(di, 0.0) * 110.0);
        bright = max(bright, (0.55 + 0.45 * aLin) * smoothstep(0.004, 0.0, di));
    }
    float dd = d * 1.12;
    // shadow on ground
    float shd = sdEll(p - vec2(0.0, gy - 0.005), vec2(0.36, 0.012));
    col *= 1.0 - 0.25 * smoothstep(0.02, -0.01, shd) * ease(range(t, 100.0, 101.0));
    col *= 1.0 - 0.45 * exp(-max(dd - 0.001, 0.0) * 260.0);
    col += vec3(1.0, 0.8, 0.45) * exp(-max(dd, 0.0) * 90.0) * 0.22;
    col = mix(col, vec3(1.0, 0.99, 0.96), fillAA(dd, PX()) * max(bright, 0.55));
    col += vec3(1.0, 0.85, 0.55) * min(flash, 1.5) * 0.35;
    float allSnap = exp(-max(t - 101.0, 0.0) * 3.0) * step(100.95, t);
    col += vec3(1.0, 0.95, 0.85) * allSnap * 0.25 * exp(-length(p) * 2.0);
    fragColor = vec4(col, 1.0);
}
