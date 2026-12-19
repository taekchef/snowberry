/* Pure C tests. No desktop, Windows SDK, pointer or Blender process required. */
#include <assert.h>
#include <stdio.h>
#include "motion.h"

static Input pointer(double scale) {
    return (Input){.now = 1000, .x = -800, .y = 100, .scale = scale,
                   .role = SNOW_ARROW, .double_ms = 500,
                   .drag_radius = 4, .double_radius = 4};
}

static void tick_at(Motion *m, Input *i, unsigned ms, int dx, int dy) {
    i->now += ms;
    i->x += dx;
    i->y += dy;
    step(m, *i);
    assert(frame_at(m) < clips[m->clip].frames);
}

static void rest(Motion *m, Input *i, unsigned ms) {
    while (ms >= 50) {
        tick_at(m, i, 50, 0, 0);
        ms -= 50;
    }
    if (ms) tick_at(m, i, ms, 0, 0);
}

static void locomotion(int hz, double dpi, int direction) {
    Input i = pointer(dpi);
    Motion m = {0};
    unsigned dt = (unsigned)lround(1000. / hz);
    step(&m, i);
    assert(m.clip == SNOW_ARROW && !mirror(&m));
    for (int n = 0; n < 8; ++n)
        tick_at(&m, &i, dt, (int)lround(.17*dt*dpi)*direction, 0);
    assert(m.clip == SNOW_WALK && mirror(&m) == (direction > 0));
    for (int n = 0; n < 14; ++n)
        tick_at(&m, &i, dt, (int)lround(1.07*dt*dpi)*direction, 0);
    assert(m.clip == SNOW_RUN && mirror(&m) == (direction > 0));
    rest(&m, &i, 85);
    assert(m.clip == SNOW_RUN);
    rest(&m, &i, 1);
    assert(m.clip == SNOW_BRAKE && mirror(&m) == (direction > 0));
    for (unsigned n = 0; n < clips[SNOW_BRAKE].frames; ++n) {
        assert(m.clip == SNOW_BRAKE && frame_at(&m) == n);
        tick_at(&m, &i, 50, 0, 0);
    }
    assert(m.clip == SNOW_ARROW && !mirror(&m));
    for (int n = 0; n < 8; ++n)
        tick_at(&m, &i, dt, -(int)lround(.17*dt*dpi)*direction, 0);
    assert(m.clip == SNOW_WALK && mirror(&m) == (direction < 0));
    rest(&m, &i, 100);
    assert(m.clip == SNOW_ARROW);
}

static void click(Motion *m, Input *i) {
    i->primary = true;
    tick_at(m, i, 50, 0, 0);
    assert(m->clip != SNOW_GRAB);
    i->primary = false;
    tick_at(m, i, 50, 0, 0);
}

static void footfall(void) {
    /* Cross the gait thresholds at different points in the cycle. Sample
     * immediately before and after rescaling so a reset always fails. */
    for (int t = 0; t < 85; ++t) {
        Input i = pointer(1.);
        Motion m = {0};
        step(&m, i);
        for (int j = 0; j < t + 2; ++j) tick_at(&m, &i, 17, 4, 0);
        assert(m.clip == SNOW_WALK);
        Millis expected = ((m.at + 17 - m.since) % duration(SNOW_WALK)) *
                          duration(SNOW_RUN) / duration(SNOW_WALK);
        tick_at(&m, &i, 17, 36, 0);
        assert(m.clip == SNOW_RUN && m.at - m.since == expected);
        assert(frame_at(&m) == expected / FRAME_MS);
        for (int j = 0; j < 14 && m.clip == SNOW_RUN; ++j) {
            expected = ((m.at + 17 - m.since) % duration(SNOW_RUN)) *
                       duration(SNOW_WALK) / duration(SNOW_RUN);
            tick_at(&m, &i, 17, 3, 0);
        }
        assert(m.clip == SNOW_WALK && m.at - m.since == expected);
        assert(frame_at(&m) == expected / FRAME_MS);
    }
}

