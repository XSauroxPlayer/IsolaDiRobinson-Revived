"""Builds the playable game folder straight from the original CD image (Robinson.bin), no mounting, no installer.

    python tools/build.py [--bin Robinson.bin] [--out game]

Copies the game files from the disc (the installer, DirectX, the autorun menu are left out), then our ddraw.dll and
Robinson.exe (from build.bat) and robinson.ini. Files already in the folder that are not on the disc (saves,
settings, logs) are kept; disc files are rewritten only when their size differs.
"""
import argparse
import os
import shutil
import struct
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# disc files the game does not need (upper case): installer, DirectX 6.1, autorun menu and its clip, demo build
SKIP = {
    'AUTORUN.INF', 'DATA.TAG', 'DIRECTX', 'DATATES', 'DIALOG.DLL', 'SETUP.INI', 'START.ICO', 'SETUP.EXE',
    'SETUP1.EXE', '_INST32I.EX_', '_ISDEL.EXE', '_SETUP.DLL', '_SYS1.CAB', '_USER1.CAB', 'DATA1.CAB', 'DEMO.EXE',
    'LAYOUT.BIN', 'SETUP.BMP', 'SETUP.INS', 'SETUP.LID', 'START.EXE',
}

OURS = [  # (source, name in the game folder)
    (os.path.join(ROOT, 'wrapper', 'build', 'ddraw', 'Release', 'ddraw.dll'), 'ddraw.dll'),
    (os.path.join(ROOT, 'wrapper', 'build', 'launcher', 'Release', 'Robinson.exe'), 'Robinson.exe'),
]


class Image:
    """A raw CD image: MODE2/2352 (the user data of a Form 1 sector starts at byte 24), MODE1/2352 or 2048."""

    def __init__(self, path):
        self.f = open(path, 'rb')
        size = os.path.getsize(path)
        self.f.seek(0)
        head = self.f.read(16)
        if size % 2352 == 0 and head[:12] == b'\x00' + b'\xff' * 10 + b'\x00':
            self.sector, self.skip = 2352, 24 if head[15] == 2 else 16
        else:
            self.sector, self.skip = 2048, 0

    def read(self, lba, length):
        out = bytearray()
        while len(out) < length:
            self.f.seek(lba * self.sector + self.skip)
            out += self.f.read(min(2048, length - len(out)))
            lba += 1
        return bytes(out)


def volume_root(img):
    """The root directory record of the Joliet volume (names with their case) or else of the primary one."""
    primary = joliet = None
    for lba in range(16, 64):
        d = img.read(lba, 2048)
        if d[1:6] != b'CD001' or d[0] == 255:
            break
        if d[0] == 1:
            primary = d
        elif d[0] == 2 and d[88:91] in (b'%/@', b'%/C', b'%/E'):
            joliet = d
    vd = joliet or primary
    if not vd:
        sys.exit('no ISO 9660 volume in the image')
    return vd[156:190], joliet is not None


def walk(img, record, joliet, path=''):
    """Yields (relative path, lba, size, date, is_dir) for everything below a directory record."""
    lba, size = struct.unpack_from('<I', record, 2)[0], struct.unpack_from('<I', record, 10)[0]
    data = img.read(lba, size)
    pos = 0
    while pos < len(data):
        n = data[pos]
        if n == 0:  # records do not cross sectors
            pos = (pos // 2048 + 1) * 2048
            continue
        r = data[pos:pos + n]
        pos += n
        raw = r[33:33 + r[32]]
        if raw in (b'\x00', b'\x01'):
            continue
        name = raw.decode('utf-16-be') if joliet else raw.decode('ascii')
        name = name.split(';')[0]
        if not joliet and name.endswith('.'):
            name = name[:-1]
        y, mo, d, h, mi, s = r[18:24]
        date = datetime(1900 + y, mo or 1, d or 1, h, mi, s).timestamp()
        rel = os.path.join(path, name)
        is_dir = bool(r[25] & 2)
        yield rel, struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0], date, is_dir
        if is_dir:
            yield from walk(img, r, joliet, rel)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--bin', default=os.path.join(ROOT, 'Robinson.bin'), help='the CD image (default Robinson.bin)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'game'), help='the game folder to make (default game)')
    a = ap.parse_args()
    if not os.path.isfile(a.bin):
        sys.exit(f'{a.bin}: not found')
    img = Image(a.bin)
    root, joliet = volume_root(img)
    os.makedirs(a.out, exist_ok=True)
    written = kept = 0
    for rel, lba, size, date, is_dir in walk(img, root, joliet):
        if rel.split(os.sep)[0].upper() in SKIP:
            continue
        dst = os.path.join(a.out, rel)
        if is_dir:
            os.makedirs(dst, exist_ok=True)
            continue
        if os.path.isfile(dst) and os.path.getsize(dst) == size:
            kept += 1
            continue
        with open(dst, 'wb') as f:
            left = size
            while left:
                chunk = min(left, 2048 * 512)
                f.write(img.read(lba, chunk))
                lba += chunk // 2048
                left -= chunk
        os.utime(dst, (date, date))
        written += 1
    print(f'{a.out}: {written} files from the disc written, {kept} already there')

    for src, name in OURS:
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(a.out, name))
        else:
            print(f'warning: {src} is missing: run build.bat first')
    ini = os.path.join(a.out, 'robinson.ini')
    if not os.path.isfile(ini):
        shutil.copy2(os.path.join(ROOT, 'wrapper', 'robinson.ini'), ini)
    print('Start the game with Robinson.exe in that folder.')


if __name__ == '__main__':
    main()
