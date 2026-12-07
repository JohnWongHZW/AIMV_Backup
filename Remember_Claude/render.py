import moderngl, numpy as np, json, subprocess, sys, os, time, math, re, argparse
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))

def _find(ext, env):
    import glob as _g
    if os.environ.get(env): return os.environ[env]
    for d in (ROOT, os.path.join(ROOT, "media"), os.path.dirname(ROOT)):
        fs = sorted(_g.glob(os.path.join(d, "*" + ext)))
        if fs: return fs[0]
    raise SystemExit(f"找不到 {ext} 文件：请放到 media/ 目录或设置环境变量 {env}")

AUDIO = _find(".flac", "MV_AUDIO")
LRC = _find(".lrc", "MV_LRC")
W, H, FPS = 1920, 1080, 24
DURATION = 232.6167
NFRAMES = int(math.ceil(DURATION * FPS))

# ---------------------------------------------------------------- data
audio = json.load(open(os.path.join(ROOT, "audio.json")))
beat = json.load(open(os.path.join(ROOT, "beat.json")))
BPM, PHASE = beat["bpm"], beat["phase"]
KICKS = np.array(beat["kicks"])

def arr(k):
    a = np.array(audio[k], dtype=np.float64)
    return np.pad(a, (0, NFRAMES + 10 - len(a)), mode="edge") if len(a) < NFRAMES + 10 else a

def smooth_ar(a, att, rel):
    o = np.zeros_like(a); v = 0.0
    for i, x in enumerate(a):
        k = att if x > v else rel
        v += (x - v) * k; o[i] = v
    return o

BASS = np.clip(smooth_ar(arr("bass"), 0.6, 0.12), 0, 1.3)
ENV = arr("env")
HIGH = np.clip(smooth_ar(arr("high"), 0.5, 0.1), 0, 1.3)

def kick_at(t):
    past = KICKS[KICKS <= t]
    if len(past) == 0: return 0.0, 99.0
    dt = t - past[-1]
    return float(math.exp(-dt / 0.16)), float(dt)

CN = ["已经蒙尘古老的笔记本　虽然不记得内容", "总弹卡壳的钢琴　散发微甜气息的松饼　也莫名让人怀恋",
      "迈步踏上还模糊不清的故事", "虽然还未能成功描绘什么东西", "只是察觉到了滴溢而出的泪水",
      "原来自己已经长这么大了啊", "日落西山的尽头便是朝霞", "照亮你的星辰也仍在四周盘旋",
      "渺小的心愿　也是明确的路标", "满含微笑的明日也定触手可及", "某人令我憧憬不已的脊背正不断远去",
      "泥泞的水洼渐渐干涸　终有一天头顶上也有彩虹", "自行车要是坏了　那就再修好就行",
      "花瓣要是枯萎了　那就再浇水便好", "你的世界　也远远不会在那结束",
      "因为熠熠生辉的时光　还在静候着我们", "珍贵无比的旋律正在流淌", "传递于你的心底",
      "满溢而出的是那宛如心跳又永不终结的心声", "啦啦啦啦啦", "迈步踏上憧憬已久的故事",
      "虽然还未能成功描绘什么东西", "但也没关系　没关系　去相信吧", "独自一人仰望着天空",
      "日落西山的尽头便是朝霞", "照亮你的星辰也仍在四周盘旋", "渺小的心愿　也是明确的路标",
      "满含微笑的明日也不曾消散", "也一定触手可及", "珍贵无比的旋律正在流淌"]

def parse_lrc():
    out = []
    for line in open(LRC, encoding="utf-8"):
        m = re.match(r"\[(\d+):(\d+)[:.](\d+)\](.*)", line.strip())
        if m:
            t = int(m.group(1)) * 60 + int(m.group(2)) + int(m.group(3)) / 100.0
            out.append((t, m.group(4).strip()))
    return out

LYR = parse_lrc()
assert len(LYR) == len(CN), (len(LYR), len(CN))
LINES = []
for i, (t, jp) in enumerate(LYR):
    nxt = LYR[i + 1][0] if i + 1 < len(LYR) else 999
    end = min(nxt - 0.3, t + 7.6)
    if i == len(LYR) - 1: end = t + 6.6
    LINES.append(dict(t0=t - 0.12, t1=end, jp=jp, cn=CN[i]))

