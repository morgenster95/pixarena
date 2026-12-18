"""Upevní zbraň a štít na ruce nahé animace (sockety). Vstup: JSON se sockety, výstup: kontaktní list snímků.
  python3 tools/attach.py <složka snímků bare> <sockets.json> <zbraň.png> <štít.png> <výstup.png> [--scale 3]
sockets.json: {"canvas":128,"grip":[x,y]   # bod rukojeti ve spritu zbraně (px od levého horního rohu)
               "frames":[{"r":[x,y,úhel],"l":[x,y]}, ...]}   # r = pravá ruka (zbraň), úhel ve stupních od svislice, + po směru hodin (dopředu u pohledu na východ); l = levá ruka (štít)
Zásady (viz .claude/skills/gladiator-sprites): zbraň se otáčí kolem ZÁPĚSTÍ/rukojeti a přes ni se vrací pěst z těla (zbraň je V ruce, ne nad ní);
štít je boční varianta (ne zepředu) a kreslí se přes předloktí."""
import sys, json, glob, math
from PIL import Image

def rot(img, ang, pivot):
    w, h = img.size; R = int(math.hypot(w, h)) + 2
    c = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0)); c.paste(img, (R - pivot[0], R - pivot[1]))
    return c.rotate(-ang, resample=Image.NEAREST, center=(R, R)), R

def frames(path):
    return sorted(glob.glob(path + '/*.png'))

def compose(body, f, weapon, shield, cfg, fist_r=4):
    W = cfg['canvas'] + 48
    cv = Image.new('RGBA', (W, cfg['canvas']), (0, 0, 0, 0)); cv.alpha_composite(body)
    if shield is not None and f.get('l'):
        sx, sy = f['l']; off = cfg.get('shield_off', [3, 4])
        cv.alpha_composite(shield, (sx - shield.width // 2 + off[0], sy - shield.height // 2 + off[1]))
    if weapon is not None and f.get('r'):
        x, y, a = f['r']
        r, R = rot(weapon, a, tuple(cfg['grip']))
        cv.alpha_composite(r, (max(0, x - R), max(0, y - R)), (max(0, R - x), max(0, R - y)))
        # pěst přes rukojeť: body pixely v okolí ruky se vrátí nahoru, meč pak vypadá jako držený
        hand = Image.new('RGBA', body.size, (0, 0, 0, 0))
        for yy in range(max(0, y - fist_r), min(body.height, y + fist_r + 1)):
            for xx in range(max(0, x - fist_r), min(body.width, x + fist_r + 1)):
                if (xx - x) ** 2 + (yy - y) ** 2 <= fist_r ** 2 and body.getpixel((xx, yy))[3]:
                    hand.putpixel((xx, yy), body.getpixel((xx, yy)))
        cv.alpha_composite(hand)
    return cv

if __name__ == '__main__':
    a = sys.argv[1:]; S = 3
    cfg = json.load(open(a[1])); wp = Image.open(a[2]).convert('RGBA'); sh = Image.open(a[3]).convert('RGBA')
    fs = frames(a[0]); box = (30, 10, cfg['canvas'] + 40, 110)
    tiles = [compose(Image.open(f).convert('RGBA'), cfg['frames'][i], wp, sh, cfg).crop(box).resize(((box[2] - box[0]) * S, (box[3] - box[1]) * S), Image.NEAREST) for i, f in enumerate(fs)]
    tw, th = tiles[0].size; cols = 4; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGBA', (tw * cols, th * rows), (190, 160, 110, 255))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * tw, (i // cols) * th), t)
    sheet.save(a[4]); print(a[4], sheet.size)
    if '--gif' in a:   # animace ve smyčce (ms na snímek 110), pozadí jako v ostatních náhledech
        g = []
        for t in tiles:
            bg = Image.new('RGBA', t.size, (190, 160, 110, 255)); bg.alpha_composite(t); g.append(bg.convert('P', palette=Image.ADAPTIVE))
        g[0].save(a[a.index('--gif') + 1], save_all=True, append_images=g[1:], duration=110, loop=0, disposal=2)
        print('gif', a[a.index('--gif') + 1])
