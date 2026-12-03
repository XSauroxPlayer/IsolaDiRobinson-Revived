# L'isola di Robinson (New Robinson, PC 2000) on Windows 11: notes

Goal: run the game on Windows 10/11 without installing it and without the disc, at high resolutions.
Same family of work as `../small soldiers port`, `../a bugs life port` (own `ddraw.dll`) and `../crazy drake port`.

## Material

| Path | Contents |
| --- | --- |
| `Robinson.bin/.cue` | the CD: one MODE2/2352 data track (172803 sectors, all Form 1 except 2), no CD audio. **The only source.** |
| `extracted/cd/` | the disc unpacked (bin -> 2048-byte ISO -> 7-Zip) |
| `game/` | test copy: root files + `DATA/` from the disc, no installer, no `DIRECTX/` (284 MB) |
| `decomp/bin/` | copies of `Roby.exe`, `Ngi32.dll`, `MiniGame.dll`, `NAV32.DLL` |
| `ghidra_project/` | Ghidra project `Robinson` (Roby.exe, Ngi32.dll analysed) |
| `decomp/Roby`, `decomp/Ngi32` | `all.c`, `functions.tsv`, `strings.tsv` from `tools/ghidra/ExportDecomp.java` |
| `tools/` | `build.py`, `write_config.py`, `run_test.ps1`, `ghidra/ExportDecomp.java` |
| `logs/` | screenshots of the test runs |

## The disc

- Russian game by **Nikita** ("Новый Робинзон", title screen "New Robinson"), Italian edition "L'isola di Robinson".
  `SETUP.INI` AppName is CP866 Russian.
- InstallShield 5 (`setup.ins`, `data1.cab` is only the file table: every file is stored **uncompressed** on the
  disc). Components "Program Files" / "Full DATA" to `<TARGETDIR>`, key `SOFTWARE\Nikita\...`, writes `config.dat`.
- `start.exe` is the autorun menu; `DataTes\SIGLA.AVi` (Indeo 3 `IV32`, 320x240, 15 fps, PCM u8) its intro clip.
- `DIRECTX/` = DirectX 6.1 redistributable: not needed.

## Binaries

| File | Built | What |
| --- | --- | --- |
| `Roby.exe` | 2000-07-19 | the game. MSVC + static MFC 4.2, 640x480. Imports NGI32 (31 ordinals), NAV32 `#1`, MiniGame `#1`, DSOUND, WINMM (`timeGetTime`, `mciSendStringA`, `mciGetErrorStringA`), comctl32, advapi32 |
| `demo.exe` | 2000-05-31 | earlier build of the same exe (same size) |
| `Ngi32.dll` | 1999-04-12 | **Nikita Game Interface**: 2D blitter (`vrt*`), resource libraries (`rs*`), software 3D (`n3d*`, unused by Roby). Loads DDRAW / DSOUND dynamically (`LoadLibraryA("DDRAW")`), GDI path through DIB sections + `SetDIBitsToDevice`/`BitBlt`, 8-bit palettes. Reads `Software\Nikita\NgiTool` (`DisableDSound`, `DisableD3DCalls`). |
| `MiniGame.dll` | 1999-07-01 | mini-games (export `MiniGame`), NGI + DirectSound, data `minigame.wdt/.sdt` |
| `NAV32.DLL` | 1998-10-23 | `navCreateInstance`, draws with VfW DrawDib (still in Windows 11) |

## Data

- `DATA\SCEN\*.DAN/.DAT` (scenes, scripts), `DATA\MOVIE\*.MV` (620 animations, 150 MB), `DATA\WAVE\wave.dan`
  (118 MB, all sounds), `DATA\CHAR`, `DATA\BAR`, plus root `*.DAT` / `*.MV` used by the mini-games.
- All are NL resource libraries: header `"NL" 00 01`, then compressed data (LZ with flag bytes), read by
  Ngi32 `rsOpenLib/rsLoad*`. No need to decode them for the port.
