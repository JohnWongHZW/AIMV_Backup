// Scene: country road after rain. someone walks away; puddles dry; a rainbow appears. (77.3 - 98.2)
// uP0: x rainbow, y puddle threshold, z figure alpha
const float HZ = 0.03;
const float CAMH = 0.10;

vec3 skyRoad(vec2 p){
    float h = p.y - HZ;
    vec3 c = mix(vec3(0.95, 0.86, 0.77), vec3(0.6, 0.74, 0.94), smoothstep(0.0, 0.2, h));
    c = mix(c, vec3(0.30, 0.48, 0.84), smoothstep(0.18, 0.62, h));
    vec2 sp = vec2(0.04, HZ + 0.075);
    float sd = length(p - sp);
    c += vec3(1.0, 0.84, 0.58) * (0.4 * exp(-sd * 8.0) + 0.14 * exp(-sd * 2.0));
    vec2 cq = vec2(p.x * 1.3 + uT * 0.008, h * 3.6) + 3.0;
    float cd = fbm(cq);
    float cl = smoothstep(0.5, 0.76, cd) * smoothstep(0.02, 0.12, h);
    if (cl > 0.001){
        float cd2 = fbm(cq + vec2(-0.02, -0.07));
        float lit = sat((cd - cd2) * 6.0 + 0.6);
        vec3 cc = mix(vec3(0.7, 0.72, 0.84), vec3(1.0, 0.98, 0.95), lit);
        cc += vec3(1.0, 0.8, 0.5) * 0.35 * exp(-sd * 5.0);
        c = mix(c, cc, cl * 0.9);
    }
    c += vec3(1.0, 0.97, 0.9) * smoothstep(0.03, 0.026, sd) * 0.8;
    // rainbow
    float ra = uP0.x;
    if (ra > 0.001){
        vec2 rc = vec2(-0.05, HZ - 0.34);
        vec2 rv = p - rc;
        float rr = length(rv);
        float ang = atan(rv.y, rv.x);
        float sweep = smoothstep(0.0, 0.25, ra * 1.25 * PI - (PI - ang));
        float fadeH = smoothstep(0.0, 0.18, h) * 0.75 + 0.25;
        float R = 0.9, w = 0.075;
        float x = (rr - (R - w)) / (2.0 * w);
        if (x > 0.0 && x < 1.0){
            vec3 rb = hsv2rgb(vec3(0.78 * (1.0 - x), 0.75, 1.0));
            float band = pow(sin(x * PI), 0.8);
            c = mix(c, c * 0.65 + rb * 0.55, band * 0.5 * sweep * fadeH * smoothstep(0.0, 0.3, ra));
        }
        c += vec3(0.05) * smoothstep(R - w, R - w - 0.25, rr) * sweep * smoothstep(0.0, 0.08, h) * ra;
        float R2 = 1.05, w2 = 0.05;
        float x2 = (rr - (R2 - w2)) / (2.0 * w2);
        if (x2 > 0.0 && x2 < 1.0){
            vec3 rb = hsv2rgb(vec3(0.78 * x2, 0.7, 1.0));
            c = mix(c, c * 0.8 + rb * 0.3, sin(x2 * PI) * 0.22 * sweep * fadeH * smoothstep(0.3, 0.8, ra));
        }
    }
    // god rays
    vec2 dv = p - sp;
    float ra2 = noise(vec2(atan(dv.y, dv.x) * 9.0, uT * 0.1));
    c += vec3(1.0, 0.9, 0.7) * pow(ra2, 3.0) * exp(-length(dv) * 2.5) * 0.25;
    return c;
}

