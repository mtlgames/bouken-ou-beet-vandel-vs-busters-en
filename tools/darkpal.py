"""List graphics panels whose own palette renders them (near) black, so a survey by eye sees nothing.

The graphics survey (docs/re/graphics.md) was read from contact sheets drawn with each file's own .nbfp/.pb.
Some files ship a palette the game never uses for them (screen/shop_arm_buy_sub.nbfp: issue #1), so the sheet
showed a black panel and its Japanese was missed. This lists every such file and renders it with a grey ramp
(indices readable) into OUT for a look by eye.

    python -X utf8 tools/darkpal.py [--out work/issues/darkpal] [--max-lum 40]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'work' / 'gfx' / 'index.tsv'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(ROOT / 'work' / 'issues' / 'darkpal'))
    ap.add_argument('--max-lum', type=int, default=40, help='mean luminance (0-255) at or below which a panel is dark')
    a = ap.parse_args()
    grey = [(255 - i * 17,) * 3 for i in range(16)] * 16
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seen = set()
    hits = []
    for line in INDEX.read_text(encoding='utf-8').splitlines():
        f = line.split('\t')
        if len(f) < 3 or not f[1].endswith('.nbfc') or f[1] in seen or not f[2].startswith('map'):
            continue
        name = f[1]
        seen.add(name)
        if not (gfx.FS / (name[:-5] + '.nbfp')).exists():
            continue
        try:
            img = gfx.Image4(name, gfx.fs_get(name), gfx.fs_get(name[:-5] + '.nbfs'), None, gfx.bpp_of(name))
        except Exception as e:  # noqa: BLE001 - report and go on: one odd file must not stop the sweep
            print('skip', name, e)
            continue
        pal = gfx.palette_for(name)
        tot = n = 0
        for y in range(img.H):
            for x in range(img.W):
                v = img.px[y][x]
                if v:
                    r, g, b = pal[(img.bank[y][x] * 16 + v) % len(pal)]
                    tot += (r * 3 + g * 6 + b) // 10
                    n += 1
        if n and tot // n <= a.max_lum:
            hits.append(name)
            gfx.to_png(img, grey).save(out / (Path(name).stem + '.png'))
            print('%s\tmean lum %d over %d px' % (name, tot // n, n))
    print('%d dark panels -> %s' % (len(hits), out))


if __name__ == '__main__':
    main()