# ---------------------------------------------------------------- keyframes
def kf(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            x = (t - a) / (b - a); x = x * x * (3 - 2 * x)
            return va + (vb - va) * x
    return keys[-1][1]

def p_notebook_in(t): return dict(uP0=(0, 0, 0, 0))
def p_notebook_out(t): return dict(uP0=(1, 0, 0, 0))

def p_sky1(t):
    ph = kf(t, [(50, 0), (55.5, 0), (60, 1), (67.5, 1), (73.5, 2)])
    hz = kf(t, [(50, -0.155), (56, -0.17), (60.5, -0.26), (67, -0.24), (73.5, -0.12), (80, -0.1)])
    trail = kf(t, [(56.5, 0), (62, 1.1), (65, 1.1), (68.5, 0)])
    wish = kf(t, [(62.3, 0), (67.8, 1)])
    if t < 64:
        sx, sy, sa = 0.0, kf(t, [(50, -0.02), (58.5, -0.26)]), kf(t, [(50, 1), (57, 0.8), (58.8, 0)])
    else:
        sx, sy, sa = 0.32, kf(t, [(68, -0.3), (78.5, 0.0)]), kf(t, [(68, 0), (71, 0.9)])
    moon = kf(t, [(57, 0), (60.5, 1), (69, 1), (72.5, 0)])
    milky = kf(t, [(57, 0), (61, 0.5), (68, 0.5), (71.5, 0)])
    return dict(uP0=(ph, hz, trail, wish), uP1=(0, 0, moon, milky), uP2=(sx, sy, sa, 0),
                uP3=(-0.52, 0.2, 0.055, kf(t, [(50, 0), (79, 0.12)])))

def p_sky2(t):
    ph = kf(t, [(171, 0.5), (179.6, 0.6), (184, 1), (196.5, 1), (203, 2)])
    hz = kf(t, [(171, 0.17), (172.5, 0.15), (179.4, -0.2), (185, -0.24), (196, -0.24), (203, -0.12), (207, -0.1)])
    milky = kf(t, [(171, 0.35), (180, 0.85), (196, 0.85), (201, 0)])
    moon = kf(t, [(179.6, 0), (184, 1), (198, 1), (202, 0.15)])
    my = kf(t, [(179.6, -0.02), (192, 0.17)])
    trail = kf(t, [(185, 0), (189.5, 1.4), (192, 1.4), (195.5, 0)])
    lant = kf(t, [(190.5, 0.35), (195, 1.0)]) if t > 190 else 0.0
    met = kf(t, [(181, 0), (183, 1), (189, 1), (191, 0)])
    sa = kf(t, [(197, 0), (200.5, 0.9)]); sy = kf(t, [(197, -0.34), (207, 0.0)])
    camx = kf(t, [(171, 0), (207, 0.1)])
    return dict(uP0=(ph, hz, trail, 0), uP1=(lant, 1, moon, milky), uP2=(0.25, sy, sa, met),
                uP3=(-0.42, my, 0.1, camx))

def p_road(t):
    return dict(uP0=(kf(t, [(88.5, 0), (94, 1)]), kf(t, [(86.8, 0.585), (93.5, 0.82)]), kf(t, [(91.5, 1), (95.5, 0)]), 0))

def p_mandala(t):
    k, dt = kick_at(t)
    return dict(uP0=(dt, 0, 0, 0))

def p_none(t): return {}

# name, shader, start, end, params, transition-into-type (0 fade, 1 flash, 2 ink)
SCENES = [
    ("notebook_in", "notebook", 0.0, 26.9, p_notebook_in, 0),
    ("paper", "paperstory", 25.7, 51.8, p_none, 0),
    ("sky1", "sky", 50.4, 78.4, p_sky1, 1),
    ("road", "road", 77.2, 98.2, p_road, 0),
    ("bike", "bike", 97.5, 104.3, p_none, 1),
    ("flower", "flower", 103.6, 110.1, p_none, 2),
    ("flight", "flight", 109.1, 121.3, p_none, 1),
    ("mandala", "mandala", 120.6, 133.2, p_none if False else p_mandala, 1),
    ("melody", "melody", 131.8, 155.7, p_none, 0),
    ("story", "storypage", 154.6, 172.6, p_none, 1),
    ("sky2", "sky", 171.0, 206.4, p_sky2, 2),
    ("notebook_out", "notebook", 204.2, 240.0, p_notebook_out, 0),
]

# ---------------------------------------------------------------- GL setup
ctx = moderngl.create_standalone_context(require=330)
print("GL:", ctx.info["GL_RENDERER"])
VS = "#version 330\nin vec2 in_pos;\nvoid main(){ gl_Position = vec4(in_pos, 0.0, 1.0); }"
vbo = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], dtype="f4").tobytes())
COMMON = open(os.path.join(ROOT, "shaders", "common.glsl"), encoding="utf-8-sig").read()

