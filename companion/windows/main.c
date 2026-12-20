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
static const wchar_t host_class[] = L"Snowberry.Companion.Tray.1";
static const wchar_t view_class[] = L"Snowberry.Companion.Sprite.1";
static const wchar_t title[] = L"Snowberry 雪美跟随";
static const unsigned sizes[] = {40, 48, 64, 80, 96};
static const Sensitivity speeds[] = {SPEED_RELAXED, SPEED_NORMAL, SPEED_SENSITIVE};
enum {
    MSG_ICON = WM_APP + 1, MSG_MENU,
    TIMER = 1, CMD_PAUSE, CMD_EXIT, CMD_FULLSCREEN,
    CMD_ANIMATE_IDLE, CMD_STILL_IDLE, CMD_HIDE_IDLE,
    CMD_BERRY, CMD_DAISY, CMD_SIZE = 20, CMD_GAP = 30, CMD_SPEED = 40, CMD_PREVIEW = 100
};

static struct {
    HINSTANCE instance;
    HWND host, view;
    UINT taskbar_created, period;
    bool tray_v4, in_menu, paused, fullscreen;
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

typedef struct { LPCWSTR resource; Clip id; } CursorType;
static const CursorType types[] = {
    {IDC_ARROW, SNOW_ARROW}, {IDC_HAND, SNOW_LINK}, {IDC_IBEAM, SNOW_TEXT},
    {IDC_CROSS, SNOW_PRECISION}, {IDC_SIZEALL, SNOW_MOVE}, {IDC_WAIT, SNOW_WAIT},
    {IDC_NO, SNOW_UNAVAILABLE}, {IDC_HELP, SNOW_HELP}, {IDC_SIZEWE, SNOW_EW},
    {IDC_SIZENS, SNOW_NS}, {IDC_SIZENWSE, SNOW_NWSE}, {IDC_SIZENESW, SNOW_NESW},
    {IDC_APPSTARTING, SNOW_PROGRESS}, {MAKEINTRESOURCEW(32631), SNOW_PEN},
    {IDC_UPARROW, SNOW_ALTERNATE}, {IDC_PIN, SNOW_LOCATION}, {IDC_PERSON, SNOW_PERSON}
};
static HCURSOR handles[LENGTH(types)];

static void cursors(void) {
    for (unsigned i = 0; i < LENGTH(types); ++i)
        handles[i] = LoadCursorW(NULL, types[i].resource);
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
        MessageBoxW(app.host, L"暂时无法显示雪美，请重新启动跟随程序。", title, MB_ICONERROR);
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
    data.hIcon = LoadImageW(app.instance, MAKEINTRESOURCEW(app.outfit ? 102 : 101), IMAGE_ICON,
                           GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON), LR_SHARED);
    lstrcpyW(data.szTip, app.paused ? L"雪美 · 已暂停，单击打开菜单" :
             app.outfit ? L"雪美 · 雏菊毛衣，单击打开菜单" : L"雪美 · 草莓装，单击打开菜单");
    if (!Shell_NotifyIconW(action, &data)) return false;
    if (action == NIM_ADD) {
        data.uVersion = NOTIFYICON_VERSION_4;
        app.tray_v4 = Shell_NotifyIconW(NIM_SETVERSION, &data) != FALSE;
    }
    return true;
}

static void command(unsigned id) {
    switch (id) {
    case CMD_EXIT: PostMessageW(app.host, WM_CLOSE, 0, 0); return;
    case CMD_PAUSE: app.paused = !app.paused; break;
    case CMD_BERRY: case CMD_DAISY:
        app.outfit = id - CMD_BERRY;
        app.warm = 0;
        break;
    case CMD_FULLSCREEN: app.fullscreen = !app.fullscreen; app.checked = 0; break;
    case CMD_ANIMATE_IDLE: case CMD_STILL_IDLE: case CMD_HIDE_IDLE:
        app.idle_mode = id;
        break;
    default:
        if (id >= CMD_SIZE && id < CMD_SIZE + LENGTH(sizes)) app.size = id - CMD_SIZE;
        if (id >= CMD_GAP && id < CMD_GAP + 3) app.gap = id - CMD_GAP;
        if (id >= CMD_SPEED && id < CMD_SPEED + LENGTH(speeds)) app.speed = id - CMD_SPEED;
        if (id >= CMD_PREVIEW && id < CMD_PREVIEW + SNOW_COUNT && !app.paused)
            app.preview = (int)(id - CMD_PREVIEW);
        break;
    }
    tray(NIM_MODIFY);
    app.motion.ready = false;
    if (!app.paused) tick();
    else {
        hide();
        period(0);
    }
}

static HMENU gallery(void) {
    HMENU menu = CreatePopupMenu();
    for (unsigned i = 0; i < LENGTH(groups); ++i) {
        HMENU items = CreatePopupMenu();
        for (unsigned j = 0; j < SNOW_COUNT; ++j) {
            if (clips[j].group == i)
                AppendMenuW(items, MF_STRING, CMD_PREVIEW+j, clips[j].name);
        }
        AppendMenuW(menu, MF_POPUP, (UINT_PTR)items, groups[i]);
    }
    return menu;
}

