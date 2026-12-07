// Scene: flying through clouds toward a dazzling sun. (109.0 - 121.3)

void main(){
    vec2 p = P();
    float t = uT;
    float lt = t - 109.0;
    vec2 sp = vec2(0.12, 0.08);
    float burst = ease(range(t, 115.0, 117.2));
    float wo = ease(range(t, 119.4, 121.2));
    vec3 col = mix(vec3(0.55, 0.72, 0.97), vec3(0.18, 0.36, 0.82), smoothstep(-0.3, 0.6, p.y));
    vec2 dv = p - sp;
    float sr = length(dv);
    col = mix(col, vec3(1.0, 0.92, 0.82), exp(-sr * 3.0) * 0.55);
    col += vec3(1.0, 0.9, 0.7) * (exp(-sr * 3.0) * 0.5 + exp(-sr * 14.0) * 0.9) * (1.0 + burst * 0.8);
    float ang = atan(dv.y, dv.x);
    float rays = noise(vec2(ang * 7.0, lt * 0.15)) * noise(vec2(ang * 17.0, lt * 0.25 + 3.0));
    vec3 rayC = vec3(1.0, 0.92, 0.75) * pow(rays, 1.6) * exp(-sr * 1.1) * (0.35 + 0.6 * burst);

    // cloud tunnel
    const float N = 8.0;
    float s = lt * 0.11 + 0.016 * pow(max(t - 115.0, 0.0), 2.0);
    float fN = s * N;
    float f = fract(fN); float m = floor(fN);
    float occl = 0.0;
    float R0 = 0.8 + burst * 0.9;
    for (int k = 0; k < 8; k++){
        float fk = float(k);
        float D = (N - fk - f) / N;
        float id = fk - m;
        vec2 o = vec2(hash11(id * 1.37), hash11(id * 7.11)) * 20.0;
        vec2 wpos = (p - sp * 0.35) * D * 3.0;
        float dens = fbm(wpos * 1.6 + o);
        float rad = length(wpos);
        float tunnel = smoothstep(R0, R0 + 0.55, rad + (dens - 0.5) * 0.6);
        float fade = smoothstep(0.02, 0.22, D) * smoothstep(1.0, 0.7, D);
        float al = smoothstep(0.48, 0.7, dens) * tunnel * fade * 0.92;
        if (al > 0.002){
            vec2 tos = normalize(sp - p + 1e-4);
            float d2 = fbm(wpos * 1.6 + o + tos * 0.08);
            float lit = sat((dens - d2) * 7.0 + 0.55);
            vec3 cc = mix(vec3(0.58, 0.64, 0.82), vec3(1.0, 0.98, 0.95), lit);
            cc += vec3(1.0, 0.85, 0.6) * exp(-sr * 2.5) * 0.4;
            cc = mix(cc, vec3(1.0), (1.0 - D) * 0.15);
            col = mix(col, cc, al);
            occl = max(occl, al * D);
        }
    }
    col += rayC * (1.0 - occl * 0.8);
    // radial streak particles
    for (int L = 0; L < 2; L++){
        float fl = float(L);
        float lr = log(max(sr, 1e-3));
        vec2 g = vec2(ang / TAU * (48.0 + fl * 30.0), lr * 5.0 - lt * (1.6 + fl * 0.8) - 2.0 * burst * lt * 0.1);
        vec2 id = floor(g); vec2 fg = fract(g) - 0.5;
        float h = hash21(id + fl * 11.0);
        if (h < 0.18){
            float st = exp(-abs(fg.x) * 18.0) * smoothstep(0.5, 0.0, abs(fg.y));
            vec3 pc = h < 0.05 ? vec3(1.0, 0.7, 0.82) : vec3(1.0, 0.97, 0.9);
            col += pc * st * 0.4 * smoothstep(0.1, 0.5, sr);
        }
    }
    // lens flare
    vec2 axis = -sp;
    for (int i = 0; i < 4; i++){
        float fi = float(i);
        float k = 0.5 + fi * 0.45;
        vec2 gp = sp + axis * k * 2.0;
        float gr = 0.03 + 0.03 * hash11(fi * 3.0);
        float gd = length(p - gp);
        vec3 gc = hsv2rgb(vec3(0.1 + fi * 0.2, 0.5, 1.0));
        col += gc * smoothstep(gr, gr * 0.6, gd) * 0.08 * (0.3 + burst);
    }
    col += vec3(1.0, 0.9, 0.75) * exp(-abs(dv.y) * 140.0) * exp(-abs(dv.x) * 2.5) * 0.35 * burst;
    col = mix(col, vec3(1.0, 0.97, 0.92) * 1.1, wo * 0.55);
    fragColor = vec4(col, 1.0);
}
