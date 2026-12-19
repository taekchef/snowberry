/*
 * Render each requested cursor to two small opaque DIBs. No display surface,
 * registry changes, hooks or files written. Output goes to the parent process.
 * Input lines: relative file, number of frames, width, light RGB, dark RGB.
 * Output: five little-endian integers, then a pair of top-down BGRX bitmaps
 * per frame. The paired Python test owns the complete file list.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <io.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>

static int pair(const char *name, int count, int requested, const unsigned int *rgb) {
    WCHAR path[MAX_PATH];
    ICONINFO info = {0};
    BITMAP image = {0};
    BITMAPINFO spec = {0};
    HDC dc = NULL;
    HBITMAP target = NULL;
    HGDIOBJ prior = NULL;
    HCURSOR cursor = NULL;
    uint32_t *buf = NULL;
    int result = 1;

    if (!MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, name, -1, path, MAX_PATH)) goto done;
    cursor = (HCURSOR) LoadImageW(NULL, path, IMAGE_CURSOR, requested, requested, LR_LOADFROMFILE);
    if (!cursor || !GetIconInfo(cursor, &info) || info.fIcon || !info.hbmColor) goto done;
    if (!GetObjectW(info.hbmColor, sizeof(image), &image)) goto done;
    if (image.bmWidth != requested || image.bmHeight != requested) goto done;
    spec.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    spec.bmiHeader.biWidth = requested;
    spec.bmiHeader.biHeight = -requested;
    spec.bmiHeader.biPlanes = 1;
    spec.bmiHeader.biBitCount = 32;
    spec.bmiHeader.biCompression = BI_RGB;
    dc = CreateCompatibleDC(NULL);
    if (!dc) goto done;
    target = CreateDIBSection(dc, &spec, DIB_RGB_COLORS, (void **)&buf, NULL, 0);
    if (!target || !buf || !(prior = SelectObject(dc, target))) goto done;
    uint32_t header[] = {0x31494447, (uint32_t)count, (uint32_t)requested, info.xHotspot, info.yHotspot};
    if (fwrite(header, 4, 5, stdout) != 5) goto done;
    size_t pixels = requested * requested;
    for (int k = 0; k < count; ++k) {
        for (int variant = 0; variant < 2; ++variant) {
            uint32_t paper = 0xff000000u | rgb[variant];
            for (size_t j = 0; j < pixels; ++j) buf[j] = paper;
            if (!DrawIconEx(dc, 0, 0, cursor, requested, requested, k, NULL, DI_NORMAL)) goto done;
            GdiFlush();
            if (fwrite(buf, 4, pixels, stdout) != pixels) goto done;
        }
    }
    result = 0;
done:
    if (result) fprintf(stderr, "%s: cannot draw at %d px, code %lu\n", name, requested, GetLastError());
    if (prior) SelectObject(dc, prior);
    if (target) DeleteObject(target);
    if (dc) DeleteDC(dc);
    if (info.hbmColor) DeleteObject(info.hbmColor);
    if (info.hbmMask) DeleteObject(info.hbmMask);
    if (cursor) DestroyCursor(cursor);
    return result;
}

int main(void) {
    char name[180];
    unsigned int rgb[2];
    int count, requested, records = 0;
    if (_setmode(_fileno(stdout), _O_BINARY) < 0) return 2;
    while (scanf("%179s %d %d %x %x", name, &count, &requested, &rgb[0], &rgb[1]) == 5) {
        if (count < 1 || count > 360 || requested < 1 || requested > 256) return 2;
        if (pair(name, count, requested, rgb)) return 1;
        ++records;
    }
    return !records || fflush(stdout);
}
