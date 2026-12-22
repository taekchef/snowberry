// All timing uses a monotonic clock. Coordinates are in logical screen points.
// This file has no access to input APIs, windows or persistent storage.
import Foundation

enum CompanionSize: Int, CaseIterable, Codable {
    case tiny = 40, small = 48, standard = 64, large = 80, largest = 96
    var points: CGFloat { CGFloat(rawValue) }
}

struct Outfit: Decodable, Equatable {
    let id, title: String
}

// Only recommend a matching cape. Changing clothes, size or reduced motion
// never changes a system preference or silently imports a different cape.
enum StrawberryCape: String, CaseIterable {
    case animated32, animated48, static32, static48

    static func recommended(size: CompanionSize, still: Bool) -> StrawberryCape {
        switch size {
        case .tiny, .small, .standard: return still ? .static32 : .animated32
        case .large, .largest: return still ? .static48 : .animated48
        }
    }

    var points: Int { self == .animated48 || self == .static48 ? 48 : 32 }
    var isStill: Bool { self == .static32 || self == .static48 }
    var title: String { "\(points) pt · " + (isStill ? "静态" : "动态") }

    func path(majorVersion: Int) -> String {
        let platform = majorVersion >= 26 ? "macOS-26-and-later" : "macOS-15-and-earlier"
        let style = isStill ? "Static" : "Animated"
        return "Pointers/\(platform)/\(style)/Strawberry-\(points)pt.cape"
    }
}

enum Spacing: Int, CaseIterable, Codable {
    case near = 4, standard = 8, far = 16
    var points: CGFloat { CGFloat(rawValue) }
    var title: String {
        switch self {
        case .near: return "近"
        case .standard: return "标准"
        case .far: return "远"
        }
    }
}

enum Sensitivity: String, CaseIterable, Codable {
    case easy = "舒缓", standard = "标准", fast = "灵敏"
    private var factor: Double {
        switch self {
        case .easy: return 1.25
        case .standard: return 1
        case .fast: return 0.8
        }
    }
    var startRunning: Double { 700 * factor }
    var stopRunning: Double { 445 * factor }
}

// This allowlist is the entire optional preference payload. No cursor
// coordinates, input samples, animations, or Mousecape state are persisted.
struct SavedSettings: Codable, Equatable {
    let outfit: String
    let size: CompanionSize
    let spacing: Spacing
    let sensitivity: Sensitivity
    let still: Bool
    let respondToClicks: Bool

    static func decode(_ data: Data?, for catalog: Catalog) -> SavedSettings? {
        guard let data = data,
              let value = try? JSONDecoder().decode(Self.self, from: data),
              catalog.outfits.contains(where: { $0.id == value.outfit }) else { return nil }
        return value
    }
}

enum Clip: String, CaseIterable {
    case walk, run, rise, dive, climb, glide, brake, tug, land
    case joy, shy, nap, curious, dance, inspect, sing
    case shiver, sneeze, yawn, stretch, clap, laugh, surprise, idea
    case cry, pout, sigh, love, sparkle, sweep, water, snack
    case arrow, link, text, precision, move, wait, unavailable, help
    case ew, ns, nwse, nesw, grab, grabbing
    case zoomIn = "zoom-in", zoomOut = "zoom-out"
    case progress, pen, alternate, location, person, copy, alias, context
    case verticalText = "vertical-text"
    case cell, col, row, scroll
    case noDrop = "no-drop"
    case picker, erase

    var moving: Bool {
        switch self {
        case .walk, .run, .rise, .dive, .climb, .glide: return true
        default: return false
        }
    }
    var directional: Bool {
        switch self {
        case .walk, .run, .brake, .climb, .glide, .tug: return true
        default: return false
        }
    }
    var gesture: Bool { self == .shiver || self == .love || self == .sparkle || self == .yawn }

    // The source is 20 fps. Adjust only locomotion, never timed expressions.
    func cadence(speed: Double) -> Double {
        func ramp(_ low: Double, _ high: Double) -> Double {
            min(1, max(0, (speed - low) / (high - low)))
        }
        switch self {
        case .walk: return 0.78 + 0.42 * ramp(45, 560)
        case .run: return 0.90 + 0.36 * ramp(445, 1650)
        case .rise, .dive, .climb, .glide: return 0.84 + 0.38 * ramp(45, 1200)
        default: return 1
        }
    }
}

enum AssetError: Error { case badCatalog, missingFrame }

struct Catalog {
    struct Group {
        let title: String
        let clips: [Clip]
    }

