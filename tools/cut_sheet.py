"""Rozstříhá arch 96x96 (3 sloupce x 2 řádky, buňka 32x48) na sprity oříznuté na obsah.
  python3 tools/cut_sheet.py art/gladiator/shields_side.png art/gladiator/shields gladius,sica,pugio,... """
import sys
from PIL import Image
src, out, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
im = Image.open(src).convert('RGBA')
for i, n in enumerate(names):
    c, r = i % 3, i // 3
    cell = im.crop((c * 32, r * 48, c * 32 + 32, r * 48 + 48))
    bb = cell.getbbox()
    if not bb:
        print('PRÁZDNÁ buňka', n); continue
    cell.crop(bb).save(f'{out}/{n}.png'); print(n, cell.crop(bb).size)
