import AppKit
import CoreGraphics
import Foundation
import ImageIO

// Each sheet contains a single action. Keep only the current sheet and its
// two most recent neighbors in memory instead of decoding the whole wardrobe.
private final class Art {
    let catalog: Catalog
    private let root: URL
    private var recent: [(key: String, image: CGImage)] = []
    private var menus: [String: [Clip: CGImage]] = [:]

    init() throws {
        guard let resources = Bundle.main.resourceURL else { throw AssetError.badCatalog }
        root = resources.appendingPathComponent("assets")
        catalog = try Catalog(data: Data(contentsOf: resources.appendingPathComponent("frames.json")))
    }

    private func decode(_ key: String, count: Int, size: Int) throws -> CGImage {
        let cols = catalog.columns
        let rows = (count + cols - 1) / cols
        let options = [kCGImageSourceShouldCacheImmediately: true] as CFDictionary
        let url = root.appendingPathComponent(key) as CFURL
        guard let source = CGImageSourceCreateWithURL(url, nil),
              let decoded = CGImageSourceCreateImageAtIndex(source, 0, options),
              decoded.width == size * cols, decoded.height == size * rows
        else { throw AssetError.missingFrame }
        return decoded
    }

    private func tile(_ image: CGImage, at index: Int, size: Int) -> CGImage? {
        let cols = catalog.columns
        let rect = CGRect(x: index % cols * size, y: index / cols * size, width: size, height: size)
        return image.cropping(to: rect)
    }

    // Reading a separate thumbnail sheet keeps menu opening independent of
    // the much larger frame cache. If it is missing the menu still has text.
    func previews(in outfit: Outfit) -> [Clip: CGImage] {
        let key = outfit.id + "/menu.png"
        if let cached = menus[key] { return cached }
        let size = catalog.menuEdge
        var items: [Clip: CGImage] = [:]
        if let sheet = try? decode(key, count: Clip.allCases.count, size: size) {
            for clip in Clip.allCases {
                items[clip] = tile(sheet, at: catalog.icon(clip), size: size)
            }
        }
        menus[key] = items
        return items
    }

    func frame(_ pose: Pose, in outfit: Outfit) throws -> CGImage {
        let key = outfit.id + "/" + pose.clip.rawValue + ".png"
        let image: CGImage
        if let index = recent.firstIndex(where: { $0.key == key }) {
            image = recent.remove(at: index).image
        } else {
            image = try decode(key, count: catalog.count(pose.clip), size: catalog.edge)
        }
        if recent.count == 3 { recent.removeLast() }
        recent.insert((key, image), at: 0)
        guard let frame = tile(image, at: pose.index, size: catalog.edge)
        else { throw AssetError.missingFrame }
        return frame
    }
}

@MainActor private final class SpriteView: NSView {
    private var tile: CGImage?
    private var mirrored = false
    var drawingRig = false { didSet { needsDisplay = true } }

    func show(_ frame: CGImage, mirrored: Bool) {
        tile = frame
        self.mirrored = mirrored
        needsDisplay = true
    }

    override func draw(_ dirtyRect: NSRect) {
        guard let context = NSGraphicsContext.current?.cgContext else { return }
        context.clear(bounds)
        guard !drawingRig, let image = tile else { return }
        context.saveGState()
        if mirrored {
            context.translateBy(x: bounds.width, y: 0)
            context.scaleBy(x: -1, y: 1)
        }
        context.interpolationQuality = .high
        context.draw(image, in: bounds)
        context.restoreGState()
    }
}

@MainActor private final class SpritePanel: NSPanel {
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }

    static func make(_ sprite: SpriteView) -> SpritePanel {
        let panel = SpritePanel(contentRect: sprite.frame, styleMask: [.borderless, .nonactivatingPanel],
                                backing: .buffered, defer: false)
        panel.contentView = sprite
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = false
        panel.isMovable = false
        panel.ignoresMouseEvents = true
        panel.hidesOnDeactivate = false
        panel.isReleasedWhenClosed = false
        panel.level = .floating
        panel.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .ignoresCycle, .stationary]
        return panel
    }
}