    private struct Index: Decodable {
        struct Item: Decodable {
            let frames, icon: Int
            let action, group: String
        }
        let fps, edge, menuEdge, columns: Int
        let clips: [String: Item]
        let outfits: [Outfit]
    }

    let edge: Int
    let menuEdge: Int
    let columns: Int
    let fps: Double
    let groups: [Group]
    let outfits: [Outfit]
    private let entries: [Clip: Index.Item]

    init(data: Data) throws {
        let index = try JSONDecoder().decode(Index.self, from: data)
        let titles = ["跟随", "表情", "常用", "调整", "拖放", "工具"]
        guard index.fps == 20, index.edge == 192, index.menuEdge == 48, index.columns == 8,
              index.outfits.first?.id == "berry",
              Set(index.outfits.map(\.id)).count == index.outfits.count,
              index.outfits.allSatisfy({ outfit in
                  !outfit.title.isEmpty && !outfit.id.isEmpty &&
                      outfit.id.utf8.allSatisfy { (97...122).contains($0) }
              }),
              index.clips.count == Clip.allCases.count,
              Set(index.clips.values.map(\.icon)) == Set(0..<Clip.allCases.count)
        else { throw AssetError.badCatalog }
        var table: [Clip: Index.Item] = [:]
        for clip in Clip.allCases {
            guard let item = index.clips[clip.rawValue], (2...120).contains(item.frames),
                  !item.action.isEmpty, titles.contains(item.group)
            else { throw AssetError.badCatalog }
            table[clip] = item
        }
        groups = titles.map { title in
            Group(title: title, clips: Clip.allCases.filter { table[$0]?.group == title })
        }
        outfits = index.outfits
        edge = index.edge
        menuEdge = index.menuEdge
        columns = index.columns
        fps = Double(index.fps)
        entries = table
    }

    // Every Clip has a validated entry, also used for the localized menu label.
    func count(_ clip: Clip) -> Int { entries[clip]!.frames }
    func icon(_ clip: Clip) -> Int { entries[clip]!.icon }
    func action(_ clip: Clip) -> String { entries[clip]!.action }
    func duration(_ clip: Clip) -> Double { Double(count(clip)) / fps }
}

struct Pose: Equatable {
    let clip: Clip
    let index: Int
    let mirrored: Bool
}

private struct Sample {
    let time: Double
    let position: CGPoint

    func distance(to point: CGPoint) -> Double {
        hypot(position.x - point.x, position.y - point.y)
    }
}

// Each axis retains only a bounding box for each of the last four
// strokes and the reversal in progress. No series of positions is kept.
private struct ShakeAxis {
    private struct Extent {
        let start: Double
        var low, high, near, far: CGFloat

        init(time: Double, along: CGFloat, across: CGFloat) {
            start = time
            low = along
            high = along
            near = across
            far = across
        }

        mutating func add(_ value: CGFloat, _ cross: CGFloat) {
            low = min(low, value)
            high = max(high, value)
            near = min(near, cross)
            far = max(far, cross)
        }
    }

    private var legs: [Extent] = []
    private var turn: Extent?
    private var peak: CGFloat = 0
    private var sign: CGFloat = 0

    mutating func update(from prior: Sample, to next: Sample, horizontal: Bool) -> Bool {
        let value = horizontal ? next.position.x : next.position.y
        let cross = horizontal ? next.position.y : next.position.x
        if turn == nil || (legs.isEmpty && next.time - (turn?.start ?? 0) > 0.75) {
            turn = Extent(time: prior.time, along: horizontal ? prior.position.x : prior.position.y,
                          across: horizontal ? prior.position.y : prior.position.x)
        }
        guard var swing = turn else { return false }
        swing.add(value, cross)
        let progress = (value - peak) * sign
        if legs.isEmpty || progress <= -24 {
            if swing.high - swing.low < 24 {
                turn = swing.far - swing.near > 32 ? nil : swing
                return false
            }
            // A reversal counts only after a full 24 pt return stroke.
            if legs.count == 4 { legs.removeFirst() }
            legs.append(swing)
            sign = value == swing.high ? 1 : -1
            peak = value
            turn = Extent(time: next.time, along: value, across: cross)
        } else {
            legs[legs.count - 1].add(value, cross)
            if progress > 0 {
                peak = value
                turn = Extent(time: next.time, along: value, across: cross)
            } else {
                turn = swing
            }
        }
        guard legs.count == 4, next.time - legs[0].start <= 0.75 else { return false }
        var bounds = legs[0]
        for leg in legs.dropFirst() {
            bounds.add(leg.low, leg.near)
            bounds.add(leg.high, leg.far)
        }
        return bounds.far - bounds.near <= min(32, 0.67 * (bounds.high - bounds.low))
    }
}

