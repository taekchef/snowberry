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
    tick_at(&m, &i, 50, -12, 0);
    assert(m.clip == SNOW_WALK);
    rest(&m, &i, 150);
    assert(m.clip == SNOW_TEXT);
    tick_at(&m, &i, 50, 0, -12);
    assert(m.clip == SNOW_RISE);
}

static void idle_variety(void) {
    Input i = pointer(1.);
    Motion m = {0};
    step(&m, i);
    for (unsigned visit=0; visit<2*IDLE_SETS; ++visit) {
        unsigned set = visit % IDLE_SETS;
        assert(!m.idling && m.idle_set == set);
        rest(&m, &i, 6000);
        unsigned idle_ms = 6000;
        for (unsigned n=0; n<5; ++n) {
            Clip clip = idle_sets[set][n];
            assert(m.idling && m.idle_set == set && m.clip == clip);
            assert(frame_at(&m) == 0);
            rest(&m, &i, duration(clip));
            idle_ms += duration(clip);
        }
        if (idle_ms < 19800) {
            assert(m.clip == SNOW_ARROW);
            rest(&m, &i, 19800-idle_ms);
        }
        assert(m.clip == SNOW_NAP);
        rest(&m, &i, 65000);
        assert(m.clip == SNOW_NAP && m.idle_set == set);
        tick_at(&m, &i, 16, 12, 0);
    }
    for (Clip id=SNOW_SHIVER; id<SNOW_COUNT; ++id) {
        m=(Motion){0};
        step(&m, i);
        play_once(&m, id, i.now);
        rest(&m, &i, duration(id)-1);
        assert(m.clip==id && frame_at(&m)+1==clips[id].frames);
        rest(&m, &i, 1);
        assert(m.clip==SNOW_ARROW);
    }
}

/* Travel in exact screen pixels, distributing rounding errors across each
 * stroke. Direction and amplitude are expressed in logical coordinates. */
static void strokes(Motion *m, Input *i, bool vertical, int signed_span, unsigned count,
                    unsigned ticks, unsigned hz) {
    Millis start = i->now;
    for (unsigned n=0; n<count; ++n) {
        int p = 0;
        for (unsigned k=1; k<=ticks; ++k) {
            int q = (int)lround(signed_span*i->scale*k/ticks);
            Millis at = start + (Millis)lround((n*ticks+k)*1000./hz);
            tick_at(m, i, (unsigned)(at-i->now), vertical ? 0 : q-p, vertical ? q-p : 0);
            p = q;
        }
        signed_span = -signed_span;
    }
}

