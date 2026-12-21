/* Snowberry Companion · Windows 10/11 x64. MIT.
 * The cursor remains owned by the OS. A separate no-activate, click-through
 * window displays the character beside it. Only the two mouse buttons and
 * current cursor are sampled, while enabled and visible to the application. */
#define COBJMACROS
#include <windows.h>
#include <shellapi.h>
#include <shellscalingapi.h>
#include "motion.h"
#include "sprite.h"

#define LENGTH(a) (sizeof(a) / sizeof(*(a)))
#include "pointer.h"
#include "preferences.h"
static const wchar_t host_class[] = L"Snowberry.Companion.Tray.1";
static const wchar_t view_class[] = L"Snowberry.Companion.Sprite.1";
static const wchar_t title[] = L"Snowberry 雪美";
static const unsigned sizes[] = {40, 48, 64, 80, 96};
static const Sensitivity speeds[] = {SPEED_RELAXED, SPEED_NORMAL, SPEED_SENSITIVE};
enum {
    MSG_ICON = WM_APP + 1, MSG_MENU,
    TIMER = 1, CMD_PAUSE, CMD_EXIT, CMD_FULLSCREEN,
    CMD_ANIMATE_IDLE, CMD_STILL_IDLE, CMD_HIDE_IDLE,
    CMD_POINTER, CMD_REMEMBER, CMD_OUTFIT = 10, CMD_SIZE = 20, CMD_GAP = 30, CMD_SPEED = 40,
    CMD_PREVIEW = 100
};

static struct {
    HINSTANCE instance;
    HWND host, view;
    UINT taskbar_created, period;
    bool tray_v4, in_menu, paused, fullscreen;
    bool pairing, has_pointers, want_pointers, remember;
    CursorSession pointers;
    int preview;
    unsigned outfit, size, gap, speed, idle_mode;
    HMONITOR monitor;
    MONITORINFO screen;
    UINT dpi;
    bool swapped;
    unsigned double_ms, warm;
    int drag_radius, double_radius;
    HCURSOR cursor;
    double reach;
    Millis checked;
    bool blocked;
    Motion motion;
    Follow follow;
    Painter painter;
    bool visible, flipped;
    Clip drawn;
    unsigned frame, alpha, costume;
    POINT pos;
} app;

static HCURSOR handles[LENGTH(types)];

static void cursors(void) {
    app.cursor = NULL;
    for (unsigned i = 0; i < LENGTH(types); ++i)
        handles[i] = stock(types[i].resource);
}

static void notice(const wchar_t *message) {
    NOTIFYICONDATAW data = {
        .cbSize = sizeof(NOTIFYICONDATAW), .hWnd = app.host, .uID = 1,
        .uFlags = NIF_INFO, .dwInfoFlags = NIIF_WARNING | NIIF_RESPECT_QUIET_TIME
    };
    lstrcpynW(data.szInfoTitle, title, LENGTH(data.szInfoTitle));
    lstrcpynW(data.szInfo, message, LENGTH(data.szInfo));
    Shell_NotifyIconW(NIM_MODIFY, &data);
}

static bool toggle_pointers(void) {
    if (!app.has_pointers || app.pairing) return false;
    app.pairing = true;
    bool ok = app.pointers.active ? restore_pointers(&app.pointers, &native_cursors)
                                  : pair_pointers(&app.pointers, &native_cursors, app.instance);
    app.pairing = false;
    cursors();
    if (!ok)
        notice(app.pointers.active
            ? L"请在“鼠标属性 → 指针”中重新应用原方案。"
            : L"草莓指针未启用，雪美会继续跟随。可在托盘菜单中重试。");
    return ok;
}

static Preferences current_settings(void) {
    return (Preferences){
        (BYTE)app.outfit, (BYTE)app.size, (BYTE)app.gap, (BYTE)app.speed,
        (BYTE)(app.idle_mode-CMD_ANIMATE_IDLE), app.fullscreen, app.want_pointers
    };
}