// Keep at most one short, relative stroke, never global screen coordinates.
// Positive y here runs down the screen, unlike AppKit's pointer coordinates.
private struct Drawing {
    private var path: [CGPoint] = []
    private var offset = CGPoint.zero
    private var started = 0.0
    private var moved: Double?
    private var ignoring = false

    mutating func ignoreUntilRest(at time: Double) {
        self = Drawing()
        moved = time
        ignoring = true
    }

    mutating func update(from prior: Sample, to next: Sample) -> Clip? {
        if prior.position != next.position {
            if moved == nil { started = prior.time }
            // The tip of a heart can move less than 3 pt over several
            // frames. It still counts as movement for the pen-up delay.
            moved = next.time
            if ignoring || next.time - started > 2.5 {
                ignoreUntilRest(at: next.time)
                return nil
            }
            offset.x += next.position.x - prior.position.x
            offset.y += prior.position.y - next.position.y
            let last = path.last ?? .zero
            if hypot(offset.x - last.x, offset.y - last.y) >= 3 {
                if path.isEmpty { path.append(.zero) }
                if path.count == 256 {
                    path = stride(from: 0, to: path.count, by: 2).map { path[$0] } + [last]
                }
                path.append(offset)
            }
        }
        guard let end = moved, next.time - end >= 0.13 else { return nil }
        defer { self = Drawing() }
        guard !ignoring, end - started >= 0.18, path.count >= 10 else { return nil }
        return classify()
    }

    private func classify() -> Clip? {
        var left = CGFloat.zero, right = CGFloat.zero, top = CGFloat.zero, bottom = CGFloat.zero
        for p in path {
            left = min(left, p.x)
            right = max(right, p.x)
            top = min(top, p.y)
            bottom = max(bottom, p.y)
        }
        let width = right - left, height = bottom - top
        guard min(width, height) >= 52, max(width, height) <= 620,
              (0.56...1.8).contains(width / height) else { return nil }
        let points = path.map { CGPoint(x: ($0.x - left) / width, y: ($0.y - top) / height) }
        let first = points[0], last = points[points.count - 1]
        let gap = hypot(first.x - last.x, first.y - last.y)
        let count = CGFloat(points.count)
        var length = CGFloat.zero, area = CGFloat.zero
        var previous = last
        for p in points {
            length += hypot(p.x - previous.x, p.y - previous.y)
            area += previous.x * p.y - previous.y * p.x
            previous = p
        }
        // A Z must visit both corners in order and stay near its three lines.
        if first.x < 0.18 && first.y < 0.18 && last.x > 0.82 && last.y > 0.82 &&
           (2.85...4.12).contains(length - gap) {
            var stage = 0
            var deviation = CGFloat.zero
            for p in points {
                if stage == 0 && p.x > 0.8 && p.y < 0.195 { stage = 1 }
                if stage == 1 && p.x < 0.2 && p.y > 0.805 { stage = 2 }
                deviation += min(p.y, 1 - p.y, abs(p.x + p.y - 1) * 0.7071)
            }
            if stage == 2 && deviation / count < 0.093 { return .yawn }
        }
        guard gap <= 0.23 && (2.65...4.22).contains(length) else { return nil }
        area = abs(area) / 2
        let notch = points.contains { $0.x > 0.392 && $0.x < 0.608 && $0.y > 0.147 && $0.y < 0.451 }
        if notch {
            let lobeL = points.contains { (0.08...0.375).contains($0.x) && $0.y < 0.11 }
            let lobeR = points.contains { (0.625...0.92).contains($0.x) && $0.y < 0.11 }
            let tip = points.contains { $0.x > 0.32 && $0.x < 0.68 && $0.y > 0.922 }
            return area > 0.4 && area < 0.78 && lobeL && lobeR && tip ? .love : nil
        }
        guard area > 0.618 && area < 0.887 else { return nil }
        var wobble = CGFloat.zero
        for p in points {
            let radius = hypot(p.x - 0.5, p.y - 0.5)
            guard radius > 0.295 else { return nil }
            wobble += abs(radius - 0.5)
        }
        return wobble / count < 0.086 ? .sparkle : nil
    }
}

private struct Gestures {
    private var horizontal = ShakeAxis(), vertical = ShakeAxis()
    private var drawing = Drawing()
    private var candidate: Sample?
    private var lastMove: Double?
    var allowedAfter = 0.0