float girlD(vec2 u, float w){
    float lift1 = max(0.0, sin(w)) * 0.012, lift2 = max(0.0, -sin(w)) * 0.012;
    float d = sdSeg(u, vec2(-0.008, 0.075), vec2(-0.011, lift1)) - 0.0055;
    d = min(d, sdSeg(u, vec2(0.008, 0.075), vec2(0.011, lift2)) - 0.0055);
    float sy = sat((u.y - 0.068) / 0.05);
    float hw = mix(0.033, 0.017, sy);
    float fl = 0.003 * sin(uT * 3.0 + u.y * 50.0) * (1.0 - sy);
    d = min(d, max(abs(u.x + fl) - hw, abs(u.y - 0.093) - 0.025));
    d = min(d, sdSeg(u, vec2(0.0, 0.112), vec2(0.0, 0.14)) - 0.014);
    float sw = sin(w) * 0.008;
    d = min(d, sdSeg(u, vec2(-0.016, 0.135), vec2(-0.022, 0.097 + sw)) - 0.0042);
    d = min(d, sdSeg(u, vec2(0.016, 0.135), vec2(0.022, 0.097 - sw)) - 0.0042);
    d = min(d, length(u - vec2(0.0, 0.158)) - 0.0135);
    float hs = 0.002 * sin(uT * 2.0);
    d = min(d, sdSeg(u, vec2(0.0, 0.155), vec2(hs, 0.112)) - 0.0145);
    // ribbon
    d = min(d, sdEll(rot(0.4) * (u - vec2(0.011, 0.168)), vec2(0.008, 0.004)));
    return d;
}