static void shakes(void) {
    assert(duration(SNOW_SHIVER)==2400);
    const unsigned rates[]={20,30,60,90,120};
    const double scales[]={1.,1.25,1.5,2.,3.};
    for (unsigned h=0; h<5; ++h)
    for (unsigned s=0; s<5; ++s)
    for (int vertical=0; vertical<=1; ++vertical)
    for (int sign=-1; sign<=1; sign+=2)
    for (int span=24; span<=72; span+=48) {
        Motion m={0};
        Input i=pointer(scales[s]);
        step(&m,i);
        rest(&m,&i,1000);
        strokes(&m,&i,vertical,sign*span,4,(unsigned)lround(rates[h]*7./60.),rates[h]);
        assert(m.shake.pending && m.clip!=SNOW_SHIVER);
        tick_at(&m,&i,86,0,0);
        assert(m.clip!=SNOW_BRAKE && m.clip!=SNOW_LAND && m.clip!=SNOW_SHIVER);
        tick_at(&m,&i,3,0,0);
        assert(m.clip!=SNOW_SHIVER);
        tick_at(&m,&i,1,0,0);
        assert(m.shake.cooldown==i.now+4000);
        for (unsigned n=0; n<48; ++n) {
            assert(m.clip==SNOW_SHIVER && frame_at(&m)==n && !mirror(&m));
            tick_at(&m,&i,50,0,0);
        }
        assert(m.clip==SNOW_ARROW);
        rest(&m,&i,720);
        assert(m.clip==SNOW_ARROW);
    }

    /* Qualifying motion may already be faster than the normal brake.
     * Up to four DIPs of residual travel are harmless. */
    for (int vertical=0;vertical<=1;++vertical) {
        Motion m={0};
        Input i=pointer(1.);
        step(&m,i);
        strokes(&m,&i,vertical,120,4,6,60);
        assert(m.running);
        for (int n=0;n<4;++n) tick_at(&m,&i,20,vertical ? 1 : 0,vertical ? 0 : 1);
        tick_at(&m,&i,10,0,0);
        assert(m.clip==SNOW_SHIVER);
        Millis trigger=i.now;
        rest(&m,&i,175);
        tick_at(&m,&i,16,11,0);
        assert(m.clip==SNOW_SHIVER);
        tick_at(&m,&i,16,1,0);
        assert(gait(m.clip));
        strokes(&m,&i,vertical,72,4,7,60);
        rest(&m,&i,330);
        assert(m.clip!=SNOW_SHIVER && m.shake.cooldown==trigger+4000);
        rest(&m,&i,(unsigned)(trigger+4000-i.now));
        strokes(&m,&i,vertical,-72,4,7,60);
        rest(&m,&i,90);
        assert(m.clip==SNOW_SHIVER);
        i.primary=!vertical;
        i.secondary=vertical;
        tick_at(&m,&i,15,0,0);
        assert(m.clip==(vertical ? SNOW_CONTEXT : SNOW_ARROW));
        i.primary=i.secondary=false;
        tick_at(&m,&i,15,0,0);
        assert(m.clip==(vertical ? SNOW_CONTEXT : SNOW_JOY));
    }

    for (int vertical=0;vertical<=1;++vertical)
    for (int test=0;test<13;++test) {
        Motion m={0};
        Input i=pointer(1.);
        step(&m,i);
        switch(test) {
        case 0: strokes(&m,&i,vertical,6,8,4,60); break;
        case 1: strokes(&m,&i,vertical,23,4,7,60); break;
        case 2: strokes(&m,&i,vertical,72,4,20,60); break;
        case 3: strokes(&m,&i,vertical,72,2,7,60); break;
        case 4: strokes(&m,&i,vertical,400,1,20,60); break;
        case 5: case 6:
            i.primary=test==5;
            i.secondary=test==6;
            tick_at(&m,&i,16,0,0);
            strokes(&m,&i,vertical,72,4,7,60);
            i.primary=i.secondary=false;
            tick_at(&m,&i,16,0,0);
            break;
        case 7:
            strokes(&m,&i,vertical,72,4,7,60);
            i.primary=true; tick_at(&m,&i,40,0,0);
            i.primary=false; tick_at(&m,&i,40,0,0);
            assert(m.clip==SNOW_JOY);
            break;
        case 8:
            strokes(&m,&i,vertical,72,4,7,60);
            tick_at(&m,&i,16,0,920);
            break;
        case 9:
            strokes(&m,&i,vertical,72,4,7,60);
            m.ready=false;
            break;
        case 10:
            strokes(&m,&i,vertical,72,2,7,60);
            rest(&m,&i,265);
            strokes(&m,&i,vertical,72,2,7,60);
            break;
        case 11:
            strokes(&m,&i,vertical,72,4,7,60);
            i.scale=2;
            break;
        case 12:
            strokes(&m,&i,vertical,72,4,7,60);
            tick_at(&m,&i,510,0,0);
            break;
        }
        for(int j=0;j<60;++j) {
            tick_at(&m,&i,17,0,0);
            assert(m.clip!=SNOW_SHIVER && m.shake.cooldown==0);
        }
    }
    for(int radius=10;radius<=110;radius+=2) {
        Input i=pointer(1.);
        Motion m={0};
        int px=radius,py=0;
        step(&m,i);
        for(int n=1;n<=64;++n) {
            double a=n*6.283185307179586/16.;
            int x=(int)lround(radius*cos(a)), y=(int)lround(radius*sin(a));
            tick_at(&m,&i,16,x-px,y-py);
            px=x;py=y;
        }
        rest(&m,&i,350);
        assert(m.clip!=SNOW_SHIVER && !m.shake.cooldown);
    }
    for (int excess=0;excess<=1;++excess) {
        Input i=pointer(1.);
        Motion m={0};
        step(&m,i);
        for(int n=0;n<4;++n)
            tick_at(&m,&i,187+n%2+(n==3 ? excess : 0),n%2 ? -72 : 72,0);
        rest(&m,&i,90);
        assert((m.clip==SNOW_SHIVER)==!excess);
    }
}

/* Trace a tilted starting phase, so the start and final sample are on
 * moving arcs. Exercise a slow heart's two cusps at high sample rates. */
static void draw(Motion *m, Input *i, Clip shape, bool reverse, int count, int hz, double size) {
    Millis start = i->now;
    int last_x = 0, last_y = 0;
    for (int j = 0; j <= count; ++j) {
        double t = (reverse ? count-j : j)/(double)count;
        double a = 6.283185307179586*(t+.22);
        double x = cos(a), y = sin(a);
        if (shape == SNOW_LOVE) {
            x = sin(a)*sin(a)*sin(a);
            y = (-13*cos(a)+5*cos(2*a)+2*cos(3*a)+cos(4*a))/16;
        } else if (shape == SNOW_YAWN) {
            int k = (int)fmin(2, 3*t);
            x = 2*(3*t-k)-1;
            y = k == 0 ? -1 : k == 1 ? x : 1;
            if (k == 1) x = -x;
        }
        int px = (int)lround(size*i->scale*x);
        int py = (int)lround(size*1.2*i->scale*y);
        if (j) {
            Millis at = start+(Millis)lround(1000.*j/hz);
            tick_at(m, i, (unsigned)(at-i->now), px-last_x, py-last_y);
            assert(!gesture_clip(m->clip));
        }
        last_x = px;
        last_y = py;
    }
}

static void erased(const Motion *m) {
    assert(!m->trace.count && !m->trace.pending && !m->trace.discarded);
    assert(!m->trace.current.x && !m->trace.current.y);
    for (unsigned j = 0; j < TRACE_CAPACITY; ++j)
        assert(!m->trace.points[j].x && !m->trace.points[j].y);
    assert(!m->shake.x.count && !m->shake.y.count);
}

