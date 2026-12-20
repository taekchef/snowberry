/* Replay the C controller on the host. No Win32 input or rendering calls. */
#include <stdio.h>
#include "motion.h"

int main(void) {
    int count, w, h, size, gap, hz;
    while (scanf("%d%d%d%d%d%d", &count, &w, &h, &size, &gap, &hz) == 6) {
        Motion motion = {0};
        Follow window = {0};
        unsigned preset = gap == 4 ? NEAR_GAP : gap == 8 ? STANDARD_GAP : FAR_GAP;
        Input in = {.scale=1, .role=SNOW_ARROW, .sensitivity=SPEED_NORMAL,
                    .double_ms=500, .double_radius=4, .drag_radius=4,
                    .padding=tool_padding(18, size, 1, preset)};
        for (int j=0; j<count; ++j) {
            int down;
            if (scanf("%d%d%d", &in.x, &in.y, &down) != 3) return 1;
            in.primary = down;
            in.now = 1000 + lround(1000.0*j/hz);
            step(&motion, in);
            follow(&window, in, motion.clip, size, 0, 0, w, h);
            printf("%d %u %d %ld %ld\n", motion.clip, frame_at(&motion), mirror(&motion),
                   lround(window.x), lround(window.y));
        }
    }
    return 0;
}