    private mutating func clear() {
        horizontal = ShakeAxis()
        vertical = ShakeAxis()
        drawing = Drawing()
        candidate = nil
        lastMove = nil
    }

    mutating func update(from prior: Sample, to next: Sample, enabled: Bool) -> Clip? {
        guard enabled, next.time >= allowedAfter else {
            clear()
            return nil
        }
        guard next.time - prior.time <= 0.25, prior.distance(to: next.position) <= 160 else {
            clear()
            drawing.ignoreUntilRest(at: next.time)
            return nil
        }
        if let end = candidate, end.distance(to: next.position) <= 4 {
            guard next.time - end.time >= Direction.coast else { return nil }
            clear()
            allowedAfter = next.time + 4
            return .shiver
        }
        if let shape = drawing.update(from: prior, to: next) {
            clear()
            allowedAfter = next.time + 4
            return shape
        }
        candidate = nil
        if let last = lastMove, next.time - last > 0.25 { clear() }
        guard prior.position != next.position else { return nil }
        lastMove = next.time
        let across = horizontal.update(from: prior, to: next, horizontal: true)
        let down = vertical.update(from: prior, to: next, horizontal: false)
        if across || down { candidate = next }
        return nil
    }
}

// Angles are measured counterclockwise in AppKit's upward-positive space.
// Nearest octant gives sectors at tan(22.5°) and tan(67.5°).
private enum Heading: Int {
    case right, upRight, up, upLeft, left, downLeft, down, downRight

    var vertical: Bool { self == .up || self == .down }
    var rightward: Bool { self == .right || self == .upRight || self == .downRight }

    func gait(running: Bool) -> Clip {
        switch self {
        case .right, .left: return running ? .run : .walk
        case .up: return .rise
        case .down: return .dive
        case .upRight, .upLeft: return .climb
        case .downRight, .downLeft: return .glide
        }
    }
}

private struct Direction {
    static let coast = 0.09
    private(set) var heading = Heading.left
    private(set) var facingRight = false
    private var established = false
    private var anchor: CGPoint?
    private var lastMotion: Double?
    private var x = 0.0, y = 0.0
    private var candidate: Heading?
    private var since = 0.0
    private var travel = 0.0

    init(facingRight: Bool = false) {
        self.facingRight = facingRight
        heading = facingRight ? .right : .left
    }

    private mutating func accept(_ proposed: Heading) {
        heading = proposed
        if !heading.vertical { facingRight = heading.rightward }
        established = true
        candidate = nil
    }

    mutating func update(from previous: Sample, to next: Sample, tugging: Bool) -> Bool {
        // Start fresh after a visible stop or a gap in polling. A slow
        // reversal inside the same stride still gets the usual hysteresis.
        if let last = lastMotion, previous.time - last >= Self.coast || next.time - previous.time >= Self.coast {
            x = 0
            y = 0
            candidate = nil
            lastMotion = nil
            anchor = nil
            if !tugging { established = false }
        }
        let reference = anchor ?? previous.position
        var dx = next.position.x - reference.x
        var dy = next.position.y - reference.y
        // At rest, ±1 pt of noise can look like a 2 pt sideways step.
        // Accumulate each axis independently until the first clear heading.
        if !established {
            if abs(dx) <= 2 { dx = 0 }
            if abs(dy) <= 2 { dy = 0 }
        }
        let distance = hypot(dx, dy)
        let moved = distance >= 1.5
        anchor = moved ? next.position : reference
        if moved { lastMotion = next.time }
        let decay = exp(-(next.time - previous.time) / 0.045)
        x = x * decay + (moved ? dx : 0)
        y = y * decay + (moved ? dy : 0)
        guard moved || candidate != nil, hypot(x, y) > 1 else { return moved }
        let angle = atan2(y, x)
        let sector = Double.pi / 4
        let octant = (Int((angle / sector).rounded()) + 8) % 8
        guard let proposed = Heading(rawValue: octant) else { return moved }
        if !established {
            accept(proposed)
            return moved
        }
        // Hold the current heading six degrees beyond the nearest boundary.
        // Cosine makes the leftward seam at ±π continuous.
        let error = angle - Double(heading.rawValue) * sector
        if cos(error) >= cos(sector / 2 + Double.pi / 30) {
            candidate = nil
            return moved
        }
        if proposed != candidate {
            candidate = proposed
            since = next.time
            travel = 0
        }
        if moved { travel += distance }
        if travel >= 5 && next.time - since >= 0.045 { accept(proposed) }
        return moved
    }
}