static void drawings(void) {
    const int hz[] = {30, 60, 90, 120}, samples[] = {24, 60, 207, 276};
    const double scale[] = {1, 1.25, 1.5, 2, 3};
    const Clip shape[] = {SNOW_SPARKLE, SNOW_LOVE, SNOW_YAWN};
    for (unsigned s = 0; s < 5; ++s)
    for (unsigned h = 0; h < 4; ++h)
    for (unsigned kind = 0; kind < 3; ++kind)
    for (int reverse = 0; reverse <= (kind != 2); ++reverse) {
        Input i = pointer(scale[s]);
        Motion m = {0};
        step(&m, i);
        draw(&m, &i, shape[kind], reverse, samples[h], hz[h], h >= 2 ? 55 : 118);
        assert(m.trace.count && m.trace.count <= TRACE_CAPACITY);
        assert(m.trace.points[0].x == 0 && m.trace.points[0].y == 0);
        rest(&m, &i, 86);
        assert(m.trace.pending && m.clip != SNOW_BRAKE && m.clip != SNOW_LAND);
        rest(&m, &i, 43);
        assert(!gesture_clip(m.clip));
        tick_at(&m, &i, 1, 0, 0);
        assert(m.clip == shape[kind] && m.shake.cooldown == i.now+4000);
        erased(&m);
        for (unsigned j = 0; j < clips[shape[kind]].frames; ++j) {
            assert(m.clip == shape[kind] && frame_at(&m) == j && !mirror(&m));
            tick_at(&m, &i, 50, 0, 0);
        }
        assert(m.clip == SNOW_ARROW);
        strokes(&m, &i, true, 72, 4, 7, 60);
        rest(&m, &i, 180);
        assert(!gesture_clip(m.clip));
    }

    for (int mode = 0; mode < 11; ++mode) {
        Input i = pointer(1);
        Motion m = {0};
        step(&m, i);
        i.primary = mode == 1;
        i.secondary = mode == 2;
        draw(&m, &i, mode == 0 ? SNOW_YAWN : SNOW_SPARKLE, true,
             mode == 4 ? 360 : 60, 60, mode == 3 ? 22 : 75);
        if (mode == 5) tick_at(&m, &i, 15, 161, 0);
        if (mode == 6) tick_at(&m, &i, 251, 0, 0);
        if (mode == 7) m.ready = false;
        if (mode == 8) clear_gestures(&m);
        if (mode == 9) i.primary = true;
        if (mode == 10) i.scale = 1.5;
        rest(&m, &i, 320);
        assert(!m.shake.cooldown && !gesture_clip(m.clip));
        erased(&m);
    }
    /* Exercise decimation, interruption and the shared cooldown. */
    for (int button = 0; button < 2; ++button) {
        Input i = pointer(1);
        Motion m = {0};
        step(&m, i);
        draw(&m, &i, SNOW_SPARKLE, false, 276, 120, 233);
        assert(m.trace.count < 200 && m.trace.count > 120);
        rest(&m, &i, 130);
        assert(m.clip == SNOW_SPARKLE);
        tick_at(&m, &i, 16, 11, 0);
        assert(m.clip == SNOW_SPARKLE);
        i.primary = button;
        tick_at(&m, &i, 16, button ? 0 : 1, 0);
        assert(!gesture_clip(m.clip));
        i.primary = false;
        tick_at(&m, &i, 16, 0, 0);
        draw(&m, &i, SNOW_LOVE, false, 60, 60, 85);
        rest(&m, &i, 130);
        assert(!gesture_clip(m.clip));
        erased(&m);
    }
}

static void quiet_pointer(void) {
    const double scales[] = {1., 1.25, 1.5, 2., 3.};
    for (unsigned s=0; s<sizeof(scales)/sizeof(*scales); ++s) {
        Input i=pointer(scales[s]);
        Motion m={0};
        step(&m,i);
        for (int n=0; n<10; ++n) tick_at(&m,&i,16,0,-4);
        assert(m.clip==SNOW_RISE);
        /* A steady pointer may alternate between adjacent pixels after a
         * real move. A previous heading must not keep the feet in motion. */
        for (int n=0; n<400; ++n) {
            tick_at(&m,&i,16,n%2 ? -1 : 1,0);
            if (n>=15 && n<364) assert(m.clip==SNOW_ARROW);
        }
        assert(m.clip==SNOW_CURIOUS);
        for (int n=0; n<25; ++n) tick_at(&m,&i,16,0,(int)ceil(i.scale));
        assert(m.clip==SNOW_DIVE);
        /* The same tiny jitter during a suspended drag is not a release. */
        i.primary=true;
        tick_at(&m,&i,16,0,0);
        tick_at(&m,&i,16,0,(int)ceil(32*i.scale));
        for (int n=0; n<32; ++n) {
            tick_at(&m,&i,16,n%2 ? -1 : 1,0);
            assert(m.clip==SNOW_TUG);
        }
        i.primary=false;
        tick_at(&m,&i,16,0,0);
        assert(m.clip==SNOW_LAND);
    }
}

