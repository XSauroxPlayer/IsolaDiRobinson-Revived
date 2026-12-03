# Writes game/CONFIG.DAT the way the installer does, but pointing at the game folder itself.
# Line 1: [0] quality ('m','x','t'), [1] 'x' = DirectDraw full screen 640x480x16, anything else = GDI window.
# Line 2: data root, absolute with drive letter (the game does _chdrive + SetCurrentDirectory on root + "DATA\",
# 100-byte buffer: keep it short). '.' only replaces the drive letter, so a relative path does not work.
# Usage: python -I tools/write_config.py [ddraw|gdi]
import pathlib, sys

mode = sys.argv[1] if len(sys.argv) > 1 else "ddraw"
flag = b"x" if mode == "ddraw" else b"g"
path = pathlib.Path(__file__).resolve().parent.parent / "game" / "CONFIG.DAT"
root = str(path.parent).encode("mbcs") + b"\\"
path.write_bytes(b"x" + flag + root + b"\r\n\x1a")
print(path, path.read_bytes())