void main(){
    vec2 p = P();
    float t = uT;
    p.x += 0.004 * sin(t * 0.45);
    float camZ = 0.25 * (t - 77.0);
    vec3 col;
    float figZ = 0.55 + (t - 78.1) * 0.24 + 0.006 * pow(max(t - 78.1, 0.0), 2.0);
    float figWX = 0.05;
    if (p.y >= HZ){
        col = skyRoad(p);
    } else {
        float dz = HZ - p.y;
        float z = CAMH / dz;
        float wx = p.x * z, wz = z + camZ;
        float pwx = z * PX() * 1.5;
        float fog = 1.0 - exp(-z * 0.07);
        float detail = exp(-z * 0.12);
        vec3 horizonC = vec3(0.95, 0.88, 0.8);
        if (abs(wx) < 0.33){
            float n = fbm(vec2(wx, wz) * 9.0);
            vec3 asph = vec3(0.30, 0.30, 0.33) * (0.85 + 0.25 * mix(0.5, n, detail));
            asph *= 0.8;
            // wet sheen reflecting sky
            vec3 refl = skyRoad(vec2(p.x, HZ + dz * 0.9));
            col = mix(asph, min(refl, vec3(0.85)) * 0.55, 0.32);
            float cl = fillAA(abs(wx) - 0.008, pwx) * step(fract(wz * 0.4), 0.45);
            float el = fillAA(abs(abs(wx) - 0.3) - 0.006, pwx);
            col = mix(col, vec3(0.92, 0.9, 0.85), max(cl, el) * 0.8);
            // puddles
            float pv = fbm(vec2(wx * 3.2, wz * 1.1) + 5.0);
            float thr = uP0.y;
            float pm = smoothstep(thr, thr + 0.025, pv);
            if (pm > 0.0){
                float rip = 0.0;
                for (int i = 0; i < 3; i++){
                    float fi = float(i);
                    float per = 1.7 + fi * 0.4;
                    float cyc = floor((t + fi) / per);
                    vec2 cc = vec2((hash11(cyc * 3.3 + fi) - 0.5) * 0.5, camZ + 0.6 + hash11(cyc * 7.1 + fi) * 2.5);
                    float age = fract((t + fi) / per) * per;
                    float dd = length((vec2(wx, wz) - cc) * vec2(1.0, 0.6));
                    rip += sin(dd * 140.0 - age * 18.0) * exp(-abs(dd - age * 0.12) * 30.0) * exp(-age * 1.5);
                }
                vec3 pr = min(skyRoad(vec2(p.x + rip * 0.002, HZ + dz + rip * 0.002)), vec3(1.0)) * vec3(0.74, 0.78, 0.86);
                col = mix(col, pr, pm * 0.95);
                col *= 1.0 - 0.25 * (smoothstep(thr - 0.03, thr, pv) - pm);
            }
            // figure shadow toward camera
            float sx = abs(wx - figWX);
            float szn = figZ + camZ;
            float sm = smoothstep(0.03, 0.012, sx) * smoothstep(szn - 0.25, szn - 0.03, wz) * step(wz, szn) * uP0.z;
            col *= 1.0 - 0.35 * sm;
        } else {
            float verge = smoothstep(0.33, 0.36, abs(wx)) * (1.0 - smoothstep(0.42, 0.45, abs(wx)));
            vec2 cell = vec2(wx * 1.4, wz * 0.7);
            vec2 cf = abs(fract(cell) - 0.5);
            float ridge = smoothstep(0.44, 0.47, max(cf.x, cf.y));
            vec3 water = skyRoad(vec2(p.x, HZ + dz)) * vec3(0.72, 0.85, 0.78);
            float sprout = step(0.65, fract(wx * 16.0)) * exp(-z * 0.35);
            vec3 rice = mix(water * 0.85, vec3(0.4, 0.54, 0.26), 0.4 * sprout + 0.3);
            vec3 grass = vec3(0.34, 0.48, 0.22) * (0.75 + 0.35 * fbm(vec2(wx, wz) * 6.0));
            col = mix(rice, grass, max(ridge, verge));
        }
        col = mix(col, horizonC, fog);
    }
    // telephone poles + wires on the right
    {
        float k0 = floor(camZ / 2.2);
        vec2 prevTop = vec2(0.0); bool hasPrev = false;
        for (int i = 9; i >= 0; i--){
            float k = k0 + 1.0 + float(i);
            float zr = k * 2.2 - camZ;
            if (zr < 0.25) continue;
            float x = 0.55 / zr;
            float yb = HZ - CAMH / zr;
            float yt = HZ + (0.42 - CAMH) / zr;
            float w = 0.011 / zr;
            float d = sdBox(p - vec2(x, (yb + yt) * 0.5), vec2(w * 0.5, (yt - yb) * 0.5));
            d = min(d, sdBox(p - vec2(x, yt - 0.03 / zr), vec2(0.045 / zr, 0.0035 / zr)));
            float fogp = 1.0 - exp(-zr * 0.07);
            vec3 pc = mix(vec3(0.22, 0.2, 0.24), vec3(0.95, 0.88, 0.8), fogp);
            col = mix(col, pc, fillAA(d, PX()));
            vec2 top = vec2(x, yt - 0.03 / zr);
            if (hasPrev){
                for (int s = -1; s <= 1; s += 2){
                    vec2 a = top + vec2(float(s) * 0.035 / zr, 0.0);
                    vec2 b = prevTop + vec2(float(s) * 0.035 / (0.55 / prevTop.x), 0.0);
                    vec2 m = (a + b) * 0.5 - vec2(0.0, 0.02 * abs(a.y - b.y) + 0.004);
                    float wd = min(sdSeg(p, a, m), sdSeg(p, m, b));
                    col = mix(col, pc * 0.9, smoothstep(PX() * 1.2, 0.0, wd) * 0.7);
                }
            }
            prevTop = top; hasPrev = true;
        }
    }
    // the girl walking away
    if (uP0.z > 0.001){
        float s = 1.0 / figZ;
        vec2 foot = vec2(figWX / figZ, HZ - CAMH / figZ);
        float w = uBeat * PI;
        vec2 u = (p - foot) / s;
        u.y -= 0.003 * abs(cos(w));
        float d = girlD(u, w) * s;
        float m = smoothstep(PX(), -PX(), d) * uP0.z;
        float rim = smoothstep(-0.0035, 0.0, d);
        vec3 fc = vec3(0.16, 0.14, 0.19) + vec3(1.0, 0.8, 0.55) * rim * 0.6;
        col = mix(col, fc, m);
        col += vec3(1.0, 0.85, 0.6) * exp(-max(d, 0.0) * 180.0) * 0.08 * uP0.z;
    }
    // birds
    for (int i = 0; i < 3; i++){
        float fi = float(i);
        vec2 bp = vec2(-0.7 + mod((t - 77.0) * (0.035 + fi * 0.008) + fi * 0.3, 1.8), 0.28 + 0.05 * fi + 0.01 * sin(t * 0.7 + fi));
        float fl = sin(t * 7.0 + fi * 2.0) * 0.006;
        float sz = 0.012 - fi * 0.002;
        float d = min(sdSeg(p, bp, bp + vec2(-sz, 0.004 + fl)), sdSeg(p, bp, bp + vec2(sz, 0.004 + fl)));
        col = mix(col, vec3(0.2, 0.22, 0.3), smoothstep(PX() * 1.3, 0.0, d) * 0.8);
    }
    fragColor = vec4(col, 1.0);
}