static void directions(void) {
    struct Case { int x, y; Clip clip; bool flip; };
    const struct Case dirs[] = {
        {-5,0,SNOW_WALK,false}, {5,0,SNOW_WALK,true},
        {0,-5,SNOW_RISE,false}, {0,5,SNOW_DIVE,false},
        {-5,-5,SNOW_CLIMB,false}, {5,-5,SNOW_CLIMB,true},
        {-5,5,SNOW_GLIDE,false}, {5,5,SNOW_GLIDE,true}
    };
    for (unsigned j = 0; j < sizeof(dirs)/sizeof(*dirs); ++j) {
        Input i = pointer(1.);
        Motion m = {0};
        struct Case d = dirs[j];
        step(&m,i);
        for (int n = 0; n < 15; ++n) tick_at(&m,&i,20,d.x,d.y);
        assert(m.clip == d.clip && mirror(&m) == d.flip);
        for (int n = 0; n < 15; ++n) tick_at(&m,&i,20,5*d.x,5*d.y);
        assert(m.running && mirror(&m) == d.flip);
        assert(m.clip == (d.y ? d.clip : SNOW_RUN));
        rest(&m,&i,86);
        assert(m.clip == (d.x ? SNOW_BRAKE : SNOW_LAND));
        assert(mirror(&m) == d.flip);
        /* A one-pixel tremor must not turn around a parked brake. */
        tick_at(&m,&i,17,d.flip ? -1 : 1,0);
        assert(m.clip == (d.x ? SNOW_BRAKE : SNOW_LAND) && mirror(&m) == d.flip);
    }
    assert(sector(HEADING_NONE,1000,414)==HORIZONTAL);
    assert(sector(HEADING_NONE,1000,415)==DIAGONAL);
    assert(sector(HEADING_NONE,414,1000)==VERTICAL);
    assert(sector(HEADING_NONE,415,1000)==DIAGONAL);
    assert(sector(HORIZONTAL,100,50)==HORIZONTAL);
    assert(sector(VERTICAL,50,100)==VERTICAL);
    assert(sector(DIAGONAL,40,100)==DIAGONAL);
    assert(sector(DIAGONAL,100,40)==DIAGONAL);
    Input i = pointer(1.);
    Motion m = {0};
    step(&m,i);
    tick_at(&m,&i,16,0,-3);
    for (int j = 0; j < 90; ++j) {
        tick_at(&m,&i,16,j%2 ? -1 : 1,-2);
        assert(m.clip == SNOW_RISE);
    }
    /* Exercise cross-octant transitions with nonzero phase and no pauses. */
    unsigned crossed = 0;
    for (unsigned k = 0; k < 8; ++k) {
        struct Case d = dirs[k];
        for (int n = 0; n < 18; ++n) {
            Clip prior = m.clip;
            Millis cycle = duration(prior), age = m.at+17-m.since;
            tick_at(&m,&i,17,d.x,d.y);
            if (prior != m.clip) {
                assert(gait(prior) && gait(m.clip));
                assert(m.at-m.since == (age%cycle)*duration(m.clip)/cycle);
                ++crossed;
            }
        }
        assert(m.clip == d.clip);
    }
    assert(crossed >= 5);
}

static void turns(void) {
    for (int sign=-1; sign<=1; sign+=2) {
        Input i=pointer(2.);
        Motion m={0};
        step(&m,i);
        tick_at(&m,&i,17,-10*sign,0);
        rest(&m,&i,150);
        /* The first visible frame can arrive before three horizontal DIP. */
        tick_at(&m,&i,17,5*sign,-5);
        assert(m.clip==SNOW_CLIMB && mirror(&m)==(sign>0));
        rest(&m,&i,150);
        tick_at(&m,&i,17,-5*sign,5);
        assert(m.clip==SNOW_GLIDE && mirror(&m)==(sign<0));

        /* A sharp corner should turn and change gait together. */
        for (int n=0;n<12;++n) tick_at(&m,&i,17,-10*sign,10);
        const int tail[]={4,3,3,2,2,1,1,1,1,0};
        for (unsigned n=0;n<sizeof(tail)/sizeof(*tail);++n)
            tick_at(&m,&i,17,-2*tail[n]*sign,2*tail[n]);
        tick_at(&m,&i,17,10*sign,0);
        assert(m.clip==SNOW_GLIDE && mirror(&m)==(sign<0));
        tick_at(&m,&i,17,26*sign,0);
        assert(m.clip==SNOW_GLIDE && mirror(&m)==(sign<0));
        tick_at(&m,&i,17,42*sign,0);
        assert(m.clip==SNOW_RUN && mirror(&m)==(sign>0));
    }
}

static void steady_vertical(void) {
    const int rates[]={60,120,144,240};
    const double scales[]={1.,1.25,2.};
    const int wobble[]={1,-1,1,-1,0,-1,1,0,1,0,-1,-1,1,0,1,-1};
    for (unsigned k=0;k<4;++k) {
        for (unsigned d=0;d<3;++d) {
            for (int sign=-1;sign<=1;sign+=2) {
                for (int speed=48;speed<=72;speed+=12) {
                    Input i=pointer(scales[d]);
                    Motion m={0};
                    step(&m,i);
                    bool moving=false;
                    for (int n=1;n<=rates[k]*2;++n) {
                        double t=(double)n/rates[k];
                        i.now=1000+(Millis)lround(t*1000);
                        i.x=-800+wobble[n%16];
                        i.y=100+sign*(int)lround(t*speed*i.scale);
                        step(&m,i);
                        if (!moving && t<.2 && m.clip==SNOW_ARROW) continue;
                        assert(m.clip==(sign>0?SNOW_DIVE:SNOW_RISE));
                        moving=true;
                    }
                }
            }
        }
    }
}

