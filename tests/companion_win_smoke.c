/* Native integration test. It neither positions the cursor nor injects input.
 * Build with --smoke. Run on an isolated desktop with no other copy open.
 * Optional --launch starts the sibling release executable and closes just
 * that process's own tray window after verifying its presentation style. */
#include "main.c"
#include <stdio.h>
#include <string.h>

#define CHECK(condition) do { if (!(condition)) { \
    fprintf(stderr, "Line %d failed: %s [Win32 %lu]\n", __LINE__, #condition, GetLastError()); \
    return 1; \
} } while (0)

static int launch(void) {
    wchar_t path[MAX_PATH];
    DWORD n = GetFullPathNameW(L".\\Snowberry-Companion.exe", MAX_PATH, path, NULL);
    CHECK(n && n < MAX_PATH);
    CHECK(!FindWindowW(host_class, NULL));
    STARTUPINFOW info = {.cb = sizeof(STARTUPINFOW)};
    PROCESS_INFORMATION proc;
    CHECK(CreateProcessW(path, NULL, NULL, NULL, FALSE, 0, NULL, NULL, &info, &proc));
    CloseHandle(proc.hThread);
    HWND live = NULL, sprite = NULL;
    for (int j = 0; j < 100; ++j) {
        live = FindWindowW(host_class, NULL);
        sprite = FindWindowW(view_class, NULL);
        if (live && sprite && IsWindowVisible(sprite)) break;
        if (WaitForSingleObject(proc.hProcess, 50) != WAIT_TIMEOUT) break;
    }
    DWORD pid = 0;
    CHECK(live && GetWindowThreadProcessId(live, &pid) && pid == proc.dwProcessId);
    bool shown = sprite && IsWindowVisible(sprite);
    CHECK(PostMessageW(live, WM_CLOSE, 0, 0));
    CHECK(WaitForSingleObject(proc.hProcess, 5000) == WAIT_OBJECT_0);
    DWORD code = 1;
    CHECK(GetExitCodeProcess(proc.hProcess, &code) && code == 0);
    CloseHandle(proc.hProcess);
    CHECK(shown);
    puts("Release process started, displayed the overlay and exited via its own tray window.");
    return 0;
}

static int images(void) {
    unsigned count = 0;
    for (unsigned costume = 0; costume < 2; ++costume) {
        for (unsigned id = 0; id < SNOW_COUNT; ++id) {
            const BYTE *src = strip_pixels(&app.painter, costume, (Clip)id);
            CHECK(src);
            CHECK(app.painter.loaded <= CACHE_SLOTS && app.painter.frames <= CACHE_FRAMES);
            unsigned held = 0;
            for (unsigned n = 0; n < app.painter.loaded; ++n) {
                Strip *s = app.painter.strips+n;
                CHECK(s->pixels && s->frames);
                held += s->frames;
                for (unsigned j = 0; j < n; ++j)
                    CHECK(app.painter.strips[j].id != s->id && app.painter.strips[j].pixels != s->pixels);
            }
            CHECK(held == app.painter.frames);
            for (unsigned frame = 0; frame < clips[id].frames; ++frame) {
                unsigned solid = 0, clear = 0;
                for (unsigned n = 0; n < ATLAS_EDGE*ATLAS_EDGE; ++n, src += 4) {
                    CHECK(src[0] <= src[3] && src[1] <= src[3] && src[2] <= src[3]);
                    solid += src[3] == 255;
                    clear += src[3] == 0;
                }
                CHECK(solid > 500 && clear > 500);
                ++count;
            }
        }
    }
    printf("WIC decoded %d embedded strips and checked alpha on %u frames.\n",
           2*SNOW_COUNT, count);
    const Clip warm[] = {SNOW_ARROW, SNOW_WALK, SNOW_RUN, SNOW_BRAKE, SNOW_JOY, SNOW_RISE,
                         SNOW_DIVE, SNOW_CLIMB, SNOW_GLIDE, SNOW_LAND, SNOW_TUG};
    const BYTE *held[LENGTH(warm)];
    for (unsigned j=0; j<LENGTH(warm); ++j) {
        held[j] = strip_pixels(&app.painter, 0, warm[j]);
        CHECK(held[j]);
    }
    for (unsigned j=0; j<LENGTH(warm); ++j)
        CHECK(held[j] == strip_pixels(&app.painter, 0, warm[j]));
    puts("Common movement clips stayed resident within the decoded-frame limit.");
    const BYTE *raw = strip_pixels(&app.painter, 0, SNOW_ARROW);
    CHECK(raw);
    BYTE *normal = malloc(MAX_EDGE * MAX_EDGE * 4);
    BYTE *flipped = malloc(MAX_EDGE * MAX_EDGE * 4);
    CHECK(normal && flipped);
    for (int edge = MIN_EDGE; edge <= MAX_EDGE; ++edge) {
        Kernel k[MAX_EDGE];
        int total = kernels(k, edge);
        for (int i = 0; i < edge; ++i) {
            CHECK(k[i].n <= TAPS && k[i].n > 0);
            int weight = 0;
            for (int j = 0; j < k[i].n; ++j) {
                CHECK(k[i].index[j] >= 0 && k[i].index[j] < ATLAS_EDGE);
                weight += k[i].weight[j];
            }
            CHECK(weight * weight == total);
        }
        if (edge % 12) continue;
        scale_frame(normal, raw, edge, false);
        scale_frame(flipped, raw, edge, true);
        if (edge == ATLAS_EDGE) CHECK(!memcmp(raw, normal, ATLAS_EDGE*ATLAS_EDGE*4));
        for (int y = 0; y < edge; ++y)
            for (int x = 0; x < edge; ++x)
                CHECK(!memcmp(normal+(y*edge+x)*4, flipped+(y*edge+edge-1-x)*4, 4));
    }
    free(normal);
    free(flipped);
    CHECK(!draw_frame(&app.painter, 0, SNOW_JOY, clips[SNOW_JOY].frames, 72, false));
    CHECK(!draw_frame(&app.painter, 2, SNOW_JOY, 0, 72, false));
    puts("All resize kernels and mirrored poses matched.");
    return 0;
}

