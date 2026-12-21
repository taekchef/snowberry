/* Embedded PNG strips are decoded using the Windows Imaging Component.
 * Keep a bounded working set of recent clips and resize in premultiplied
 * alpha so the thin cream edge remains clean at fractional desktop scales. */
#pragma once
#include <wincodec.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include "catalog.h"

/* Short movement clips should survive repeated turns. Budget by the number
 * of decoded frames as well as clips to cap pixel storage at 22.8 MiB. */
enum { CACHE_SLOTS = 12, CACHE_FRAMES = 288, MIN_EDGE = 36, MAX_EDGE = 384 };

typedef struct {
    unsigned id, frames;
    BYTE *pixels;
} Strip;

typedef struct {
    IWICImagingFactory *wic;
    Strip strips[CACHE_SLOTS];
    unsigned loaded, frames;
    uint64_t accesses;
    HDC dc;
    HBITMAP bitmap;
    HGDIOBJ previous;
    BYTE *pixels;
    unsigned edge;
} Painter;

static bool painter_init(Painter *p) {
    return SUCCEEDED(CoCreateInstance(&CLSID_WICImagingFactory, NULL, CLSCTX_INPROC_SERVER,
                                      &IID_IWICImagingFactory, (void **)&p->wic));
}

static void painter_clear(Painter *p) {
    if (p->dc) {
        SelectObject(p->dc, p->previous);
        DeleteObject(p->bitmap);
        DeleteDC(p->dc);
    }
    if (p->wic) IWICImagingFactory_Release(p->wic);
    for (int i = 0; i < CACHE_SLOTS; ++i) free(p->strips[i].pixels);
    *p = (Painter){0};
}

static BYTE *decode(IWICImagingFactory *wic, unsigned id, unsigned count) {
    HRSRC resource = FindResourceW(NULL, MAKEINTRESOURCEW(id), RT_RCDATA);
    if (!resource) return NULL;
    DWORD size = SizeofResource(NULL, resource);
    BYTE *raw = LockResource(LoadResource(NULL, resource));
    if (!size || !raw) return NULL;

    IWICStream *stream = NULL;
    IWICBitmapDecoder *decoder = NULL;
    IWICBitmapFrameDecode *frame = NULL;
    IWICFormatConverter *converter = NULL;
    UINT width = 0, height = 0;
    BYTE *pixels = NULL;

    if (FAILED(IWICImagingFactory_CreateStream(wic, &stream)) ||
        FAILED(IWICStream_InitializeFromMemory(stream, raw, size)) ||
        FAILED(IWICImagingFactory_CreateDecoderFromStream(wic, (IStream *)stream, NULL,
                                        WICDecodeMetadataCacheOnLoad, &decoder)) ||
        FAILED(IWICBitmapDecoder_GetFrame(decoder, 0, &frame)) ||
        FAILED(IWICBitmapFrameDecode_GetSize(frame, &width, &height)) ||
        width != ATLAS_EDGE || height != ATLAS_EDGE * count ||
        FAILED(IWICImagingFactory_CreateFormatConverter(wic, &converter)) ||
        FAILED(IWICFormatConverter_Initialize(converter, (IWICBitmapSource *)frame,
                    &GUID_WICPixelFormat32bppPBGRA, WICBitmapDitherTypeNone,
                    NULL, 0, WICBitmapPaletteTypeCustom))) goto done;
    UINT bytes = width * height * 4;
    pixels = malloc(bytes);
    if (pixels && FAILED(IWICFormatConverter_CopyPixels(converter, NULL, width * 4,
                                                        bytes, pixels))) {
        free(pixels);
        pixels = NULL;
    }
done:
    if (converter) IWICFormatConverter_Release(converter);
    if (frame) IWICBitmapFrameDecode_Release(frame);
    if (decoder) IWICBitmapDecoder_Release(decoder);
    if (stream) IWICStream_Release(stream);
    return pixels;
}

