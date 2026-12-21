/* A single unfinished freehand gesture in relative, 96-DPI displacements.
 * The shape classifier needs neither screen coordinates nor a window handle. */
#pragma once
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "catalog.h"

enum { TRACE_CAPACITY = 256, TRACE_PAUSE = 130 };
typedef struct { double x, y; } Offset;
typedef struct {
    Offset points[TRACE_CAPACITY], current;
    uint64_t started, last, moved;
    unsigned count;
    bool pending, discarded;
} Trace;

static void clear_trace(Trace *t) {
    if (t->count || t->discarded) memset(t, 0, sizeof(*t));
}

static void discard_trace(Trace *t, uint64_t now) {
    clear_trace(t);
    t->discarded = true;
    t->last = now;
}

static Clip classify(const Trace *t) {
    if (t->count < 10 || t->last - t->started < 180 || t->last - t->started > 2500)
        return SNOW_COUNT;
    double left = 0, top = 0, right = 0, bottom = 0;
    for (unsigned j = 1; j < t->count; ++j) {
        Offset p = t->points[j];
        left = fmin(left, p.x);
        top = fmin(top, p.y);
        right = fmax(right, p.x);
        bottom = fmax(bottom, p.y);
    }
    double w = right-left, h = bottom-top;
    if (w < 52 || h < 52 || w > 620 || h > 620 || w/h < .56 || w/h > 1.8)
        return SNOW_COUNT;

    /* Normalize each axis independently to accept tall and wide drawings.
     * Compute area, length and shape landmarks in one pass, without another
     * copy of the stroke. Positive y points down on the Windows desktop. */
    Offset start = {-left/w, -top/h}, last = start;
    double length = 0, area = 0, z_error = 0, radial_error = 0, nearest = 1;
    unsigned corner = 0;
    bool dip = false, lobe_l = false, lobe_r = false, tip = false;
    for (unsigned j = 0; j < t->count; ++j) {
        double x = (t->points[j].x-left)/w, y = (t->points[j].y-top)/h;
        length += hypot(last.x-x, last.y-y);
        area += last.x*y - last.y*x;
        last = (Offset){x, y};
        if (!corner && x > .80 && y < .195) corner = 1;
        else if (corner == 1 && x < .20 && y > .805) corner = 2;
        z_error += fmin(fmin(y, 1-y), fabs(x+y-1)*.7071);
        if (x > .392 && x < .608 && y > .147 && y < .451) dip = true;
        if (x >= .08 && x <= .375 && y < .11) lobe_l = true;
        if (x >= .625 && x <= .92 && y < .11) lobe_r = true;
        if (x > .32 && x < .68 && y > .922) tip = true;
        double radius = hypot(x-.5, y-.5);
        nearest = fmin(nearest, radius);
        radial_error += fabs(radius-.5);
    }
    if (start.x < .18 && start.y < .18 && last.x > .82 && last.y > .82 &&
        corner == 2 && length >= 2.85 && length <= 4.12 && z_error/t->count < .093)
        return SNOW_YAWN;
    double gap = hypot(start.x-last.x, start.y-last.y);
    if (gap > .23 || length+gap < 2.65 || length+gap > 4.22) return SNOW_COUNT;
    area = .5*fabs(area + last.x*start.y - last.y*start.x);
    if (area > .40 && area < .78 && dip && lobe_l && lobe_r && tip) return SNOW_LOVE;
    if (area > .618 && area < .887 && nearest > .295 && !dip && radial_error/t->count < .086)
        return SNOW_SPARKLE;
    return SNOW_COUNT;
}

static Clip trace_step(Trace *t, double dx, double dy, uint64_t now) {
    if (t->discarded) {
        if (hypot(dx, dy) >= 3) t->last = now;
        if (now - t->last >= TRACE_PAUSE) clear_trace(t);
        return SNOW_COUNT;
    }
    if (!t->count) {
        if (!dx && !dy) return SNOW_COUNT;
        t->count = 1;  /* first point is always (0, 0) */
        t->started = t->last = now;
    }
    t->current.x += dx;
    t->current.y += dy;
    /* A hand-drawn heart slows to almost zero at each cusp. Sub-three-DIP
     * moves still indicate motion even though they add no sample. */
    if (dx || dy) t->moved = now;
    Offset last = t->points[t->count-1];
    if (hypot(t->current.x-last.x, t->current.y-last.y) >= 3) {
        if (now - t->started > 2500) {
            discard_trace(t, now);
            return SNOW_COUNT;
        }
        if (t->count == TRACE_CAPACITY) {
            /* Retain both endpoints when decimating a high-rate drawing. */
            unsigned n = 0;
            for (unsigned j = 0; j < t->count; j += 2) t->points[n++] = t->points[j];
            t->points[n++] = last;
            memset(t->points+n, 0, (TRACE_CAPACITY-n)*sizeof(Offset));
            t->count = n;
        }
        t->points[t->count++] = t->current;
        t->last = now;
        t->pending = false;
    }
    /* Check before the regular braking animation starts. Only a recognized
     * drawing may suppress that animation for the last 44 ms of settling. */
    if (now - t->last < 86) return SNOW_COUNT;
    Clip shape = classify(t);
    if (now - t->moved < TRACE_PAUSE && now - t->last < 250) {
        t->pending = shape != SNOW_COUNT;
        return SNOW_COUNT;
    }
    clear_trace(t);
    return shape;
}

static bool gesture_clip(Clip id) {
    return id == SNOW_SHIVER || id == SNOW_YAWN || id == SNOW_LOVE || id == SNOW_SPARKLE;
}
