/* Deterministic pointer behaviour. Times are monotonic milliseconds.
 * Positions arrive as desktop pixels. Speed thresholds use 96-DPI units.
 * No OS calls, files, input hooks or background threads are needed here. */
#pragma once
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include "catalog.h"

typedef uint64_t Millis;

typedef struct {
    Millis now;
    int x, y;
    double scale;
    bool primary, secondary;
    Clip role;
    unsigned double_ms;
    int drag_radius, double_radius, padding;
} Input;

typedef struct {
    bool ready, primary, secondary, dragging, ignore_buttons;
    bool walking, running, right;
    int x, y, start_x, start_y, tap_x, tap_y;
    unsigned taps;
    double speed, turn, fast_distance;
    Millis at, active, moved, pressed, tapped, last_run;
    Clip clip, event, role;
    Millis since, until;
} Motion;

typedef struct {
    bool ready, left, above;
    double x, y;
    Millis at;
} Follow;

static unsigned duration(Clip id) {
    return clips[id].frames * FRAME_MS;
}

static void play_once(Motion *m, Clip id, Millis now) {
    m->event = m->clip = id;
    m->until = now + duration(id);
    m->since = now;
}

static bool far_from(Input i, int x, int y, int radius) {
    return fabs((double)i.x - x) > radius || fabs((double)i.y - y) > radius;
}

static void buttons(Motion *m, Input i) {
    if (m->ignore_buttons) {
        m->ignore_buttons = i.primary || i.secondary;
        return;
    }
    if (i.primary && !m->primary) {
        m->pressed = i.now;
        m->start_x = i.x;
        m->start_y = i.y;
        m->dragging = false;
        m->until = 0;
    }
    if ((i.primary || m->primary) && far_from(i, m->start_x, m->start_y, i.drag_radius))
        m->dragging = true;
    if (!i.primary && m->primary) {
        if (!m->dragging && i.now - m->pressed < 550) {
            if (i.now - m->tapped > i.double_ms ||
                far_from(i, m->tap_x, m->tap_y, i.double_radius)) m->taps = 0;
            m->tapped = i.now;
            m->tap_x = i.x;
            m->tap_y = i.y;
            m->taps = (m->taps % 3) + 1;
            play_once(m, m->taps == 1 ? SNOW_JOY :
                         m->taps == 2 ? SNOW_SHY : SNOW_DANCE, i.now);
        } else {
            m->taps = 0;
            play_once(m, SNOW_PERSON, i.now);
        }
    }
    if (i.secondary && !m->secondary) {
        m->taps = 0;
        play_once(m, SNOW_CONTEXT, i.now);
    }
    if (i.primary || i.secondary || m->primary || m->secondary) {
        m->active = i.now;
        m->last_run = 0;
        m->fast_distance = 0;
    }
    m->primary = i.primary;
    m->secondary = i.secondary;
}

static Clip resting(Millis idle, Clip role) {
    if (idle < 6000) return role;
    idle -= 6000;
    const Clip sequence[] = {SNOW_CURIOUS, SNOW_INSPECT, SNOW_SING, SNOW_DANCE, SNOW_ARROW};
    for (unsigned i = 0; i < sizeof(sequence)/sizeof(*sequence); ++i) {
        if (idle < duration(sequence[i])) return sequence[i];
        idle -= duration(sequence[i]);
    }
    return SNOW_NAP;
}

static Clip choose(const Motion *m, Input i) {
    if (m->primary) {
        if (i.role == SNOW_UNAVAILABLE) return SNOW_NO_DROP;
        if (m->dragging) {
            switch (i.role) {
            case SNOW_TEXT: case SNOW_PRECISION: case SNOW_MOVE: case SNOW_EW:
            case SNOW_NS: case SNOW_NWSE: case SNOW_NESW: return i.role;
            default: return SNOW_GRABBING;
            }
        }
        /* A normal tap should go straight into the heart jump, without
         * flashing one frame of the long-press pose in between. */
        return i.now - m->pressed < 120 ? m->clip : SNOW_GRAB;
    }
    if (m->secondary) return SNOW_CONTEXT;
    if (i.now < m->until) return m->event;
    if (m->running) return SNOW_RUN;
    if (m->walking) return SNOW_WALK;
    return resting(i.now - m->active, i.role);
}