static const BYTE *strip_pixels(Painter *p, unsigned outfit, Clip clip) {
    unsigned rid = RESOURCE_ID(outfit, clip);
    unsigned index = 0;
    while (index < p->loaded && p->strips[index].id != rid) ++index;
    Strip recent;
    if (index == p->loaded) {
        unsigned count = clips[clip].frames;
        if (count > CACHE_FRAMES) return NULL;
        while (p->loaded == CACHE_SLOTS || p->frames + count > CACHE_FRAMES) {
            Strip *oldest = &p->strips[--p->loaded];
            p->frames -= oldest->frames;
            free(oldest->pixels);
            *oldest = (Strip){0};
        }
        BYTE *pixels = decode(p->wic, rid, count);
        if (!pixels) return NULL;
        recent = (Strip){rid, count, pixels};
        p->frames += count;
        index = p->loaded++;
    } else {
        recent = p->strips[index];
    }
    /* Move the descriptor only. The decoded image never gets copied. */
    if (index) memmove(p->strips+1, p->strips, index*sizeof(Strip));
    p->strips[0] = recent;
    ++p->accesses;
    return recent.pixels;
}

static bool surface(Painter *p, unsigned edge) {
    if (edge < MIN_EDGE || edge > MAX_EDGE) return false;
    if (edge == p->edge) return true;
    if (!p->dc) p->dc = CreateCompatibleDC(NULL);
    if (!p->dc) return false;
    BITMAPINFO info = {0};
    info.bmiHeader = (BITMAPINFOHEADER){
        .biSize = sizeof(BITMAPINFOHEADER), .biWidth = (LONG)edge, .biHeight = -(LONG)edge,
        .biPlanes = 1, .biBitCount = 32, .biCompression = BI_RGB
    };
    BYTE *pixels = NULL;
    HBITMAP bitmap = CreateDIBSection(p->dc, &info, DIB_RGB_COLORS, (void **)&pixels, NULL, 0);
    if (!bitmap) return false;
    HGDIOBJ old = SelectObject(p->dc, bitmap);
    if (!old) {
        DeleteObject(bitmap);
        return false;
    }
    if (p->bitmap) DeleteObject(p->bitmap);
    else p->previous = old;
    p->bitmap = bitmap;
    p->pixels = pixels;
    p->edge = edge;
    return true;
}

/* Each output sample covers an exact interval of the source image. Above
 * native size, use a one-pixel interval centred on the same coordinate
 * (bilinear filtering). The same weights apply on the two square axes. */
enum { TAPS = ATLAS_EDGE / MIN_EDGE + 2 };
typedef struct {
    int n, index[TAPS], weight[TAPS];
} Kernel;

static int kernels(Kernel *k, int edge) {
    int radius = edge > ATLAS_EDGE ? edge : ATLAS_EDGE;
    int den = edge * 2;
    for (int i = 0; i < edge; ++i) {
        int center = (2 * i + 1) * ATLAS_EDGE;
        int stop = center + radius;
        int a = center - radius;
        k[i].n = 0;
        while (a < stop) {
            int pixel = a < 0 ? -1 : a / den;
            int b = (pixel + 1) * den;
            if (b > stop) b = stop;
            int t = k[i].n++;
            k[i].index[t] = pixel < 0 ? 0 : pixel >= ATLAS_EDGE ? ATLAS_EDGE - 1 : pixel;
            k[i].weight[t] = b - a;
            a = b;
        }
    }
    return 4 * radius * radius;
}

static void scale_frame(BYTE *out, const BYTE *in, int edge, bool flip) {
    Kernel k[MAX_EDGE];
    int total = kernels(k, edge);
    for (int y = 0; y < edge; ++y) {
        for (int x = 0; x < edge; ++x) {
            int sums[4] = {0};
            for (int v = 0; v < k[y].n; ++v) {
                const BYTE *row = in + 4 * ATLAS_EDGE * k[y].index[v];
                for (int u = 0; u < k[x].n; ++u) {
                    int w = k[y].weight[v] * k[x].weight[u];
                    const BYTE *pixel = row + 4 * k[x].index[u];
                    for (int c = 0; c < 4; ++c) sums[c] += w * pixel[c];
                }
            }
            BYTE *to = out + ((y * edge) + (flip ? edge-1-x : x)) * 4;
            for (int c = 0; c < 4; ++c)
                to[c] = (BYTE)((sums[c]+total/2) / total);
        }
    }
}

static bool draw_frame(Painter *p, unsigned outfit, Clip clip, unsigned frame,
                       unsigned edge, bool flip) {
    if (outfit >= OUTFIT_COUNT || (unsigned)clip >= SNOW_COUNT ||
        frame >= clips[clip].frames) return false;
    const BYTE *strip = strip_pixels(p, outfit, clip);
    if (!strip || !surface(p, edge)) return false;
    const BYTE *src = strip + frame * ATLAS_EDGE * ATLAS_EDGE * 4;
    scale_frame(p->pixels, src, (int)edge, flip);
    return true;
}
