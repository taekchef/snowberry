/* Native integration test. It neither positions the cursor nor injects input.
 * Build with --smoke. Run on an isolated desktop with no other copy open.
 * Optional --launch starts the sibling release executable, temporarily
 * changing the isolated desktop's cursors until its tray window closes. */
#include "main.c"
#include <stdio.h>
#include <string.h>

#define CHECK(condition) do { if (!(condition)) { \
    fprintf(stderr, "Line %d failed: %s [Win32 %lu]\n", __LINE__, #condition, GetLastError()); \
    return 1; \
} } while (0)

/* An empty virtual desktop can report CURSOR_SHOWING with no cursor handle.
 * The release correctly hides in that situation. Give it a normal client
 * area under the stationary pointer, without positioning or injecting input. */
static HWND client_surface(POINT p) {
    WNDCLASSW wc = {
        .hInstance = GetModuleHandleW(NULL), .lpfnWndProc = DefWindowProcW,
        .lpszClassName = L"Snowberry.TestSurface", .hCursor = LoadCursorW(NULL, IDC_ARROW),
        .hbrBackground = (HBRUSH)(COLOR_WINDOW+1)
    };
    if (!RegisterClassW(&wc)) return NULL;
    HWND w = CreateWindowW(wc.lpszClassName, L"Snowberry test", WS_CAPTION | WS_VISIBLE,
                           p.x-200, p.y-150, 400, 300, NULL, NULL, wc.hInstance, NULL);
    if (w) UpdateWindow(w);
    return w;
}

static int launch(bool require_swap) {
    wchar_t path[MAX_PATH];
    DWORD n = GetFullPathNameW(L".\\Snowberry.exe", MAX_PATH, path, NULL);
    CHECK(n && n < MAX_PATH);
    CHECK(!FindWindowW(host_class, NULL));
    uint64_t original[LENGTH(types)];
    for (unsigned i=0; i<LENGTH(types); ++i)
        original[i] = cursor_stamp(stock(types[i].resource), NULL);
    CHECK(original[0]);
    STARTUPINFOW info = {.cb = sizeof(STARTUPINFOW)};
    PROCESS_INFORMATION proc;
    ULONGLONG started = GetTickCount64();
    CHECK(CreateProcessW(path, NULL, NULL, NULL, FALSE, 0, NULL, NULL, &info, &proc));
    CloseHandle(proc.hThread);
    HWND live = NULL, sprite = NULL, surface = NULL;
    CURSORINFO ci = {.cbSize = sizeof(CURSORINFO)};
    if (GetCursorInfo(&ci) && (ci.flags & CURSOR_SHOWING) && !ci.hCursor) {
        puts("Empty desktop has no cursor. Opening an ordinary test window.");
        surface = client_surface(ci.ptScreenPos);
    }
    for (int j = 0; j < 600; ++j) {
        MSG msg;
        while (PeekMessageW(&msg, NULL, 0, 0, PM_REMOVE)) DispatchMessageW(&msg);
        live = FindWindowW(host_class, NULL);
        sprite = FindWindowW(view_class, NULL);
        if (live && sprite && IsWindowVisible(sprite)) break;
        if (WaitForSingleObject(proc.hProcess, 50) != WAIT_TIMEOUT) break;
    }
    DWORD pid = 0;
    CHECK(live && GetWindowThreadProcessId(live, &pid) && pid == proc.dwProcessId);
    bool shown = sprite && IsWindowVisible(sprite);
    printf("Release host found, overlay %s after %llu ms.\n",
           shown ? "visible" : (sprite ? "hidden" : "absent"),
           (unsigned long long)(GetTickCount64()-started));
    uint64_t current = cursor_stamp(stock(IDC_ARROW), NULL);
    CHECK(PostMessageW(live, WM_CLOSE, 0, 0));
    CHECK(WaitForSingleObject(proc.hProcess, 15000) == WAIT_OBJECT_0);
    DWORD code = 1;
    CHECK(GetExitCodeProcess(proc.hProcess, &code) && code == 0);
    CloseHandle(proc.hProcess);
    if (surface) DestroyWindow(surface);
    CHECK(shown);
    for (unsigned i=0; i<LENGTH(types); ++i)
        CHECK(cursor_stamp(stock(types[i].resource), NULL) == original[i]);
    CHECK(current);
    if (current == original[0]) {
        puts("Arrow unchanged. An actual desktop scheme swap was not verified.");
        CHECK(!require_swap);
    } else {
        puts("System arrow changed during launch and the original cursor set was restored.");
    }
    puts("Release process started, displayed the overlay and exited via its own tray window.");
    return 0;
}

