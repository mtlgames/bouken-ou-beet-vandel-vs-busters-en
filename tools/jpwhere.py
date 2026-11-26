"""Map jp_left.py hits to the ROM region / NitroFS file that holds them, to sort code and data noise from text.

    python -X utf8 tools/jpwhere.py JP_LEFT_OUTPUT.txt [--rom build/beet_en.nds]

jp_left (`--le16`) scans both word phases, so ARM code and binary tables give false "Japanese" runs. Each hit line
(`0xOFFSET  NB  text`) is printed with its region: header, arm9, arm7, overlay N, or the NitroFS file name, and an
`odd` flag for a run at an odd offset (this game's text is 16-bit aligned everywhere it was extracted).
"""
import argparse
import re
import struct
from pathlib import Path

import ndspy.rom


def regions(path):
    r = ndspy.rom.NintendoDSRom.fromFile(path)
    data = Path(path).read_bytes()
    h = struct.unpack_from('<4I4I', data, 0x20)
    out = [(h[0], h[0] + h[3], 'arm9'), (h[4], h[4] + h[7], 'arm7')]
    fat_off, fat_len = struct.unpack_from('<2I', data, 0x48)
    names = {}
    for i, n in enumerate(r.filenames.files if hasattr(r.filenames, 'files') else []):
        names[i] = n

    def walk(folder, prefix=''):
        for i, n in enumerate(folder.files):
            yield folder.firstID + i, prefix + n
        for n, sub in folder.folders:
            yield from walk(sub, prefix + n + '/')
    names = dict(walk(r.filenames))
    for fid in range(fat_len // 8):
        s, e = struct.unpack_from('<2I', data, fat_off + fid * 8)
        out.append((s, e, names.get(fid, 'overlay/file %d' % fid)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('hits')
    ap.add_argument('--rom', default='build/beet_en.nds')
    a = ap.parse_args()
    regs = regions(a.rom)
    for line in Path(a.hits).read_text(encoding='utf-8').splitlines():
        m = re.match(r'0x([0-9A-F]+)\s', line)
        if not m:
            continue
        o = int(m[1], 16)
        where = next((n for s, e, n in regs if s <= o < e), 'gap')
        print('%s\t%s\t%s' % (where, 'odd' if o & 1 else 'even', line.strip()))


if __name__ == '__main__':
    main()