static void initial_settings(bool use_saved) {
    Preferences p = {.size=2, .gap=STANDARD_GAP, .speed=1, .fullscreen=1, .strawberry=1};
    app.remember = use_saved && preferences(PREF_LOAD, &p);
    app.outfit = p.outfit;
    app.size = p.size;
    app.gap = p.gap;
    app.speed = p.speed;
    app.idle_mode = CMD_ANIMATE_IDLE + p.idle;
    app.fullscreen = p.fullscreen != 0;
    app.want_pointers = p.strawberry != 0;
}

static void save_settings(PreferenceAction action) {
    Preferences p = current_settings();
    if (preferences(action, &p))
        app.remember = action != PREF_FORGET;
    else
        notice(action == PREF_FORGET ? L"无法移除 Snowberry.prefs。请检查文件夹权限。"
               : L"这次设置没有保存。请将程序解压到可写入的本地文件夹。");
}

static Clip role_of(HCURSOR cursor) {
    for (unsigned i = 0; cursor && i < LENGTH(types); ++i)
        if (cursor == handles[i]) return types[i].id;
    return SNOW_ARROW;
}

/* Cache size and hotspot, not the cursor image. Stock cursors can change
 * with accessibility settings independently of the display's scale. */
static double pointer_reach(HCURSOR cursor, Clip role, double scale) {
    if (app.cursor == cursor && app.reach > 0) return app.reach;
    app.cursor = cursor;
    double side = GetSystemMetricsForDpi(SM_CXCURSOR, app.dpi);
    double hotspot = .09375 * side;
    ICONINFO info;
    if (GetIconInfo(cursor, &info)) {
        BITMAP bm;
        HBITMAP bitmap = info.hbmColor ? info.hbmColor : info.hbmMask;
        if (bitmap && GetObjectW(bitmap, sizeof(bm), &bm) && bm.bmWidth > 0) {
            side = fmax(bm.bmWidth, info.hbmColor ? bm.bmHeight : bm.bmHeight/2);
            hotspot = .5 * ((double)info.xHotspot + info.yHotspot);
        }
        if (info.hbmColor) DeleteObject(info.hbmColor);
        if (info.hbmMask) DeleteObject(info.hbmMask);
    }
    double reach = bounded(.66 * side - hotspot, .31 * side, .66 * side);
    if (side <= 32 * scale) reach = fmin(18 * scale, reach);
    if (role == SNOW_HELP || role == SNOW_PROGRESS || role == SNOW_PERSON)
        reach += .125 * side;
    app.reach = reach;
    return reach;
}

static int canvas_size(double scale) {
    return (int)bounded(lround(sizes[app.size]*scale), MIN_EDGE, MAX_EDGE);
}

static bool fullscreen(RECT screen) {
    HWND fg = GetForegroundWindow();
    if (!fg || fg == GetDesktopWindow() || fg == GetShellWindow() || IsIconic(fg))
        return false;
    RECT rect;
    if (!GetWindowRect(fg, &rect) || rect.left > screen.left || rect.top > screen.top ||
        rect.right < screen.right || rect.bottom < screen.bottom) return false;
    if (IsZoomed(fg) && (GetWindowLongPtrW(fg, GWL_STYLE) & WS_CAPTION)) return false;
    wchar_t name[64] = {0};
    GetClassNameW(fg, name, LENGTH(name));
    return wcscmp(name, L"WorkerW") && wcscmp(name, L"Progman");
}

static bool screen_for(POINT pos, Millis now) {
    HMONITOR monitor = MonitorFromPoint(pos, MONITOR_DEFAULTTONEAREST);
    if (!monitor) return false;
    if (app.monitor != monitor) {
        app.monitor = monitor;
        app.screen.cbSize = sizeof(MONITORINFO);
        if (!GetMonitorInfoW(monitor, &app.screen)) {
            app.monitor = NULL;
            return false;
        }
        UINT dx, dy;
        app.dpi = SUCCEEDED(GetDpiForMonitor(monitor, MDT_EFFECTIVE_DPI, &dx, &dy)) && dx
            ? dx : 96;
        app.swapped = GetSystemMetrics(SM_SWAPBUTTON) != 0;
        app.double_ms = GetDoubleClickTime();
        app.drag_radius = (int)fmax(3, GetSystemMetricsForDpi(SM_CXDRAG, app.dpi));
        app.double_radius = (int)fmax(3, GetSystemMetricsForDpi(SM_CXDOUBLECLK, app.dpi) / 2);
        app.cursor = NULL;
        /* Positions and the button history share desktop coordinates.
         * Only the work area and placement change on a normal crossing. */
        app.follow.ready = false;
        app.checked = 0;
    }
    if (!app.checked || now - app.checked >= 190) {
        app.checked = now;
        app.blocked = app.fullscreen && fullscreen(app.screen.rcMonitor);
    }
    return !app.blocked;
}

