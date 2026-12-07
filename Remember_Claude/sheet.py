import glob, os, sys
from PIL import Image, ImageDraw
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
files = sorted(glob.glob(os.path.join(d, "t*.png")))
per = 6
cw, ch = 960, 540
for si in range(0, len(files), per):
    group = files[si:si + per]
    sheet = Image.new("RGB", (cw * 2, ch * 3), (0, 0, 0))
    for i, f in enumerate(group):
        im = Image.open(f).convert("RGB").resize((cw, ch))
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 120, 28], fill=(0, 0, 0))
        dr.text((6, 6), os.path.basename(f)[1:-4], fill=(255, 255, 0))
        sheet.paste(im, ((i % 2) * cw, (i // 2) * ch))
    sheet.save(os.path.join(d, f"sheet_{si // per:02d}.jpg"), quality=88)
print("ok")