static void choice(HMENU parent, const wchar_t *name, unsigned first, unsigned index,
                   const wchar_t *const *labels, unsigned count) {
    HMENU items = CreatePopupMenu();
    for (unsigned i = 0; i < count; ++i)
        AppendMenuW(items, MF_STRING, first+i, labels[i]);
    CheckMenuRadioItem(items, first, first+count-1, first+index, MF_BYCOMMAND);
    AppendMenuW(parent, MF_POPUP, (UINT_PTR)items, name);
}

static void menu(void) {
    if (app.in_menu) return;
    app.in_menu = true;
    period(0);
    hide();
    HMENU choices = CreatePopupMenu();
    AppendMenuW(choices, MF_STRING, CMD_PAUSE, app.paused ? L"继续跟随" : L"暂停跟随");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    AppendMenuW(choices, MF_STRING, CMD_BERRY, L"草莓装");
    AppendMenuW(choices, MF_STRING, CMD_DAISY, L"雏菊毛衣");
    CheckMenuRadioItem(choices, CMD_BERRY, CMD_DAISY, CMD_BERRY+app.outfit, MF_BYCOMMAND);
    const wchar_t *labels[] = {L"迷你 · 40", L"小 · 48", L"标准 · 64", L"大 · 80", L"特大 · 96"};
    const wchar_t *gaps[] = {L"近 · 4", L"标准 · 8", L"远 · 16"};
    const wchar_t *levels[] = {L"舒缓", L"标准", L"灵敏"};
    choice(choices, L"雪美大小", CMD_SIZE, app.size, labels, LENGTH(labels));
    choice(choices, L"指针间距", CMD_GAP, app.gap, gaps, LENGTH(gaps));
    choice(choices, L"快跑灵敏度", CMD_SPEED, app.speed, levels, LENGTH(levels));
    AppendMenuW(choices, MF_POPUP | (app.paused ? MF_GRAYED : 0), (UINT_PTR)gallery(), L"动作相册");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    AppendMenuW(choices, app.fullscreen ? MF_CHECKED : 0, CMD_FULLSCREEN, L"全屏时隐藏");
    HMENU rest = CreatePopupMenu();
    AppendMenuW(rest, MF_STRING, CMD_ANIMATE_IDLE, L"保留动画");
    AppendMenuW(rest, MF_STRING, CMD_STILL_IDLE, L"打盹后静止");
    AppendMenuW(rest, MF_STRING, CMD_HIDE_IDLE, L"打盹后隐藏");
    CheckMenuRadioItem(rest, CMD_ANIMATE_IDLE, CMD_HIDE_IDLE, app.idle_mode, MF_BYCOMMAND);
    AppendMenuW(choices, MF_POPUP, (UINT_PTR)rest, L"休息方式");
    AppendMenuW(choices, MF_SEPARATOR, 0, NULL);
    AppendMenuW(choices, MF_STRING, CMD_EXIT, L"退出雪美");
    POINT p = {0};
    GetCursorPos(&p);
    SetForegroundWindow(app.host);
    UINT selection = (UINT)TrackPopupMenu(choices, TPM_RIGHTBUTTON | TPM_RETURNCMD |
                  TPM_NONOTIFY | TPM_BOTTOMALIGN | TPM_CENTERALIGN,
                  p.x, p.y, 0, app.host, NULL);
    PostMessageW(app.host, WM_NULL, 0, 0);
    DestroyMenu(choices);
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
    case WM_DISPLAYCHANGE: case WM_SETTINGCHANGE: case WM_DPICHANGED:
        app.monitor = NULL;
        if (msg != WM_DPICHANGED) app.motion.ready = false;
        cursors();
        return 0;
    case WM_DESTROY:
        period(0);
        tray(NIM_DELETE);
        if (app.view) DestroyWindow(app.view);
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}

static bool open_windows(HINSTANCE instance) {
    app.instance = instance;
    app.size = 2;
    app.gap = STANDARD_GAP;
    app.speed = 1;
    app.idle_mode = CMD_ANIMATE_IDLE;
    app.preview = -1;
    app.fullscreen = true;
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
    if (single && GetLastError() == ERROR_ALREADY_EXISTS) {
        HWND existing = FindWindowW(host_class, NULL);
        if (existing) PostMessageW(existing, MSG_MENU, 0, 0);
        CloseHandle(single);
        return 0;
    }
    int code = 1;
    HRESULT com = CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    if (SUCCEEDED(com) && open_windows(instance) && tray(NIM_ADD)) {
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
    painter_clear(&app.painter);
    if (SUCCEEDED(com)) CoUninitialize();
    if (single) CloseHandle(single);
    return code;
}