static double measured_rate(int dx, int dy, Clip id) {
    Input i = pointer(1.);
    Motion m = {0};
    step(&m,i);
    for (int n=0;n<40;++n) tick_at(&m,&i,20,dx,dy);
    Millis elapsed=0;
    for (int n=0;n<100;++n) {
        Millis prior=m.at-m.since;
        tick_at(&m,&i,20,dx,dy);
        assert(m.clip==id);
        elapsed += (m.at-m.since+duration(id)-prior)%duration(id);
    }
    double expected=cadence(id,hypot(dx,dy)*50);
    assert(fabs(elapsed/2000.-expected)<.002);
    return elapsed/2000.;
}

static void pace(void) {
    assert(measured_rate(2,0,SNOW_WALK)<measured_rate(10,0,SNOW_WALK));
    assert(measured_rate(16,0,SNOW_RUN)<measured_rate(32,0,SNOW_RUN));
    assert(measured_rate(0,-3,SNOW_RISE)<measured_rate(0,-23,SNOW_RISE));
    assert(measured_rate(3,3,SNOW_GLIDE)<measured_rate(18,18,SNOW_GLIDE));
    const Sensitivity levels[] = {SPEED_RELAXED,SPEED_NORMAL,SPEED_SENSITIVE};
    for (unsigned n=0;n<3;++n) {
        Input i = pointer(1.);
        Motion m = {0};
        i.sensitivity = levels[n];
        step(&m,i);
        /* 600 and 800 DIP/s cross the sensitive and normal thresholds. */
        for (int j=0;j<25;++j) tick_at(&m,&i,20,12,0);
        assert(m.running==(levels[n]==SPEED_SENSITIVE));
        for (int j=0;j<25;++j) tick_at(&m,&i,20,16,0);
        assert(m.running==(levels[n]!=SPEED_RELAXED));
        for (int j=0;j<25;++j) tick_at(&m,&i,20,20,0);
        assert(m.running);
        /* Slowing to 500 and then 400 tests the distinct exit speeds. */
        for (int j=0;j<25;++j) tick_at(&m,&i,20,10,0);
        assert(m.running==(levels[n]!=SPEED_RELAXED));
        for (int j=0;j<25;++j) tick_at(&m,&i,20,8,0);
        assert(m.running==(levels[n]==SPEED_SENSITIVE));
        for (int j=0;j<25;++j) tick_at(&m,&i,20,4,0);
        assert(!m.running);
        rest(&m,&i,100);
        assert(m.clip==SNOW_ARROW);
    }
}

static void pulls(void) {
    for (int direction=-1;direction<=1;direction+=2) {
        Input i=pointer(2.);
        Motion m={0};
        step(&m,i);
        i.primary=true;
        tick_at(&m,&i,20,0,0);
        rest(&m,&i,120);
        assert(m.clip==SNOW_GRAB);
        tick_at(&m,&i,100,14*direction,0);
        assert(m.clip==SNOW_GRABBING);
        tick_at(&m,&i,150,33*direction,0);
        assert(m.clip==SNOW_GRABBING);
        tick_at(&m,&i,10,direction,0);
        assert(m.clip==SNOW_TUG && mirror(&m)==(direction>0));
        rest(&m,&i,300);
        assert(m.clip==SNOW_TUG);
        tick_at(&m,&i,100,-20*direction,0);
        assert(m.clip==SNOW_TUG && mirror(&m)==(direction<0));
        i.primary=false;
        tick_at(&m,&i,16,0,0);
        for (unsigned n=0;n<clips[SNOW_LAND].frames;++n) {
            assert(m.clip==SNOW_LAND && frame_at(&m)==n);
            tick_at(&m,&i,50,0,0);
        }
        assert(m.clip==SNOW_ARROW);
        i.primary=true;
        tick_at(&m,&i,16,0,0);
        tick_at(&m,&i,16,38*direction,0); /* Only 19 logical px, but fast. */
        assert(m.clip==SNOW_TUG);
    }
    const Clip roles[]={SNOW_TEXT,SNOW_PRECISION,SNOW_MOVE,SNOW_EW,SNOW_NS,SNOW_NWSE,
                        SNOW_NESW,SNOW_ZOOM_IN,SNOW_ZOOM_OUT,SNOW_PEN,SNOW_COL,SNOW_ROW};
    for (unsigned j=0;j<sizeof(roles)/sizeof(*roles);++j) {
        Input i=pointer(1.);
        Motion m={0};
        i.role=roles[j];
        step(&m,i);
        i.primary=true;
        tick_at(&m,&i,16,0,0);
        i.role=SNOW_ARROW;
        tick_at(&m,&i,16,44,22);
        assert(m.clip==roles[j] && !m.tugging);
        i.primary=false;
        tick_at(&m,&i,16,0,0);
        assert(m.clip==SNOW_PERSON);
    }
}

