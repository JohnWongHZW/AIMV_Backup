// Scene: the story page revisited, now in watercolor. camera walks along the path. (154.5 - 172.6)

float pathY2(float x){ return -0.2 + 0.1 * sin(x * 2.4 + 0.3) + 0.03 * sin(x * 6.1 + 2.0); }

float sketchD(int i, vec2 v){
    return sdStar5(v, 0.05 + 0.008 * float(i), 0.45);
}

void main(){
    vec2 p = P();
    float t = uT;
    float camX = -0.6 + (t - 154.5) * 0.11;
    vec2 q = p * 0.92 + vec2(camX, 0.0);
    float pw = 1.4 * PX() / 1.08;
    vec3 col = paperTex(q * 1.2 + 31.0);
    float gran = noise(q * 140.0);
    vec3 ink = vec3(0.55, 0.37, 0.14);
    float lineA = 0.0;
    float gl = 0.0;
    float e; float c; float ap;

    // 1. piano keys (blue)
    ap = easeOut(range(camX, -1.3, -0.85));
    {
        vec2 k = (q - vec2(-0.62, 0.02)) / 0.6;
        c = wcBlob(q, vec2(-0.62, 0.02), 0.2 * ap + 0.001, 2.0, e); col = pigment(col, vec3(0.62, 0.74, 1.0), c, e, 0.75, gran);
        float d = abs(sdBox(k, vec2(0.25, 0.085)));
        float kx = (k.x + 0.25) / 0.05; float b = floor(kx + 0.5);
        if (abs(k.y) < 0.085 && b >= 1.0 && b <= 9.0) d = min(d, abs(kx - b) * 0.05);
        d *= 0.6;
        lineA = max(lineA, fillAA(d - 0.0012, pw) * ap);
    }
    // 2. bicycle wheel (aqua)
    ap = easeOut(range(camX, -0.85, -0.4));
    {
        vec2 c0 = vec2(-0.15, 0.16);
        c = wcBlob(q, c0, 0.17 * ap + 0.001, 6.0, e); col = pigment(col, vec3(0.6, 0.92, 0.88), c, e, 0.75, gran);
        vec2 v = q - c0; float r = length(v);
        float d = abs(r - 0.085);
        float sa = mod(atan(v.y, v.x) - t * 1.5 + PI / 10.0, TAU / 10.0) - PI / 10.0;
        if (r < 0.085) d = min(d, abs(sin(sa)) * r);
        d = min(d, abs(r - 0.075));
        lineA = max(lineA, fillAA(d - 0.0012, pw) * ap);
    }
    // 3. rainbow
    ap = easeOut(range(camX, -0.4, 0.05));
    {
        vec2 c0 = vec2(0.32, -0.02);
        vec2 v = q - c0; float r = length(v);
        for (int i = 0; i < 6; i++){
            float rr = 0.2 - float(i) * 0.016;
            float band = smoothstep(0.009, 0.006, abs(r - rr)) * step(0.0, v.y + 0.02 * fbm(q * 9.0));
            float n = fbm(q * 7.0 + float(i));
            vec3 pig = hsv2rgb(vec3(float(i) / 7.0, 0.5, 1.0));
            float sweep = step(PI - atan(v.y, v.x), ap * PI * 1.05);
            col = pigment(col, pig, band * sweep, 0.0, 0.8 * (0.7 + 0.4 * n), gran);
        }
        float d = min(abs(r - 0.21), abs(r - 0.11));
        lineA = max(lineA, fillAA(d - 0.001, pw) * step(0.0, v.y) * ap * 0.7);
    }
    // 4. flower (pink)
    ap = easeOut(range(camX, 0.05, 0.5));
    {
        vec2 c0 = vec2(0.82, 0.12);
        c = wcBlob(q, c0, 0.16 * ap + 0.001, 9.0, e); col = pigment(col, vec3(1.0, 0.72, 0.82), c, e, 0.6, gran);
        vec2 v = q - c0; float r = length(v); float a = atan(v.y, v.x);
        float petal = r - 0.07 * (0.55 + 0.45 * abs(cos(a * 3.0))) * ap;
        col = pigment(col, vec3(1.0, 0.55, 0.7), smoothstep(0.003, -0.003, petal), smoothstep(-0.015, 0.0, petal) * step(petal, 0.0), 0.7, gran);
        lineA = max(lineA, fillAA(abs(petal) - 0.0011, pw) * ap);
        lineA = max(lineA, fillAA(abs(r - 0.016) - 0.0011, pw) * ap);
        lineA = max(lineA, fillAA(sdSeg(q, c0 + vec2(0.0, -0.07), c0 + vec2(0.01, -0.2)) - 0.0012, pw) * ap);
    }
    // 5. crescent moon + star (gold)
    ap = easeOut(range(camX, 0.5, 0.95));
    {
        vec2 c0 = vec2(1.3, 0.08);
        c = wcBlob(q, c0, 0.22 * ap + 0.001, 13.0, e); col = pigment(col, vec3(0.62, 0.62, 0.95), c, e, 0.75, gran);
        float m = max(length(q - c0) - 0.075, -(length(q - c0 - vec2(0.03, 0.02)) - 0.065));
        col = pigment(col, vec3(1.0, 0.86, 0.5), smoothstep(0.003, -0.003, m) * ap, 0.0, 0.9, gran);
        lineA = max(lineA, fillAA(abs(m) - 0.0012, pw) * ap);
        float sd = sdStar5(q - c0 - vec2(0.12, 0.08), 0.025, 0.45);
        col = pigment(col, vec3(1.0, 0.86, 0.5), smoothstep(0.002, -0.002, sd) * ap, 0.0, 0.9, gran);
        gl += exp(-max(sd, 0.0) * 80.0) * ap;
    }
    // golden path linking memories
    {
        float pr = camX + 0.75;
        float y = pathY2(q.x);
        float d = abs(q.y - y);
        float dash = smoothstep(0.62, 0.55, fract(q.x * 24.0));
        float vis = smoothstep(pr, pr - 0.03, q.x);
        float pa = fillAA(d - 0.0022, pw) * dash * vis;
        lineA = max(lineA, pa);
        gl += pa * 0.4;
        vec2 tip = vec2(pr, pathY2(pr));
        gl += exp(-length(q - tip) * 50.0) * 1.5;
    }
    col = mix(col, ink, lineA * 0.85);
    // clumsy star scribbles -> turn gold -> sparkles
    float goldT = range(t, 166.0, 167.5);
    float dissolve = range(t, 167.5, 170.0);
    for (int i = 0; i < 3; i++){
        float fi = float(i);
        float ts = 160.8 + fi * 1.4;
        if (t < ts) continue;
        vec2 c0 = vec2(0.28 + fi * 0.3, 0.3 - 0.03 * fi);
        vec2 v = q - c0;
        vec2 vv = v + (vec2(noise(v * 20.0 + fi * 3.0), noise(v * 20.0 + 7.0 + fi)) - 0.5) * 0.02 * (1.0 - goldT);
        float d = abs(sketchD(i, rot(0.2 * fi) * vv));
        float aa = (atan(v.y, v.x) + PI) / TAU;
        float vis = step(aa, range(t, ts, ts + 1.0) * 1.02);
        float g = fillAA(d - 0.0016, pw) * vis;
        float n = noise(q * 30.0 + fi);
        float alive = 1.0 - smoothstep(n - 0.1, n + 0.1, dissolve * 1.2);
        col = mix(col, mix(vec3(0.3, 0.3, 0.35), vec3(0.85, 0.6, 0.2), goldT), g * 0.85 * alive);
        gl += exp(-max(d, 0.0) * 160.0) * goldT * alive * vis * 1.2;
        // sparkles rising
        if (dissolve > 0.0){
            for (int j = 0; j < 8; j++){
                float fj = float(j);
                float ang = hash11(fi * 13.0 + fj) * TAU;
                vec2 sp0 = c0 + vec2(cos(ang), sin(ang)) * 0.05;
                float age = t - 167.5 - hash11(fj * 3.0 + fi) * 1.5;
                if (age < 0.0) continue;
                vec2 sp = sp0 + vec2(0.02 * sin(age * 3.0 + fj), age * 0.08);
                float dd = length(q - sp);
                col += vec3(1.0, 0.85, 0.5) * exp(-dd * 250.0) * exp(-age * 0.7) * 1.4;
            }
        }
    }
    col += vec3(1.0, 0.75, 0.35) * gl * 0.22;
    col *= 0.86 + 0.18 * smoothstep(-0.9, 0.6, dot(p, vec2(-0.6, 0.8)));
    col *= vec3(1.02, 0.99, 0.95);
    float glowEnd = ease(range(t, 169.5, 172.4));
    col = mix(col, col * vec3(0.55, 0.5, 0.75), glowEnd * 0.5);
    col += vec3(1.0, 0.85, 0.6) * glowEnd * exp(-length(q - vec2(1.3, 0.08)) * 4.0) * 0.6;
    fragColor = vec4(col, 1.0);
}