@MainActor private final class Companion: NSObject, NSApplicationDelegate, NSMenuDelegate {
    private let art: Art
    private let status = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
    private let sprite = SpriteView(frame: NSRect(x: 0, y: 0, width: 64, height: 64))
    private lazy var panel = SpritePanel.make(sprite)
    #if SNOWBERRY_LIVE
    private lazy var stage = Stage(in: sprite)
    private var realTime = true
    #endif
    private var motion: Motion
    private var placement = Placement()
    private var lastPose: Pose?
    private var screen: NSScreen?
    private var timer: Timer?
    private var rate = 0
    private var paused = false
    private var menuOpen = false
    private var helpOpen = false
    private var asleep = false
    private var respondToClicks = true
    private var still = NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
    private var outfit: Outfit
    private var size = CompanionSize.standard
    private var spacing = Spacing.standard
    private var sensitivity = Sensitivity.standard
    private static let settingsKey = "SnowberrySettings.v1"
    private var rememberSettings = false
    private var queued: Clip?
    private let greeting = Pose(clip: .arrow, index: 0, mirrored: false)

    init(art: Art) {
        self.art = art
        let stored = UserDefaults.standard.data(forKey: Self.settingsKey)
        if let saved = SavedSettings.decode(stored, for: art.catalog),
           let selected = art.catalog.outfits.first(where: { $0.id == saved.outfit }) {
            rememberSettings = true
            outfit = selected
            size = saved.size
            spacing = saved.spacing
            sensitivity = saved.sensitivity
            still = saved.still || NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
            respondToClicks = saved.respondToClicks
        } else {
            outfit = art.catalog.outfits[0]
        }
        motion = Motion(art.catalog)
        super.init()
    }

    private func mainMenu() -> NSMenu {
        let menu = NSMenu()
        menu.autoenablesItems = false
        menu.delegate = self
        return menu
    }