static void swing_turns(void) {
    unsigned count=clips[SNOW_TUG].frames;
    assert(count==24);
    for (int sign=-1;sign<=1;sign+=2) {
        for (unsigned n=0;n<count;++n) {
            Input i=pointer(1.);
            Motion m={0};
            step(&m,i);
            i.primary=true;
            tick_at(&m,&i,16,0,0);
            tick_at(&m,&i,16,40*sign,0);
            Millis since=m.since;
            rest(&m,&i,duration(SNOW_TUG)+n*FRAME_MS);
            assert(m.clip==SNOW_TUG && mirror(&m)==(sign>0) && frame_at(&m)==n);
            tick_at(&m,&i,9,-40*sign,0);
            assert(m.since==since && mirror(&m)==(sign<0) && frame_at(&m)==(n+count/2)%count);
            tick_at(&m,&i,9,40*sign,0);
            assert(m.since==since && mirror(&m)==(sign>0) && frame_at(&m)==n);
            tick_at(&m,&i,FRAME_MS-18,0,0);
            assert(m.since==since && frame_at(&m)==(n+1)%count);
            i.primary=false;
            tick_at(&m,&i,16,0,0);
            assert(m.clip==SNOW_LAND && frame_at(&m)==0 && !mirror(&m));
        }
    }
}

static void suspended(Input i, int edge) {
    Follow f={0};
    i.x=-950;
    i.y=-620;
    follow(&f,i,SNOW_RISE,edge,-1920,-1080,0,0);
    double start=f.x;
    i.now+=16;
    follow(&f,i,SNOW_LAND,edge,-1920,-1080,0,0);
    assert(f.x==start && !f.hanging);
    for(int n=0;n<40;++n) {
        i.now+=16;
        double previous=f.x;
        follow(&f,i,SNOW_TUG,edge,-1920,-1080,0,0);
        assert(f.x<=previous && f.x>=i.x-edge*.5);
        assert(previous-f.x<edge*.25);
        assert(f.y>i.y);
    }
    assert(fabs(f.x+edge*.5-i.x)<.1 && f.hanging);
    assert(fabs(f.y-i.y-i.padding-10*i.scale)<.6);
    for(unsigned n=0;n<duration(SNOW_LAND);n+=16) {
        i.now+=16;
        follow(&f,i,SNOW_LAND,edge,-1920,-1080,0,0);
        assert(f.hanging && fabs(f.x+edge*.5-i.x)<.1);
    }
    for(int n=0;n<40;++n) {
        i.now+=16;
        double previous=f.x;
        follow(&f,i,SNOW_ARROW,edge,-1920,-1080,0,0);
        assert(!f.hanging && f.x>=previous && f.x<=start);
        assert(f.x-previous<edge*.25);
    }
    assert(fabs(f.x-start)<.1);
    for(int n=0;n<100;++n) {
        i.x=-1800+17*n;
        i.y=-1045+10*n;
        i.now+=16;
        follow(&f,i,SNOW_TUG,edge,-1920,-1080,0,0);
        assert(f.x>=-1920 && f.x<=-edge && f.y>=-1080 && f.y<=-edge);
        assert(i.x<f.x || i.y<f.y || i.x>f.x+edge || i.y>f.y+edge);
        if(f.weight==1. && i.x<-edge/2 && i.x>-1920+edge/2)
            assert(fabs(f.x+edge*.5-i.x)<=edge*.25);
    }
    i.y=-1;
    i.now+=16;
    follow(&f,i,SNOW_LAND,edge,-1920,-1080,0,0);
    assert(f.above && f.y+edge<i.y);
}

/* Replay the actual press, tug and release on the way to both bottom
 * corners and straight down. At 120 Hz add a one-pixel tremor across
 * the midline to verify that a turn never switches shoulders halfway. */
