/* Robinson.exe: starts the game from its folder, no installation and no CD.
   Roby.exe reads config.dat from its folder: byte 0 = install type, byte 1 = 'x' for DirectDraw full screen (our
   ddraw.dll), then the data root, which it enters with _chdrive + SetCurrentDirectory (an absolute path with a
   drive letter, in a 100-byte buffer together with "DATA\"). The installer wrote the CD drive there; we write
   the game folder, in its short form when it is too long. */
#include <windows.h>
#include <stdio.h>

#define MAX_ROOT 88 /* 100-byte buffer: root + "\DATA\" + terminator, with a margin */

static void fail(const char *msg)
{
    MessageBoxA(NULL, msg, "L'isola di Robinson", MB_ICONERROR);
    ExitProcess(1);
}

int WINAPI WinMain(HINSTANCE inst, HINSTANCE prev, LPSTR cmdline, int show)
{
    char dir[MAX_PATH], root[MAX_PATH], path[MAX_PATH + 32], msg[MAX_PATH + 256];
    GetModuleFileNameA(NULL, dir, MAX_PATH);
    *strrchr(dir, '\\') = 0;

    lstrcpyA(root, dir);
    if (lstrlenA(root) > MAX_ROOT) {
        DWORD n = GetShortPathNameA(dir, root, sizeof root);
        if (!n || n >= sizeof root || n > MAX_ROOT) {
            wsprintfA(msg, "The game folder path is too long for the game (at most %d characters):\n\n%s\n\n"
                           "Move the folder closer to the root of the drive.", MAX_ROOT, dir);
            fail(msg);
        }
    }
    if (root[1] != ':') {
        wsprintfA(msg, "The game must be on a drive with a letter (not a network path):\n\n%s", dir);
        fail(msg);
    }

    wsprintfA(path, "%s\\CONFIG.DAT", dir);
    char type = 'x';
    FILE *f = fopen(path, "rb");
    if (f) {
        int c = fgetc(f);
        if (c == 'm' || c == 'x' || c == 't') type = (char)c;
        fclose(f);
    }
    f = fopen(path, "wb");
    if (!f) {
        wsprintfA(msg, "Cannot write %s.\n\nThe game folder must be writable (saves go there too).", path);
        fail(msg);
    }
    fprintf(f, "%cx%s\\\r\n\x1a", type, root);
    fclose(f);

    /* The game window predates our ddraw.dll: only a compatibility layer can make the process DPI-aware, so that
       Windows does not stretch the picture a second time on screens with scaling above 100%. */
    char layer[512] = "";
    GetEnvironmentVariableA("__COMPAT_LAYER", layer, sizeof layer - 16);
    if (!strstr(layer, "HighDpiAware")) {
        if (*layer) lstrcatA(layer, " ");
        lstrcatA(layer, "HighDpiAware");
        SetEnvironmentVariableA("__COMPAT_LAYER", layer);
    }

    char exe[MAX_PATH + 16], line[MAX_PATH + 1024];
    wsprintfA(exe, "%s\\Roby.exe", dir);
    _snprintf(line, sizeof line, "\"%s\" %s", exe, cmdline);
    line[sizeof line - 1] = 0;
    STARTUPINFOA si = { sizeof si };
    PROCESS_INFORMATION pi;
    if (!CreateProcessA(exe, line, NULL, NULL, FALSE, 0, NULL, dir, &si, &pi)) {
        wsprintfA(msg, "Cannot start %s (error %lu).", exe, GetLastError());
        fail(msg);
    }
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}