struct Motion {
    private let catalog: Catalog
    private let sensitivity: Sensitivity
    private var previous, down, tap, progress: Sample?
    private var clickCount = 0
    private var dragging = false
    private var tugging = false
    private var initialTugRight = false
    private var secondaryDown = false
    private var ignoreHeld = false
    private var speed = 0.0
    private var direction = Direction()
    private var phase = 0.0, cadence = 1.0
    // Unrounded, unreflected clock for the optional real-time renderer.
    var rigFrame: Double { phase * Double(catalog.count(current)) }
    private var movedAt, ranAt: Double?
    private var activeAt = 0.0
    private var current = Clip.arrow
    private var enteredAt = 0.0
    private var reaction: (clip: Clip, start: Sample, manual: Bool)?
    private var rotation = 0
    private var gestures = Gestures()
    private static let idleSequences: [[Clip]] = [
        [.curious, .inspect, .sing, .dance, .arrow],
        [.curious, .sweep, .water, .snack, .yawn, .arrow],
        [.stretch, .clap, .laugh, .love, .sparkle, .arrow],
        [.surprise, .shiver, .idea, .sing, .yawn, .arrow],
        [.curious, .sneeze, .sigh, .idea, .clap, .arrow],
    ]

    init(_ catalog: Catalog, sensitivity: Sensitivity = .standard) {
        self.catalog = catalog
        self.sensitivity = sensitivity
    }

    mutating func restart(sensitivity: Sensitivity) {
        let cooldown = gestures.allowedAfter, sequence = rotation
        self = Motion(catalog, sensitivity: sensitivity)
        gestures.allowedAfter = cooldown
        rotation = sequence
    }

    mutating func preview(_ clip: Clip, now: Double, point: CGPoint) {
        restart(sensitivity: sensitivity)
        let start = Sample(time: now, position: point)
        previous = start
        activeAt = now
        enteredAt = now
        ignoreHeld = true // Dismiss the menu's own mouse-up without triggering a click.
        reaction = (clip, start, true)
    }

    private mutating func travel(from prior: Sample, to next: Sample) -> Bool {
        let dt = max(0.001, next.time - prior.time)
        let distance = prior.distance(to: next.position)
        let instantaneous = min(3600, distance / dt)
        speed += (instantaneous - speed) * (1 - exp(-dt / 0.040))
        guard direction.update(from: prior, to: next, tugging: tugging) else { return false }
        // After a real walk, alternating between adjacent positions can
        // keep an established heading alive. Count net travel in points.
        if down == nil, let anchor = progress, let last = movedAt,
           next.time - last < Direction.coast, anchor.distance(to: next.position) < 4 {
            if next.time - anchor.time >= 0.20 {
                direction = Direction(facingRight: direction.facingRight)
                movedAt = nil
                speed = 0
                return false
            }
        } else {
            progress = next
        }
        movedAt = next.time
        if speed >= sensitivity.startRunning ||
            (distance >= 54 && instantaneous >= sensitivity.startRunning) {
            ranAt = next.time
        }
        return true
    }

    private mutating func buttons(_ sample: Sample, held: Bool, secondary: Bool) {
        if ignoreHeld {
            ignoreHeld = held || secondary
            return
        }
        if let last = tap, sample.time - last.time > 0.36 { tap = nil }
        if secondary && !secondaryDown && !held {
            tap = nil
            ranAt = nil
            reaction = (.context, sample, false)
        }
        secondaryDown = secondary
        if held && down == nil {
            down = sample
            reaction = nil
            // Do not carry the approach direction into a newly started drag.
            direction = Direction(facingRight: direction.facingRight)
        }
        guard let press = down else { return }
        speed = 0
        ranAt = nil
        movedAt = nil
        let distance = press.distance(to: sample.position)
        if distance >= 6 || sample.time - press.time >= 0.25 {
            dragging = true
            tap = nil
        }
        // Latch once per drag. Moving back through the inner radius must not
        // drop the airborne pose while the user is still holding the button.
        if distance >= 24 { tugging = true }
        guard !held else { return }
        if dragging {
            reaction = (tugging ? .land : .person, sample, false)
        } else {
            if let last = tap, sample.time - last.time <= 0.36, last.distance(to: sample.position) < 9 {
                clickCount = clickCount % 3 + 1
            } else {
                clickCount = 1
            }
            tap = sample
            let clip: Clip = clickCount == 1 ? .joy : (clickCount == 2 ? .shy : .dance)
            reaction = (clip, sample, false)
        }
        down = nil
        dragging = false
        tugging = false
    }