static void interaction(void) {
    Input i = pointer(1.);
    Motion m = {0};
    step(&m, i);
    click(&m, &i);
    assert(m.clip == SNOW_JOY && frame_at(&m) == 0);
    click(&m, &i);
    assert(m.clip == SNOW_SHY && frame_at(&m) == 0);
    click(&m, &i);
    assert(m.clip == SNOW_DANCE);
    rest(&m, &i, 510);
    click(&m, &i);
    assert(m.clip == SNOW_JOY);
    tick_at(&m, &i, 50, 20, 10);
    click(&m, &i);
    assert(m.clip == SNOW_JOY);
    rest(&m, &i, duration(SNOW_JOY));
    assert(m.clip == SNOW_ARROW);
    i.secondary = true;
    tick_at(&m, &i, 50, 0, 0);
    assert(m.clip == SNOW_CONTEXT);
    i.secondary = false;
    tick_at(&m, &i, 50, 0, 0);
    assert(m.clip == SNOW_CONTEXT);
    i.primary = true;
    tick_at(&m, &i, 50, 0, 0);
    rest(&m, &i, 120);
    assert(m.clip == SNOW_GRAB);
    tick_at(&m, &i, 50, 10, 3);
    assert(m.clip == SNOW_GRABBING);
    i.role = SNOW_UNAVAILABLE;
    tick_at(&m, &i, 50, 2, 0);
    assert(m.clip == SNOW_NO_DROP);
    i.role = SNOW_EW;
    tick_at(&m, &i, 50, 9, 0);
    assert(m.clip == SNOW_EW);
    i.primary = false;
    tick_at(&m, &i, 50, 0, 0);
    assert(m.clip == SNOW_PERSON);
    rest(&m, &i, duration(SNOW_PERSON));
    assert(m.clip == SNOW_EW);
    /* Wake from suspension with the button down, release without a new click. */
    i.primary = true;
    tick_at(&m, &i, 800, 12, 0);
    i.primary = false;
    tick_at(&m, &i, 50, 0, 0);
    assert(m.clip == SNOW_EW);
}

static void idle(void) {
    Input i = pointer(1.);
    Motion m = {0};
    step(&m, i);
    i.role = SNOW_TEXT;
    rest(&m, &i, 6049);
    assert(m.clip == SNOW_TEXT);
    tick_at(&m, &i, 1, 0, 0);
    Clip order[] = {SNOW_CURIOUS, SNOW_INSPECT, SNOW_SING, SNOW_DANCE, SNOW_ARROW};
    for (unsigned j = 0; j < sizeof(order)/sizeof(*order); ++j) {
        assert(m.clip == order[j] && frame_at(&m) == 0);
        rest(&m, &i, duration(order[j]));
    }
    assert(m.clip == SNOW_NAP);
    rest(&m, &i, duration(SNOW_NAP) * 3);
    assert(m.clip == SNOW_NAP);
    tick_at(&m, &i, 50, 0, -12);
    assert(m.clip == SNOW_WALK);
    rest(&m, &i, 150);
    assert(m.clip == SNOW_TEXT);
}

static void edges(void) {
    Follow f = {0};
    Input i = pointer(2.);
    i.x = -2; i.y = -50;
    follow(&f, i, 144, -1920, -1080, 0, 0);
    assert(f.left && f.above && f.x == -166 && f.y == -214);
    for (int y = -1090; y < 11; y += 103) {
        for (int x = -1930; x < 11; x += 57) {
            i.x = x; i.y = y; i.now += 16;
            follow(&f, i, 144, -1920, -1080, 0, 0);
            assert(f.x >= -1920 && f.x <= -144 && f.y >= -1080 && f.y <= -144);
        }
    }
    i.x = 10; i.y = 10; i.now += 16;
    f.ready = false;
    follow(&f, i, 144, 0, 0, 1920, 1010);
    assert(!f.left && !f.above && f.x == 30 && f.y == 30);
}

int main(void) {
    const int rates[] = {20, 30, 60, 90, 120};
    const double scales[] = {1, 1.25, 1.5, 2, 3};
    for (unsigned h = 0; h < sizeof(rates)/sizeof(*rates); ++h)
        for (unsigned s = 0; s < sizeof(scales)/sizeof(*scales); ++s)
            for (int d = -1; d <= 1; d += 2) locomotion(rates[h], scales[s], d);
    footfall();
    interaction();
    idle();
    edges();
    puts("Companion: 50 motion cases, 170 gait transitions, taps, drag, resume, idle cycle and monitor bounds passed.");
    return 0;
}