static int images(void) {
    unsigned count = 0;
    for (unsigned costume = 0; costume < OUTFIT_COUNT; ++costume) {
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
           OUTFIT_COUNT*SNOW_COUNT, count);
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
    CHECK(!draw_frame(&app.painter, OUTFIT_COUNT, SNOW_JOY, 0, 72, false));
    puts("All resize kernels and mirrored poses matched.");
    return 0;
}

static int outfits(void) {
    command(CMD_PAUSE);
    CHECK(app.paused && !app.visible);
    for (unsigned i = 0; i < OUTFIT_COUNT; ++i) {
        command(CMD_OUTFIT+i);
        CHECK(app.outfit == i && app.warm == 0);
        HBITMAP looks[MENU_IMAGES] = {0};
        unsigned long long accesses = app.painter.accesses;
        HMENU menu = settings_menu(looks);
        CHECK(app.painter.accesses == accesses);
        HMENU wardrobe = GetSubMenu(menu, 0);
        CHECK(GetMenuItemCount(wardrobe) == OUTFIT_COUNT);
        CHECK((GetMenuState(menu, CMD_POINTER, MF_BYCOMMAND) != (UINT)-1) == app.has_pointers);
        for (unsigned j = 0; j < OUTFIT_COUNT; ++j) {
            MENUITEMINFOW info = {
                .cbSize = sizeof(MENUITEMINFOW), .fMask = MIIM_BITMAP | MIIM_STATE
            };
            CHECK(GetMenuItemInfoW(wardrobe, CMD_OUTFIT+j, FALSE, &info));
            CHECK(((info.fState & MFS_CHECKED) != 0) == (i == j));
            CHECK(looks[j] && info.hbmpItem == looks[j]);
            CHECK(draw_frame(&app.painter, j, SNOW_JOY, 0, 64, false));
        }
        HMENU album = GetSubMenu(menu, app.has_pointers ? 7 : 6);
        HMENU faces = GetSubMenu(album, EXPRESSION_GROUP);
        CHECK(GetMenuItemCount(faces) == 16);
        GdiFlush();
        for (unsigned j = 0; j < SNOW_COUNT; ++j) {
            HBITMAP image = looks[OUTFIT_COUNT+j];
            if (clips[j].group != EXPRESSION_GROUP) {
                CHECK(!image);
                continue;
            }
            MENUITEMINFOW info = {.cbSize = sizeof(MENUITEMINFOW), .fMask = MIIM_BITMAP};
            CHECK(GetMenuItemInfoW(faces, CMD_PREVIEW+j, FALSE, &info));
            CHECK(image && info.hbmpItem == image);
            BITMAP bm;
            CHECK(GetObjectW(image, sizeof(bm), &bm) && bm.bmBits);
            CHECK(bm.bmWidth >= 24 && bm.bmWidth == bm.bmHeight && bm.bmBitsPixel == 32);
            unsigned solid = 0, clear = 0;
            for (int y = 0; y < bm.bmHeight; ++y) {
                BYTE *row = (BYTE *)bm.bmBits + bm.bmWidthBytes*y;
                for (int x = 0; x < bm.bmWidth; ++x) {
                    solid += row[4*x+3] == 255;
                    clear += row[4*x+3] == 0;
                }
            }
            CHECK(solid >= 25 && clear >= 25);
        }
        CHECK(DestroyMenu(menu));
        for (unsigned j = 0; j < MENU_IMAGES; ++j)
            if (looks[j]) CHECK(DeleteObject(looks[j]));
    }
    puts("All outfits, expression previews, check marks and sprite resources passed.");
    return 0;
}

/* Exercise Win32 cursor resources while keeping every mutation confined to
 * this in-process table. Some Wine versions implement SetSystemCursor as a
 * successful no-op, so an actual swap test cannot rely on its return code. */
static struct {
    HCURSOR current[LENGTH(types)];
    uint64_t initial[LENGTH(types)];
    bool no_change, cannot_reload;
    LPCWSTR fail;
    unsigned reloads;
} fixture;

static HCURSOR fixture_get(LPCWSTR role) {
    for (unsigned i = 0; i < LENGTH(types); ++i)
        if (role == types[i].resource) return fixture.current[i];
    return NULL;
}