static bool sample(Input *i) {
    CURSORINFO ci = {.cbSize = sizeof(CURSORINFO)};
    if (!GetCursorInfo(&ci) || !(ci.flags & CURSOR_SHOWING) ||
        (ci.flags & CURSOR_SUPPRESSED) || !ci.hCursor) return false;
    Millis now = GetTickCount64();
    if (!screen_for(ci.ptScreenPos, now)) return false;
    bool left = (GetAsyncKeyState(VK_LBUTTON) & 0x8000) != 0;
    bool right = (GetAsyncKeyState(VK_RBUTTON) & 0x8000) != 0;
    double scale = app.dpi / 96.;
    Clip role = role_of(ci.hCursor);
    double reach = pointer_reach(ci.hCursor, role, scale);
    *i = (Input){
        .now = now, .x = ci.ptScreenPos.x, .y = ci.ptScreenPos.y, .scale = scale,
        .primary = app.swapped ? right : left, .secondary = app.swapped ? left : right,
        .role = role, .double_ms = app.double_ms,
        .drag_radius = app.drag_radius, .double_radius = app.double_radius,
        .padding = tool_padding(reach, canvas_size(scale), scale, app.gap),
        .sensitivity = speeds[app.speed]
    };
    return true;
}

static void hide(void) {
    clear_gestures(&app.motion);
    if (app.visible) ShowWindow(app.view, SW_HIDE);
    app.visible = false;
    app.follow.ready = false;
}

static bool sleeping_still(void) {
    return app.idle_mode == CMD_STILL_IDLE && app.motion.clip == SNOW_NAP &&
           app.motion.at - app.motion.since >= duration(SNOW_NAP);
}

static bool present(Input i, RECT work) {
    step(&app.motion, i);
    if (app.preview >= 0) {
        play_once(&app.motion, (Clip)app.preview, i.now);
        app.preview = -1;
    }
    if (app.idle_mode == CMD_HIDE_IDLE && i.now - app.motion.active >= 26000) {
        hide();
        return true;
    }
    unsigned edge = (unsigned)canvas_size(i.scale);
    Clip id = app.motion.clip;
    follow(&app.follow, i, id, (int)edge, work.left, work.top, work.right, work.bottom);
    POINT pos = {(LONG)lround(app.follow.x), (LONG)lround(app.follow.y)};
    unsigned frame = sleeping_still() ? 0 : frame_at(&app.motion);
    bool flip = mirror(&app.motion);
    bool changed = !app.visible || app.drawn != id || app.frame != frame ||
                   app.flipped != flip || app.painter.edge != edge || app.costume != app.outfit;
    /* Lower opacity momentarily if the pointer overtakes the character. */
    double distance = fmax(fabs(i.x - pos.x - edge*.5) / (edge*.36),
                           fabs(i.y - pos.y - edge*.5) / (edge*.48));
    BYTE alpha = (BYTE)bounded(95 + 145 * distance, 138, 255);
    if (changed && !draw_frame(&app.painter, app.outfit, id, frame, edge, flip)) return false;
    if (changed || alpha != app.alpha) {
        POINT origin = {0};
        SIZE size = {(LONG)edge, (LONG)edge};
        BLENDFUNCTION blend = {AC_SRC_OVER, 0, alpha, AC_SRC_ALPHA};
        if (!UpdateLayeredWindow(app.view, NULL, &pos, &size, app.painter.dc,
                                 &origin, 0, &blend, ULW_ALPHA)) return false;
    } else if (pos.x != app.pos.x || pos.y != app.pos.y) {
        if (!SetWindowPos(app.view, NULL, pos.x, pos.y, 0, 0,
                          SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOZORDER)) return false;
    }
    if (!app.visible) ShowWindow(app.view, SW_SHOWNOACTIVATE);
    app.pos = pos;
    app.drawn = id;
    app.frame = frame;
    app.flipped = flip;
    app.alpha = alpha;
    app.costume = app.outfit;
    app.visible = true;
    return true;
}

