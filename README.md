# L'isola di Robinson Revived

*[Leggi in italiano](README.it.md)*

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/xsauroxplayer)

![The beach, full screen at 1920x1440](docs/screenshot.png)

**L'isola di Robinson** (Nikita, 2000), the Italian edition of the Russian adventure game *New Robinson*, running
on Windows 10 and 11. The game asks Windows for a 640x480 16-bit DirectDraw screen, which Windows 10 and 11 no
longer offer: it closed at once without a message. This project gives it its own `ddraw.dll` that emulates that
screen and shows it scaled to the monitor.

The original files are unchanged. The fix is a DLL next to them, a small launcher and a settings file.

## Play

1. Download `IsolaDiRobinson-Revived.zip` from the [Releases](../../releases) page and unzip it.
2. Run `L'isola di Robinson\Robinson.exe`.

You don't need to install anything, mount an image or have the CD. The game runs in a borderless full-screen window,
scaled to your monitor with its original 4:3 shape and sharp pixels; Alt+Enter switches to a window and back.
Saves go to the `DATA` folder inside the game folder, so keep it somewhere you can write to (not Program Files).

## What it fixes

- **The display mode.** The new `ddraw.dll` implements the DirectDraw the game uses (a 640x480 16-bit primary
  surface, palettes, clippers) and draws the picture with Direct3D 11, scaled with a sharp-bilinear filter (GDI as a
  fallback). The mouse is mapped back to the game's 640x480 screen.
- **Smooth movies and sound.** The game updates the screen up to a thousand times a second: the picture is shown
  from a thread of its own, once per refresh, so the game never waits for the monitor.
- **Installation and CD.** `Robinson.exe` writes the game's `config.dat` with the folder it is in (the installer
  wrote the CD drive) and starts `Roby.exe`: the game reads everything from its folder.
- **Window.** Alt+Enter switches between full screen and a window at the largest whole multiple of 640x480 that
  fits; the game's own window placement (a 640x480 popup at the screen corner) is ignored.

## Settings

`robinson.ini`, next to the game:

| Section | Key | Values (default first) | Effect |
| --- | --- | --- | --- |
| `[display]` | `mode` | `fullscreen`, `window` | fullscreen is a borderless window covering the monitor |
| `[display]` | `filter` | `sharp`, `smooth`, `nearest` | scaling: crisp even pixels, bilinear, or plain pixel repetition |
| `[display]` | `integer_scale` | `0`, `1` | scale by whole numbers only (black borders) |
| `[display]` | `renderer` | `gpu`, `gdi` | Direct3D 11, or GDI if the graphics card gives trouble |
| `[mouse]` | `capture` | `1`, `0` | in full screen, keep the cursor inside the picture while the game is in front |
| `[debug]` | `log` | `1`, `0`, `2` | `ddraw_log.txt`: 0 none, 1 setup and problems, 2 everything |

## Building

Needs Python 3, 7-Zip and Visual Studio 2022 with C++. The disc image is not in this repository: put
`Robinson.bin` (MODE2/2352, the only track of the CD) in the repository folder, or pass its path.

```
powershell -ExecutionPolicy Bypass -File tools/make_dist.ps1 [-Bin Robinson.bin]
```

It runs `build.bat` (the DLL and the launcher), `tools\build.py` (the game folder, read straight from the CD image:
no mounting, no installer), then writes `dist\L'isola di Robinson\` and `dist\IsolaDiRobinson-Revived.zip`.
`python tools/build.py` alone makes the test folder `game\`; files already there that are not on the disc (saves,
settings) are kept.

| Path | Contents |
| --- | --- |
| `wrapper\src\` | the `ddraw.dll` sources (C): `ddraw.c` DirectDraw, palettes, clippers; `surface.c` surfaces; `present.c` the window, Direct3D 11 / GDI presentation and the user32 hooks for the mouse |
| `wrapper\robinson.ini` | the default settings |
| `launcher\` | `Robinson.exe`, writes `config.dat` and starts `Roby.exe` |
| `tools\` | `build.py`, `make_dist.ps1`, `run_test.ps1` (automated test runs), `write_config.py`, `ghidra\` export script |
| `NOTES.md` | how the game and the port work, and the findings behind each fix |

## Testing

`tools\run_test.ps1` starts the game, clicks and presses keys at given seconds (clicks in the game's 640x480
coordinates), takes screenshots, closes it and prints the log:

```
pwsh -File tools/run_test.ps1 -Seconds 40 -Clicks "6:330,77" -Keys "10:esc 20:altenter" -FrameShots 3 -Front
```

It refuses to start while `Roby.exe` is running. Environment variables read by `ddraw.dll`:

| Variable | Effect |
| --- | --- |
| `RBW_LOG_LEVEL=n` | log level, overrides `[debug] log`; 2 adds screen update statistics every 2 s |
| `RBW_LOG=path` | log file instead of `ddraw_log.txt` |
| `RBW_SHOTS=n` | save the shown frame every n seconds in `shots\` (32-bit BMP) |

## License

The code in this repository is under the [MIT License](LICENSE). L'isola di Robinson and its data belong to their
rights holders.

## Support

This project is free. If it is useful to you, you can [buy me a coffee on Ko-fi](https://ko-fi.com/xsauroxplayer).