    private func resting(_ idle: Double) -> Clip {
        guard idle >= 6 else { return .arrow }
        var elapsed = idle - 6
        for clip in Self.idleSequences[rotation] {
            if elapsed < catalog.duration(clip) { return clip }
            elapsed -= catalog.duration(clip)
        }
        return .nap
    }

    private mutating func action(at sample: Sample) -> Clip {
        if tugging { return .tug }
        if dragging { return .grabbing }
        if let press = down {
            // Keep the last clip running while a short tap is being resolved.
            // Dragging never waits for this threshold.
            if sample.time - press.time >= 0.10 { return .grab }
            return current.gesture ? .arrow : current
        }
        if secondaryDown { return .context }
        let now = sample.time
        if let event = reaction {
            let distance = event.start.distance(to: sample.position)
            let close = event.clip.gesture ? distance < 12 : distance <= 12
            if now - event.start.time + 1e-8 < catalog.duration(event.clip) &&
                (event.manual || event.clip == .land || close) {
                return event.clip
            }
            reaction = nil
        }
        if let moved = movedAt, now - moved < Direction.coast {
            if let fast = ranAt, speed < sensitivity.stopRunning && now - fast >= 0.11 {
                ranAt = nil
            }
            return direction.heading.gait(running: ranAt != nil)
        }
        if let fast = ranAt {
            ranAt = nil
            if now - fast < 0.25 { return direction.heading.vertical ? .land : .brake }
        }
        if (current == .brake || current == .land) && now - enteredAt < catalog.duration(current) {
            return current
        }
        return resting(now - activeAt)
    }

    private mutating func frame(_ clip: Clip, now: Double, dt: Double) -> Int {
        let restart = reaction?.clip == clip && reaction?.start.time == now
        if clip != current || restart { enteredAt = now }
        defer { current = clip }
        let count = catalog.count(clip)
        if !clip.moving || reaction?.manual == true {
            // Menu playback and one-shot actions keep the original timing.
            let elapsed = now - enteredAt
            phase = (elapsed / catalog.duration(clip)).truncatingRemainder(dividingBy: 1)
            cadence = 1
            return Int(elapsed * catalog.fps + 1e-8) % count
        }
        let target = clip.cadence(speed: speed)
        if current.moving && !restart {
            // One normalized stride clock for all eight directions. Switching
            // between the 22, 14 and 16 frame loops retains the supporting foot.
            cadence += (target - cadence) * (1 - exp(-dt / 0.08))
            let cycles = 0.5 / catalog.duration(current) + 0.5 / catalog.duration(clip)
            phase = (phase + dt * cadence * cycles).truncatingRemainder(dividingBy: 1)
        } else {
            phase = 0
            cadence = target
        }
        return Int(phase * Double(count) + 1e-8) % count
    }

    mutating func sample(now: Double, point: CGPoint, held: Bool, secondary: Bool = false,
                         allowGestures: Bool = true) -> Pose {
        let next = Sample(time: now, position: point)
        let dt = now - (previous?.time ?? now)
        if let prior = previous, now >= prior.time, now - prior.time <= 0.45 {
            let moved = travel(from: prior, to: next)
            if moved || held || down != nil || secondary || secondaryDown {
                if now - activeAt > 6 { rotation = (rotation + 1) % Self.idleSequences.count }
                activeAt = now
            }
            if !allowGestures, let event = reaction, event.clip.gesture, !event.manual { reaction = nil }
            let free = allowGestures && !held && !secondary && down == nil && !secondaryDown &&
                !ignoreHeld && reaction?.manual != true
            if let clip = gestures.update(from: prior, to: next, enabled: free) {
                // A deliberate gesture wins over braking. Clear only the old
                // stride so the next movement can start in any direction.
                speed = 0
                tap = nil
                ranAt = nil
                movedAt = nil
                progress = nil
                direction = Direction(facingRight: direction.facingRight)
                activeAt = now
                reaction = (clip, next, false)
            }
        } else {
            // A long scheduling gap or screen change is not a mouse flick.
            restart(sensitivity: sensitivity)
            enteredAt = now
            activeAt = now
            ignoreHeld = held || secondary
        }
        previous = next
        buttons(next, held: held, secondary: secondary)
        let clip = action(at: next)
        let mirrored = clip.directional && direction.facingRight
        if clip == .tug && current != .tug { initialTugRight = mirrored }
        var index = frame(clip, now: now, dt: dt)
        // Reflect the pendulum half a cycle later to keep the body on the
        // same side of its pivot. Reversing again restores the original clock.
        if clip == .tug && mirrored != initialTugRight {
            let count = catalog.count(.tug)
            index = (index + count / 2) % count
        }
        return Pose(clip: clip, index: index, mirrored: mirrored)
    }
}