static void period(UINT ms) {
    if (app.period == ms) return;
    if (app.period) KillTimer(app.host, TIMER);
    app.period = ms;
    if (ms && !SetTimer(app.host, TIMER, ms, NULL)) PostMessageW(app.host, WM_CLOSE, 0, 0);
}

static void tick(void) {
    if (app.paused || app.in_menu) return;
    Input input;
    if (!sample(&input)) {
        hide();
        app.motion.ready = false;
        period(180);
        return;
    }
    if (!present(input, app.screen.rcWork)) {
        period(0);
        MessageBoxW(app.host, L"暂时无法显示雪美，请重新打开程序。", title, MB_ICONERROR);
        PostMessageW(app.host, WM_CLOSE, 0, 0);
        return;
    }
    Millis idle = input.now - app.motion.active;
    const Clip common[] = {SNOW_WALK, SNOW_RUN, SNOW_BRAKE, SNOW_JOY, SNOW_RISE,
                           SNOW_DIVE, SNOW_CLIMB, SNOW_GLIDE, SNOW_LAND, SNOW_TUG};
    if (app.warm < LENGTH(common) && idle >= 250 + app.warm * 160)
        strip_pixels(&app.painter, app.outfit, common[app.warm++]);
    period(!app.visible || sleeping_still() ? 50 : idle > 3000 ? 30 : 15);
}

static bool tray(DWORD action) {
    NOTIFYICONDATAW data = {
        .cbSize = sizeof(NOTIFYICONDATAW), .hWnd = app.host, .uID = 1,
        .uFlags = NIF_ICON | NIF_MESSAGE | NIF_TIP | NIF_SHOWTIP,
        .uCallbackMessage = MSG_ICON
    };
    data.hIcon = LoadImageW(app.instance, MAKEINTRESOURCEW(ICON_ID(app.outfit)), IMAGE_ICON,
                           GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON), LR_SHARED);
    swprintf(data.szTip, LENGTH(data.szTip), L"雪美 · %ls，单击打开菜单",
             app.paused ? L"已暂停" : outfit_names[app.outfit]);
    if (!Shell_NotifyIconW(action, &data)) return false;
    if (action == NIM_ADD) {
        data.uVersion = NOTIFYICON_VERSION_4;
        app.tray_v4 = Shell_NotifyIconW(NIM_SETVERSION, &data) != FALSE;
    }
    return true;
}

static void command(unsigned id) {
    Preferences before = current_settings();
    switch (id) {
    case CMD_EXIT: PostMessageW(app.host, WM_CLOSE, 0, 0); return;
    case CMD_PAUSE: app.paused = !app.paused; break;
    case CMD_POINTER:
        if (toggle_pointers()) app.want_pointers = app.pointers.active;
        break;
    case CMD_REMEMBER: save_settings(app.remember ? PREF_FORGET : PREF_CREATE); break;
    case CMD_FULLSCREEN: app.fullscreen = !app.fullscreen; app.checked = 0; break;
    case CMD_ANIMATE_IDLE: case CMD_STILL_IDLE: case CMD_HIDE_IDLE:
        app.idle_mode = id;
        break;
    default:
        if (id >= CMD_OUTFIT && id < CMD_OUTFIT + OUTFIT_COUNT) {
            app.outfit = id - CMD_OUTFIT;
            app.warm = 0;
        }
        if (id >= CMD_SIZE && id < CMD_SIZE + LENGTH(sizes)) app.size = id - CMD_SIZE;
        if (id >= CMD_GAP && id < CMD_GAP + 3) app.gap = id - CMD_GAP;
        if (id >= CMD_SPEED && id < CMD_SPEED + LENGTH(speeds)) app.speed = id - CMD_SPEED;
        if (id >= CMD_PREVIEW && id < CMD_PREVIEW + SNOW_COUNT && !app.paused)
            app.preview = (int)(id - CMD_PREVIEW);
        break;
    }
    Preferences after = current_settings();
    if (app.remember && memcmp(&before, &after, sizeof(before))) save_settings(PREF_UPDATE);
    tray(NIM_MODIFY);
    app.motion.ready = false;
    if (!app.paused) tick();
    else {
        hide();
        period(0);
    }
}