static int desktop(void) {
    CHECK(SUCCEEDED(CoInitializeEx(NULL, COINIT_APARTMENTTHREADED)));
    CHECK(open_windows(GetModuleHandleW(NULL)));
    CHECK(tray(NIM_ADD));
    LONG_PTR flags = GetWindowLongPtrW(app.view, GWL_EXSTYLE);
    LONG_PTR required = WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW;
    CHECK((flags & required) == required);
    CHECK(SendMessageW(app.view, WM_NCHITTEST, 0, 0) == HTTRANSPARENT);
    CHECK(SendMessageW(app.view, WM_MOUSEACTIVATE, 0, 0) == MA_NOACTIVATE);
    CHECK(role_of(NULL) == SNOW_ARROW);
    CHECK(role_of(LoadCursorW(NULL, IDC_HAND)) == SNOW_LINK);
    CHECK(role_of(LoadCursorW(NULL, IDC_IBEAM)) == SNOW_TEXT);
    CHECK(role_of(LoadCursorW(NULL, IDC_SIZEWE)) == SNOW_EW);
    HMENU album = gallery();
    CHECK(GetMenuItemCount(album) == (int)LENGTH(groups));
    int sum = 0;
    for (unsigned i = 0; i < LENGTH(groups); ++i)
        sum += GetMenuItemCount(GetSubMenu(album, (int)i));
    CHECK(sum == SNOW_COUNT);
    DestroyMenu(album);

    RECT work = {0, 0, 880, 620};
    Input input = {.now = 1000, .x = 185, .y = 65, .scale = 1., .role = SNOW_ARROW,
                   .double_ms = 500, .drag_radius = 4, .double_radius = 4};
    CHECK(present(input, work));
    CHECK(app.visible && IsWindowVisible(app.view));
    CHECK(GetForegroundWindow() != app.view);
    RECT r;
    CHECK(GetWindowRect(app.view, &r) && r.right-r.left == 64);
    CHECK(app.gap == STANDARD_GAP && speeds[app.speed] == SPEED_NORMAL);
    POINT center = {(r.right+r.left)/2, (r.bottom+r.top)/2};
    CHECK(WindowFromPoint(center) != app.view);
    for (unsigned i = 0; i < 12; ++i) {
        input.x += 18; input.now += 16;
        CHECK(present(input, work));
    }
    CHECK(app.drawn == SNOW_RUN && app.flipped);
    input.now += 90;
    CHECK(present(input, work) && app.drawn == SNOW_BRAKE);
    input.now += 70;
    input.primary = true;
    CHECK(present(input, work) && app.drawn != SNOW_GRAB);
    input.now += 120;
    CHECK(present(input, work) && app.drawn == SNOW_GRAB);
    input.now += 50;
    input.primary = false;
    CHECK(present(input, work) && app.drawn == SNOW_JOY);
    for (int n = 0; n < 15; ++n) {
        input.y += 6; input.now += 16;
        CHECK(present(input, work));
    }
    CHECK(app.drawn == SNOW_DIVE && !app.flipped);
    for (int n = 0; n < 10; ++n) {
        input.x += 5; input.y -= 5; input.now += 16;
        CHECK(present(input, work));
    }
    CHECK(app.drawn == SNOW_CLIMB && app.flipped);
    input.primary = true;
    input.now += 120;
    CHECK(present(input, work));
    input.x -= 30; input.now += 40;
    CHECK(present(input, work) && app.drawn == SNOW_TUG && !app.flipped);
    /* Even a one-screen test host can exercise the monitor refresh path.
     * The cache miss must not make a held button look like a new session. */
    app.monitor = NULL;
    CHECK(app.follow.ready && app.motion.tugging);
    bool was_fullscreen = app.fullscreen;
    app.fullscreen = false;
    CHECK(screen_for((POINT){input.x, input.y}, input.now));
    app.fullscreen = was_fullscreen;
    CHECK(!app.follow.ready && app.motion.ready && app.motion.primary);
    for (int n = 0; n < 32; ++n) {
        input.now += 16;
        CHECK(present(input, work) && app.drawn == SNOW_TUG);
    }
    CHECK(GetWindowRect(app.view, &r));
    CHECK((r.right+r.left)/2 == input.x && r.top > input.y);
    input.primary = false;
    input.now += 16;
    CHECK(present(input, work) && app.drawn == SNOW_LAND);
    CHECK(GetWindowRect(app.view, &r));
    CHECK((r.right+r.left)/2 == input.x && r.top > input.y);
    for (int n = 0; n < 80; ++n) {
        input.now += 16;
        CHECK(present(input, work));
    }
    CHECK(app.drawn == SNOW_ARROW && GetWindowRect(app.view, &r) && r.left > input.x);
    app.outfit = 1;
    app.size = 4;
    input.x = 875; input.y = 615; input.scale = 2.;
    input.now += 250;
    CHECK(present(input, work));
    CHECK(GetWindowRect(app.view, &r) && r.right-r.left == 192);
    CHECK(r.right <= work.right && r.bottom <= work.bottom && app.costume == 1);
    command(CMD_PAUSE);
    CHECK(!app.visible && app.period == 0 && app.paused);
    command(CMD_BERRY);
    CHECK(!app.outfit && !app.visible);
    command(CMD_SIZE);
    CHECK(app.size == 0);
    for (unsigned n = 0; n < LENGTH(sizes); ++n) {
        command(CMD_SIZE+n);
        CHECK(canvas_size(1.) == (int)sizes[n] && canvas_size(2.) == 2*(int)sizes[n]);
    }
    command(CMD_SIZE+2);
    for (unsigned n = 0; n < 3; ++n) {
        command(CMD_GAP+n); command(CMD_SPEED+n);
        CHECK(app.gap == n && app.speed == n);
    }
    command(CMD_GAP+STANDARD_GAP);
    command(CMD_SPEED+1);
    command(CMD_FULLSCREEN);
    CHECK(!app.fullscreen);
    command(CMD_HIDE_IDLE);
    CHECK(app.idle_mode == CMD_HIDE_IDLE);
    command(CMD_PAUSE);
    CHECK(!app.paused && app.period);
    period(0);
    app.motion.ready = false;
    CHECK(present(input, work));
    for (int n = 0; n < 260; ++n) {
        input.now += 100;
        CHECK(present(input, work));
    }
    CHECK(!app.visible);
    input.now += 50;
    input.x -= 10;
    CHECK(present(input, work) && app.visible);
    app.idle_mode = CMD_STILL_IDLE;
    for (int n = 0; n < 240; ++n) {
        input.now += 100;
        CHECK(present(input, work));
    }
    CHECK(sleeping_still() && app.visible && app.frame == 0);
    uint64_t before = app.painter.accesses;
    for (int n = 0; n < 120; ++n) {
        input.now += 50;
        CHECK(present(input, work) && app.frame == 0);
    }
    CHECK(before == app.painter.accesses);
    input.x -= 10; input.now += 50;
    CHECK(present(input, work) && !sleeping_still() && app.painter.accesses > before);
    hide();
    puts("Tray, click-through, size, outfit, pause, idle hide, zero extra draws in still mode, wake passed.");
    CHECK(images() == 0);
    DestroyWindow(app.host);
    CHECK(!IsWindow(app.view));
    painter_clear(&app.painter);
    CoUninitialize();
    return 0;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    if (argc == 2 && !strcmp(argv[1], "--launch")) return launch();
    return desktop();
}
