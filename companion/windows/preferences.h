/* Portable, opt-in settings. Store only seven bounded menu choices.
 * Never interpret a path, command, or free-form string from a preferences file. */
#pragma once
#include <windows.h>
#include <stdbool.h>
#include <string.h>
#include <wchar.h>
#include "catalog.h"

typedef struct {
    BYTE outfit, size, gap, speed, idle, fullscreen, strawberry;
} Preferences;

typedef enum { PREF_LOAD, PREF_CREATE, PREF_UPDATE, PREF_FORGET } PreferenceAction;

static bool valid_preferences(Preferences p) {
    return p.outfit < OUTFIT_COUNT && p.size < 5 && p.gap < 3 && p.speed < 3 &&
           p.idle < 3 && p.fullscreen <= 1 && p.strawberry <= 1;
}

static bool preferences_file(const wchar_t *path, PreferenceAction action, Preferences *prefs) {
    if (!path || !*path) return false;
    static const BYTE signature[] = "Snowberry\1";
    struct {
        BYTE header[sizeof(signature)];
        Preferences values;
    } file = {0};
    bool create = action == PREF_CREATE, forget = action == PREF_FORGET;
    bool write = create || action == PREF_UPDATE;
    if (write && !valid_preferences(*prefs)) return false;
    DWORD access = GENERIC_READ | (write ? GENERIC_WRITE : 0) | (create || forget ? DELETE : 0);
    HANDLE h = CreateFileW(path, access, FILE_SHARE_READ, NULL, create ? CREATE_NEW : OPEN_EXISTING,
                           FILE_ATTRIBUTE_NORMAL | FILE_FLAG_OPEN_REPARSE_POINT, NULL);
    if (h == INVALID_HANDLE_VALUE) return forget && GetLastError() == ERROR_FILE_NOT_FOUND;

    BY_HANDLE_FILE_INFORMATION info;
    FILE_DISPOSITION_INFO remove = {.DeleteFile = TRUE};
    DWORD bytes = 0;
    bool ok = false;
    if (GetFileType(h) != FILE_TYPE_DISK || !GetFileInformationByHandle(h, &info) ||
        (info.dwFileAttributes & (FILE_ATTRIBUTE_DIRECTORY | FILE_ATTRIBUTE_REPARSE_POINT)) ||
        info.nNumberOfLinks != 1) goto done;
    /* Read and validate through the same open handle used to update or
     * forget. Ignore unrelated files instead of replacing them. */
    if (!create && (info.nFileSizeHigh || info.nFileSizeLow != sizeof(file) ||
                    !ReadFile(h, &file, sizeof(file), &bytes, NULL) || bytes != sizeof(file) ||
                    memcmp(file.header, signature, sizeof(signature)) ||
                    !valid_preferences(file.values))) goto done;
    if (action == PREF_LOAD) {
        *prefs = file.values;
        ok = true;
    } else if (forget) {
        ok = SetFileInformationByHandle(h, FileDispositionInfo, &remove, sizeof(remove)) != FALSE;
    } else if (write) {
        memcpy(file.header, signature, sizeof(signature));
        file.values = *prefs;
        LARGE_INTEGER start = {0};
        ok = SetFilePointerEx(h, start, NULL, FILE_BEGIN) &&
             WriteFile(h, &file, sizeof(file), &bytes, NULL) && bytes == sizeof(file);
    }
done:
    if (!ok && create) SetFileInformationByHandle(h, FileDispositionInfo, &remove, sizeof(remove));
    CloseHandle(h);
    return ok;
}

static bool preferences(PreferenceAction action, Preferences *prefs) {
    wchar_t path[MAX_PATH];
    DWORD n = GetModuleFileNameW(NULL, path, MAX_PATH);
    if (n < 4 || n >= MAX_PATH || path[1] != L':' || path[2] != L'\\') return false;
    wchar_t drive[] = {path[0], L':', L'\\', 0};
    UINT type = GetDriveTypeW(drive);
    if (type != DRIVE_FIXED && type != DRIVE_REMOVABLE && type != DRIVE_RAMDISK) return false;
    wchar_t *name = wcsrchr(path, L'\\') + 1;
    static const wchar_t file[] = L"Snowberry.prefs";
    if ((size_t)(name-path) + sizeof(file)/sizeof(*file) > MAX_PATH) return false;
    memcpy(name, file, sizeof(file));
    return preferences_file(path, action, prefs);
}
