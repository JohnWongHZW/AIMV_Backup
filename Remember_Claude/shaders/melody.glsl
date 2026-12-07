// Scene: bridge. flowing staff lines of light, a beating heart, notes rising like fireflies. (131.6 - 155.6)

float staffY(float x, float k, float t){
    return (k - 2.0) * 0.034 - 0.02 + 0.05 * sin(x * 2.2 - t * 0.7 + k * 0.25) + 0.015 * sin(x * 5.3 + t * 0.9);
}

void main(){
    vec2 p = P();
    float t = uT;
    float lt = t - 132.4;
    vec3 col = mix(vec3(0.05, 0.07, 0.18), vec3(0.008, 0.012, 0.045), smoothstep(-0.5, 0.6, p.y));
    float neb = fbm(p * 1.6 + vec2(t * 0.01, 0.0));
    col += mix(vec3(0.2, 0.12, 0.35), vec3(0.08, 0.2, 0.4), fbm(p * 0.8 + 3.0)) * neb * neb * 0.35;
    col += vec3(0.85, 0.9, 1.0) * (starField(p, 110.0, 0.2, 7.0) + starField(p, 60.0, 0.06, 8.0)) * 0.7;
    col += bokehLayer(p, 6.0, vec2(t * 0.02, t * 0.01), 0.25, vec3(0.4, 0.5, 1.0), vec3(0.9, 0.6, 0.9), 4.0) * 0.25;

    // heart
    float ha = easeOut(range(t, 137.8, 140.6));
    float beatOn = range(t, 143.4, 144.6) * (1.0 - range(t, 154.0, 155.6) * 0.5);
    float bph = fract(uBeat);
    float pulse = (exp(-bph * 9.0) + 0.55 * exp(-max(bph - 0.22, 0.0) * 9.0) * step(0.22, bph)) * beatOn;
    float hs = 0.29 * ha * (1.0 + 0.07 * pulse);
    vec2 hc = vec2(0.0, -0.02);
    vec2 hp = (p - hc) / max(hs, 1e-3) + vec2(0.0, 0.58);
    float hd = sdHeart(hp) * hs;
    if (ha < 0.001) hd = 1e3;
    float rip = beatOn > 0.0 ? exp(-abs(hd - bph * 0.6) * 50.0) * (1.0 - bph) * beatOn : 0.0;
    float rip2 = beatOn > 0.0 ? exp(-abs(hd - fract(uBeat + 0.5) * 0.6) * 70.0) * (1.0 - fract(uBeat + 0.5)) * beatOn * 0.4 : 0.0;

    // staff lines
    float reveal = range(t, 132.0, 135.5);
    float la = range(t, 149.0, 150.5);
    for (int k = 0; k < 5; k++){
        float fk = float(k);
        float disp = beatOn > 0.0 ? 0.012 * sin(hd * 40.0 - t * 6.0) * exp(-max(hd, 0.0) * 4.0) * beatOn : 0.0;
        float y = staffY(p.x, fk, t) + disp;
        float d = abs(p.y - y);
        float vis = smoothstep(-1.0 + reveal * 2.4, -1.0 + reveal * 2.4 - 0.3, p.x);
        vec3 lc = mix(vec3(0.5, 0.78, 1.0), vec3(1.0, 0.82, 0.55), 0.5 + 0.5 * sin(p.x * 1.5 + fk));
        lc = mix(lc, hsv2rgb(vec3(fract(p.x * 0.25 + fk * 0.08 + t * 0.05), 0.5, 1.0)), la);
        float inside = hd < 0.0 ? 0.5 : 1.0;
        col += lc * (exp(-d * 1100.0) * 0.9 + exp(-d * 130.0) * 0.16) * vis * inside;
    }
    // notes travelling along the staff
    for (int i = 0; i < 12; i++){
        float fi = float(i);
        float h1 = hash11(fi * 3.3 + 1.0), h2 = hash11(fi * 5.9 + 2.0);
        float x = fract(h1 + lt * 0.045) * 2.4 - 1.2;
        float pos = floor(h2 * 9.0) * 0.5;
        float y = staffY(x, pos, t);
        float a = smoothstep(1.15, 0.9, abs(x)) * reveal * smoothstep(-1.0 + reveal * 2.4, -1.0 + reveal * 2.4 - 0.3, x);
        a *= 1.0 - la * 0.6;
        float d = noteGlyph((p - vec2(x, y)) / 1.3) * 1.3;
        vec3 nc = mix(vec3(0.75, 0.9, 1.0), vec3(1.0, 0.85, 0.6), h2);
        col = mix(col, nc, fillAA(d, PX()) * a);
        col += nc * exp(-max(d, 0.0) * 120.0) * 0.3 * a;
    }
    // heart render
    if (ha > 0.001){
        float yy = sat(hp.y / 1.1);
        vec3 hcol = mix(vec3(1.0, 0.4, 0.58), vec3(1.0, 0.8, 0.7), yy);
        float fill = smoothstep(PX(), -PX(), hd);
        col = mix(col, col * 0.6 + hcol * 0.35 * (1.0 + pulse * 0.5), fill * 0.75 * ha);
        col += hcol * fill * exp(hd * 18.0) * 0.25 * ha;
        col += hcol * (exp(-abs(hd) * 380.0) * 1.0 + exp(-abs(hd) * 45.0) * 0.3) * ha * (1.0 + pulse * 0.9);
        col += vec3(1.0, 0.65, 0.75) * (rip + rip2) * 0.6;
        // drawing-on sparkle tracing the outline
        if (t < 140.8){
            float ang = (t - 137.8) / 3.0 * TAU;
            vec2 tp = hc + vec2(sin(ang), cos(ang)) * hs * 0.6;
            col += vec3(1.0, 0.9, 0.8) * exp(-length(p - tp) * 70.0) * 0.8 * win(t, 137.8, 140.8, 0.3, 0.5);
        }
    }
    // la la la: rising glowing notes / fireflies
    if (la > 0.0){
        for (int i = 0; i < 22; i++){
            float fi = float(i);
            float per = 3.5 + hash11(fi * 1.7) * 2.0;
            float tt = t - 149.0 + hash11(fi * 4.1) * per;
            float ph = fract(tt / per); float cyc = floor(tt / per);
            float x0 = (hash11(fi * 9.1 + cyc * 3.3) - 0.5) * 1.4;
            vec2 pos = vec2(x0 + 0.04 * sin(ph * 8.0 + fi), -0.45 + ph * 1.0);
            float a = sin(ph * PI) * la * (1.0 - range(t, 154.4, 155.6));
            vec3 fc = hsv2rgb(vec3(fract(0.08 + hash11(fi * 2.2) * 0.9), 0.45, 1.0));
            if (mod(fi, 3.0) < 1.0){
                float d = noteGlyph(p - pos);
                col = mix(col, fc, fillAA(d, PX()) * a);
                col += fc * exp(-max(d, 0.0) * 100.0) * 0.3 * a;
            } else {
                float d = length(p - pos);
                col += fc * (exp(-d * 260.0) * 1.2 + exp(-d * 40.0) * 0.12) * a;
            }
        }
    }
    col += vec3(1.0, 0.85, 0.75) * ease(range(t, 154.0, 155.6)) * 0.5;
    fragColor = vec4(col, 1.0);
}
