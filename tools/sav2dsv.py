"""Turn a player's raw battery save (melonDS / RetroArch / no$gba .sav, 8192 bytes) into a DeSmuME .dsv.

DeSmuME (emu.py --sav) ignores a raw .sav for this game: the title then offers only New Game. A .dsv is the raw save
plus DeSmuME's footer; this copies the footer from a fixture DeSmuME wrote itself (work/saves/clear_save.dsv).

    python -X utf8 tools/sav2dsv.py PLAYER.sav work/states/issueN.dsv
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZE = 8192
MARK = b'|<--Snip above here'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sav')
    ap.add_argument('out')
    ap.add_argument('--footer-from', default=str(ROOT / 'work' / 'saves' / 'clear_save.dsv'))
    a = ap.parse_args()
    raw = Path(a.sav).read_bytes()
    if MARK in raw:
        raise SystemExit('%s is already a .dsv' % a.sav)
    if len(raw) != SIZE:
        raise SystemExit('%s: %d bytes, expected %d (this game\'s EEPROM)' % (a.sav, len(raw), SIZE))
    ref = Path(a.footer_from).read_bytes()
    if ref.find(MARK) != SIZE:
        raise SystemExit('%s has no DeSmuME footer at %d' % (a.footer_from, SIZE))
    Path(a.out).write_bytes(raw + ref[SIZE:])
    print(a.out)


if __name__ == '__main__':
    main()