static bool fixture_replace(LPCWSTR role, HCURSOR cursor) {
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        if (role != types[i].resource) continue;
        if (fixture.no_change || fixture.fail == role) {
            DestroyCursor(cursor);
            return fixture.no_change;
        }
        DestroyCursor(fixture.current[i]);
        fixture.current[i] = cursor;
        return true;
    }
    DestroyCursor(cursor);
    return false;
}

static bool fixture_reload(void) {
    ++fixture.reloads;
    if (fixture.cannot_reload) return false;
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        if (fixture.current[i]) DestroyCursor(fixture.current[i]);
        /* Static fixture originals make snapshot comparisons deterministic. */
        fixture.current[i] = CopyCursor(stock(i % 2 ? IDC_CROSS : IDC_ARROW));
        if (!fixture.current[i]) return false;
    }
    return true;
}

static bool restored(const CursorSession *session, unsigned start) {
    if (session->active) return false;
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        if (session->item[i].owned || session->item[i].backup) return false;
        if (i >= start && cursor_stamp(fixture.current[i], NULL) != fixture.initial[i])
            return false;
    }
    return true;
}

static int pointer_checks(void) {
    const CursorOps standin = {fixture_get, fixture_replace, fixture_reload};
    CursorSession session = {0};
    if (!app.has_pointers) {
        CHECK(!pair_pointers(&session, &standin, app.instance));
        CHECK(!session.active && fixture.reloads == 0);
        puts("Character-only build has no cursor resources or pointer menu item.");
        return 0;
    }
    CHECK(fixture_reload());
    const int widths[] = {32, 48, 64, 96};
    for (unsigned i = 0; i < LENGTH(types); ++i) {
        fixture.initial[i] = cursor_stamp(fixture.current[i], NULL);
        CHECK(fixture.initial[i] != 0);
        for (unsigned j = 0; j < LENGTH(widths); ++j) {
            Clip id = types[i].id;
            HCURSOR h = strawberry(app.instance, id, widths[j]);
            int width = 0;
            CHECK(h && cursor_stamp(h, &width) && width == widths[j]);
            if (id == SNOW_WAIT || id == SNOW_PROGRESS) {
                HDC dc = CreateCompatibleDC(NULL);
                HBITMAP bmp = CreateBitmap(32, 32, 1, 32, NULL);
                HGDIOBJ old = SelectObject(dc, bmp);
                BYTE pixels[2][32*32*4];
                CHECK(old);
                for (unsigned k=0; k<2; ++k) {
                    CHECK(PatBlt(dc, 0, 0, 32, 32, BLACKNESS));
                    CHECK(DrawIconEx(dc, 0, 0, h, 32, 32, k*7, NULL, DI_NORMAL));
                    CHECK(GetBitmapBits(bmp, sizeof(pixels[k]), pixels[k]) == sizeof(pixels[k]));
                }
                CHECK(memcmp(pixels[0], pixels[1], sizeof(pixels[0])));
                SelectObject(dc, old);
                DeleteObject(bmp);
                DeleteDC(dc);
            }
            CHECK(DestroyCursor(h));
        }
    }
    CHECK(pair_pointers(&session, &standin, app.instance));
    CHECK(session.active && !pair_pointers(&session, &standin, app.instance));
    CHECK(!scheme_changed(&session, &standin));
    for (unsigned i = 0; i < LENGTH(types); ++i)
        CHECK(session.item[i].owned && session.item[i].stamp != fixture.initial[i]);
    CHECK(restore_pointers(&session, &standin));
    CHECK(restore_pointers(&session, &standin));
    CHECK(restored(&session, 0) && fixture.reloads == 2);

    fixture.fail = IDC_IBEAM;
    CHECK(!pair_pointers(&session, &standin, app.instance));
    CHECK(restored(&session, 0) && fixture.reloads == 3);
    fixture.fail = IDC_PIN;
    CHECK(pair_pointers(&session, &standin, app.instance));
    CHECK(restore_pointers(&session, &standin));
    CHECK(restored(&session, 0) && fixture.reloads == 4);
    fixture.fail = NULL;
    fixture.no_change = true;
    CHECK(!pair_pointers(&session, &standin, app.instance));
    CHECK(restored(&session, 0) && fixture.reloads == 5);
    fixture.no_change = false;

    fixture.cannot_reload = true;
    CHECK(pair_pointers(&session, &standin, app.instance));
    fixture.fail = IDC_HAND;
    CHECK(!restore_pointers(&session, &standin));
    CHECK(session.active && session.item[1].owned && session.item[1].backup);
    fixture.fail = NULL;
    CHECK(restore_pointers(&session, &standin));
    CHECK(restored(&session, 0) && fixture.reloads == 7);
    fixture.cannot_reload = false;

    CHECK(pair_pointers(&session, &standin, app.instance));
    CHECK(fixture_replace(IDC_ARROW, CopyCursor(stock(IDC_IBEAM))));
    uint64_t external = cursor_stamp(fixture_get(IDC_ARROW), NULL);
    CHECK(external && external != fixture.initial[0]);
    CHECK(scheme_changed(&session, &standin));
    fixture.fail = IDC_HAND;
    CHECK(!restore_pointers(&session, &standin));
    CHECK(session.active && session.copy_only);
    fixture.fail = NULL;
    CHECK(restore_pointers(&session, &standin));
    CHECK(restored(&session, 1) && fixture.reloads == 7);
    CHECK(!session.copy_only);
    CHECK(cursor_stamp(fixture_get(IDC_ARROW), NULL) == external);
    for (unsigned i = 0; i < LENGTH(types); ++i) DestroyCursor(fixture.current[i]);
    puts("17 embedded cursor types at four sizes and two moving pointers passed.");
    puts("Simulated scheme swap, rollback, unsupported roles, no-op, retry and external change passed.");
    return 0;
}

