// Scene: a wilted flower is watered and blooms. (103.5 - 110.1)

vec2 bez2(vec2 a, vec2 b, vec2 c, float s){ return mix(mix(a, b, s), mix(b, c, s), s); }

void main(){
    vec2 p = P();
    float t = uT;
    float rv = ease(range(t, 105.0, 107.4));
    float bl = easeOutBack(range(t, 106.1, 108.2));
    float blLin = range(t, 106.1, 108.2);
    // background garden light
    vec3 col = mix(vec3(0.12, 0.22, 0.16), vec3(0.55, 0.62, 0.4), smoothstep(-0.7, 0.7, p.y + p.x * 0.3));
    col = mix(col, col * vec3(1.25, 1.15, 0.9) + vec3(0.25, 0.2, 0.1), rv * 0.8);
    vec2 sp = vec2(-0.7, 0.55);
    float sd = length(p - sp);
    col += vec3(1.0, 0.9, 0.65) * (0.35 + 0.35 * rv) * exp(-sd * 1.6);
    vec2 dv = p - sp;
    float rays = noise(vec2(atan(dv.y, dv.x) * 14.0, t * 0.15));
    col += vec3(1.0, 0.92, 0.7) * pow(rays, 3.0) * exp(-sd * 1.0) * (0.15 + 0.3 * rv);
    col += bokehLayer(p, 5.0, vec2(t * 0.03, t * 0.01), 0.35, vec3(0.6, 0.85, 0.4), vec3(1.0, 0.9, 0.5), 1.0) * 0.5;
    col += bokehLayer(p, 9.0, vec2(-t * 0.02, t * 0.015), 0.3, vec3(0.5, 0.75, 0.4), vec3(0.9, 1.0, 0.7), 2.0) * 0.35;
    col += bokehLayer(p, 6.5, vec2(t * 0.01, -t * 0.02), 0.45, vec3(1.0, 0.6, 0.75), vec3(1.0, 0.8, 0.9), 3.0) * 0.6 * blLin;
    // ground blur
    col = mix(col, vec3(0.1, 0.18, 0.1), smoothstep(-0.35, -0.6, p.y) * 0.6);

    // stem
    vec2 P0 = vec2(0.0, -0.62);
    vec2 P2 = mix(vec2(0.2, -0.17), vec2(0.0, 0.07), rv);
    vec2 P1 = mix(vec2(0.13, 0.04), vec2(0.03, -0.25), rv);
    float dS = 1e3;
    vec2 prev = P0;
    for (int k = 1; k <= 18; k++){
        vec2 cur = bez2(P0, P1, P2, float(k) / 18.0);
        dS = min(dS, sdSeg(p, prev, cur));
        prev = cur;
    }
    vec3 stemC = mix(vec3(0.38, 0.4, 0.22), vec3(0.3, 0.62, 0.28), rv);
    col = mix(col, stemC * (0.8 + 0.4 * smoothstep(0.006, -0.006, p.x - P1.x * 0.5)), fillAA(dS - 0.0065, PX()));
    // leaves
    for (int i = 0; i < 2; i++){
        float s = 0.38 + 0.17 * float(i);
        vec2 lp = bez2(P0, P1, P2, s);
        float side = i == 0 ? 1.0 : -1.0;
        float la = side * mix(-1.6, -0.5, rv) + (side < 0.0 ? PI : 0.0);
        vec2 v = rot(-la) * (p - lp);
        float sz = mix(0.06, 0.085, rv);
        float ld = sdEll(v - vec2(sz, 0.0), vec2(sz, sz * 0.32));
        vec3 lc = mix(vec3(0.42, 0.42, 0.2), vec3(0.32, 0.66, 0.3), rv) * (0.85 + 0.25 * smoothstep(0.0, 0.02, v.y));
        lc *= 1.0 - 0.3 * smoothstep(0.003, 0.0, abs(v.y)) * step(0.0, v.x);
        col = mix(col, lc, fillAA(ld, PX()));
    }
    // flower head
    float tilt = mix(-2.3, 0.0, rv);
    float squash = mix(0.42, 1.0, rv);
    vec2 v = rot(-tilt) * (p - P2);
    v.y /= squash;
    float R = mix(0.07, 0.165, max(bl, 0.0));
    float open = mix(0.45, 1.0, sat(bl));
    float r = length(v); float a = atan(v.y, v.x);
    const float N = 12.0;
    float seg = TAU / N;
    vec3 wither = vec3(0.55, 0.42, 0.33);
    vec3 pink = vec3(1.0, 0.52, 0.7);
    for (int k = 1; k >= 0; k--){
        float off = float(k) * seg * 0.5;
        float ac = (floor((a - off) / seg) + 0.5) * seg + off;
        float best = 1e3; vec2 bw = vec2(0.0);
        for (int j = -1; j <= 1; j++){
            float acj = ac + float(j) * seg;
            vec2 w = rot(-acj) * v;
            float L = R * (k == 0 ? 1.0 : 0.86) * (0.92 + 0.08 * hash11(floor(acj * 10.0)));
            float pd = sdEll(w - vec2(L * 0.55, 0.0), vec2(L * 0.5, L * 0.17 * open));
            if (pd < best){ best = pd; bw = w / L; }
        }
        vec3 pc = mix(wither, pink * (k == 0 ? 1.0 : 0.8), rv);
        pc = mix(pc, vec3(1.0, 0.9, 0.93), smoothstep(0.4, 1.05, bw.x) * rv * 0.7);
        pc *= 1.0 - 0.18 * exp(-abs(bw.y) * 60.0) * step(0.1, bw.x);
        pc *= 0.85 + 0.15 * smoothstep(0.1, 0.0, best);
        col = mix(col, pc, fillAA(best, PX() * 1.5));
    }
    float cdk = r - 0.033 * mix(0.8, 1.0, rv);
    vec3 cc = mix(vec3(0.45, 0.35, 0.15), vec3(1.0, 0.78, 0.25), rv) * (0.75 + 0.35 * noise(v * 260.0));
    col = mix(col, cc, fillAA(cdk, PX()));
    col += vec3(1.0, 0.75, 0.4) * exp(-r * 20.0) * 0.35 * rv;
    // bloom burst
    float burst = exp(-max(t - 106.8, 0.0) * 1.2) * step(106.6, t);
    vec2 dp = p - P2;
    float rr = length(dp); float aa = atan(dp.y, dp.x);
    col += vec3(1.0, 0.85, 0.75) * pow(abs(cos(aa * 6.0 + t * 0.3)), 30.0) * exp(-rr * 3.0) * burst * 0.6;
    col += vec3(1.0, 0.9, 0.8) * exp(-rr * 6.0) * burst * 0.4;
    // sparkles flying out
    for (int i = 0; i < 14; i++){
        float fi = float(i);
        float age = t - 106.7 - hash11(fi * 2.1) * 0.6;
        if (age < 0.0) continue;
        float ang = hash11(fi * 7.3) * TAU;
        vec2 pos = P2 + vec2(cos(ang), sin(ang)) * (0.08 + age * 0.18) + vec2(0.0, -age * age * 0.03);
        float dd = length(p - pos);
        col += vec3(1.0, 0.8, 0.9) * exp(-dd * 300.0) * exp(-age * 0.8) * 1.2;
    }
    // water drops
    for (int i = 0; i < 9; i++){
        float fi = float(i);
        float t0 = 103.9 + fi * 0.3;
        float age = t - t0;
        if (age < 0.0 || age > 0.9) continue;
        float x = P2.x + (hash11(fi * 3.7) - 0.5) * 0.16;
        float y = 0.62 - 1.7 * age * age;
        float hit = P2.y + 0.02;
        if (y < hit){
            float sa = (hit - y) / 0.4;
            col += vec3(0.85, 0.95, 1.0) * exp(-length(p - vec2(x, hit)) * 120.0) * exp(-sa * 6.0) * 1.2;
            continue;
        }
        vec2 dv2 = (p - vec2(x, y)) * vec2(1.0, 0.55);
        float dd = length(dv2) - 0.008;
        col = mix(col, col * 0.7 + vec3(0.7, 0.85, 1.0) * 0.5, fillAA(dd, PX()));
        col += vec3(1.0) * exp(-length(p - vec2(x - 0.003, y + 0.006)) * 600.0) * 0.8;
        col += vec3(0.6, 0.8, 1.0) * exp(-max(dd, 0.0) * 90.0) * 0.25;
    }
    fragColor = vec4(col, 1.0);
}