static void choice(HMENU parent, const wchar_t *name, unsigned first, unsigned index,
                   const wchar_t *const *labels, unsigned count) {
    HMENU items = CreatePopupMenu();
    for (unsigned i = 0; i < count; ++i)
        AppendMenuW(items, MF_STRING, first+i, labels[i]);
    CheckMenuRadioItem(items, first, first+count-1, first+index, MF_BYCOMMAND);
    AppendMenuW(parent, MF_POPUP, (UINT_PTR)items, name);
}

/* Opening the tray menu reads only small icons, keeping the animation cache
 * available for playback. Bitmaps live until TrackPopupMenu returns. */
enum { MENU_IMAGES = OUTFIT_COUNT + SNOW_COUNT };

static HBITMAP thumbnail(unsigned resource, int edge) {
    HICON icon = LoadImageW(app.instance, MAKEINTRESOURCEW(resource),
                           IMAGE_ICON, edge, edge, 0);
    if (!icon) return NULL;
    HDC dc = CreateCompatibleDC(NULL);
    BITMAPINFO bi = {0};
    bi.bmiHeader = (BITMAPINFOHEADER){
        .biSize=sizeof(BITMAPINFOHEADER), .biWidth=edge, .biHeight=-edge,
        .biPlanes=1, .biBitCount=32, .biCompression=BI_RGB
    };
    BYTE *pixels = NULL;
    HBITMAP image = dc ? CreateDIBSection(dc, &bi, DIB_RGB_COLORS, (void **)&pixels, NULL, 0) : NULL;
    HGDIOBJ old = image ? SelectObject(dc, image) : NULL;
    bool ok = false;
    if (old && pixels) {
        memset(pixels, 0, 4 * edge * edge);
        ok = DrawIconEx(dc, 0, 0, icon, edge, edge, 0, NULL, DI_NORMAL) != FALSE;
    }
    if (old) SelectObject(dc, old);
    if (dc) DeleteDC(dc);
    DestroyIcon(icon);
    if (!ok && image) DeleteObject(image);
    return ok ? image : NULL;
}

static HBITMAP illustrate(HMENU parent, UINT command, unsigned resource, int size) {
    HBITMAP image = thumbnail(resource, MulDiv(size, app.dpi ? (int)app.dpi : 96, 96));
    if (image) {
        MENUITEMINFOW item = {
            .cbSize = sizeof(MENUITEMINFOW), .fMask = MIIM_BITMAP, .hbmpItem = image
        };
        SetMenuItemInfoW(parent, command, FALSE, &item);
    }
    return image;
}

static HMENU gallery(HBITMAP images[SNOW_COUNT]) {
    HMENU menu = CreatePopupMenu();
    for (unsigned i = 0; i < LENGTH(groups); ++i) {
        HMENU items = CreatePopupMenu();
        for (unsigned j = 0; j < SNOW_COUNT; ++j) {
            if (clips[j].group != i) continue;
            AppendMenuW(items, MF_STRING, CMD_PREVIEW+j, clips[j].name);
            if (i == EXPRESSION_GROUP)
                images[j] = illustrate(items, CMD_PREVIEW+j, EXPRESSION_ID(app.outfit, j), 24);
        }
        AppendMenuW(menu, MF_POPUP, (UINT_PTR)items, groups[i]);
    }
    return menu;
}