static int portable_settings(void) {
    wchar_t temp[MAX_PATH], path[MAX_PATH];
    DWORD n = GetTempPathW(MAX_PATH, temp);
    CHECK(n && n < MAX_PATH && GetTempFileNameW(temp, L"snw", 0, path));
    Preferences original = {OUTFIT_COUNT - 1,4,2,2,2,1,0}, loaded = {0};
    /* An unrelated file at the chosen path must survive every operation. */
    CHECK(!preferences_file(path, PREF_LOAD, &loaded));
    CHECK(!preferences_file(path, PREF_CREATE, &original));
    CHECK(!preferences_file(path, PREF_UPDATE, &original));
    CHECK(!preferences_file(path, PREF_FORGET, &original));
    CHECK(DeleteFileW(path));
    CHECK(!preferences_file(path, PREF_LOAD, &loaded));
    CHECK(!preferences_file(path, PREF_UPDATE, &original));
    CHECK(preferences_file(path, PREF_CREATE, &original));
    CHECK(preferences_file(path, PREF_LOAD, &loaded));
    CHECK(!memcmp(&loaded, &original, sizeof(loaded)));
    Preferences bad = original;
    bad.outfit = OUTFIT_COUNT;
    CHECK(!preferences_file(path, PREF_UPDATE, &bad));
    bad = original; bad.size = 5; CHECK(!valid_preferences(bad));
    bad = original; bad.gap = 3; CHECK(!valid_preferences(bad));
    bad = original; bad.speed = 3; CHECK(!valid_preferences(bad));
    bad = original; bad.idle = 3; CHECK(!valid_preferences(bad));
    bad = original; bad.fullscreen = 2; CHECK(!valid_preferences(bad));
    bad = original; bad.strawberry = 2; CHECK(!valid_preferences(bad));
    CHECK(SetFileAttributesW(path, FILE_ATTRIBUTE_READONLY));
    Preferences changed = {0,2,1,1,0,1,1};
    CHECK(!preferences_file(path, PREF_UPDATE, &changed));
    CHECK(preferences_file(path, PREF_LOAD, &loaded));
    CHECK(!memcmp(&loaded, &original, sizeof(loaded)));
    CHECK(SetFileAttributesW(path, FILE_ATTRIBUTE_NORMAL));
    CHECK(preferences_file(path, PREF_UPDATE, &changed));
    CHECK(preferences_file(path, PREF_LOAD, &loaded));
    CHECK(!memcmp(&loaded, &changed, sizeof(loaded)));
    CHECK(preferences_file(path, PREF_FORGET, &changed));
    CHECK(GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES);
    CHECK(preferences_file(path, PREF_FORGET, &changed));
    puts("Opt-in preferences, bounds, read-only fallback and unrelated file protection passed.");
    return 0;
}

