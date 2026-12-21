/* Deterministic pointer behaviour. Times are monotonic milliseconds.
 * Positions arrive as desktop pixels. Speed thresholds use 96-DPI units.
 * No OS calls, files, input hooks or background threads are needed here. */
#pragma once
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include "catalog.h"
#include "gestures.h"

typedef uint64_t Millis;

typedef enum { SPEED_NORMAL, SPEED_RELAXED, SPEED_SENSITIVE } Sensitivity;
typedef enum { HEADING_NONE, HORIZONTAL, DIAGONAL, VERTICAL } Heading;
enum { NEAR_GAP, STANDARD_GAP, FAR_GAP };

typedef struct {
    double pos;
    Millis at;
} Turn;

typedef struct {
    Turn turns[5]; /* origin and four alternating extrema, in relative DIPs */
    unsigned count;
    double low, high; /* cross-axis excursion */
} ShakeAxis;

typedef struct {
    ShakeAxis x, y;
    double scale;
    Offset current, stop;
    bool pending;
    Millis still, cooldown, last;
} Shake;

typedef struct {
    Millis now;
    int x, y;
    double scale;
    bool primary, secondary;
    Clip role;
    unsigned double_ms;
    int drag_radius, double_radius, padding;
    Sensitivity sensitivity;
} Input;

typedef struct {
    bool ready, primary, secondary, dragging, ignore_buttons;
    bool walking, running, right, down, tugging, entry_right;
    bool pending_right, pending_down;
    int x, y, start_x, start_y, tap_x, tap_y, event_x, event_y;
    int anchor_x, anchor_y;
    unsigned taps;
    double speed, turn, fast_distance, vx, vy, fraction;
    Millis at, active, moved, pressed, tapped, last_run, pending_at;
    Heading heading, pending;
    Clip clip, event, role, held_role;
    Millis since, until;
    Shake shake;
    Trace trace;
    unsigned idle_set;
    bool idling;
} Motion;

typedef struct {
    bool ready, left, above, hanging, turn_left;
    double x, y;
    double pull;   /* Press/release envelope, independent of the screen edge. */
    double lift;   /* Route from below (0) to above (1) the pointer. */
    double weight; /* Actual horizontal centering after the detour. */
    double slide_x, slide_y; /* Ordinary offset, 0 = right/below, 1 = left/above. */
    Millis at;
} Follow;

static unsigned duration(Clip id) {
    return clips[id].frames * FRAME_MS;
}

static double bounded(double n, double low, double high) {
    return fmax(low, fmin(high, n));
}

/* The bundled 32 px arrow projects about 18 px from its hotspot along
 * each axis. Allow for the transparent margins of compact characters and
 * for extra-large system cursors. Inputs and output are physical pixels. */
static int tool_padding(double reach, int edge, double scale, unsigned preset) {
    double gap = preset == NEAR_GAP ? 4 : preset == FAR_GAP ? 16 : 8;
    double extra = reach - 18*scale + (64*scale - edge)*.20;
    return (int)lround(gap*scale + fmax(0., extra));
}

static double speed_threshold(Sensitivity level) {
    return level == SPEED_RELAXED ? 1.25 : level == SPEED_SENSITIVE ? .8 : 1.;
}

static void play_once(Motion *m, Clip id, Millis now) {
    m->event = m->clip = id;
    m->until = now + duration(id);
    m->since = now;
    m->event_x = m->x;
    m->event_y = m->y;
    m->entry_right = m->right;
    m->fraction = 0;
}

static bool far_from(Input i, int x, int y, int radius) {
    return fabs((double)i.x - x) > radius || fabs((double)i.y - y) > radius;
}

