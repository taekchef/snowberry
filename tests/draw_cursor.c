/* Read-only Win32 cursor probe. Feed the manifest produced by check_windows.py.
 * Paint each subframe to a private DIB. Does not change settings or the desktop. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static int probe(const char *name, int steps, int requested) {
    WCHAR filename[MAX_PATH];
    ICONINFO ii = {0};
    BITMAP bm = {0};
    BITMAPINFO info = {0};
    HCURSOR cur = NULL;
    HDC ctx = NULL;
    HBITMAP target = NULL;
    HGDIOBJ old = NULL;
    uint32_t *pixels = NULL, *prior = NULL;
    int rc = 1, changes = 0, w, h;
    size_t n;
    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, name, -1, filename, MAX_PATH)) goto cleanup;
    cur = requested ? (HCURSOR) LoadImageW(NULL, filename, IMAGE_CURSOR,
                                            requested, requested, LR_LOADFROMFILE)
                    : LoadCursorFromFileW(filename);
    if (!cur || !GetIconInfo(cur, &ii) || ii.fIcon || !ii.hbmColor) goto cleanup;
    if (!GetObjectW(ii.hbmColor, sizeof bm, &bm)) goto cleanup;
    w = bm.bmWidth;
    h = bm.bmHeight;
    if (w != h || w < 1 || w > 512 || ii.xHotspot >= (DWORD)w || ii.yHotspot >= (DWORD)h) goto cleanup;
    n = (size_t)w * h;
    info.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    info.bmiHeader.biWidth = w;
    info.bmiHeader.biHeight = -h;
    info.bmiHeader.biPlanes = 1;
    info.bmiHeader.biBitCount = 32;
    info.bmiHeader.biCompression = BI_RGB;
    ctx = CreateCompatibleDC(NULL);
    if (!ctx) goto cleanup;
    target = CreateDIBSection(ctx, &info, DIB_RGB_COLORS, (void **)&pixels, NULL, 0);
    if (!target || !pixels || !(old = SelectObject(ctx, target))) goto cleanup;
    prior = (uint32_t *)calloc(n, sizeof(*prior));
    if (!prior) goto cleanup;
    for (int i = 0; i < steps; ++i) {
        memset(pixels, 0, n * sizeof(*pixels));
        if (!DrawIconEx(ctx, 0, 0, cur, w, h, i, NULL, DI_NORMAL)) {
            fprintf(stderr, "DrawIconEx failed at frame %d\n", i);
            goto cleanup;
        }
        GdiFlush();
        size_t lit = 0;
        for (size_t j = 0; j < n; ++j) lit += !!(pixels[j] & 0xffffffu);
        if (lit < n/12 || lit > n*4/5) {
            fprintf(stderr, "Unexpected visible area %zu of %zu\n", lit, n);
            goto cleanup;
        }
        if (i && memcmp(prior, pixels, n * sizeof(*pixels))) ++changes;
        memcpy(prior, pixels, n * sizeof(*pixels));
    }
    printf("%s %d %d %d %lu %lu %d\n", name, steps, requested, w, ii.xHotspot, ii.yHotspot, changes);
    rc = 0;
cleanup:
    if (rc) fprintf(stderr, "Cannot load or draw %s at %d pixels (error %lu)\n", name, requested, GetLastError());
    free(prior);
    if (old) SelectObject(ctx, old);
    if (target) DeleteObject(target);
    if (ctx) DeleteDC(ctx);
    if (ii.hbmColor) DeleteObject(ii.hbmColor);
    if (ii.hbmMask) DeleteObject(ii.hbmMask);
    if (cur) DestroyCursor(cur);
    return rc;
}

int main(void) {
    char file[192];
    int frames, edge, count = 0, failures = 0;
    while (scanf("%191s %d %d", file, &frames, &edge) == 3) {
        if (frames < 1 || frames > 360 || edge < 0 || edge > 256) return 2;
        ++count;
        failures += probe(file, frames, edge);
    }
    return !count || failures;
}
