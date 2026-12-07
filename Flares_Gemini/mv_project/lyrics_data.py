"""Synchronized bilingual lyrics, impact callouts, and credits for 《耀斑》."""

# Each entry: (start_s, end_s, en_text, zh_text, style)
# style in: 'normal', 'glitch', 'whisper', 'chorus', 'impact', 'glass', 'climax', 'fall_hit'
LYRICS = [
    # Verse 1A
    (14.614, 17.920, "I feel the pain and anger, wicked monster, losin' control", "愤怒 源自苦弱 邪恶生物挣脱枷锁", "glitch"),
    (17.950, 21.060, "I'm ready for a battle, wakened shadow, blood on my soul", "步入 硝烟战火 阴影苏醒金血入魄", "glitch"),
    (21.095, 27.300, "Burn it, burning it all, heavens, let them fall~ Haha", "烧吧 烧尽神国 乐园 已陨落 哈哈", "impact"),
    # Verse 1B
    (27.654, 30.960, "They taste of bitter ashes, littered plastic, crumblin' away", "痛饮 死灰苦涩 糟粕四散崩溃沉没", "glitch"),
    (30.989, 34.110, "They glimpse the broken faces, devil racin', searching for faith", "掠过 面孔零落 恶兽驰骋争向神堕", "glitch"),
    (34.142, 40.350, "Crushing, crushing it all, shadows, watch them crawl~ Hahaha", "撕破 撕裂所有 黑夜 也跪我", "impact"),
    # Pre-Chorus 1
    (40.606, 44.320, "Creepin' up my brain", "癫狂染意念", "whisper"),
    (44.365, 49.100, "Learnin' from my pain", "苦痛中蔓延", "whisper"),
    # Chorus 1
    (49.742, 53.220, "Baby watchin' it burn, send death to isolation", "白夜 烈日燎燃 看孤身 爆发耀斑", "chorus"),
    (53.263, 57.080, "Oh watchin' it burn, ain't got no hesitation", "（Oh）厄焰狂乱 看骄阳 无畏崩坍（oh）", "chorus"),
    (57.118, 59.820, "Watchin' it burn, we're fallin' higher", "越是粉碎（我）越要俯瞰", "chorus"),
    (59.846, 64.500, "Oh oh oh oh oh oh oh oh oh~", "", "chorus"),
    # Verse 2
    (64.933, 68.020, "I'll cast your dark intentions, convolution, never before", "破纵横 阴谋交错 斩断混沌从未有过", "glitch"),
    (68.051, 71.260, "I'll fight with skeletons, adrenaline, conviction in war", "焚血骨 血灰血肉 激素迸射定罪战火", "glitch"),
    (71.301, 77.200, "Terror, terror is near, I will shatter you all!", "来吧 恐怖压迫，碾碎 这世末！", "impact"),
    # Chorus 2
    (79.093, 82.390, "Baby watchin' it burn, send death to isolation", "白夜 烈日燎燃 看孤身 爆发耀斑", "chorus"),
    (82.422, 85.810, "Oh watchin' it burn, ain't got no hesitation", "（oh）厄焰狂乱 看骄阳 无畏崩坍（oh）", "chorus"),
    (85.839, 89.180, "Watchin' it burn, we're fallin' higher", "越是粉碎（我）越要俯瞰", "chorus"),
    (89.214, 92.180, "Oh oh oh oh oh oh oh~", "", "chorus"),
    # Post-Chorus Overdrive
    (92.214, 98.500, "Watchin' it burn! Oh watchin' it burn!", "爆发耀斑（oh）无畏崩坍", "impact"),
    (98.822, 102.010, "Watchin' it burn!", "越是粉碎", "impact"),
    (102.054, 105.900, "Watchin' it burn!", "越 要 俯 瞰", "impact"),
    # Shattered Glass Bridge
    (119.614, 123.780, "Like glass that shattered, reaching through the darkness", "琉璃成飞灰 偏要刺破黑夜", "glass"),
    (123.813, 127.210, "Voices trailing fires, echo of desires", "呼声牵动残焰 自由渴念不歇", "glass"),
    (127.245, 131.100, "A world of silence, sound of Death's parading", "沉默这世界 末日狂欢不灭", "glass"),
    (131.133, 138.200, "Phantoms in the shadow, softly waiting…", "直到往日旧念 为我阖眼……", "glass"),
    # Final Chorus — Detonation & Deicide
    (140.181, 143.760, "I'm tearin' it down! Embrace the detonation", "撕碎 金血怒绽 拥抱我 爆裂璀璨", "climax"),
    (143.797, 147.370, "Burnin' it loud! Cravin' our damn creation", "三千万转 响彻这 罪业回环（oh）", "climax"),
    (147.406, 150.270, "Breakin' the chain! I'm reachin' for ya", "锁链挣断（我）向你之畔", "climax"),
    (150.302, 153.330, "Oh oh oh oh oh oh yeah!!", "", "climax"),
    (153.366, 157.180, "Shout till the end! This blaze is my salvation!", "咆哮 直至终焉 此身为 救世烈焰", "climax"),
    (157.214, 160.380, "Sword in the wind! I strike without damnation!", "侵晨作剑 再创世 无毁信念", "climax"),
    (160.413, 166.400, "Shatter the skies! No fate, no king, no god!", "破晓星天 轮回 命运 乌有", "climax"),
    # 8x Climax Coda — FALL TO MY NAME!
    (166.714, 169.650, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (169.694, 173.010, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (173.053, 176.380, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (176.421, 179.430, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (179.470, 183.240, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (183.277, 186.840, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
    (186.886, 189.680, "… MY NAME!", "向 我", "whisper"),
    (189.726, 195.800, "FALL TO MY NAME!", "向我俯首！", "fall_hit"),
]

FALL_HIT_TIMES = [
    166.714, 169.694, 173.053, 176.421,
    179.470, 183.277, 186.886, 189.726,
]

INTRO_CREDITS = [
    "LYRICS // Ruby Qu / 王可鑫 Eli.W (HOYO-MiX) / YMIR",
    "MUSIC // 王可鑫 Eli.W (HOYO-MiX) / 宫奇Gon (HOYO-MiX)",
    "VOCAL // YMIR   |   PRODUCED BY HOYO-MiX",
]

OUTRO_CREDITS = [
    ("耀 斑", "FLARES OF THE BLAZING SUN"),
    ("人声 VOCAL", "YMIR"),
    ("作词 LYRICS", "Ruby Qu / 王可鑫 Eli.W / YMIR"),
    ("作曲·编曲·制作", "王可鑫 Eli.W / 宫奇Gon (HOYO-MiX)"),
    ("电吉他 GUITAR", "宫奇Gon / 程子岂SevenOranges / 陈义"),
    ("贝司·鼓 BASS & DRUMS", "宣一亨Hento / 眭逸凡Patrick"),
    ("制谱 COPYIST", "吴泽熙 Jersey Wu (HOYO-MiX)"),
    ("混音·母带 MIX & MASTER", "宫奇Gon / 王天培"),
    ("出品 PRODUCED BY", "HOYO-MiX // HONKAI: STAR RAIL"),
]


def get_active_lyric(t: float):
    """Return (entry, progress_0_1, elapsed_s, remaining_s) or None."""
    for entry in LYRICS:
        t0, t1, en, zh, style = entry
        if t0 <= t <= t1:
            dur = max(0.01, t1 - t0)
            return entry, (t - t0) / dur, t - t0, t1 - t
    return None