- Saves: `DATA\start.sav`, `DATA\begin.bgi` etc. are written next to the data (the game folder must be writable).

## Start-up (Roby.exe `FUN_00409070`)

1. `GlobalMemoryStatus`; if `dwAvailPhys + dwAvailPageFile < 100000000`: "Occorrono %dMb di memoria libera..."
   (did not trigger on this machine).
2. Reads `config.dat` from the current folder: byte 0 = quality (`m`/`x`/`t`), byte 1 = `x` -> DirectDraw full
   screen, anything else -> GDI window; then one line with the data root (the installer writes the CD drive, e.g.
   `e:\`). `"."` only replaces the drive letter: the root must be an absolute path with a drive letter.
3. Root + `DATA\` is entered with `_chdrive` + `SetCurrentDirectoryA` (`FUN_00419810`, **100-byte buffer**: long
   paths overflow) and `startup.dan` is opened; if missing: "Inserire Robinson CD-ROM" (Riprova/Annulla loop).
   No other CD check, no `GetDriveType`.
4. `ngiTuneDirectDraw(4, hwnd)` in DirectDraw mode = `SetDisplayMode(640, 480, 16)` (flag 2 = 8-bit,
   0x1000 variants = 800x600). Turns the screen saver off (SPI 0x10/0x11).
5. Window: MFC frame `Robinson`, popup 645x485 at -3,-3 (covers 640x480 at the top-left of the desktop).
6. Movies: `.MV` through Ngi32; a script command can play an AVI through MCI `avivideo` (`FUN_0040ab90`,
   child window, Esc/space/click skips). Only AVI on the disc: `DataTes\SIGLA.AVi` (Indeo 3: no codec on
   Windows 11). Whether a script uses it is not verified yet (scripts are inside NL libraries).

## Test runs (2026-12-03, Windows 11, 3440x1440)

`python -I tools/write_config.py gdi|ddraw` writes `game\CONFIG.DAT` with the absolute game path;
`pwsh -File tools/run_test.ps1 -Seconds 30 -Shots "6 15 25" -Front` runs it (`-Front` gives it the foreground:
the game idles while inactive), saves `logs\shot_N.png`, lists the process windows (catches message boxes).

- Relative root in `config.dat` -> "Inserire Robinson CD-ROM".
- **GDI mode (`xg`)**: works with no install and no disc: "New Robinson" logo, then the Italian main menu
  (`logs` 2026-12-03). The window is a fixed 640x480 at the top-left corner of the desktop: tiny on a high-res
  screen, no scaling. `PrintWindow` captures only the grey background (the game draws outside WM_PAINT).
- **DirectDraw mode (`xx`)**: exits after 1.3 s with code 4, no window, no message. Most likely the system
  `SetDisplayMode(640,480,16)` refusal already seen in Small Soldiers; not investigated.

## Phase 1: our own ddraw.dll (wrapper/, 2026-12-03)

The logging ddraw.dll from A Bug's Life confirmed the failure: system `SetDisplayMode(640,480,16)` returns
E_NOTIMPL (Windows 11 lists only 32-bit modes). New 2D-only wrapper, written from the A Bug's Life one:

- `ddraw.c` IDirectDraw/2 (modes 640x480 and 800x600 at 8/16 bit, virtual), palettes, clippers. Ngi32 attaches a
  clipper to the primary and reads `GetClipList` (one rect = the virtual screen). It also asks for IDirect3D2 to
  list 3D drivers: E_NOINTERFACE is fine.
- `surface.c` surfaces in DIB sections; Ngi32 creates only a primary (no back buffer) and draws into it with
  Blt/Lock many times per frame (up to ~1000 updates/s in the intro).
- `present.c` borderless full screen or window (Alt+Enter), Direct3D 11 with a sharp-bilinear shader (GDI
  fallback), on **its own thread**: the game converts only the changed rect into a BGRA frame and returns; the
  thread shows the latest frame once per refresh. Presenting on the game thread waited for the vsync on every
  update (240 updates/s at 3.9 ms each on a 240 Hz screen): the game, its movies and their sound lagged.
  User32 hooks in Roby.exe, Ngi32, MiniGame, NAV32: the game window is the whole 640x480 screen (GetCursorPos,
  SetCursorPos, GetMessagePos, Screen/ClientToScreen, MapWindowPoints, Get(Client|Window)Rect, WindowFromPoint,
  GetSystemMetrics, ClipCursor, mouse messages in Peek/GetMessage). Roby.exe keeps calling
  `SetWindowPos(-3,-3,645,485)`: ignored.
- `launcher/launcher.c` -> `Robinson.exe`: writes `CONFIG.DAT` (`x` + `x` + game folder, short path when longer
  than 88 chars), sets `__COMPAT_LAYER=HighDpiAware`, starts Roby.exe.
- `robinson.ini` next to the game ([display] mode/filter/integer_scale/renderer, [mouse] capture, [debug] log).
- Build: `build.bat` (VS 2022 CMake, Win32), copies ddraw.dll, Robinson.exe, robinson.ini into `game\`.
- Tests: `pwsh -File tools/run_test.ps1 -Seconds 40 -Clicks "6:330,77" -FrameShots 3 -Front` (clicks in
  640x480 coordinates, frame dumps in `game\shots`, `RBW_LOG_LEVEL=2` log with present statistics).
  (6:330,77 = "Inizia un nuovo gioco" in the main menu.)

Verified: menu, new game, intro movie, gameplay (user played it, mouse OK).
Ngi32 updates with `Lock` of the whole primary (no rect), ~1200 times/s in the intro: the conversion to BGRA is
done on the present thread, once per refresh (on the game thread it took 20-60% of its time).
The intro close-up of Robinson on the ship shows only 5-6 different pictures/s (the storm 6-13) and lasts 6 s
whatever the game speed: it is the original animation (the user compared it with a video of the original).

## Checks (2026-12-03)

- **AVI**: the script command `ShowNav <name>` plays `<name>.avi` from `DATA\` through MCI (`FUN_0040ab90`).
  There is no AVI in `DATA\`; `DataTes\SIGLA.AVi` belongs to the autorun menu (`start.exe`, listed in
  `DataTes\Settings.txt`). Nothing to convert.
- **NAV32.DLL** (draws with DrawDib straight on the window DC) is only called from `FUN_0040b2f0`, which nothing
  calls: dead code.
- **Mini-games** (`MiniGame.dll`, script command `StartGame`): draw through Ngi32 (our DirectDraw), read the mouse
  with PeekMessageA/GetClientRect (hooked), run in the exe folder (`minigame.wdt/.sdt`, root `*.DAT/*.MV`).
  Not reached in a test yet.
- **Alt+Enter**: the game reads keys from its queue with PeekMessageA and never dispatches them, so the window
  procedure never sees it: handled in our PeekMessageA/GetMessageA hooks (the message becomes WM_NULL).
  Window mode (2x, centred) and back, Alt+Tab and back: verified with `run_test.ps1 -Keys`.
- **Saves**: `DATA\<slot>.sav` + `<slot>.ngb` (menu: floppy icon in the bar, 600,440). Saving verified in a
  test, saving and loading by the user.

## Build from the disc

`python tools/build.py [--bin Robinson.bin] [--out game]` reads the image itself (MODE2/2352 Form 1 sectors,
ISO 9660 with Joliet names), writes the game files (no installer, DirectX, autorun menu, demo.exe), copies
ddraw.dll / Robinson.exe from `build.bat` and robinson.ini. Existing files not on the disc (saves, ini, log) are
kept. Output compared byte by byte with the 7-Zip extraction: identical.