static HMENU settings_menu(HBITMAP looks[MENU_IMAGES]) {
    HMENU choices = CreatePopupMenu();
    HMENU outfits = CreatePopupMenu();
    for (unsigned i = 0; i < OUTFIT_COUNT; ++i) {
        AppendMenuW(outfits, MF_STRING, CMD_OUTFIT+i, outfit_names[i]);
        looks[i] = illustrate(outfits, CMD_OUTFIT+i, PREVIEW_ID(i), 28);
    }
    CheckMenuRadioItem(outfits, CMD_OUTFIT, CMD_OUTFIT+OUTFIT_COUNT-1,
                       CMD_OUTFIT+app.outfit, MF_BYCOMMAND);
    AppendMenuW(choices, MF_POPUP, (UINT_PTR)outfits, L"换装");
    if (app.has_pointers)
        AppendMenuW(choices, app.pointers.active ? MF_CHECKED : 0, CMD_POINTER, L"草莓指针");
    AppendMenuW(choices, MF_STRING, CMD_PAUSE, app.paused ? L"继续跟随" : L"暂停跟随");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    const wchar_t *labels[] = {L"迷你 · 40", L"小 · 48", L"标准 · 64", L"大 · 80", L"特大 · 96"};
    const wchar_t *gaps[] = {L"近 · 4", L"标准 · 8", L"远 · 16"};
    const wchar_t *levels[] = {L"舒缓", L"标准", L"灵敏"};
    choice(choices, L"雪美大小", CMD_SIZE, app.size, labels, LENGTH(labels));
    choice(choices, L"指针间距", CMD_GAP, app.gap, gaps, LENGTH(gaps));
    choice(choices, L"快跑灵敏度", CMD_SPEED, app.speed, levels, LENGTH(levels));
    HMENU album = gallery(looks + OUTFIT_COUNT);
    AppendMenuW(choices, MF_POPUP | (app.paused ? MF_GRAYED : 0), (UINT_PTR)album, L"动作相册");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    AppendMenuW(choices, app.fullscreen ? MF_CHECKED : 0, CMD_FULLSCREEN, L"全屏时隐藏雪美");
    HMENU rest = CreatePopupMenu();
    AppendMenuW(rest, MF_STRING, CMD_ANIMATE_IDLE, L"保留动画");
    AppendMenuW(rest, MF_STRING, CMD_STILL_IDLE, L"打盹后静止");
    AppendMenuW(rest, MF_STRING, CMD_HIDE_IDLE, L"打盹后隐藏");
    CheckMenuRadioItem(rest, CMD_ANIMATE_IDLE, CMD_HIDE_IDLE, app.idle_mode, MF_BYCOMMAND);
    AppendMenuW(choices, MF_POPUP, (UINT_PTR)rest, L"休息方式");
    AppendMenuW(choices, app.remember ? MF_CHECKED : 0, CMD_REMEMBER, L"记住设置");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    AppendMenuW(choices, MF_STRING, CMD_EXIT, L"退出雪美");
    return choices;
}

static void menu(void) {
    if (app.in_menu || app.pairing) return;
    app.in_menu = true;
    period(0);
    hide();
    HBITMAP looks[MENU_IMAGES] = {0};
    HMENU choices = settings_menu(looks);
    POINT p = {0};
    GetCursorPos(&p);
    SetForegroundWindow(app.host);
    UINT selection = (UINT)TrackPopupMenu(choices, TPM_RIGHTBUTTON | TPM_RETURNCMD |
                  TPM_NONOTIFY | TPM_BOTTOMALIGN | TPM_CENTERALIGN,
                  p.x, p.y, 0, app.host, NULL);
    PostMessageW(app.host, WM_NULL, 0, 0);
    DestroyMenu(choices);
    for (unsigned i = 0; i < MENU_IMAGES; ++i)
        if (looks[i]) DeleteObject(looks[i]);
    app.in_menu = false;
    command(selection);
}

static LRESULT CALLBACK overlay(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_NCHITTEST) return HTTRANSPARENT;
    if (msg == WM_MOUSEACTIVATE) return MA_NOACTIVATE;
    if (msg == WM_CLOSE) return PostMessageW(app.host, WM_CLOSE, 0, 0);
    return DefWindowProcW(hwnd, msg, wp, lp);
}