def make_prog(src):
    prog = ctx.program(vertex_shader=VS, fragment_shader=src)
    vao = ctx.vertex_array(prog, [(vbo, "2f", "in_pos")])
    return prog, vao

def setu(prog, name, val):
    try:
        prog[name].value = val
    except KeyError:
        pass

PROGS = {}
for s in SCENES:
    if s[1] not in PROGS:
        src = COMMON + "\n" + open(os.path.join(ROOT, "shaders", s[1] + ".glsl"), encoding="utf-8-sig").read()
        try:
            PROGS[s[1]] = make_prog(src)
        except Exception as e:
            print("COMPILE ERROR in", s[1]); print(e); sys.exit(1)

COMP_SRC = COMMON + """
uniform sampler2D tA; uniform sampler2D tB; uniform float uMix; uniform int uType; uniform float uFade;
void main(){
    vec2 uv = gl_FragCoord.xy / uRes;
    vec3 a = texture(tA, uv).rgb; vec3 c = a;
    if (uMix > 0.0){
        vec3 b = texture(tB, uv).rgb; float m = uMix;
        if (uType == 0){ c = mix(a, b, ease(m)); }
        else if (uType == 1){ c = mix(a, b, ease(m)); float fl = pow(sin(m * PI), 3.0); c = mix(c, c * 0.6 + vec3(1.0, 0.95, 0.88) * 0.55, fl * 0.75); }
        else {
            vec2 q = uv * vec2(uRes.x / uRes.y, 1.0);
            float n = fbm(q * 2.5) * 0.75 + fbm(q * 11.0) * 0.25;
            float th = m * 1.25 - 0.12;
            float mm = smoothstep(n - 0.16, n + 0.16, th);
            c = mix(a, b, mm);
            c += vec3(1.0, 0.85, 0.6) * exp(-abs(th - n) * 14.0) * 0.12 * sin(m * PI);
        }
    }
    fragColor = vec4(c * uFade, 1.0);
}
"""
POST_SRC = COMMON + """
uniform sampler2D tC; uniform float uFrame;
vec3 bl(vec2 uv, float l){
    vec2 o = exp2(l) / uRes;
    return (textureLod(tC, uv + o * vec2(0.5, 0.5), l).rgb + textureLod(tC, uv + o * vec2(-0.5, 0.5), l).rgb +
            textureLod(tC, uv + o * vec2(0.5, -0.5), l).rgb + textureLod(tC, uv + o * vec2(-0.5, -0.5), l).rgb) * 0.25;
}
void main(){
    vec2 uv = gl_FragCoord.xy / uRes;
    vec2 d = uv - 0.5;
    float ca = 0.0016 * dot(d, d) * 4.0;
    vec3 c;
    c.r = texture(tC, uv + d * ca).r; c.g = texture(tC, uv).g; c.b = texture(tC, uv - d * ca).b;
    vec3 b = bl(uv, 2.0) * 0.12 + bl(uv, 3.0) * 0.2 + bl(uv, 4.0) * 0.28 + bl(uv, 5.0) * 0.24 + bl(uv, 6.0) * 0.16;
    c += max(b - vec3(0.42), 0.0) * 0.55 + b * 0.05;
    c *= 1.0 - 0.3 * pow(length(d * vec2(1.0, 0.85)) * 1.25, 2.6);
    for (int i = 0; i < 3; i++){ float x = c[i]; c[i] = x < 0.82 ? x : 0.82 + 0.18 * (1.0 - exp(-(x - 0.82) / 0.18)); }
    float g = hash21(gl_FragCoord.xy + fract(uFrame * 0.6180339) * 100.0) + hash21(gl_FragCoord.xy * 1.3 + uFrame) - 1.0;
    c += g * 0.016;
    fragColor = vec4(max(c, 0.0), 1.0);
}
"""
TEXT_SRC = COMMON + """
uniform sampler2D tT; uniform vec4 uRect; uniform vec2 uJP; uniform vec2 uCN; uniform float uSplit;
uniform float uTin; uniform float uTout; uniform float uDelay; uniform float uDur; uniform float uSoft; uniform float uInk;
void main(){
    vec2 uv = (gl_FragCoord.xy - uRect.xy) / uRect.zw;
    if (uv.x < -0.01 || uv.x > 1.01 || uv.y < -0.05 || uv.y > 1.05){ fragColor = vec4(0.0); return; }
    bool isJP = uv.y > uSplit;
    float t0 = uTin + (isJP ? 0.0 : uDelay);
    vec2 ex = isJP ? uJP : uCN;
    float xn = (uv.x - ex.x) / max(ex.y - ex.x, 1e-3);
    float prog = (uT - t0) / uDur;
    float r = sat((prog * (1.0 + uSoft) - xn) / uSoft);
    r = r * r * (3.0 - 2.0 * r);
    float o = sat((uT - (uTout - 0.8)) / 0.8);
    o = o * o;
    float vis = r * (1.0 - o);
    vec2 suv = uv + vec2(0.0, -(1.0 - r) * 0.05 + o * 0.04);
    float lod = (1.0 - r) * 3.0 + o * 3.0;
    float a = textureLod(tT, suv, lod).r * vis;
    float sh = textureLod(tT, suv + vec2(-0.001, 0.014), 3.0).r * 0.5 + textureLod(tT, suv, 5.0).r * 0.45;
    sh = sat(sh * 1.3) * vis * 0.75;
    float gA = textureLod(tT, suv, 4.0).r * vis;
    vec3 tc = mix(vec3(1.0, 0.985, 0.95), vec3(0.24, 0.16, 0.17), uInk);
    float front = exp(-pow((prog * (1.0 + uSoft) - uSoft * 0.5 - xn) * 9.0, 2.0)) * (1.0 - o) * (1.0 - smoothstep(1.0, 1.3, prog));
    tc += mix(vec3(1.0, 0.8, 0.5) * 0.5, vec3(0.75, 0.45, 0.15) * 0.6, uInk) * front;
    vec3 gc = vec3(1.0, 0.86, 0.62) * gA * 0.22 * (1.0 - uInk);
    sh *= mix(1.0, 0.85, uInk);
    vec3 halo = vec3(1.0, 0.97, 0.9) * sh * uInk;
    float A = 1.0 - (1.0 - a) * (1.0 - sh);
    fragColor = vec4(tc * a + (gc + halo) * (1.0 - a), A);
}
"""
comp_prog, comp_vao = make_prog(COMP_SRC)
post_prog, post_vao = make_prog(POST_SRC)
text_prog, text_vao = make_prog(TEXT_SRC)

