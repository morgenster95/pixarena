"""Náčrt arény: dva gladiátoři se střídavě sekají. Pozadí kreslené v kódu (pixel art), sprity 1:1.
  python3 tools/arena_mock.py <out.gif> [still.png]   (potřebuje art/gladiator/..., viz cesty níž)"""
import sys, glob, json, random
sys.path.insert(0, 'tools')
from PIL import Image, ImageDraw
from attach import compose

G = 'art/gladiator/'
body_files = sorted(glob.glob(G + 'outfit_strike/bare/animations/strike-*/east/*.png'))
cfg = json.load(open(G + 'strike_sockets.json'))
W, H, S = 400, 230, 3
FLOOR = 200
rnd = random.Random(7)

def tint_loin(img, rgb):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a and min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 40:
                k = (r + g + b) / 3 / 255
                px[x, y] = (int(rgb[0] * k), int(rgb[1] * k), int(rgb[2] * k), a)
    return img

def fighter(weapon, shield, tint, mirror):
    wp = Image.open(G + 'weapons/' + weapon + '.png').convert('RGBA'); sh = Image.open(G + 'shields/' + shield + '.png').convert('RGBA')
    out = []
    for i, f in enumerate(body_files):
        b = tint_loin(Image.open(f).convert('RGBA'), tint) if tint else Image.open(f).convert('RGBA')
        c = compose(b, cfg['frames'][i], wp, sh, cfg)
        out.append(c.transpose(Image.FLIP_LEFT_RIGHT) if mirror else c)
    return out

# ---------- pozadí (jednou) ----------
STONE = [(176, 150, 112), (196, 170, 128), (150, 126, 92), (120, 98, 72)]
def background():
    bg = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(bg)
    for y in range(0, 44):   # nebe, pruhy s ditheringem
        t = y / 44; col = (int(126 + 70 * t), int(172 + 40 * t), int(214 + 10 * t))
        d.line([(0, y), (W, y)], fill=col)
    for y in range(44, 100):   # horní tribuny: kámen, oblouky, dav
        d.line([(0, y), (W, y)], fill=STONE[2] if (y // 14) % 2 else STONE[0])
    for x in range(0, W, 25): d.rectangle([x, 44, x + 3, 100], fill=STONE[3])
    for x in range(12, W, 25): d.rectangle([x, 52, x + 8, 66], fill=(60, 48, 40)); d.arc([x, 48, x + 8, 58], 180, 360, fill=(60, 48, 40))
    heads = [(222, 168, 130), (196, 140, 104), (236, 196, 160), (170, 120, 90)]
    cloth = [(168, 44, 44), (230, 220, 200), (60, 88, 150), (200, 160, 60), (90, 120, 70), (230, 220, 200)]
    for row, y0 in enumerate((70, 84)):   # dav ve dvou řadách
        for x in range(2 + row * 3, W, 6):
            if rnd.random() < 0.9:
                c = rnd.choice(cloth); d.rectangle([x, y0 + 4, x + 3, y0 + 9], fill=c); d.rectangle([x, y0, x + 3, y0 + 3], fill=rnd.choice(heads))
    for y in range(100, 148):   # podium: cihly
        d.line([(0, y), (W, y)], fill=STONE[1] if (y // 8) % 2 else STONE[0])
    for y in range(100, 148, 8):
        for x in range((y // 8 % 2) * 10, W, 20): d.line([(x, y), (x, y + 7)], fill=STONE[2])
    d.rectangle([0, 98, W, 101], fill=STONE[3]); d.rectangle([0, 146, W, 149], fill=STONE[3])
    for gx in (46, 332):   # brány s mříží
        d.rectangle([gx, 108, gx + 22, 147], fill=(36, 28, 26)); d.arc([gx, 100, gx + 22, 118], 180, 360, fill=(36, 28, 26)); d.rectangle([gx, 108, gx + 22, 111], fill=(36, 28, 26))
        for k in range(gx + 3, gx + 22, 5): d.line([(k, 108), (k, 147)], fill=(110, 100, 90))
    for bx, col in ((20, (150, 36, 36)), (180, (150, 36, 36)), (372, (150, 36, 36))):   # prapory
        d.rectangle([bx, 102, bx + 10, 130], fill=col); d.polygon([(bx, 130), (bx + 5, 136), (bx + 10, 130)], fill=col); d.rectangle([bx + 3, 108, bx + 7, 112], fill=(214, 176, 70))
    for y in range(149, H):   # písek
        base = (214, 184, 132) if y < 190 else (200, 168, 118)
        d.line([(0, y), (W, y)], fill=base)
    for _ in range(1400):
        x, y = rnd.randrange(W), rnd.randrange(150, H); d.point((x, y), fill=rnd.choice([(226, 198, 148), (190, 156, 108), (204, 172, 122)]))
    for y in (166, 182, 208): d.line([(0, y), (W, y)], fill=(196, 164, 114))
    return bg

bg = background()
A = fighter('gladius', 'scutum_side', None, False)
B = fighter('sica', 'oval_side', (150, 60, 60), True)
OXA, OXB, OY = 60, 148, FLOOR - 103

def shadow(img, cx, y):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([cx - 22, y - 3, cx + 22, y + 4], fill=(70, 50, 30, 110)); img.alpha_composite(sh)

seq = []   # (index A, index B, recoil B, recoil A)
idle = 0
for i in range(8): seq.append((i, idle, 3 if i in (4, 5) else 0, 0))
seq += [(idle, idle, 0, 0)] * 3
for i in range(8): seq.append((idle, i, 0, 3 if i in (4, 5) else 0))
seq += [(idle, idle, 0, 0)] * 3
frames = []
for n, (ia, ib, rb, ra) in enumerate(seq):
    f = bg.copy()
    # dav se hýbe: hlavy v horních řadách o pixel nahoru/dolů střídavě
    if n % 4 < 2: f.alpha_composite(bg.crop((0, 70, W, 94)), (0, 69))
    shadow(f, OXA + 70 - ra, FLOOR); shadow(f, OXB + 112 + rb, FLOOR)
    f.alpha_composite(A[ia], (OXA - ra, OY)); f.alpha_composite(B[ib], (OXB + rb, OY))
    frames.append(f)
big = [f.resize((W * S, H * S), Image.NEAREST) for f in frames]
pal = [f.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=128) for f in big]
pal[0].save(sys.argv[1], save_all=True, append_images=pal[1:], duration=110, loop=0)
big[4].convert('RGB').save(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].replace('.gif', '.png'))
print(sys.argv[1], len(frames))
