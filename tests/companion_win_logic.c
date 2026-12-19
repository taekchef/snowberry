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

static void clearance(void) {
    const int sizes[]={40,48,64,80,96};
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
    edges();
    directions();
    turns();
    steady_vertical();
    pace();
    pulls();
    swing_turns();
    clearance();
    puts("Companion: 50 motion cases, 170 gait transitions, eight directions, adaptive pace, "
         "72 vertical paths, 48 swing reversals, taps, drag, landing, "
         "75 size/spacing/DPI cases, idle cycle and monitor bounds passed.");
    return 0;
}