static void bottom_turn(Input i, int edge, int dir, int speed, int hz, int stop) {
    int width=(int)lround(1366*i.scale), height=(int)lround(768*i.scale);
    int left=hz==60?0:-width, top=hz==60?0:-height;
    int right=left+width, bottom=top+height;
    int end=dir>0?right-1:dir<0?left:left+width/2;
    int stride=(int)lround(speed*i.scale*60/hz);
    int distance=(int)fmax(240*i.scale, 2*edge+16*stride);
    int drag=(distance-stop+stride-1)/stride;
    bool on_switch=dir==1 && stop==edge+i.padding-2;
    int release=on_switch?drag:drag+1;
    Millis frame_ms=(1000+hz-1)/hz;
    Motion m={0};
    Follow f={0};
    Millis released=0;
    int shoulder=0;
    bool below=false, landed=false;
    for(int n=-1;n<drag+2*hz;++n) {
        int room=(int)fmax(stop, distance-stride*(n>0?n:0));
        int old_x=i.x, old_y=i.y;
        i.now=1000+(Millis)lround((n+1)*1000./hz);
        i.primary=n>=0 && n<release;
        i.x=end-dir*room;
        if(!dir && hz==120 && n>=0 && n<drag) i.x+=n%2?1:-1;
        i.y=bottom-1-room;
        step(&m,i);
        double x=f.x, y=f.y;
        follow(&f,i,m.clip,edge,left,top,right,bottom);
        /* present() rounds the top-left corner before drawing the HWND. */
        int px=(int)lround(f.x), py=(int)lround(f.y);
        assert(px>=left && px+edge<=right && py>=top && py+edge<=bottom);
        assert(i.x<px || i.x>px+edge || i.y<py || i.y>py+edge);
        if(m.clip==SNOW_TUG && py>i.y) below=true;
        if(f.hanging && room<=1.5*edge+i.padding) {
            double travel=hypot(f.x-x,f.y-y);
            double pointer_travel=hypot(i.x-old_x,i.y-old_y);
            assert(travel<=.25*edge+(speed>2?pointer_travel:0.));
            if(i.y>=py && i.y<=py+edge) {
                int side=px>i.x?1:-1;
                assert(!shoulder || shoulder==side);
                assert(!dir || side==-dir);
                shoulder=side;
            }
        }
        if(on_switch && n==release-1) assert(!f.left);
        if(on_switch && n==release) assert(f.left);
        if(n==release) released=i.now;
        if(released && i.now-released<duration(SNOW_LAND)) {
            assert(m.clip==SNOW_LAND && f.hanging);
            if(i.now-released+frame_ms>=duration(SNOW_LAND)) {
                assert(f.above && py+edge<i.y);
                assert(fabs(f.x-bounded(i.x-edge*.5,left,right-edge))<1.);
                landed=true;
            }
        }
    }
    assert(below && shoulder && landed && !f.hanging && m.clip==SNOW_ARROW);
    assert(fabs(f.x-(i.x+(dir>0?-edge-i.padding:i.padding)))<1.);
}

/* Press close to the bottom before the sweep has time to finish. At 60 Hz
 * the 24 px lift used to send her a full width sideways in a single tick. */
static void late_tugs(void) {
    const struct Path { int x, y, dx, dy, wait, drag; bool ease; } paths[] = {
        {850,680, 0,2,8,60,true}, {850,680,0,2,0,60,true},
        {850,680, 0,2,8,19,true}, /* Release partway through the turn. */
        {850,690,-3,3,8,40,true}, {850,690, 3,3,8,40,true},
        {1255,675,2,3,8,40,true}, {1273,672,-2,3,8,40,false},
        {1261,677,3,2,8,40,false},
        {1273,672,-2,3,8,6,false} /* Release just before lift-off. */
    };
    const int edge=64, right=1366, bottom=768;
    for(unsigned k=0;k<sizeof(paths)/sizeof(*paths);++k) {
        const struct Path p=paths[k];
        Motion m={0};
        Follow f={0};
        Input i=pointer(1.);
        i.padding=tool_padding(18,edge,1,STANDARD_GAP);
        int release=2+p.wait+p.drag;
        Millis released=0;
        double travel=0;
        bool hugged=false, lifted=false;
        for(int n=0;n<=release+180;++n) {
            i.now=1000+(Millis)lround(n*1000./60);
            i.primary=n>0 && n<release;
            if(i.primary && n>1+p.wait)
                travel+=p.ease?fmin(1.,(n-1-p.wait)/9.):1.;
            i.x=(int)fmin(right-1,p.x+lround(p.dx*travel));
            i.y=(int)fmin(bottom-1,p.y+lround(p.dy*travel));
            step(&m,i);
            double x=f.x, y=f.y;
            follow(&f,i,m.clip,edge,0,0,right,bottom);
            int px=(int)lround(f.x), py=(int)lround(f.y);
            assert(px>=0 && px+edge<=right && py>=0 && py+edge<=bottom);
            assert(i.x<px || i.x>px+edge || i.y<py || i.y>py+edge);
            if(n) assert(hypot(f.x-x,f.y-y)<=edge*.25);
            if(m.clip==SNOW_GRABBING) hugged=true;
            if(m.clip==SNOW_TUG) lifted=true;
            if(n==release) {
                released=i.now;
                assert(lifted==(hypot(i.x-p.x,i.y-p.y)>=24));
            }
            Clip ending=lifted?SNOW_LAND:SNOW_PERSON;
            if(released && i.now-released<duration(ending))
                assert(m.clip==ending && f.hanging==lifted);
        }
        assert(hugged && m.clip==SNOW_ARROW && !f.hanging);
        assert(f.left==(i.x+edge+i.padding>right));
        assert(lround(f.x)==i.x+(f.left?-edge-i.padding:i.padding));
        assert(lround(f.y)==i.y-edge-i.padding);
    }
}

/* Follow an unpressed pointer to the bottom-right corner and back along
 * the bottom edge, the right edge or the diagonal. Hold still at each end
 * to catch a late jump after a fast approach. */
