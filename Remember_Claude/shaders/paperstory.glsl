// Scene: blank paper. path of light, clumsy sketches, tears blooming into a watercolor sunset (26.5 - 51.8)

float pathY(float x){ return -0.24 + 0.11 * sin(x * 2.6 + 0.6) + 0.035 * sin(x * 6.3 + 1.0); }
float pathDY(float x){ return 0.11 * 2.6 * cos(x * 2.6 + 0.6) + 0.035 * 6.3 * cos(x * 6.3 + 1.0); }

float shapeD(int i, vec2 v){
    if (i == 0) return sdStar5(v, 0.085, 0.45);
    if (i == 1){
        float d = abs(sdBox(v + vec2(0.0, 0.03), vec2(0.065, 0.048)));
        d = min(d, sdSeg(v, vec2(-0.085, 0.018), vec2(0.0, 0.092)));
        d = min(d, sdSeg(v, vec2(0.085, 0.018), vec2(0.0, 0.092)));
        d = min(d, abs(sdBox(v + vec2(-0.025, 0.05), vec2(0.014, 0.028))));
        return d;
    }
    return sdHeart(v / 0.13 + vec2(0.0, 0.5)) * 0.13;
}

void main(){
    vec2 p = P();
    float t = uT;
    float lt = t - 26.0;
    float zoom = 1.0 + 0.0025 * lt;
    vec2 q = p / zoom + vec2(0.006 * lt, 0.0);
    float pw = 1.4 * PX() / zoom;
    vec3 col = paperTex(q * 1.2 + 11.0);
    float gran = noise(q * 140.0);

    // ambiguous watercolor shapes
    float amb = ease(range(t, 26.6, 30.5));
    {
        float e; float c;
        c = wcBlob(q, vec2(-0.55, 0.12), 0.32, 1.0 + t * 0.07, e); col = pigment(col, vec3(0.72, 0.8, 0.92), c, e, 0.35 * amb, gran);
        c = wcBlob(q, vec2(0.12, 0.2), 0.36, 5.0 + t * 0.06, e); col = pigment(col, vec3(0.82, 0.78, 0.92), c, e, 0.3 * amb, gran);
        c = wcBlob(q, vec2(0.62, 0.06), 0.3, 9.0 + t * 0.08, e); col = pigment(col, vec3(0.78, 0.9, 0.82), c, e, 0.3 * amb, gran);
    }

    // tears -> watercolor blooms
    const vec3 DP[6] = vec3[6](vec3(-0.25, 0.04, 38.25), vec3(0.32, 0.14, 39.15), vec3(0.04, -0.1, 39.95),
                               vec3(-0.62, -0.08, 40.85), vec3(0.64, -0.14, 41.55), vec3(-0.06, 0.27, 42.3));
    const vec3 DC[6] = vec3[6](vec3(0.55, 0.72, 0.98), vec3(0.98, 0.6, 0.74), vec3(0.74, 0.62, 0.96),
                               vec3(0.55, 0.86, 0.9), vec3(1.0, 0.8, 0.5), vec3(0.98, 0.68, 0.62));
    float spread = ease(range(t, 43.3, 50.0));
    float sparkle = 0.0;
    float ripple = 0.0;
    for (int i = 0; i < 6; i++){
        float dt = t - DP[i].z;
        if (dt < 0.0) continue;
        vec2 c0 = DP[i].xy;
        float dist = length(q - c0);
        float r = 0.24 * easeOut(dt / 3.0) + 0.5 * spread;
        float e;
        float cov = wcBlob(q, c0, r + 0.001, float(i) * 3.7, e);
        col = pigment(col, DC[i], cov, e, 0.8, gran);
        sparkle += exp(-dt * 7.0) * exp(-dist * 55.0) * 1.5;
        float rr = dt * 0.32;
        ripple += exp(-abs(dist - rr) * 140.0) * exp(-dt * 1.6);
    }
    // falling drops (approach then impact)
    for (int i = 0; i < 6; i++){
        float dt = t - DP[i].z;
        if (dt > -0.45 && dt < 0.0){
            float k = 1.0 + dt / 0.45;
            vec2 c0 = DP[i].xy + vec2(0.0, 0.02 * (1.0 - k));
            float rad = 0.012 + 0.02 * k;
            float dd = length(q - c0);
            col *= 1.0 - 0.18 * k * exp(-dd * dd / (rad * rad * 4.0));
            col += vec3(1.0) * k * 0.5 * smoothstep(rad, rad * 0.4, length(q - c0 - vec2(-rad * 0.3, rad * 0.3)));
        }
    }
    // big sunset wash
    if (spread > 0.0){
        float wf = mix(-0.3, 1.5, spread);
        float d = length(q * vec2(0.75, 1.0) - vec2(0.0, 0.0)) - wf + (fbm(q * 3.0 + 4.0) - 0.5) * 0.4;
        float cov = smoothstep(0.03, -0.03, d);
        float e = cov * smoothstep(-0.18, 0.0, d);
        float y = q.y;
        vec3 sk = mix(vec3(1.0, 0.68, 0.42), vec3(1.0, 0.62, 0.7), smoothstep(-0.1, 0.12, y));
        sk = mix(sk, vec3(0.55, 0.52, 0.88), smoothstep(0.1, 0.45, y));
        vec3 sea = vec3(0.55, 0.5, 0.8);
        sk = mix(sea, sk, smoothstep(-0.17, -0.14, y + 0.01 * sin(q.x * 9.0)));
        float sunR = length(q - vec2(0.0, -0.02));
        float reserve = smoothstep(0.06, 0.08, sunR);
        sk = mix(vec3(1.0, 0.95, 0.75), sk, reserve);
        col = pigment(col, sk, cov, e, 0.9, gran);
    }
    // path of light
    {
        float pr = mix(-1.1, 1.1, ease(range(t, 26.6, 32.0)));
        float y = pathY(q.x); float dy = pathDY(q.x);
        float d = abs(q.y - y) / sqrt(1.0 + dy * dy);
        float dash = smoothstep(0.62, 0.55, fract(q.x * 24.0));
        float vis = smoothstep(pr, pr - 0.02, q.x);
        float ink = fillAA(d - 0.0022, pw) * dash * vis;
        col = mix(col, vec3(0.56, 0.38, 0.14), ink * 0.85 * (1.0 - 0.6 * spread));
        vec2 tip = vec2(pr, pathY(pr));
        vec2 v = q - tip;
        float tw = win(t, 26.6, 33.0, 0.3, 1.0);
        float rays = exp(-abs(v.x) * 700.0) * exp(-abs(v.y) * 28.0) + exp(-abs(v.y) * 700.0) * exp(-abs(v.x) * 28.0);
        col += vec3(1.0, 0.8, 0.45) * (exp(-length(v) * 45.0) * 0.7 + rays * 0.6) * tw;
        col += vec3(1.0, 0.85, 0.6) * ink * 0.15 * (0.6 + 0.4 * sin(q.x * 30.0 - t * 4.0));
    }
    // clumsy sketches that wobble & get erased
    for (int i = 0; i < 3; i++){
        float ts = 32.35 + float(i) * 1.85;
        if (t < ts || t > ts + 2.6) continue;
        vec2 c0 = (i == 0) ? vec2(-0.42, 0.1) : ((i == 1) ? vec2(0.06, 0.13) : vec2(0.5, 0.06));
        vec2 v = q - c0;
        float wob = 0.012 * (1.0 + 2.5 * range(t, ts + 0.6, ts + 1.3));
        vec2 vv = v + (vec2(noise(v * 22.0 + t * 2.0), noise(v * 22.0 + 7.0 + t * 2.0)) - 0.5) * wob;
        float d = abs(shapeD(i, vv));
        float d2 = abs(shapeD(i, vv * 1.03 + 0.004 * vec2(sin(t * 3.0), cos(t * 2.0))));
        float a = (atan(v.y, v.x) + PI) / TAU;
        float prog = range(t, ts, ts + 1.0);
        float vis = step(a, prog * 1.02);
        float g = fillAA(d - 0.0016, pw) + 0.6 * fillAA(d2 - 0.001, pw);
        float er = range(t, ts + 1.3, ts + 2.3);
        float erase = smoothstep(0.0, 0.25, er * 1.3 - noise(q * 25.0) * 0.3);
        float alpha = sat(g) * vis * (1.0 - erase);
        col = mix(col, vec3(0.3, 0.3, 0.35), alpha * 0.8);
        col = mix(col, col * 0.93, sat(g) * vis * erase * (1.0 - er) * 0.6);
    }
    col += vec3(1.0, 0.97, 0.9) * sparkle;
    col *= 1.0 + 0.06 * ripple;
    col += vec3(0.9, 0.95, 1.0) * ripple * 0.08;

    // light
    col *= 0.84 + 0.2 * smoothstep(-0.9, 0.6, dot(p, vec2(-0.6, 0.8)));
    col *= vec3(1.02, 0.99, 0.95);
    float glowUp = ease(range(t, 47.5, 51.6));
    col *= 1.0 + 0.35 * glowUp;
    col += vec3(1.0, 0.85, 0.6) * glowUp * (0.6 * exp(-length(q - vec2(0.0, -0.02)) * 6.0));
    fragColor = vec4(col, 1.0);
}