static int desktop(void) {
    CHECK(SUCCEEDED(CoInitializeEx(NULL, COINIT_APARTMENTTHREADED)));
    CHECK(open_windows(GetModuleHandleW(NULL), false));
    CHECK(!app.remember && app.want_pointers);
    CHECK(tray(NIM_ADD));
    HANDLE single = CreateMutexW(NULL, FALSE, L"Local\\Snowberry.Companion.1");
    CHECK(single && GetLastError() != ERROR_ALREADY_EXISTS);
    CHECK(wWinMain(app.instance, NULL, NULL, 0) == 0);
    MSG pending;
    CHECK(PeekMessageW(&pending, app.host, MSG_MENU, MSG_MENU, PM_REMOVE));
    CHECK(!PeekMessageW(&pending, app.host, MSG_MENU, MSG_MENU, PM_REMOVE));
    CloseHandle(single);
    puts("Second launch requested the menu in the existing instance.");
    LONG_PTR flags = GetWindowLongPtrW(app.view, GWL_EXSTYLE);
    LONG_PTR required = WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW;
    CHECK((flags & required) == required);
    CHECK(SendMessageW(app.view, WM_NCHITTEST, 0, 0) == HTTRANSPARENT);
    CHECK(SendMessageW(app.view, WM_MOUSEACTIVATE, 0, 0) == MA_NOACTIVATE);
    CHECK(role_of(NULL) == SNOW_ARROW);
    CHECK(role_of(LoadCursorW(NULL, IDC_HAND)) == SNOW_LINK);
    CHECK(role_of(LoadCursorW(NULL, IDC_IBEAM)) == SNOW_TEXT);
    CHECK(role_of(LoadCursorW(NULL, IDC_SIZEWE)) == SNOW_EW);
    HBITMAP thumbnails[SNOW_COUNT] = {0};
    HMENU album = gallery(thumbnails);
    CHECK(GetMenuItemCount(album) == (int)LENGTH(groups));
    CHECK(!wcscmp(groups[LENGTH(groups)-1], L"表情"));
    CHECK(GetMenuItemCount(GetSubMenu(album, LENGTH(groups)-1)) == 16);
    CHECK(!wcscmp(clips[SNOW_SHIVER].name, L"发抖"));
    int sum = 0;
    for (unsigned i = 0; i < LENGTH(groups); ++i)
        sum += GetMenuItemCount(GetSubMenu(album, (int)i));
    CHECK(sum == SNOW_COUNT);
    DestroyMenu(album);
    for (unsigned j = 0; j < SNOW_COUNT; ++j)
        if (thumbnails[j]) CHECK(DeleteObject(thumbnails[j]));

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
    app.outfit = OUTFIT_COUNT - 1;
    app.size = 4;
    input.x = 875; input.y = 615; input.scale = 2.;
    input.now += 250;
    CHECK(present(input, work));
    CHECK(GetWindowRect(app.view, &r) && r.right-r.left == 192);
    CHECK(r.right <= work.right && r.bottom <= work.bottom && app.costume == OUTFIT_COUNT - 1);
    command(CMD_PAUSE);
    CHECK(!app.visible && app.period == 0 && app.paused);
    command(CMD_OUTFIT);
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
    /* Simulated coordinates go through the normal renderer, never to the OS. */
    input.now += 5000;
    input.scale = 1.;
    for (unsigned j = 0; j <= 48; ++j) {
        double angle = 6.283185307179586*j/48;
        input.x = 360+(int)lround(100*cos(angle));
        input.y = 260+(int)lround(84*sin(angle));
        input.now += 16;
        CHECK(present(input, work));
    }
    CHECK(app.motion.trace.count > 40);
    input.now += 130;
    CHECK(present(input, work) && app.drawn == SNOW_SPARKLE && !app.motion.trace.count);
    input.now += 16;
    input.x += 12;
    CHECK(present(input, work) && !gesture_clip(app.drawn));
    input.now += 4100;
    CHECK(present(input, work));
    input.now += 16;
    input.x += 34;
    CHECK(present(input, work) && app.motion.trace.count);
    CHECK(SendMessageW(app.host, WM_POWERBROADCAST, PBT_APMSUSPEND, 0));
    CHECK(!app.visible && !app.motion.trace.count && !app.motion.shake.x.count);
    puts("Gesture animation, interruption and suspend cleanup passed.");
    hide();
    puts("Tray, click-through, size, outfit, pause, idle hide, zero extra draws in still mode, wake passed.");
    CHECK(images() == 0);
    CHECK(outfits() == 0);
    CHECK(pointer_checks() == 0);
    CHECK(portable_settings() == 0);
    DestroyWindow(app.host);
    CHECK(!IsWindow(app.view));
    painter_clear(&app.painter);
    CoUninitialize();
    return 0;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    if (argc == 2 && !strcmp(argv[1], "--launch")) return launch(false);
    if (argc == 2 && !strcmp(argv[1], "--launch-strict")) return launch(true);
    return argc == 1 ? desktop() : 2;
}