static void corner_trip(Input i, int edge, int dx, int dy, int speed) {
    Motion m={0};
    Follow f={0};
    int width=(int)lround(1366*i.scale), height=(int)lround(768*i.scale);
    int right=speed==2?width:0, bottom=speed==2?height:0;
    int stride=(int)lround(speed*i.scale), distance=(int)lround(320*i.scale);
    int steps=(distance+stride-1)/stride;
    for(int n=0;n<=2*steps+120;++n) {
        int room=(int)bounded((double)(steps-n)*stride,0.,distance);
        if(n>steps+60) room=(int)fmin(distance,(n-steps-60)*stride);
        int old_x=i.x, old_y=i.y;
        i.now=1000+(Millis)lround(n*1000./60.);
        i.x=right-1-dx*room;
        i.y=bottom-1-dy*room;
        step(&m,i);
        double x=f.x, y=f.y;
        follow(&f,i,m.clip,edge,right-width,bottom-height,right,bottom);
        assert(!f.hanging);
        int px=(int)lround(f.x), py=(int)lround(f.y);
        assert(px>=right-width && px+edge<=right && py>=bottom-height && py+edge<=bottom);
        assert(i.x<px || i.x>px+edge || i.y<py || i.y>py+edge);
        if(n) {
            double travel=hypot(f.x-x,f.y-y);
            double pointer_travel=hypot(i.x-old_x,i.y-old_y);
            assert(travel<=(speed==2 ? .25*edge : .35*edge+pointer_travel));
        }
        if(n==steps+60) {
            assert(px+edge+i.padding==i.x && py+edge+i.padding==i.y);
            /* A large pointer warp must not replay the corner sweep. */
            Follow reset=f;
            Input center=i;
            center.now+=17;
            center.x=right-width/2;
            center.y=bottom-height/2;
            follow(&reset,center,SNOW_ARROW,edge,right-width,bottom-height,right,bottom);
            assert(reset.x==center.x+i.padding && reset.y==center.y+i.padding);
        }
    }
    assert(lround(f.x)==i.x+(dx?i.padding:-edge-i.padding));
    assert(lround(f.y)==i.y+(dy?i.padding:-edge-i.padding));
}

static void clearance(void) {
    const int sizes[]={40,48,64,80,96};
    const int speeds[]={2,16};
    const double scales[]={1,1.25,1.5,2,3};
    for(unsigned d=0;d<5;++d) {
        double scale=scales[d];
        for(unsigned s=0;s<5;++s) {
            int edge=(int)lround(sizes[s]*scale);
            int previous=0;
            for(unsigned gap=0;gap<3;++gap) {
                Input i=pointer(scale);
                i.padding=tool_padding(18*scale,edge,scale,gap);
                assert(i.padding>previous && i.padding<edge);
                assert(tool_padding(40*scale,edge,scale,gap)>i.padding);
                previous=i.padding;
                suspended(i,edge);
                for(int dir=-1;dir<=1;++dir)
                    for(int hz=60;hz<=120;hz*=2)
                        for(unsigned v=0;v<2;++v) {
                            bottom_turn(i,edge,dir,speeds[v],hz,0);
                            bottom_turn(i,edge,dir,speeds[v],hz,edge);
                            /* Release on the first pixel past the anchor switch. */
                            if(dir==1) bottom_turn(i,edge,dir,speeds[v],hz,edge+i.padding-2);
                        }
                for(unsigned v=0;v<2;++v) {
                    corner_trip(i,edge,1,0,speeds[v]);
                    corner_trip(i,edge,0,1,speeds[v]);
                    corner_trip(i,edge,1,1,speeds[v]);
                }
                Follow f={0};
                for(int n=0;n<105;++n) {
                    i.x=-1850+17*n;
                    i.y=-1060+10*n;
                    i.now+=16;
                    follow(&f,i,SNOW_WALK,edge,-1920,-1080,0,0);
                    assert(f.x >= -1920 && f.x <= -edge && f.y >= -1080 && f.y <= -edge);
                    assert(i.x < f.x || i.y < f.y || i.x > f.x+edge || i.y > f.y+edge);
                }
            }
        }
    }
    assert(tool_padding(18,64,1,NEAR_GAP)==4);
    assert(tool_padding(18,64,1,STANDARD_GAP)==8);
    assert(tool_padding(18,64,1,FAR_GAP)==16);
}

static void edges(void) {
    Follow f = {0};
    Input i = pointer(2.);
    i.x = -2; i.y = -50;
    follow(&f, i, SNOW_ARROW, 144, -1920, -1080, 0, 0);
    assert(f.left && f.above && f.x == -166 && f.y == -214);
    for (int y = -1090; y < 11; y += 103) {
        for (int x = -1930; x < 11; x += 57) {
            i.x = x; i.y = y; i.now += 16;
            follow(&f, i, SNOW_WALK, 144, -1920, -1080, 0, 0);
            assert(f.x >= -1920 && f.x <= -144 && f.y >= -1080 && f.y <= -144);
        }
    }
    i.x = 10; i.y = 10; i.now += 16;
    f.ready = false;
    follow(&f, i, SNOW_ARROW, 144, 0, 0, 1920, 1010);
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
    idle_variety();
    shakes();
    drawings();
    quiet_pointer();
    edges();
    directions();
    turns();
    steady_vertical();
    pace();
    pulls();
    swing_turns();
    clearance();
    late_tugs();
    puts("Companion: 50 motion cases, 170 gait transitions, eight directions, adaptive pace, "
         "72 vertical paths, 48 swing reversals, taps, drag, landing, "
         "75 size/spacing/DPI cases, 2100 bottom turns, 450 corner round trips, "
         "late tugs, post-motion jitter, four quiet routines, 16 expressions, "
         "200 axis shakes, 100 drawings, rejection, interruption, cooldown, "
         "path erasure and monitor bounds passed.");
    return 0;
}
