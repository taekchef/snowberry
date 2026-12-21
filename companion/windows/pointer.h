/* Temporary, session-only system cursors. The pointer remains a real OS
 * cursor, even while the click-through sprite catches up. No registry writes.
 * SetSystemCursor consumes a private HCURSOR, never a shared stock handle. */
#pragma once
#include <windows.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "catalog.h"

typedef struct { LPCWSTR resource; Clip id; } CursorType;
static const CursorType types[] = {
    {IDC_ARROW, SNOW_ARROW}, {IDC_HAND, SNOW_LINK}, {IDC_IBEAM, SNOW_TEXT},
    {IDC_CROSS, SNOW_PRECISION}, {IDC_SIZEALL, SNOW_MOVE}, {IDC_WAIT, SNOW_WAIT},
    {IDC_NO, SNOW_UNAVAILABLE}, {IDC_HELP, SNOW_HELP}, {IDC_SIZEWE, SNOW_EW},
    {IDC_SIZENS, SNOW_NS}, {IDC_SIZENWSE, SNOW_NWSE}, {IDC_SIZENESW, SNOW_NESW},
    {IDC_APPSTARTING, SNOW_PROGRESS}, {MAKEINTRESOURCEW(32631), SNOW_PEN},
    {IDC_UPARROW, SNOW_ALTERNATE}, {IDC_PIN, SNOW_LOCATION}, {IDC_PERSON, SNOW_PERSON}
};

typedef struct {
    HCURSOR (*get)(LPCWSTR role);
    bool (*replace)(LPCWSTR role, HCURSOR cursor);
    bool (*reload)(void);
} CursorOps;

static HCURSOR stock(LPCWSTR role) {
    return LoadCursorW(NULL, role);
}

static bool replace_stock(LPCWSTR role, HCURSOR cursor) {
    return SetSystemCursor(cursor, (DWORD)(UINT_PTR)role) != FALSE;
}

static bool reload_scheme(void) {
    return SystemParametersInfoW(SPI_SETCURSORS, 0, NULL, 0) != FALSE;
}

static const CursorOps native_cursors = {stock, replace_stock, reload_scheme};

typedef struct {
    HCURSOR backup;
    uint64_t stamp;
    bool owned;
} CursorBackup;

typedef struct {
    CursorBackup item[LENGTH(types)];
    bool active, copy_only;
} CursorSession;

static bool pointers_embedded(HINSTANCE instance) {
    return FindResourceW(instance, MAKEINTRESOURCEW(STATIC_ID(SNOW_ARROW)),
                         RT_GROUP_CURSOR) != NULL;
}

static HCURSOR strawberry(HINSTANCE instance, Clip id, int width) {
    HCURSOR cursor = NULL;
    if (id == SNOW_WAIT || id == SNOW_PROGRESS) {
        cursor = LoadImageW(instance, MAKEINTRESOURCEW(ANIMATED_ID(id)),
                            IMAGE_CURSOR, width, width, 0);
    }
    if (!cursor)
        cursor = LoadImageW(instance, MAKEINTRESOURCEW(STATIC_ID(id)),
                            IMAGE_CURSOR, width, width, 0);
    return cursor;
}

/* A stock handle can stay the same while its contents change. Compare frame
 * zero and the hotspot, so a later change by the user doesn't get undone.
 * All drawing is into a private DIB, never a capture of the desktop. */
static uint64_t cursor_stamp(HCURSOR cursor, int *width) {
    ICONINFO ii;
    if (!cursor || !GetIconInfo(cursor, &ii)) return 0;
    BITMAP image;
    if (width && GetObjectW(ii.hbmColor ? ii.hbmColor : ii.hbmMask, sizeof(image), &image)
            && image.bmWidth > *width && image.bmWidth <= 256)
        *width = image.bmWidth;
    if (ii.hbmColor) DeleteObject(ii.hbmColor);
    if (ii.hbmMask) DeleteObject(ii.hbmMask);

    enum { SIDE = 32 };
    HDC dc = CreateCompatibleDC(NULL);
    if (!dc) return 0;
    BITMAPINFO bi = {0};
    bi.bmiHeader = (BITMAPINFOHEADER){
        .biSize=sizeof(BITMAPINFOHEADER), .biWidth=SIDE, .biHeight=-SIDE,
        .biPlanes=1, .biBitCount=32, .biCompression=BI_RGB
    };
    DWORD *pixels = NULL;
    HBITMAP dib = CreateDIBSection(dc, &bi, DIB_RGB_COLORS, (void **)&pixels, NULL, 0);
    HGDIOBJ old = dib ? SelectObject(dc, dib) : NULL;
    uint64_t stamp = 0;
    if (old && pixels) {
        memset(pixels, 0, SIDE * SIDE * sizeof(*pixels));
        if (DrawIconEx(dc, 0, 0, cursor, SIDE, SIDE, 0, NULL, DI_NORMAL)) {
            GdiFlush();
            stamp = ((uint64_t)ii.xHotspot << 32) | ii.yHotspot;
            for (unsigned k = 0; k < SIDE * SIDE; ++k)
                stamp = (stamp ^ pixels[k]) * UINT64_C(1099511628211);
        }
    }
    if (old) SelectObject(dc, old);
    if (dib) DeleteObject(dib);
    DeleteDC(dc);
    return stamp;
}