// An exact critically damped step, independent of display refresh rate.
// Keep velocity across a reversal so quick changes do not snap the anchor.
private struct Spring {
    private var progress = 0.0
    private var velocity = 0.0

    mutating func step(towards enabled: Bool, dt: Double, rate: Double = 29) -> CGFloat {
        let goal = enabled ? 1.0 : 0.0
        if dt < 0 || dt >= 0.45 {
            progress = goal
            velocity = 0
        } else {
            let displacement = progress - goal
            let impulse = velocity + rate * displacement
            let damping = exp(-rate * dt)
            progress = goal + (displacement + impulse * dt) * damping
            velocity = (velocity - rate * impulse * dt) * damping
        }
        return CGFloat(min(1, max(0, progress)))
    }
}

// AppKit uses an upward-positive, global coordinate system. A window's origin
// is its lower-left corner. Visible frames can have negative origins.
struct Placement {
    private var previous: Sample?
    private var right = true
    private var above = false
    private var suspended = false
    private var horizontal = Spring(), hanging = Spring()
    private var lag = CGPoint.zero
    private var crossingRight: Bool?
    private var offset = CGPoint.zero

    // The hotspot is at the upper left of the berry. Reserve its visible
    // width on a right-side crossing and ease under its curved lower edge.
    // These bounds include 1x and 2x images at the recommended cursor size.
    private func reach(_ size: CGFloat) -> CGFloat { size >= 80 ? 34 : 24 }

    private func underBerry(x: CGFloat, size: CGFloat) -> CGFloat {
        let depth: CGFloat = size >= 80 ? 28 : (size <= 48 ? 20 : 18)
        let slope = depth - (x + (size <= 48 ? 0 : 8)) / 2
        return max(0, min(depth, slope, reach(size) - x, size + x + 2))
    }

    // Keep offsets in pointer coordinates. First move to the open side,
    // cross the pointer's height there, then rejoin the moving target.
    private mutating func route(_ goal: CGPoint, at point: CGPoint, within bounds: CGRect,
                                size: CGFloat, gap: CGFloat, step: CGFloat) -> CGPoint {
        guard let throughRight = crossingRight, let last = previous else {
            offset = goal
            return goal
        }
        let margin = size + gap + 1
        // Finish each leg before the next edge closes off the route. In a
        // narrow space, horizontal pointer motion can also limit vertical travel.
        func advance(_ current: CGFloat, _ to: CGFloat, room: CGFloat, closing: CGFloat) -> CGFloat {
            let ticks = closing > 0 ? max(1, floor((room - margin) / closing) + 1) : CGFloat.infinity
            let amount = max(step, abs(to - current) / ticks)
            if abs(to - current) <= amount { return to }
            return current + (to > current ? amount : -amount)
        }
        // One extra point protects the requested gap when rounding the window.
        let sideX = throughRight ? reach(size) : -margin
        let clear = above ? offset.y >= gap + 1 : offset.y <= -margin
        if clear {
            let dx = goal.x - offset.x, dy = goal.y - offset.y
            let distance = hypot(dx, dy)
            if distance <= step {
                offset = goal
                crossingRight = nil
            } else {
                offset.x += dx * step / distance
                offset.y += dy * step / distance
            }
        } else if offset.x != sideX {
            let room = above ? point.y - bounds.minY : bounds.maxY - point.y
            let dy = point.y - last.position.y
            offset.x = advance(offset.x, sideX, room: room, closing: above ? -dy : dy)
        } else {
            let room = throughRight ? bounds.maxX - point.x - (sideX - gap - 1) : point.x - bounds.minX
            let dx = point.x - last.position.x
            offset.y = advance(offset.y, goal.y, room: room, closing: throughRight ? dx : -dx)
        }
        return offset
    }

