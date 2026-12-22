import AppKit
import WebKit

// One transparent, mouse-transparent subview inside the existing floating
// panel. The renderer is bundled, with a deny-all network policy. It only
// receives pose, timing and velocity, never absolute desktop coordinates.
@MainActor final class Stage {
    private weak var host: NSView?
    private var web: WKWebView?
    private var costume: String?
    private var pending = false
    private var generation = 0
    private var sentAt = 0.0
    private var lastPoint = CGPoint.zero
    private var lastCheck = 0.0
    private(set) var faulty = false
    private(set) var showing = false
    var onChange: ((Bool) -> Void)?

    init(in host: NSView) { self.host = host }

    private func reveal(_ value: Bool) {
        guard value != showing else { return }
        showing = value
        web?.alphaValue = value ? 1 : 0
        onChange?(value)
    }

    func reset(discard: Bool = false) {
        generation += 1
        sentAt = 0
        lastCheck = 0
        pending = false
        reveal(false)
        if discard {
            web?.stopLoading()
            web?.removeFromSuperview()
            web = nil
            costume = nil
            faulty = false
        }
    }

    private func select(_ name: String) {
        reset(discard: true)
        costume = name
        guard let host = host,
              let url = Bundle.main.url(forResource: name, withExtension: "html", subdirectory: "Stage")
        else { faulty = true; return }
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .nonPersistent()
        config.preferences.javaScriptCanOpenWindowsAutomatically = false
        let view = WKWebView(frame: host.bounds, configuration: config)
        view.autoresizingMask = [.width, .height]
        view.underPageBackgroundColor = .clear
        // Older versions of WebKit may not expose transparent page drawing.
        // Keep using the native sheets if a clear background is unavailable.
        guard view.responds(to: NSSelectorFromString("setDrawsBackground:")) ||
              view.responds(to: NSSelectorFromString("_setDrawsBackground:"))
        else { faulty = true; return }
        view.setValue(false, forKey: "drawsBackground")
        view.alphaValue = 0
        host.addSubview(view)
        web = view
        view.loadFileURL(url, allowingReadAccessTo: url)
    }

    func update(_ pose: Pose, now: Double, point: CGPoint, frame: Double, outfit: String) {
        if outfit != costume { select(outfit) }
        guard !faulty, let view = web, !view.isLoading else { return }
        if pending {
            // Coalesce updates instead of filling the WebKit queue on a
            // slow machine. If it stalls the sprite is immediately available.
            if now - sentAt > 0.22 { reveal(false) }
            if now - sentAt > 1.5 { faulty = true }
            return
        }
        guard showing || now - lastCheck >= 0.075 else { return }
        let dt = now - sentAt
        let fresh = sentAt == 0 || dt <= 0 || dt > 0.35
        let vx = fresh ? 0 : Double(point.x - lastPoint.x) / dt
        let vy = fresh ? 0 : Double(lastPoint.y - point.y) / dt
        let spec: [String: Any] = ["id": pose.clip.rawValue, "right": pose.mirrored,
                                   "frame": frame, "vx": vx, "vy": vy, "dt": fresh ? 0 : dt]
        guard let bytes = try? JSONSerialization.data(withJSONObject: spec),
              let input = String(data: bytes, encoding: .utf8) else { return }
        sentAt = now
        lastCheck = now
        lastPoint = point
        pending = true
        let token = generation
        view.evaluateJavaScript("window.drawSnow && window.drawSnow(" + input + ")") {
            [weak self] result, error in
            guard let owner = self, token == owner.generation else { return }
            owner.pending = false
            let state = (result as? NSNumber)?.intValue ?? 0
            if error != nil || state < 0 { owner.faulty = true }
            owner.reveal(!owner.faulty && state > 0)
        }
    }
}