static bool system_drag(Clip role) {
    switch (role) {
    case SNOW_TEXT: case SNOW_PRECISION: case SNOW_PEN: case SNOW_MOVE:
    case SNOW_EW: case SNOW_NS: case SNOW_NWSE: case SNOW_NESW:
    case SNOW_ZOOM_IN: case SNOW_ZOOM_OUT: case SNOW_COL: case SNOW_ROW:
        return true;
    default: return false;
    }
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
        m->held_role = i.role;
        m->dragging = m->tugging = false;
        m->speed = m->turn = m->vx = m->vy = 0;
        m->heading = m->pending = HEADING_NONE;
        m->walking = m->running = false;
        m->until = 0;
    }
    if (i.primary || m->primary) {
        if (far_from(i, m->start_x, m->start_y, i.drag_radius)) m->dragging = true;
        if (system_drag(i.role)) m->held_role = i.role;
        if (m->dragging && !system_drag(m->held_role) &&
            (m->running || hypot((double)i.x - m->start_x, (double)i.y - m->start_y) >= 24*i.scale))
            m->tugging = true;
    }
    if (!i.primary && m->primary) {
        if (!m->dragging && i.now - m->pressed < 550) {
            if (m->pressed - m->tapped > i.double_ms ||
                far_from(i, m->tap_x, m->tap_y, i.double_radius)) m->taps = 0;
            m->tapped = m->pressed;
            m->tap_x = i.x;
            m->tap_y = i.y;
            m->taps = (m->taps % 3) + 1;
            play_once(m, m->taps == 1 ? SNOW_JOY :
                         m->taps == 2 ? SNOW_SHY : SNOW_DANCE, i.now);
        } else {
            m->taps = 0;
            play_once(m, m->tugging && !system_drag(m->held_role) ? SNOW_LAND : SNOW_PERSON, i.now);
        }
        m->dragging = m->tugging = false;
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

static const Clip idle_sets[][5] = {
    {SNOW_CURIOUS, SNOW_INSPECT, SNOW_SING, SNOW_DANCE, SNOW_ARROW},
    {SNOW_CURIOUS, SNOW_SWEEP, SNOW_WATER, SNOW_SNACK, SNOW_YAWN},
    {SNOW_STRETCH, SNOW_CLAP, SNOW_LAUGH, SNOW_LOVE, SNOW_SPARKLE},
    {SNOW_SURPRISE, SNOW_SHIVER, SNOW_SNEEZE, SNOW_SIGH, SNOW_IDEA}
};
enum { IDLE_SETS = sizeof(idle_sets) / sizeof(*idle_sets) };

static Clip resting(Millis idle, Clip role, unsigned set) {
    if (idle < 6000) return role;
    if (idle >= 19800) return SNOW_NAP;
    idle -= 6000;
    for (unsigned i = 0; i < sizeof(*idle_sets)/sizeof(Clip); ++i) {
        Clip id = idle_sets[set][i];
        if (idle < duration(id)) return id;
        idle -= duration(id);
    }
    return SNOW_ARROW;
}

/* Only confirm a reversal after 24 DIPs of actual return travel. Keep the
 * tip moving until then, so high polling rates and small hesitations do not
 * count as extra strokes. Five points describe four completed strokes. */
static bool shake_axis(ShakeAxis *a, double from, double to, double cross_from, double cross_to,
                       Millis at, Millis now) {
    if (!a->count || (a->count < 5 && now-a->turns[0].at > 750) ||
        cross_to-a->low > 32 || a->high-cross_to > 32) {
        a->count = 1;
        a->turns[0] = (Turn){from, at};
        a->low = a->high = cross_from;
    }
    if (cross_to < a->low) a->low = cross_to;
    if (cross_to > a->high) a->high = cross_to;
    if (a->high-a->low > 32) {
        a->count = 0;
        return false;
    }
    Turn *tip = &a->turns[a->count-1];
    double delta = to-tip->pos;
    if (a->count == 1) {
        if (fabs(delta) < 24-1e-7) {
            if (fabs(delta) <= 4) tip->at = now;
            return false;
        }
        a->turns[a->count++] = (Turn){to, now};
    } else {
        double ahead = tip->pos > tip[-1].pos ? delta : -delta;
        if (ahead > 0) {
            *tip = (Turn){to, now};
        } else if (ahead <= -24+1e-7) {
            if (a->count == 5) {
                for (unsigned n = 0; n < 4; ++n) a->turns[n] = a->turns[n+1];
                --a->count;
            }
            a->turns[a->count++] = (Turn){to, now};
        }
    }
    if (a->count < 5 || now-a->turns[0].at > 750) return false;
    /* A tight circle could fit the absolute limit. Require one dominant
     * axis even for a small gesture to distinguish it from circling. */
    double low = a->turns[0].pos, high = low;
    for (unsigned n=1; n<5; ++n) {
        if (a->turns[n].pos < low) low = a->turns[n].pos;
        if (a->turns[n].pos > high) high = a->turns[n].pos;
    }
    return a->high-a->low <= .65*(high-low);
}

static void clear_gestures(Motion *m) {
    m->shake = (Shake){.cooldown=m->shake.cooldown};
    clear_trace(&m->trace);
}

/* Observe without delaying the normal gait. Consume only once, after
 * settling within four DIPs for 90 ms. A button or warp cancels the trace. */
static bool shake_end(Motion *m, double dx, double dy, Millis now) {
    Shake *s = &m->shake;
    Offset from = s->current;
    s->current = (Offset){from.x+dx, from.y+dy};
    if (s->pending && hypot(s->current.x-s->stop.x, s->current.y-s->stop.y) <= 4)
        return now-s->still >= 90;
    if (!dx && !dy) {
        if (now-s->last >= TRACE_PAUSE)
            *s = (Shake){.scale=s->scale, .cooldown=s->cooldown};
        return false;
    }
    s->last = now;
    bool x = shake_axis(&s->x, from.x, s->current.x, from.y, s->current.y, m->at, now);
    bool y = shake_axis(&s->y, from.y, s->current.y, from.x, s->current.x, m->at, now);
    s->pending = x || y;
    if (s->pending) {
        s->stop = s->current;
        s->still = now;
    }
    return false;
}

static Clip gesture_step(Motion *m, Input i, double dx, double dy, double distance) {
    if (i.primary || i.secondary || m->primary || m->secondary || m->ignore_buttons ||
        m->dragging || i.now < m->shake.cooldown || i.now-m->at > 250 ||
        (m->shake.scale && m->shake.scale != i.scale)) {
        clear_gestures(m);
        return SNOW_COUNT;
    }
    if (distance > 160) {
        clear_gestures(m);
        discard_trace(&m->trace, i.now);
        return SNOW_COUNT;
    }
    m->shake.scale = i.scale;
    Clip shape = shake_end(m, dx, dy, i.now) ? SNOW_SHIVER : trace_step(&m->trace, dx, dy, i.now);
    if (shape != SNOW_COUNT) {
        clear_gestures(m);
        m->shake.cooldown = i.now+4000;
    }
    return shape;
}

/* Half-width of an octant is 22.5 degrees. Keep the previous octant for
 * an extra 5 degrees on either side of a boundary to reject small tremors. */
static Heading sector(Heading prior, double x, double y) {
    double ax = fabs(x), ay = fabs(y);
    if (prior == HORIZONTAL && ay <= .52057*ax) return HORIZONTAL;
    if (prior == VERTICAL && ax <= .52057*ay) return VERTICAL;
    if (prior == DIAGONAL && ay >= .31530*ax && ax >= .31530*ay) return DIAGONAL;
    if (ay <= .414214*ax) return HORIZONTAL;
    if (ax <= .414214*ay) return VERTICAL;
    return DIAGONAL;
}

static bool gait(Clip id) {
    return id == SNOW_WALK || id == SNOW_RUN || id == SNOW_RISE ||
           id == SNOW_DIVE || id == SNOW_CLIMB || id == SNOW_GLIDE;
}

static double smooth(double speed, double low, double high) {
    double z = bounded((speed-low)/(high-low), 0., 1.);
    return z*z*(3.-2.*z);
}

static void direction(Motion *m, Millis now, double dx, double dy, double decay, double instant) {
    m->vx = m->vx * decay + dx;
    m->vy = m->vy * decay + dy;
    if (!dx && !dy) return;
    if (m->turn * dx < 0) m->turn = 0;
    m->turn += dx;

    /* A one-pixel wobble spans two pixels from side to side. Ignore it until
     * horizontal travel builds up in either the same direction or the sum. */
    bool sway = fabs(m->turn) <= 2. && fabs(m->vx) <= 2.;
    if ((sway && fabs(m->vy) <= 2.) || hypot(m->vx, m->vy) < 1.5) return;
    Heading h = sway ? VERTICAL : sector(m->heading, m->vx, m->vy);
    bool starting = !m->walking && !m->tugging;
    bool right = m->right;
    if (h != VERTICAL && (starting || m->heading == VERTICAL || fabs(m->turn) >= 3))
        right = m->vx > 0.;
    bool down = h != HORIZONTAL && m->vy > 0.;
    /* Accept a new pose and its facing together. Only an in-flight turn
     * needs confirmation. A new stride must never inherit the old facing. */
    if (m->pending != h || m->pending_right != right || m->pending_down != down) {
        m->pending = h;
        m->pending_right = right;
        m->pending_down = down;
        m->pending_at = now;
    }
    if (starting || m->heading == HEADING_NONE || now - m->pending_at >= 22 ||
        instant >= 1080 || m->speed >= 700) {
        m->heading = h;
        m->right = right;
        m->down = down;
    }
}

static double cadence(Clip id, double speed) {
    if (id == SNOW_WALK) return .78 + .42*smooth(speed, 45, 560);
    if (id == SNOW_RUN) return .90 + .36*smooth(speed, 445, 1650);
    /* The same 16-frame vertical/diagonal action spans both gaits. */
    return .78 + .23*smooth(speed, 45, 700) + .25*smooth(speed, 700, 1650);
}

static Clip choose(const Motion *m, Input i) {
    if (m->primary) {
        if (i.role == SNOW_UNAVAILABLE) return SNOW_NO_DROP;
        if (m->dragging) {
            if (system_drag(m->held_role)) return m->held_role;
            return m->tugging ? SNOW_TUG : SNOW_GRABBING;
        }
        /* A normal tap should go straight into the heart jump, without
         * flashing one frame of the long-press pose in between. */
        return i.now - m->pressed < 120
            ? (gesture_clip(m->clip) ? i.role : m->clip) : SNOW_GRAB;
    }
    if (m->secondary) return SNOW_CONTEXT;
    if (i.now < m->until) return m->event;
    if (m->walking) {
        if (m->heading == VERTICAL) return m->down ? SNOW_DIVE : SNOW_RISE;
        if (m->heading == DIAGONAL) return m->down ? SNOW_GLIDE : SNOW_CLIMB;
        return m->running ? SNOW_RUN : SNOW_WALK;
    }
    return resting(i.now - m->active, i.role, m->idle_set);
}

static void step(Motion *m, Input i) {
    if (!m->ready || i.now - m->at > 500) {
        unsigned next = (m->idle_set + m->idling) % IDLE_SETS;
        Millis cooldown = i.now >= m->at ? m->shake.cooldown : 0;
        *m = (Motion){.ready = true, .ignore_buttons = i.primary || i.secondary,
                      .x = i.x, .y = i.y, .clip = i.role, .role = i.role, .at = i.now,
                      .anchor_x = i.x, .anchor_y = i.y,
                      .idle_set = next, .shake.cooldown = cooldown,
                      .active = i.now, .since = i.now, .moved = i.now};
    }
    if (m->role != i.role) {
        m->role = i.role;
        m->anchor_x = i.x;
        m->anchor_y = i.y;
        m->active = i.now;
    }
    double dx = (i.x - (double)m->x) / i.scale, dy = (i.y - (double)m->y) / i.scale;
    double distance = hypot(dx, dy);
    Clip gesture = gesture_step(m, i, dx, dy, distance);
    double elapsed = (double)(i.now - m->at), ms = fmax(1., elapsed);
    double decay = exp(-ms / 42.);
    if (distance > 0) {
        /* Distinguish net travel from a stream of adjacent-pixel samples.
         * A nudge after a pause still wakes her immediately. */
        if (i.now - m->moved >= 86 ||
            hypot(i.x-(double)m->anchor_x, i.y-(double)m->anchor_y) >= 4*i.scale) {
            m->anchor_x = i.x;
            m->anchor_y = i.y;
            m->active = i.now;
        }
        m->moved = i.now;
    }
    m->x = i.x;
    m->y = i.y;
    m->at = i.now;
    double instant = fmin(3600., distance * 1000. / ms);
    m->speed += (instant - m->speed) * (1. - decay);
    direction(m, i.now, dx, dy, decay, instant);
    bool drawing = m->shake.pending || m->trace.pending;
    bool stopped = gesture != SNOW_COUNT || (!drawing &&
                             (i.now - m->moved >= 86 || i.now - m->active >= 200));
    /* Keep the gait through the last few still samples. Otherwise a fast
     * stop inserts a single frame of walking right before the brake. */
    if (stopped) {
        m->speed = 0;
        m->running = m->walking = false;
    } else if (distance > 0 && m->heading != HEADING_NONE) {
        double threshold = speed_threshold(i.sensitivity);
        m->running = m->speed > (m->running ? 445 : 700) * threshold ||
                     (distance > 12 && instant > 1080 * threshold);
        m->walking = m->running || m->speed > (m->walking ? 20 : 44);
        if (!m->running && distance >= 2) m->fast_distance = 0;
    }
    if (m->running && distance > 0) {
        if (i.now - m->last_run > 175) m->fast_distance = 0;
        m->fast_distance += distance;
        m->last_run = i.now;
    }

    buttons(m, i);
    if (gesture != SNOW_COUNT) {
        play_once(m, gesture, i.now);
        m->last_run = 0;
        m->fast_distance = 0;
    }
    if (distance > 0 && i.now < m->until) {
        double moved = hypot((double)i.x-m->event_x, (double)i.y-m->event_y)/i.scale;
        bool settling = m->event == SNOW_BRAKE || m->event == SNOW_LAND;
        if (gesture_clip(m->event)) {
            if (moved >= 12) m->until = 0;
        } else if (m->walking && (moved >= 32 || (moved >= 9 && i.now - m->since >= 90) ||
                   (settling && moved >= 3))) m->until = 0;
    }
    if (stopped && m->fast_distance > 38 && i.now - m->last_run < 175 &&
        !m->primary && !m->secondary && !drawing && i.now >= m->until) {
        play_once(m, m->heading == VERTICAL ? SNOW_LAND : SNOW_BRAKE, i.now);
        m->fast_distance = 0;
    }
    if (stopped) {
        m->heading = m->pending = HEADING_NONE;
        m->vx = m->vy = m->turn = 0.;
    }
    bool idle = i.now - m->active >= 6000;
    if (m->idling && !idle) m->idle_set = (m->idle_set+1) % IDLE_SETS;
    m->idling = idle;
    Clip next = choose(m, i);
    if (next != m->clip) {
        /* All directional gaits share a footfall phase.
         * Preserve subframe time, so accelerating mid-stride keeps the same
         * foot on the ground and easing off does not snap back to frame zero. */
        Millis offset = 0;
        if (gait(m->clip) && gait(next)) {
            Millis cycle = duration(m->clip);
            offset = ((i.now - m->since) % cycle) * duration(next) / cycle;
        }
        m->entry_right = m->right;
        m->clip = next;
        m->since = i.now > offset ? i.now - offset : 0;
        m->fraction = 0;
    } else if (gait(next) && m->walking && i.now >= m->until && !m->primary) {
        /* Adjust integrated time, never multiply the entire elapsed time
         * by a new rate. Retain fractional milliseconds between samples. */
        double adjusted = (double)(i.now - m->since) +
                          elapsed * (cadence(next, m->speed)-1.) + m->fraction;
        Millis whole = (Millis)floor(fmax(0., adjusted));
        Millis offset = whole % duration(next);
        m->fraction = adjusted - (double)whole;
        m->since = i.now >= offset ? i.now - offset : 0;
    }
}

static unsigned frame_at(const Motion *m) {
    unsigned count = clips[m->clip].frames;
    Millis frame = (m->at - m->since) / FRAME_MS;
    /* Reflecting a swinging body also reverses its displacement. Pair the
     * mirror with the opposite half of the loop, leaving the clock intact. */
    if (m->clip == SNOW_TUG && m->right != m->entry_right) frame += count/2;
    return (unsigned)(frame % count);
}

static bool mirror(const Motion *m) {
    if (m->clip == SNOW_BRAKE) return m->entry_right;
    return m->right && (m->clip == SNOW_WALK || m->clip == SNOW_RUN ||
                        m->clip == SNOW_CLIMB || m->clip == SNOW_GLIDE || m->clip == SNOW_TUG);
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

/* While suspended, take the long way around the pointer. Use a quarter
 * of the turn to swing out, half to rise, and a quarter to swing back.
 * Normally the clock carries the turn through even if dragging stops.
 * A fast approach to either edge can advance it to keep the tip clear,
 * leaving the final swing back to the clock. */
static double turn_limit(double room, double start, double clear) {
    return .25*bounded((start-room)/(start-clear), 0., 1.)
         + .45*bounded(1.-room/clear, 0., 1.);
}

/* If the screen clips the preferred exit, use the opposite face. */
static double clear_face(int p, int low, int high, int edge, double safe, bool neg) {
    double before = p-edge-safe, after = p+safe;
    return before >= low && (neg || after > high-edge) ? before : after;
}

/* Finish the first leg before the supporting side runs out of space. */
static double slide(double phase, bool neg, double ms, double room, double start, double clear) {
    double minimum = bounded((start-room)/(start-clear), 0., 1.);
    double time = (neg ? phase : 1.-phase) + ms/260.;
    double amount = bounded(time, minimum, 1.);
    return neg ? amount : 1.-amount;
}

/* Apply only the eased change of offset, without overshooting if the
 * lag already carried the character part of the way to the other side. */
static double slide_target(double *position, int p, int low, int high, int edge, int pad,
                           double previous, double phase) {
    double span = edge+2*pad;
    double to = bounded(p+pad-span*smooth(phase,0.,1.), low, high-edge);
    if (phase == previous) return to;
    double from = bounded(p+pad-span*smooth(previous,0.,1.), low, high-edge);
    *position += bounded(to-*position, fmin(0.,to-from), fmax(0.,to-from));
    return to;
}

/* Sweep just one axis at a time. Reserve a wider corner so the first
 * sweep can finish while the other axis still protects the hotspot. */
static void sweep(Follow *f, Input i, int edge, int pad, double safe, double ms, bool jump,
                  int left, int top, int right, int bottom, double *x, double *y) {
    double start = 1.5*edge+pad;
    if (!f->left && !f->above && right-i.x < start && bottom-i.y < start &&
        i.x-left >= edge+pad && i.y-top >= edge+pad) {
        if (right-i.x > bottom-i.y) f->above = true;
        else f->left = true;
    }
    if (jump || hypot(f->x-*x, f->y-*y) > edge*3.5) {
        f->slide_x = f->left;
        f->slide_y = f->above;
    }
    double old_x = f->slide_x, old_y = f->slide_y;
    if (old_x != f->left && (old_y == 0. || old_y == 1.)) {
        double room = old_y > 0. ? i.y-top : bottom-i.y;
        f->slide_x = slide(old_x, f->left, ms, room, start, edge+safe);
    } else if (old_y != f->above) {
        double room = old_x > 0. ? i.x-left : right-i.x;
        f->slide_y = slide(old_y, f->above, ms, room, start, edge+safe);
    }
    *x = slide_target(&f->x, i.x, left, right, edge, pad, old_x, f->slide_x);
    *y = slide_target(&f->y, i.y, top, bottom, edge, pad, old_y, f->slide_y);
    /* A tug starting mid-sweep picks up the nearer vertical side. */
    f->lift = f->slide_y >= .5;
}

static void follow(Follow *f, Input i, Clip clip, int edge, int left, int top, int right, int bottom) {
    double ms = (double)(i.now - f->at);
    bool jump = !f->ready || ms > 250;
    /* A tug settles beneath the pointer. Stay there for the landing, then
     * glide back to the usual side. A vertical sprint also lands, but never
     * hangs, so it keeps its regular offset throughout. */
    bool entering = clip == SNOW_TUG && !f->hanging;
    f->hanging = clip == SNOW_TUG || (f->ready && f->hanging && clip == SNOW_LAND);
    f->pull = jump ? (double)f->hanging :
        bounded(f->pull + (f->hanging ? ms/115. : -ms/170.), 0., 1.);
    double centered = smooth(f->pull, 0., 1.);
    int pad = i.padding > 0 ? i.padding : (int)lround(10 * i.scale);
    double safe = fmin(pad, 2*i.scale);
    double start = 1.5*edge+pad, room = bottom-i.y, east = right-i.x;
    bool lower_left = f->left && !f->above;
    double x = anchor(i.x, left, right, edge, pad, &f->left);
    int drop = pad + (int)lround(10*i.scale*centered);
    bool turning = f->lift > 0. && f->lift < 1.;
    if (jump || (!f->hanging && (!turning || f->pull == 0.))) {
        anchor(i.y, top, bottom, edge, drop, &f->above);
        /* If a grab reopens the right side with less than a quarter-width
         * to spare below, rise first. This also protects a short release. */
        if (!jump && i.primary && (clip == SNOW_GRAB || clip == SNOW_GRABBING) &&
            lower_left && !f->left && room < edge+pad+edge*.25 && i.x-left >= edge+pad) {
            f->left = true;
            f->above = true;
        }
        f->lift = f->above;
    } else {
        double head = i.y-top;
        double low = turn_limit(room, start, edge+safe);
        double high = 1. - turn_limit(head, start, edge+safe);
        /* A lift can interrupt a horizontal sweep. Blend from the visible
         * position instead of jumping to the far end of the sweep. */
        if (f->hanging && f->left && room < start && centered < 1. && f->x-x > edge*.5)
            x = f->x;
        if (!turning) {
            /* Choose once. Prefer the roomier side, but stay on the right
             * if the lift starts there and there is space to rise. Near a
             * corner, do so only past halfway through the outward swing. */
            bool stay_right = entering && room < start && f->x+edge*.25 > i.x &&
                              east >= fmax(edge+pad, room+safe) &&
                              (east >= start+edge*.5 || low > .125);
            f->turn_left = !stay_right && i.x-left > east;
        }
        if (room < start && head > room) f->above = true;
        else if (room > start+edge*.5 || head < fmin(start, room)) f->above = false;
        /* If a diagonal closes the right lane, advance the rise before the
         * character runs out of space on that side of the hotspot. */
        if (f->above && !f->turn_left && east < start)
            low = fmax(low, .25+.45*bounded((start-east)/(start-edge-safe), 0., 1.));
        f->lift = bounded(f->lift + (f->above ? ms : -ms)/640., low, high);
    }
    double rise = smooth(f->lift, .25, .75);
    double y = bounded(i.y+drop - rise*(edge+2*drop), top, bottom-edge);
    double side = smooth(fmin(f->lift, 1.-f->lift), 0., .25);
    f->weight = centered*(1.-side);
    double aside = bounded(i.x+(f->turn_left ? -edge-pad : pad), left, right-edge);
    x += f->weight * (bounded(i.x-edge*.5, left, right-edge) - x)
       + side * (aside - x);
    if (f->hanging || centered > 0.) {
        f->slide_x = f->left;
        f->slide_y = f->above;
    } else {
        sweep(f, i, edge, pad, safe, ms, jump, left, top, right, bottom, &x, &y);
    }
    double blend = jump || hypot(f->x-x, f->y-y) > edge*3.5
        ? 1. : 1. - exp(-ms/(49.-8.*centered));
    f->x = bounded(f->x+(x-f->x)*blend, left, right-edge);
    f->y = bounded(f->y+(y-f->y)*blend, top, bottom-edge);
    double engaged = fmax(centered, side);
    bool moving_x = f->slide_x > 0. && f->slide_x < 1.;
    bool moving_y = f->slide_y > 0. && f->slide_y < 1.;
    if (engaged == 0. && !moving_x && !moving_y) {
        /* Ease the lag down on the supporting axis ahead of a sweep.
         * A fast diagonal mustn't have to clear a whole face in one tick. */
        double dx = fmax(0., (bottom-i.y-start)*(f->slide_y ? -.5 : .5));
        double dy = fmax(0., (right-i.x-start)*(f->slide_x ? -.5 : .5));
        if (dx < 2*edge) f->x = f->slide_x ? fmin(f->x, fmax(left, i.x-edge-safe+dx))
                                           : fmax(f->x, fmin(right-edge, i.x+safe-dx));
        if (dy < 2*edge) f->y = f->slide_y ? fmin(f->y, fmax(top, i.y-edge-safe+dy))
                                           : fmax(f->y, fmin(bottom-edge, i.y+safe-dy));
    }
    if (engaged > 0.) {
        /* Limit the trailing distance during very fast drags and leave the
         * pointer tip accessible even when diving toward the bottom edge. */
        double swing = edge*(1.25 - engaged);
        double trail = swing - side*fmax(0., swing-(pad-safe));
        f->x = bounded(f->x, x-trail, x+trail);
        /* Move the tighter vertical limit continuously with the turn. */
        double slack = fmin(swing, swing*(1.-engaged) + 4*i.scale);
        f->y = bounded(f->y, y-slack-rise*(swing-slack), y+swing-rise*(swing-slack));
    }
    /* A south-east flick can catch the trailing character. In that case
     * move only the nearer axis clear, keeping the actual point exposed. */
    if (i.x > f->x-safe && i.x < f->x+edge+safe &&
        i.y > f->y-safe && i.y < f->y+edge+safe) {
        /* During the turn the intended resting side may be a full width
         * away. Clear the nearer face of the current rectangle instead. */
        bool west = (side > 0. || moving_y) ? f->x+edge*.5 < i.x : f->slide_x >= .5;
        bool north = (side > 0. || moving_x) ? f->y+edge*.5 < i.y : f->slide_y >= .5;
        double px = clear_face(i.x, left, right, edge, safe, west);
        double py = clear_face(i.y, top, bottom, edge, safe, north);
        bool xfits = px >= left && px <= right-edge;
        bool yfits = py >= top && py <= bottom-edge;
        /* Don't pin a new tug to the wrong side while it swings across. */
        bool crossing = side > 0. && west != f->turn_left && north == (py < i.y);
        if (xfits && (!yfits || moving_y ||
                      (!moving_x && !crossing && fabs(px-f->x) <= fabs(py-f->y)))) f->x = px;
        else if (yfits) f->y = py;
    }
    f->at = i.now;
    f->ready = true;
}