static void forget_cursor(CursorBackup *item) {
    if (item->backup) DestroyCursor(item->backup);
    *item = (CursorBackup){0};
}

static bool pointer_changed(const CursorBackup *item, const CursorOps *ops, LPCWSTR role) {
    if (!item->owned || !item->stamp) return false;
    uint64_t now = cursor_stamp(ops->get(role), NULL);
    return now && now != item->stamp;
}

static bool scheme_changed(const CursorSession *session, const CursorOps *ops) {
    for (unsigned i = 0; i < LENGTH(types); ++i)
        if (pointer_changed(&session->item[i], ops, types[i].resource)) return true;
    return false;
}

/* Restore the user's saved scheme, including any animated cursors. Fall
 * back to per-role snapshots if another app has taken over or if the shell
 * doesn't support SPI_SETCURSORS. Retain failed restores for another try. */
static bool restore_pointers(CursorSession *session, const CursorOps *ops) {
    if (!session->active) return true;
    bool any = false;
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        CursorBackup *item = &session->item[i];
        if (!item->owned) continue;
        if (pointer_changed(item, ops, types[i].resource)) {
            session->copy_only = true;
            forget_cursor(item);
        } else any = true;
    }

    bool reloaded = any && !session->copy_only && ops->reload();
    bool ok = true;
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        CursorBackup *item = &session->item[i];
        if (!item->owned) continue;
        if (!reloaded) {
            HCURSOR copy = item->backup ? CopyCursor(item->backup) : NULL;
            if (!copy || !ops->replace(types[i].resource, copy)) {
                ok = false;
                continue;
            }
        }
        forget_cursor(item);
    }
    session->active = !ok;
    if (ok) session->copy_only = false;
    return ok;
}

/* Extended roles are available on only some Windows versions. The main
 * arrow and all standard mouse tools must work together, or roll back. */
static bool optional_role(Clip id) {
    return id == SNOW_PEN || id == SNOW_LOCATION || id == SNOW_PERSON || id == SNOW_HELP;
}

static bool pair_pointers(CursorSession *session, const CursorOps *ops, HINSTANCE instance) {
    if (session->active || !pointers_embedded(instance)) return false;
    int width = GetSystemMetrics(SM_CXCURSOR);
    if (width < 1 || width > 256) width = 32;
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        CursorType type = types[i];
        HCURSOR shared = ops->get(type.resource);
        if (!shared && optional_role(type.id)) continue;
        if (!shared) goto failed;
        uint64_t before = cursor_stamp(shared, i == 0 ? &width : NULL);
        HCURSOR next = strawberry(instance, type.id, width);
        if (!next) goto failed;
        uint64_t expected = cursor_stamp(next, NULL);
        CursorBackup *item = &session->item[i];
        item->backup = CopyCursor(shared);
        if (!ops->replace(type.resource, next)) {
            forget_cursor(item);
            if (optional_role(type.id)) continue;
            goto failed;
        }
        item->stamp = cursor_stamp(ops->get(type.resource), NULL);
        item->owned = true;
        session->active = true;
        if (before && expected && before != expected && item->stamp == before) {
            /* Some compatibility layers report success without doing anything.
             * Keep the snapshot in the rollback set even with a stale handle. */
            if (!optional_role(type.id)) goto failed;
        }
    }
    return true;
failed:
    restore_pointers(session, ops);
    return false;
}
