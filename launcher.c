#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <wchar.h>

int WINAPI wWinMain(HINSTANCE app, HINSTANCE previous, PWSTR flags, int show) {
    wchar_t path[32768], exe[32768], cmd[128];
    DWORD size = GetModuleFileNameW(NULL, path, 32768);
    if (!size || size > 32700 || !wcsrchr(path, L'\\')) return 1;
    *wcsrchr(path, L'\\') = 0;
    swprintf(exe, 32768, L"%ls\\runtime\\pythonw.exe", path);
    int check = wcscmp(flags, L"--check") == 0;
    HANDLE mutex = NULL;
    if (!check) {
        mutex = CreateMutexW(NULL, FALSE, L"Local\\MazePilot-Controller");
        if (!mutex || GetLastError() == ERROR_ALREADY_EXISTS) {
            MessageBoxW(NULL, L"MazePilot is already running. Check the taskbar or system tray.", L"MazePilot", MB_ICONINFORMATION);
            return 1;
        }
    }
    wcscpy(cmd, check ? L"pythonw.exe -B boot.py --check" : L"pythonw.exe -B boot.py");
    STARTUPINFOW si = { .cb = sizeof(si) };
    PROCESS_INFORMATION pi = {0};
    if (!CreateProcessW(exe, cmd, NULL, NULL, FALSE, 0, NULL, path, &si, &pi)) {
        MessageBoxW(NULL, L"Extract the entire ZIP before starting MazePilot.", L"MazePilot", MB_ICONERROR);
        return 1;
    }
    CloseHandle(pi.hThread);
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hProcess);
    if (mutex) CloseHandle(mutex);
    return (int)code;
}
