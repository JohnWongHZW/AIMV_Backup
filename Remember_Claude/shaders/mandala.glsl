// Scene: instrumental drop. a rotating mandala of light-petals pulsing with the beat. (120.6 - 133.2)
// uP0.x = seconds since last kick

void main(){
    vec2 p = P();
    float t = uT;
    float lt = t - 121.0;
    float kick = uKick;
    float intro = easeOut(range(t, 120.6, 122.8));
    float outro = 1.0 - ease(range(t, 131.4, 133.1));
    vec2 q = rot(lt * 0.05) * p * (1.0 - 0.04 * kick);
    float r = length(q); float a = atan(q.y, q.x);
    vec3 col = mix(vec3(0.17, 0.07, 0.3), vec3(0.025, 0.02, 0.09), smoothstep(0.0, 0.95, r));
    col += vec3(0.9, 0.42, 0.62) * exp(-r * 3.2) * 0.3 * (1.0 + kick * 0.7);
    col += vec3(0.25, 0.3, 0.7) * fbm(q * 2.0 + lt * 0.05) * 0.12;
    // warp stars
    for (int L = 0; L < 2; L++){
        float fl = float(L);
        vec2 g = vec2(a / TAU * (70.0 + fl * 40.0), log(max(r, 1e-3)) * 7.0 - lt * (1.4 + fl) - kick * 0.0);
        vec2 id = floor(g); vec2 fg = fract(g) - 0.5;
        float h = hash21(id + fl * 5.0);
        if (h < 0.22){
            float st = exp(-abs(fg.x) * 14.0) * smoothstep(0.5, 0.0, abs(fg.y));
            col += hsv2rgb(vec3(fract(0.55 + h * 2.0), 0.35, 1.0)) * st * 0.5 * smoothstep(0.05, 0.4, r);
        }
    }
    // shockwave from last kick
    float tk = uP0.x;
    float sw = exp(-tk * 2.2);
    col += vec3(1.0, 0.8, 0.9) * exp(-abs(r - tk * 0.85) * 60.0) * sw * 0.45 * intro;
    // petal rings
    float sc = mix(0.55, 1.0, intro);
    for (int k = 0; k < 6; k++){
        float fk = float(k);
        float rk = (0.075 + 0.078 * fk) * sc * (1.0 + 0.05 * kick * (1.0 - fk * 0.12));
        float n = 6.0 + 2.0 * fk;
        float dir = mod(fk, 2.0) < 0.5 ? 1.0 : -1.0;
        float rotA = dir * lt * (0.28 - 0.025 * fk) + fk * 0.3;
        float seg = TAU / n;
        float aa = mod(a - rotA + seg * 0.5, seg) - seg * 0.5;
        vec2 w = vec2(r - rk, aa * r);
        float pl = (0.03 + 0.004 * fk) * sc; float pwd = pl * 0.42;
        float pd = sdEll(w, vec2(pl, pwd));
        vec3 hue = hsv2rgb(vec3(fract(0.86 + fk * 0.085 + lt * 0.015), 0.45, 1.0));
        float fill = smoothstep(0.002, -0.002, pd);
        float inner = smoothstep(0.0, -pwd, pd);
        col = mix(col, hue * 0.3 + hue * 0.45 * inner, fill * 0.55);
        float pulse = 0.7 + 0.7 * kick * (k == int(mod(floor(uBeat), 6.0)) ? 1.6 : 0.6);
        col += hue * (exp(-abs(pd) * 520.0) * 0.85 + exp(-abs(pd) * 80.0) * 0.2) * pulse;
        vec2 dw = vec2(r - rk - pl * 1.55, (mod(a - rotA, seg) - seg * 0.5) * r);
        float dd = length(dw) - 0.0035 * sc;
        col += vec3(1.0, 0.92, 0.75) * exp(-max(dd, 0.0) * 380.0) * 0.8;
        col += hue * exp(-abs(r - rk - pl * 1.2) * 1000.0) * 0.3;
    }
    // center star
    vec2 cv = rot(-lt * 0.4) * q;
    float star = exp(-abs(cv.x) * 220.0) * exp(-abs(cv.y) * 10.0) + exp(-abs(cv.y) * 220.0) * exp(-abs(cv.x) * 10.0);
    col += vec3(1.0, 0.88, 0.7) * (exp(-r * 22.0) * (1.2 + kick) + star * 0.6);
    col += vec3(1.0, 0.8, 0.9) * pow(abs(cos(a * 8.0 + lt * 0.5)), 40.0) * exp(-r * 2.0) * 0.3 * kick;
    // drifting petals
    vec2 g = (p * rot(lt * 0.1)) * 7.0 + vec2(0.0, lt * 0.4);
    vec2 id = floor(g); vec2 fg = fract(g) - 0.5;
    float h = hash21(id + 3.0);
    if (h < 0.12){
        vec2 v = rot(lt * (1.0 + h * 8.0) + h * 30.0) * (fg - (hash22(id) - 0.5) * 0.4);
        col = mix(col, vec3(1.0, 0.75, 0.85), smoothstep(0.02, -0.02, sdEll(v, vec2(0.11, 0.055))) * 0.7);
    }
    col *= outro;
    fragColor = vec4(col, 1.0);
}