static void step(Motion *m, Input i) {
    if (!m->ready || i.now - m->at > 500) {
        *m = (Motion){.ready = true, .ignore_buttons = i.primary || i.secondary,
                      .x = i.x, .y = i.y, .clip = i.role, .role = i.role, .at = i.now,
                      .active = i.now, .since = i.now, .moved = i.now};
    }
    if (m->role != i.role) {
        m->role = i.role;
        m->active = i.now;
    }
    double dx = (i.x - (double)m->x) / i.scale, dy = (i.y - (double)m->y) / i.scale;
    double distance = hypot(dx, dy);
    double ms = i.now > m->at ? (double)(i.now - m->at) : 1.;
    if (distance > 0) {
        m->moved = m->active = i.now;
        /* Reversals need a few pixels of travel to prevent a jittering face. */
        if (m->turn * dx < 0) m->turn = 0;
        m->turn += dx;
        if (fabs(m->turn) >= 3) m->right = m->turn > 0;
    }
    m->x = i.x;
    m->y = i.y;
    m->at = i.now;
    double instant = fmin(3600., distance * 1000. / ms);
    m->speed += (instant - m->speed) * (1. - exp(-ms / 42.));
    bool stopped = i.now - m->moved >= 86;
    /* Keep the gait through the last few still samples. Otherwise a fast
     * stop inserts a single frame of walking right before the brake. */
    if (stopped) {
        m->speed = 0;
        m->running = m->walking = false;
    } else if (distance > 0) {
        m->running = m->speed > (m->running ? 445 : 700) ||
                     (distance > 12 && instant > 1080);
        m->walking = m->running || m->speed > (m->walking ? 20 : 44);
    }
    if (m->running && distance > 0) {
        if (i.now - m->last_run > 175) m->fast_distance = 0;
        m->fast_distance += distance;
        m->last_run = i.now;
    }

    buttons(m, i);
    if (m->walking && distance > 0 &&
        (m->event == SNOW_BRAKE || i.now - m->since > 180)) m->until = 0;
    if (stopped && m->fast_distance > 38 && i.now - m->last_run < 175 &&
        !m->primary && !m->secondary && i.now >= m->until) {
        play_once(m, SNOW_BRAKE, i.now);
        m->fast_distance = 0;
    }
    Clip next = choose(m, i);
    if (next != m->clip) {
        /* Walk and run have different durations but identical footfall phase.
         * Preserve subframe time, so accelerating mid-stride keeps the same
         * foot on the ground and easing off does not snap back to frame zero. */
        Millis offset = 0;
        if ((m->clip == SNOW_WALK && next == SNOW_RUN) ||
            (m->clip == SNOW_RUN && next == SNOW_WALK)) {
            Millis cycle = duration(m->clip);
            offset = ((i.now - m->since) % cycle) * duration(next) / cycle;
        }
        m->clip = next;
        m->since = i.now > offset ? i.now - offset : 0;
    }
}

static unsigned frame_at(const Motion *m) {
    return (unsigned)(((m->at - m->since) / FRAME_MS) % clips[m->clip].frames);
}

static bool mirror(const Motion *m) {
    return m->right && (m->clip == SNOW_WALK || m->clip == SNOW_RUN || m->clip == SNOW_BRAKE);
}

static double bounded(double n, double low, double high) {
    return fmax(low, fmin(high, n));
}

/* Prefer the lower right of the hotspot. Flip before reaching an edge and
 * leave enough hysteresis for small pointer adjustments in a corner. */
static double anchor(int p, int low, int high, int edge, int pad, bool *neg) {
    int extent = pad + edge;
    if (p + extent > high && p - extent >= low) *neg = true;
    if (p + extent + edge / 2 < high || p - extent < low) *neg = false;
    double n = *neg ? p - extent : p + pad;
    return bounded(n, low, high - edge);
}

static void follow(Follow *f, Input i, int edge, int left, int top, int right, int bottom) {
    int pad = (int)fmax(lround(10 * i.scale), i.padding);
    double x = anchor(i.x, left, right, edge, pad, &f->left);
    double y = anchor(i.y, top, bottom, edge, pad, &f->above);
    double ms = (double)(i.now - f->at);
    double blend = !f->ready || ms > 250 || hypot(f->x-x, f->y-y) > edge*3.5
        ? 1. : 1. - exp(-ms/49.);
    f->x = bounded(f->x+(x-f->x)*blend, left, right-edge);
    f->y = bounded(f->y+(y-f->y)*blend, top, bottom-edge);
    f->at = i.now;
    f->ready = true;
}
