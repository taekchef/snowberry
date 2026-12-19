import AppKit
import CoreGraphics
import Foundation
import ImageIO

private enum Outfit: String { case berry, daisy }

// Each sheet contains a single action. Keep only the current sheet and its
// two most recent neighbors in memory instead of decoding both outfits.
private final class Art {
    let catalog: Catalog
    private let root: URL
    private var recent: [(key: String, image: CGImage)] = []

    init() throws {
        guard let resources = Bundle.main.resourceURL else { throw AssetError.badCatalog }
        root = resources.appendingPathComponent("assets")
        catalog = try Catalog(data: Data(contentsOf: resources.appendingPathComponent("frames.json")))
    }

    func frame(_ pose: Pose, in outfit: Outfit) throws -> CGImage {
        let key = outfit.rawValue + "/" + pose.clip.rawValue + ".png"
        let image: CGImage
        let size = catalog.edge
        let cols = catalog.columns
        if let index = recent.firstIndex(where: { $0.key == key }) {
            image = recent.remove(at: index).image
        } else {
            let rows = (catalog.count(pose.clip) + cols - 1) / cols
            let options = [kCGImageSourceShouldCacheImmediately: true] as CFDictionary
            let url = root.appendingPathComponent(key) as CFURL
            guard let source = CGImageSourceCreateWithURL(url, nil),
                  let decoded = CGImageSourceCreateImageAtIndex(source, 0, options),
                  decoded.width == size * cols, decoded.height == size * rows
            else { throw AssetError.missingFrame }
            image = decoded
        }
        if recent.count == 3 { recent.removeLast() }
        recent.insert((key, image), at: 0)
        let rect = CGRect(x: pose.index % cols * size, y: pose.index / cols * size,
                          width: size, height: size)
        guard let tile = image.cropping(to: rect) else { throw AssetError.missingFrame }
        return tile
    }
}

@MainActor private final class SpriteView: NSView {
    private var tile: CGImage?
    private var mirrored = false

    func show(_ frame: CGImage, mirrored: Bool) {
        tile = frame
        self.mirrored = mirrored
        needsDisplay = true
    }

    override func draw(_ dirtyRect: NSRect) {
        guard let context = NSGraphicsContext.current?.cgContext else { return }
        context.clear(bounds)
        guard let image = tile else { return }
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
    private var motion: Motion
    private var placement = Placement()
    private var lastPose: Pose?
    private var screen: NSScreen?
    private var timer: Timer?
    private var rate = 0
    private var paused = false
    private var menuOpen = false
    private var asleep = false
    private var respondToClicks = true
    private var still = NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
    private var outfit = Outfit.berry
    private var size: CGFloat = 64
    private var queued: Clip?
    private let greeting = Pose(clip: .arrow, index: 0, mirrored: false)

    init(art: Art) {
        self.art = art
        motion = Motion(art.catalog)
        super.init()
    }

    func applicationDidFinishLaunching(_ note: Notification) {
        let menu = NSMenu()
        menu.autoenablesItems = false
        menu.delegate = self
        status.menu = menu
        status.button?.toolTip = "雪美 · 换装、暂停或退出"
        let center = NSWorkspace.shared.notificationCenter
        center.addObserver(self, selector: #selector(sleeping), name: NSWorkspace.willSleepNotification, object: nil)
        center.addObserver(self, selector: #selector(waking), name: NSWorkspace.didWakeNotification, object: nil)
        restart()
    }

    func applicationWillTerminate(_ note: Notification) {
        setRate(0)
        NSWorkspace.shared.notificationCenter.removeObserver(self)
        NSStatusBar.system.removeStatusItem(status)
    }

    func applicationDidChangeScreenParameters(_ note: Notification) { restart() }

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
        item("雪美 · Snowberry", nil, in: menu).isEnabled = false
        _ = item(paused ? "继续跟随" : "暂停并隐藏", #selector(togglePause), in: menu)
        menu.addItem(.separator())
        _ = item("草莓装", #selector(changeOutfit), value: "berry", checked: outfit == .berry, in: menu)
        _ = item("雏菊毛衣", #selector(changeOutfit), value: "daisy", checked: outfit == .daisy, in: menu)
        let sizes = NSMenu()
        sizes.autoenablesItems = false
        for (n, label) in [(48, "小巧"), (64, "标准"), (96, "放大")] {
            _ = item("\(label)  ·  \(n) pt", #selector(resize), value: String(n),
                     checked: size == CGFloat(n), in: sizes)
        }
        item("大小", nil, in: menu).submenu = sizes
        menu.addItem(.separator())
        _ = item("静态跟随", #selector(toggleStill), checked: still, in: menu)
        item("回应点击和拖动", #selector(toggleClicks), checked: respondToClicks, in: menu).isEnabled = !still
        let gestures = NSMenu()
        gestures.autoenablesItems = false
        for (id, label) in [("joy", "送你一颗心"), ("shy", "害羞"), ("inspect", "看看雏菊"),
                            ("sing", "哼小曲"), ("dance", "跳舞"), ("nap", "打盹")] {
            _ = item(label, #selector(play), value: id, in: gestures)
        }
        let perform = item("做个动作", nil, in: menu)
        perform.submenu = gestures
        perform.isEnabled = !still && !paused
        menu.addItem(.separator())
        _ = item("退出雪美", #selector(quit), in: menu)
    }

    @objc private func togglePause() { paused.toggle(); restart() }
    @objc private func toggleStill() { still.toggle(); restart() }
    @objc private func toggleClicks() { respondToClicks.toggle(); restart() }
    @objc private func quit() { NSApp.terminate(nil) }

    @objc private func changeOutfit(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String, let skin = Outfit(rawValue: value) {
            outfit = skin
            restart()
        }
    }

    @objc private func resize(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String, let edge = Int(value) {
            size = CGFloat(edge)
            panel.setContentSize(NSSize(width: size, height: size))
            restart()
        }
    }

    @objc private func play(_ sender: NSMenuItem) {
        if let value = sender.representedObject as? String { queued = Clip(rawValue: value) }
    }

    private func restart() {
        motion = Motion(art.catalog)
        lastPose = nil
        screen = nil
        placement = Placement()
        if paused || asleep || menuOpen {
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
        guard !paused && !menuOpen && !asleep else { return }
        let now = ProcessInfo.processInfo.systemUptime
        let point = NSEvent.mouseLocation
        if screen?.frame.contains(point) != true {
            let screens = NSScreen.screens
            screen = screens.first { $0.frame.contains(point) }
                ?? screens.first { $0.frame.insetBy(dx: -1, dy: -1).contains(point) }
            placement = Placement()
        }
        guard let bounds = screen?.visibleFrame,
              let origin = placement.origin(now: now, point: point, size: size, bounds: bounds)
        else {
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
                                                    secondary: buttons & 2 != 0)
        if lastPose != pose {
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

@MainActor private func showAssetError() {
    let alert = NSAlert()
    alert.messageText = "雪美找不到完整的动作文件"
    alert.informativeText = "请重新解压完整的跟随包，保留 Resources 文件夹后再构建。"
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