def mk_target(dtype="f2", mip=False):
    tex = ctx.texture((W, H), 4, dtype=dtype)
    tex.repeat_x = tex.repeat_y = False
    if mip:
        tex.build_mipmaps()
        tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    return tex, ctx.framebuffer(color_attachments=[tex])

texA, fboA = mk_target()
texB, fboB = mk_target()
texC, fboC = mk_target(mip=True)
texF, fboF = mk_target("f1")

# ---------------------------------------------------------------- text
FONT_JP = os.path.join(ROOT, "assets", "NotoSerifJP.ttf")
FONT_CN = next((f for f in [os.path.join(ROOT, "assets", "NotoSerifSC-VF.ttf"), r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
                             "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"] if os.path.exists(f)), None)
assert FONT_CN, "缺少中文字体：请把 NotoSerifSC-VF.ttf 放到 assets/"
FONT_EN = os.path.join(ROOT, "assets", "CormorantGaramond-Italic.ttf")

def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght is not None:
        try:
            f.set_variation_by_axes([wght])
        except Exception as e:
            print("var font", path, e)
    return f

def draw_line(draw, text, f, baseline, track, Wd):
    widths = [f.getlength(ch) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = (Wd - total) / 2
    x0 = x
    for ch, w in zip(text, widths):
        draw.text((x, baseline), ch, font=f, fill=255, anchor="ls")
        x += w + track
    return x0 / Wd, (x - track) / Wd

def make_tex(img):
    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    tex = ctx.texture(img.size, 1, img.tobytes(), alignment=1)
    tex.repeat_x = tex.repeat_y = False
    tex.build_mipmaps()
    tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    return tex

fJP = font(FONT_JP, 54, 500)
fCN = font(FONT_CN, 31, 420)
TH = 250
for L in LINES:
    img = Image.new("L", (W, TH), 0)
    dr = ImageDraw.Draw(img)
    L["jpx"] = draw_line(dr, L["jp"], fJP, 98, 3, W)
    L["cnx"] = draw_line(dr, L["cn"], fCN, 192, 4, W)
    L["tex"] = make_tex(img)
    L["rect"] = (0, 46, W, TH)
    L["split"] = 1 - 130 / TH
    n = len(L["jp"])
    L["dur"] = min(2.2, max(0.9, 0.09 * n))
    L["soft"] = 0.25
    L["delay"] = 0.35

def card(lines, height):
    img = Image.new("L", (W, height), 0)
    dr = ImageDraw.Draw(img)
    for text, f, base, track in lines:
        draw_line(dr, text, f, base, track, W)
    return make_tex(img)

TITLE = dict(tex=card([("Remember", font(FONT_EN, 156, 500), 175, 4),
                       ("yuigot  ·  月見ヤチヨ (cv.早見沙織)", font(FONT_JP, 34, 400), 262, 4),
                       ("『超かぐや姫！』", font(FONT_JP, 28, 400), 318, 6)], 400),
             rect=(0, (H - 400) // 2 + 30, W, 400), t0=0.7, t1=6.5, jpx=(0.3, 0.7), cnx=(0.3, 0.7),
             split=0.0, dur=2.4, soft=0.9, delay=0.0)
CREDITS = dict(tex=card([("Remember", font(FONT_EN, 120, 500), 140, 3),
                         ("作词　真崎エリカ　　作曲　yuigot　　编曲　是", font(FONT_CN, 30, 400), 225, 5),
                         ("歌　月見ヤチヨ (cv.早見沙織)　　『超かぐや姫！』", font(FONT_JP, 28, 400), 282, 5)], 340),
               rect=(0, (H - 340) // 2 + 40, W, 340), t0=224.8, t1=231.6, jpx=(0.3, 0.7), cnx=(0.3, 0.7),
               split=0.0, dur=2.6, soft=0.9, delay=0.0)

INK = [(0, 0), (25.9, 0), (26.4, 1), (50.9, 1), (51.1, 0), 
       (109.5, 0), (109.6, 1), (120.9, 1), (121.0, 0), (155.0, 0), (155.05, 1), (171.7, 1), (171.8, 0),
       (205.0, 0), (206.0, 1)]

def draw_text(item, t):
    if not (item["t0"] <= t <= item["t1"] + 0.05): return
    item["tex"].use(location=0)
    pr = text_prog
    setu(pr, "tT", 0); setu(pr, "uRes", (W, H)); setu(pr, "uT", t)
    setu(pr, "uRect", tuple(float(v) for v in item["rect"]))
    setu(pr, "uJP", item["jpx"]); setu(pr, "uCN", item["cnx"]); setu(pr, "uSplit", item["split"])
    setu(pr, "uTin", item["t0"]); setu(pr, "uTout", item["t1"]); setu(pr, "uDelay", item["delay"])
    setu(pr, "uDur", item["dur"]); setu(pr, "uSoft", item["soft"]); setu(pr, "uInk", float(kf(t, INK)))
    text_vao.render(moderngl.TRIANGLE_STRIP)

# ---------------------------------------------------------------- frame
def render_scene(sc, t, fbo, fi):
    prog, vao = PROGS[sc[1]]
    fbo.use()
    k, _ = kick_at(t)
    setu(prog, "uRes", (W, H)); setu(prog, "uT", t); setu(prog, "uL", t - sc[2])
    setu(prog, "uBass", float(BASS[fi])); setu(prog, "uEnv", float(ENV[fi])); setu(prog, "uHigh", float(HIGH[fi]))
    setu(prog, "uKick", k); setu(prog, "uBeat", (t - PHASE) * BPM / 60.0)
    pars = {"uP0": (0, 0, 0, 0), "uP1": (0, 0, 0, 0), "uP2": (0, 0, 0, 0), "uP3": (0, 0, 0, 0)}
    pars.update(sc[4](t))
    for kk, v in pars.items(): setu(prog, kk, tuple(float(x) for x in v))
    vao.render(moderngl.TRIANGLE_STRIP)

def render_frame(fi):
    t = fi / FPS
    act = [s for s in SCENES if s[2] <= t < s[3]]
    a = act[0]
    render_scene(a, t, fboA, fi)
    mix, typ = 0.0, 0
    if len(act) > 1:
        b = act[1]
        render_scene(b, t, fboB, fi)
        mix = (t - b[2]) / (a[3] - b[2]); typ = b[5]
    fboC.use()
    texA.use(location=0); texB.use(location=1)
    setu(comp_prog, "tA", 0); setu(comp_prog, "tB", 1); setu(comp_prog, "uRes", (W, H))
    setu(comp_prog, "uMix", float(mix)); setu(comp_prog, "uType", int(typ))
    fade = min(1.0, t / 1.2) * min(1.0, max(0.0, (DURATION - 0.3 - t) / 3.0))
    setu(comp_prog, "uFade", float(fade))
    comp_vao.render(moderngl.TRIANGLE_STRIP)
    texC.build_mipmaps()
    fboF.use()
    texC.use(location=0)
    setu(post_prog, "tC", 0); setu(post_prog, "uRes", (W, H)); setu(post_prog, "uFrame", float(fi))
    post_vao.render(moderngl.TRIANGLE_STRIP)
    ctx.enable(moderngl.BLEND)
    ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
    draw_text(TITLE, t)
    for L in LINES: draw_text(L, t)
    draw_text(CREDITS, t)
    ctx.disable(moderngl.BLEND)
    return fboF.read(components=3, alignment=1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=DURATION)
    ap.add_argument("--small", action="store_true")
    args = ap.parse_args()
    if args.stills:
        os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
        for s in args.stills.split(","):
            t = float(s); fi = int(round(t * FPS))
            t0 = time.time()
            data = render_frame(fi); ctx.finish()
            dt = time.time() - t0
            img = Image.frombytes("RGB", (W, H), data).transpose(Image.FLIP_TOP_BOTTOM)
            if args.small: img = img.resize((960, 540), Image.LANCZOS)
            img.save(os.path.join(ROOT, "preview", f"t{t:07.2f}.png"))
            print(f"still {t} {dt*1000:.0f} ms")
    if args.out:
        f0, f1 = int(args.start * FPS), min(NFRAMES, int(math.ceil(args.end * FPS)))
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-ss", f"{f0 / FPS:.4f}", "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-vf", "vflip",
               "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
               "-tune", "film", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", args.out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        for fi in range(f0, f1):
            proc.stdin.write(render_frame(fi))
            if (fi - f0) % 120 == 0:
                el = time.time() - t0; done = fi - f0 + 1
                print(f"frame {fi}/{f1} t={fi / FPS:.1f}s  {done / el:.2f} fps  eta {(f1 - fi) / (done / el) / 60:.1f} min", flush=True)
        proc.stdin.close(); proc.wait()
        print("done", time.time() - t0)