    mutating func origin(now: Double, point: CGPoint, size: CGFloat,
                         bounds: CGRect, spacing: Spacing = .standard, clip: Clip = .arrow) -> CGPoint? {
        guard size > 0 && bounds.width >= size && bounds.height >= size else { return nil }
        let dt = previous.map { now - $0.time } ?? 1
        let gap = spacing.points
        // Leave clearance for a 32 pt berry at the standard size and a
        // 48 pt berry at larger sizes. The system click point never moves.
        let ordinaryDrop = max(size >= 80 ? 22 : (size <= 48 ? 18 : 12), gap + (size / 8).rounded())
        let heldDrop = max(size >= 80 ? 24 : 18, gap + (size * 5 / 32).rounded())
        suspended = clip == .tug || (suspended && clip == .land)
        let suspension = hanging.step(towards: suspended, dt: dt)
        let drop = ordinaryDrop + (heldDrop - ordinaryDrop) * suspension

        // Hysteresis prevents toggling at a display edge. Stay on the same
        // side during the landing unless the pointer actually moves away.
        if right && point.x + gap + size > bounds.maxX {
            right = false
        } else if !right && point.x + gap + size + 18 <= bounds.maxX {
            right = true
        }
        let roomBelow = point.y - bounds.minY
        let roomAbove = bounds.maxY - point.y
        let oldAbove = above
        // Reserve time for a full side change at a 140 pt/s descent. Faster
        // approaches adjust the horizontal step using the actual displacement.
        let span = size + 2 * gap
        let speed = min(480, max(360, span * 5))
        // Allow enough time to cross on the berry's wider side even on a
        // narrow display when a descent becomes a diagonal near the corner.
        let extra = reach(size) - gap - 1
        let lead = (span + 2 + extra) * 140 / speed + 3 + extra
        let threshold = size + max(drop, gap + lead)
        if !above && roomBelow < threshold && roomAbove >= size + drop {
            above = true
        } else if above && (roomBelow >= threshold + 18 || roomAbove < size + drop) {
            above = false
        }
        if dt < 0 || dt >= 0.45 {
            crossingRight = nil
        } else if oldAbove != above && crossingRight == nil ||
                    crossingRight != nil && above && offset.y <= -size - gap - 1 && roomBelow > size + gap + 30 {
            // While still safely underneath, anticipate a diagonal turn on
            // narrow displays. Commit to that side before crossing vertically.
            let vx = (point.x - (previous?.position.x ?? point.x)) / max(0.001, dt)
            let forecast = point.x + max(-60, min(60, vx * 0.15))
            let roomRight = bounds.maxX - forecast - reach(size)
            let roomLeft = forecast - bounds.minX - gap - 1
            if crossingRight == nil || abs(roomRight - roomLeft) > 18 {
                crossingRight = roomRight > roomLeft
            }
        }
        // Bound the peak speed of a long horizontal spring travel.
        let side = horizontal.step(towards: right, dt: dt, rate: min(29, 1800 / Double(span)))
        let dx = -size / 2 + (1 - suspension) * (2 * side - 1) * (size / 2 + gap)
        let dy = above ? drop : -size - drop

        if let last = previous, dt >= 0, dt < 0.45 {
            let limit = size * 0.16
            let decay = CGFloat(exp(-dt / 0.034))
            lag.x = min(limit, max(-limit, (lag.x + last.position.x - point.x) * decay))
            lag.y = min(limit, max(-limit, (lag.y + last.position.y - point.y) * decay))
        } else {
            lag = .zero
        }
        // The suspended pose can swing either way. Outside the drag, inertia
        // is allowed away from the cursor so text and tools stay readable.
        let trailX = (right == (lag.x >= 0)) ? lag.x : lag.x * suspension
        let trailY = above ? max(0, lag.y) : min(0, lag.y)
        let goal = CGPoint(x: dx + trailX, y: dy + trailY)
        let shift = route(goal, at: point, within: bounds, size: size, gap: gap, step: speed * CGFloat(dt))
        previous = Sample(time: now, position: point)
        var x = min(max((point.x + shift.x).rounded(), bounds.minX), bounds.maxX - size)
        var y = min(max((point.y + shift.y).rounded(), bounds.minY), bounds.maxY - size)
        if y + size <= point.y {
            let ceiling = point.y - size - underBerry(x: x - point.x, size: size)
            y = max(bounds.minY, min(y, floor(ceiling)))
        }
        if x - gap < point.x && point.x < x + size + gap &&
            y - gap < point.y && point.y < y + size + gap {
            // Last resort for a discontinuity or a very narrow display.
            let left = point.x - size - gap
            let rightX = point.x + gap
            if right && rightX + size <= bounds.maxX { x = rightX }
            else if left >= bounds.minX { x = left }
            else if rightX + size <= bounds.maxX { x = rightX }
            else if roomBelow >= size + gap { y = point.y - gap - size }
            else if roomAbove >= size + gap { y = point.y + gap }
            else { return nil }
        }
        return CGPoint(x: x, y: y)
    }
}