    func applicationDidFinishLaunching(_ note: Notification) {
        #if SNOWBERRY_LIVE
        stage.onChange = { [weak self] active in
            self?.sprite.drawingRig = active
            if !active { self?.lastPose = nil }
        }
        #endif
        status.menu = mainMenu()
        status.button?.toolTip = "雪美 · 草莓指针、换装或退出"
        let center = NSWorkspace.shared.notificationCenter
        center.addObserver(self, selector: #selector(sleeping), name: NSWorkspace.willSleepNotification, object: nil)
        center.addObserver(self, selector: #selector(waking), name: NSWorkspace.didWakeNotification, object: nil)
        panel.setContentSize(NSSize(width: size.points, height: size.points))
        restart()
    }

    func applicationWillTerminate(_ note: Notification) {
        setRate(0)
        NSWorkspace.shared.notificationCenter.removeObserver(self)
        NSStatusBar.system.removeStatusItem(status)
    }

    func applicationDidChangeScreenParameters(_ note: Notification) { restart() }

    // A crowded menu bar can hide the status item behind the camera notch.
    // Reopening the existing app offers the same controls at the pointer.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        guard !menuOpen && !helpOpen && !asleep else { return false }
        let menu = mainMenu()
        menuNeedsUpdate(menu)
        _ = menu.popUp(positioning: nil, at: NSEvent.mouseLocation, in: nil)
        return false
    }

    @objc private func sleeping(_ note: Notification) { asleep = true; restart() }
    @objc private func waking(_ note: Notification) { asleep = false; restart() }

    // Hide the companion and stop reading pointer state during menu interaction.
    func menuWillOpen(_ menu: NSMenu) { menuOpen = true; restart() }
    func menuDidClose(_ menu: NSMenu) { menuOpen = false; restart() }

    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        func item(_ text: String, _ action: Selector?, value: String = "",
                  checked: Bool = false, in parent: NSMenu) -> NSMenuItem {
            let choice = NSMenuItem(title: text, action: action, keyEquivalent: "")
            choice.target = self
            choice.representedObject = value
            choice.state = checked ? .on : .off
            parent.addItem(choice)
            return choice
        }
        let pointers = NSMenu(title: "草莓指针")
        pointers.autoenablesItems = false
        let suggestion = StrawberryCape.recommended(size: size, still: still)
        _ = item("导入到 Mousecape", #selector(importCape), value: suggestion.rawValue, in: pointers)
        item(suggestion.title + " · 选中主题后点 Apply Cape", nil, in: pointers).isEnabled = false
        if ProcessInfo.processInfo.operatingSystemVersion.majorVersion >= 26 {
            item("请先确认 Mousecape 支持当前系统", nil, in: pointers).isEnabled = false
        }
        let variants = NSMenu(title: "导入其他样式")
        variants.autoenablesItems = false
        for cape in StrawberryCape.allCases where cape != suggestion {
            _ = item(cape.title, #selector(importCape), value: cape.rawValue, in: variants)
        }
        item("导入其他样式", nil, in: pointers).submenu = variants
        _ = item("在访达中显示", #selector(revealCape), value: suggestion.rawValue, in: pointers)
        if mousecapeApp != nil {
            pointers.addItem(.separator())
            _ = item("打开 Mousecape，按 ⌘R 恢复", #selector(showMousecape), in: pointers)
        }
        item("草莓指针", nil, in: menu).submenu = pointers
        let outfits = NSMenu(title: "换装")
        outfits.autoenablesItems = false
        for option in art.catalog.outfits {
            let choice = item(option.title, #selector(changeOutfit), value: option.id,
                              checked: option == outfit, in: outfits)
            if let image = art.previews(in: option)[.arrow] {
                choice.image = NSImage(cgImage: image, size: NSSize(width: 24, height: 24))
            }
        }
        item("换装", nil, in: menu).submenu = outfits
        _ = item(paused ? "继续跟随" : "暂停跟随", #selector(togglePause), in: menu)
        menu.addItem(.separator())
        let sizes = NSMenu(title: "雪美大小")
        sizes.autoenablesItems = false
        for option in CompanionSize.allCases {
            let title = "\(option.rawValue) pt" + (option == .standard ? "  ·  默认" : "")
            _ = item(title, #selector(resize), value: String(option.rawValue),
                     checked: size == option, in: sizes)
        }
        item(sizes.title, nil, in: menu).submenu = sizes
        let gaps = NSMenu(title: "指针间距")
        gaps.autoenablesItems = false
        for option in Spacing.allCases {
            _ = item("\(option.title)  ·  \(option.rawValue) pt", #selector(changeSpacing),
                     value: String(option.rawValue), checked: spacing == option, in: gaps)
        }
        item(gaps.title, nil, in: menu).submenu = gaps
        let speeds = NSMenu(title: "快跑灵敏度")
        speeds.autoenablesItems = false
        for option in Sensitivity.allCases {
            _ = item(option.rawValue, #selector(changeSensitivity), value: option.rawValue,
                     checked: sensitivity == option, in: speeds)
        }
        let tuning = item(speeds.title, nil, in: menu)
        tuning.submenu = speeds
        tuning.isEnabled = !still
        let gestures = NSMenu(title: "动作相册")
        gestures.autoenablesItems = false
        let previews = art.previews(in: outfit)
        for group in art.catalog.groups {
            let choices = NSMenu(title: group.title)
            choices.autoenablesItems = false
            for clip in group.clips {
                let choice = item(art.catalog.action(clip), #selector(play), value: clip.rawValue, in: choices)
                if let pose = previews[clip] {
                    choice.image = NSImage(cgImage: pose, size: NSSize(width: 20, height: 20))
                }
            }
            let header = item("\(group.title)  ·  \(group.clips.count)", nil, in: gestures)
            header.submenu = choices
        }
        let perform = item(gestures.title, nil, in: menu)
        perform.submenu = gestures
        perform.isEnabled = !still && !paused
        menu.addItem(.separator())
        #if SNOWBERRY_LIVE
        let rendering = stage.faulty ? "实时 3D（当前用兼容动画）" : "实时 3D"
        _ = item(rendering, #selector(toggleLive), checked: realTime, in: menu)
        #endif
        _ = item("静态跟随", #selector(toggleStill), checked: still, in: menu)
        item("回应点击、拖动和手势", #selector(toggleClicks), checked: respondToClicks, in: menu).isEnabled = !still
        _ = item("记住设置", #selector(toggleRemember), checked: rememberSettings, in: menu)
        menu.addItem(.separator())
        item("退出雪美", #selector(quit), in: menu).toolTip =
            "下次双击 Snowberry.app。恢复指针请在 Mousecape 按 ⌘R。"
    }

    @objc private func togglePause() { paused.toggle(); restart() }
    #if SNOWBERRY_LIVE
    @objc private func toggleLive() { realTime.toggle(); restart() }
    #endif
    @objc private func toggleStill() { still.toggle(); settingsChanged() }
    @objc private func toggleClicks() { respondToClicks.toggle(); settingsChanged() }
    @objc private func quit() { NSApp.terminate(nil) }

    @objc private func toggleRemember() {
        rememberSettings.toggle()
        if rememberSettings {
            saveSettings()
        } else {
            UserDefaults.standard.removeObject(forKey: Self.settingsKey)
        }
    }

    private func saveSettings() {
        let options = SavedSettings(outfit: outfit.id, size: size, spacing: spacing, sensitivity: sensitivity,
                                    still: still, respondToClicks: respondToClicks)
        if let data = try? JSONEncoder().encode(options) {
            UserDefaults.standard.set(data, forKey: Self.settingsKey)
        }
    }

    private func settingsChanged() {
        if rememberSettings { saveSettings() }
        restart()
    }

    @objc private func changeOutfit(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String,
           let skin = art.catalog.outfits.first(where: { $0.id == value }) {
            outfit = skin
            settingsChanged()
        }
    }

    @objc private func resize(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String,
           let n = Int(value), let selected = CompanionSize(rawValue: n) {
            size = selected
            panel.setContentSize(NSSize(width: size.points, height: size.points))
            settingsChanged()
        }
    }

    @objc private func changeSpacing(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String,
           let n = Int(value), let selected = Spacing(rawValue: n) {
            spacing = selected
            settingsChanged()
        }
    }

    @objc private func changeSensitivity(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String, let selected = Sensitivity(rawValue: value) {
            sensitivity = selected
            settingsChanged()
        }
    }

    @objc private func play(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String { queued = Clip(rawValue: value) }
    }

    private func restart() {
        #if SNOWBERRY_LIVE
        stage.reset(discard: still || !realTime || asleep)
        #endif
        motion.restart(sensitivity: sensitivity)
        lastPose = nil
        screen = nil
        placement = Placement()
        if paused || asleep || menuOpen || helpOpen {
            setRate(0)
            panel.orderOut(nil)
        } else {
            setRate(60)
        }
        if let image = try? art.frame(greeting, in: outfit) {
            status.button?.image = NSImage(cgImage: image, size: NSSize(width: 20, height: 20))
        }
        status.button?.title = paused ? "暂停" : ""
        status.button?.imagePosition = paused ? .imageLeading : .imageOnly
    }

    private func setRate(_ hz: Int) {
        guard rate != hz else { return }
        timer?.invalidate()
        timer = nil
        rate = hz
        guard hz > 0 else { return }
        let tick = Timer(timeInterval: 1 / Double(hz), target: self,
                         selector: #selector(update), userInfo: nil, repeats: true)
        tick.tolerance = 0.002
        RunLoop.main.add(tick, forMode: .common)
        timer = tick
    }

    @objc private func update(_ tick: Timer) {
        guard !paused && !menuOpen && !helpOpen && !asleep else { return }
        let now = ProcessInfo.processInfo.systemUptime
        let point = NSEvent.mouseLocation
        let sameScreen = screen?.frame.contains(point) == true
        if !sameScreen {
            let screens = NSScreen.screens
            screen = screens.first { $0.frame.contains(point) }
                ?? screens.first { $0.frame.insetBy(dx: -1, dy: -1).contains(point) }
            placement = Placement()
        }
        guard let bounds = screen?.visibleFrame else {
            // Drop an unfinished gesture as soon as the display disappears.
            motion.restart(sensitivity: sensitivity)
            panel.orderOut(nil)
            return
        }
        if let selected = queued {
            motion.preview(selected, now: now, point: point)
            queued = nil
        }
        let buttons = !still && respondToClicks ? NSEvent.pressedMouseButtons : 0
        let pose = still ? greeting : motion.sample(now: now, point: point,
                                                    held: buttons & 1 != 0,
                                                    secondary: buttons & 2 != 0,
                                                    allowGestures: sameScreen && respondToClicks && buttons == 0)
        guard let origin = placement.origin(now: now, point: point, size: size.points,
                                            bounds: bounds, spacing: spacing, clip: pose.clip)
        else {
            panel.orderOut(nil)
            return
        }
        #if SNOWBERRY_LIVE
        if realTime && !still {
            if !sameScreen { stage.reset() }
            stage.update(pose, now: now, point: point, frame: motion.rigFrame, outfit: outfit.id)
        }
        #endif
        if !sprite.drawingRig && lastPose != pose {
            do {
                sprite.show(try art.frame(pose, in: outfit), mirrored: pose.mirrored)
                lastPose = pose
            } catch {
                setRate(0)
                panel.orderOut(nil)
                showAssetError()
                NSApp.terminate(nil)
                return
            }
        }
        if panel.frame.origin != origin { panel.setFrameOrigin(origin) }
        if !panel.isVisible { panel.orderFrontRegardless() }
        setRate((still || pose.clip == .nap) ? 40 : 60)
    }
}

// Only send a selected local document to Mousecape when asked. Mousecape
// handles Apply Cape and Restore Defaults. There is no system cursor hook.
private extension Companion {
    var mousecapeApp: URL? {
        NSWorkspace.shared.urlForApplication(withBundleIdentifier: "com.alexzielenski.Mousecape")
    }

    @objc func showMousecape() {
        guard let app = mousecapeApp else { return }
        NSWorkspace.shared.openApplication(at: app, configuration: NSWorkspace.OpenConfiguration(),
                                           completionHandler: nil)
    }

    func capeURL(_ sender: NSMenuItem) -> URL? {
        guard let key = sender.representedObject as? String,
              let cape = StrawberryCape(rawValue: key),
              let resources = Bundle.main.resourceURL else { return nil }
        let version = ProcessInfo.processInfo.operatingSystemVersion.majorVersion
        let url = resources.appendingPathComponent(cape.path(majorVersion: version))
        guard FileManager.default.isReadableFile(atPath: url.path) else {
            let alert = NSAlert()
            alert.messageText = "找不到草莓指针"
            alert.informativeText = "请在新文件夹里完整解压，再双击 Snowberry.command。"
            _ = presentHelp(alert)
            return nil
        }
        return url
    }

    func presentHelp(_ alert: NSAlert) -> NSApplication.ModalResponse {
        helpOpen = true
        restart()
        defer { helpOpen = false; restart() }
        alert.window.level = .floating
        return alert.runModal()
    }

    @objc func revealCape(_ sender: NSMenuItem) {
        guard let url = capeURL(sender) else { return }
        NSWorkspace.shared.activateFileViewerSelecting([url])
    }

    @objc func importCape(_ sender: NSMenuItem) {
        guard let url = capeURL(sender) else { return }
        let desktop = NSWorkspace.shared
        guard let app = mousecapeApp else {
            let alert = NSAlert()
            alert.messageText = "配上草莓指针需要 Mousecape"
            alert.informativeText = "装好后再点「导入到 Mousecape」。现在也可以用原来的指针。"
            alert.addButton(withTitle: "打开下载页")
            alert.addButton(withTitle: "稍后")
            alert.addButton(withTitle: "查看指针文件")
            switch presentHelp(alert) {
            case .alertFirstButtonReturn:
                if let site = URL(string: "https://github.com/alexzielenski/Mousecape/releases") {
                    desktop.open(site)
                }
            case .alertThirdButtonReturn:
                desktop.activateFileViewerSelecting([url])
            default: break
            }
            return
        }
        desktop.open([url], withApplicationAt: app, configuration: NSWorkspace.OpenConfiguration()) {
            [weak self] _, error in
            guard error != nil, let owner = self else { return }
            DispatchQueue.main.async {
                let alert = NSAlert()
                alert.messageText = "请手动导入草莓指针"
                alert.informativeText = "把选中的文件拖到程序坞的 Mousecape 图标上，再点 Capes → Apply Cape。"
                alert.addButton(withTitle: "在访达中显示")
                alert.addButton(withTitle: "取消")
                if owner.presentHelp(alert) == .alertFirstButtonReturn {
                    NSWorkspace.shared.activateFileViewerSelecting([url])
                }
            }
        }
    }
}

@MainActor private func showAssetError() {
    let alert = NSAlert()
    alert.messageText = "雪美找不到完整的动作文件"
    alert.informativeText = "请在新文件夹里完整解压，再双击 Snowberry.command。"
    alert.runModal()
}

@main enum Snowberry {
    @MainActor static func main() {
        let app = NSApplication.shared
        app.setActivationPolicy(.accessory)
        do {
            let delegate = try Companion(art: Art())
            app.delegate = delegate
            withExtendedLifetime(delegate) { app.run() }
        } catch {
            showAssetError()
        }
    }
}