static LRESULT CALLBACK host(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == app.taskbar_created && msg && !tray(NIM_ADD))
        PostMessageW(hwnd, WM_CLOSE, 0, 0);
    switch (msg) {
    case WM_TIMER: if (wp == TIMER) tick(); return 0;
    case MSG_ICON: {
        UINT event = LOWORD(lp);
        if (app.tray_v4 ? event == NIN_SELECT || event == NIN_KEYSELECT || event == WM_CONTEXTMENU
                        : event == WM_LBUTTONUP || event == WM_RBUTTONUP) menu();
        return 0;
    }
    case MSG_MENU: menu(); return 0;
    case WM_POWERBROADCAST:
        if (wp == PBT_APMSUSPEND) {
            hide();
            app.motion.ready = false;
        }
        return TRUE;
    case WM_DISPLAYCHANGE: case WM_SETTINGCHANGE: case WM_DPICHANGED:
        clear_gestures(&app.motion);
        app.monitor = NULL;
        if (msg != WM_DPICHANGED) app.motion.ready = false;
        if (msg == WM_SETTINGCHANGE && wp == SPI_SETCURSORS && !app.pairing &&
            app.pointers.active && scheme_changed(&app.pointers, &native_cursors))
            toggle_pointers();
        cursors();
        return 0;
    case WM_ENDSESSION:
        clear_gestures(&app.motion);
        if (wp && app.pointers.active) toggle_pointers();
        return 0;
    case WM_DESTROY:
        clear_gestures(&app.motion);
        period(0);
        if (app.pointers.active) toggle_pointers();
        tray(NIM_DELETE);
        if (app.view) DestroyWindow(app.view);
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}

static bool open_windows(HINSTANCE instance, bool use_saved) {
    app.instance = instance;
    app.has_pointers = pointers_embedded(instance);
    initial_settings(use_saved);
    app.preview = -1;
    app.taskbar_created = RegisterWindowMessageW(L"TaskbarCreated");
    WNDCLASSW wc = {.hInstance = instance, .lpfnWndProc = host, .lpszClassName = host_class};
    if (!RegisterClassW(&wc)) return false;
    wc.lpfnWndProc = overlay;
    wc.lpszClassName = view_class;
    if (!RegisterClassW(&wc)) return false;
    app.host = CreateWindowExW(WS_EX_TOOLWINDOW, host_class, title, WS_POPUP,
                               0, 0, 0, 0, NULL, NULL, instance, NULL);
    if (!app.host) return false;
    app.view = CreateWindowExW(WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE |
                               WS_EX_TOOLWINDOW | WS_EX_TOPMOST, view_class, title, WS_POPUP,
                               0, 0, 1, 1, NULL, NULL, instance, NULL);
    cursors();
    return app.view && painter_init(&app.painter);
}

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR line, int show) {
    (void)previous; (void)line; (void)show;
    HANDLE single = CreateMutexW(NULL, FALSE, L"Local\\Snowberry.Companion.1");
    if (!single) {
        MessageBoxW(NULL, L"无法检查雪美是否已经打开，请稍后再试。", title, MB_ICONERROR);
        return 1;
    }
    if (GetLastError() == ERROR_ALREADY_EXISTS) {
        HWND existing = FindWindowW(host_class, NULL);
        if (existing) PostMessageW(existing, MSG_MENU, 0, 0);
        CloseHandle(single);
        return 0;
    }
    int code = 1;
    HRESULT com = CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    if (SUCCEEDED(com) && open_windows(instance, true) && tray(NIM_ADD)) {
        if (app.has_pointers && app.want_pointers) toggle_pointers();
        tick();
        MSG msg;
        int status;
        while ((status = GetMessageW(&msg, NULL, 0, 0)) > 0) {
            TranslateMessage(&msg);
            DispatchMessageW(&msg);
        }
        if (status == 0) code = (int)msg.wParam;
    } else {
        MessageBoxW(NULL, L"无法启动雪美，请确认系统托盘可用。", title, MB_ICONERROR);
    }
    if (app.host && IsWindow(app.host)) DestroyWindow(app.host);
    if (app.pointers.active && !restore_pointers(&app.pointers, &native_cursors)) {
        MessageBoxW(NULL, L"指针未能自动恢复。按 Win + R，输入 main.cpl 并回车，"
                          L"在“指针”中选回原方案，点“应用”。", title, MB_ICONWARNING);
        for (unsigned i = 0; i < LENGTH(types); ++i) forget_cursor(&app.pointers.item[i]);
    }
    painter_clear(&app.painter);
    if (SUCCEEDED(com)) CoUninitialize();
    if (single) CloseHandle(single);
    return code;
}
