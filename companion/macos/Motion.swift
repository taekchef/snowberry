// All timing uses a monotonic clock. Coordinates are in logical screen points.
// This file has no access to input APIs, windows or persistent storage.
import Foundation

enum Clip: String, CaseIterable {
    case arrow, grab, grabbing, person, context
    case walk, run, brake, joy, shy, nap, curious, dance, inspect, sing

    var moving: Bool { self == .walk || self == .run }
    var directional: Bool { moving || self == .brake }
}

enum AssetError: Error { case badCatalog, missingFrame }

struct Catalog {
    private struct Index: Decodable {
        struct Item: Decodable { let frames: Int }
        let fps, edge, columns: Int
        let clips: [String: Item]
    }

    let edge: Int
    let columns: Int
    let fps: Double
    private let lengths: [Clip: Int]

    init(data: Data) throws {
        let index = try JSONDecoder().decode(Index.self, from: data)
        guard index.fps == 20, index.edge == 192, index.columns == 8
        else { throw AssetError.badCatalog }
        var table: [Clip: Int] = [:]
        for clip in Clip.allCases {
            guard let n = index.clips[clip.rawValue]?.frames, (2...120).contains(n)
            else { throw AssetError.badCatalog }
            table[clip] = n
        }
        edge = index.edge
        columns = index.columns
        fps = Double(index.fps)
        lengths = table
    }

    func count(_ clip: Clip) -> Int { lengths[clip]! }  // Total table checked in init.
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

struct Motion {
    private let catalog: Catalog
    private var previous, down, tap: Sample?
    private var clickCount = 0
    private var dragging = false
    private var secondaryDown = false
    private var ignoreHeld = false
    private var speed = 0.0
    private var turn = 0.0
    private var facingRight = false
    private var movedAt, ranAt: Double?
    private var activeAt = 0.0
    private var current = Clip.arrow
    private var enteredAt = 0.0
    private var reaction: (clip: Clip, start: Sample, manual: Bool)?
    private var rotation = 0

    init(_ catalog: Catalog) { self.catalog = catalog }

    mutating func preview(_ clip: Clip, now: Double, point: CGPoint) {
        self = Motion(catalog)
        let start = Sample(time: now, position: point)
        previous = start
        activeAt = now
        enteredAt = now
        ignoreHeld = true // Dismiss the menu's own mouse-up without triggering a click.
        reaction = (clip, start, true)
    }

    private mutating func travel(from prior: Sample, to next: Sample) {
        let dt = max(0.001, next.time - prior.time)
        let distance = prior.distance(to: next.position)
        let instantaneous = min(3600, distance / dt)
        speed += (instantaneous - speed) * (1 - exp(-dt / 0.040))
        guard distance > 0 else { return }
        movedAt = next.time
        if speed >= 690 || (distance >= 54 && instantaneous >= 750) {
            ranAt = next.time
        }
        let dx = next.position.x - prior.position.x
        if dx * turn < 0 { turn = 0 }
        turn += dx
        if abs(turn) >= 4 {
            facingRight = turn > 0
            turn = 0
        }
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
        }
        guard let press = down else { return }
        speed = 0
        ranAt = nil
        movedAt = nil
        if press.distance(to: sample.position) >= 6 || sample.time - press.time > 0.25 {
            dragging = true
            tap = nil
        }
        guard !held else { return }
        if dragging {
            reaction = (.person, sample, false)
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
    }

    private func resting(_ idle: Double) -> Clip {
        guard idle >= 6 else { return .arrow }
        let extras: [Clip] = [.inspect, .sing, .dance]
        var elapsed = idle - 6
        for clip in [.curious, extras[rotation], extras[(rotation + 1) % 3],
                     extras[(rotation + 2) % 3], .arrow] {
            if elapsed < catalog.duration(clip) { return clip }
            elapsed -= catalog.duration(clip)
        }
        return .nap
    }

    private mutating func action(at sample: Sample) -> Clip {
        if dragging { return .grabbing }
        if down != nil { return .grab }
        if secondaryDown { return .context }
        let now = sample.time
        if let event = reaction {
            if now - event.start.time < catalog.duration(event.clip) &&
                (event.manual || event.start.distance(to: sample.position) <= 12) {
                return event.clip
            }
            reaction = nil
        }
        if let moved = movedAt, now - moved < 0.09 {
            if let fast = ranAt, speed >= 410 || now - fast < 0.11 { return .run }
            return .walk
        }
        if let fast = ranAt {
            ranAt = nil
            if now - fast < 0.25 { return .brake }
        }
        if current == .brake && now - enteredAt < catalog.duration(.brake) { return .brake }
        return resting(now - activeAt)
    }

    mutating func sample(now: Double, point: CGPoint, held: Bool, secondary: Bool = false) -> Pose {
        let next = Sample(time: now, position: point)
        if let prior = previous, now >= prior.time, now - prior.time <= 0.45 {
            travel(from: prior, to: next)
            if point != prior.position || held || down != nil || secondary || secondaryDown {
                if now - activeAt > 6 { rotation = (rotation + 1) % 3 }
                activeAt = now
            }
        } else {
            // A long scheduling gap or screen change is not a mouse flick.
            self = Motion(catalog)
            enteredAt = now
            activeAt = now
            ignoreHeld = held || secondary
        }
        previous = next
        buttons(next, held: held, secondary: secondary)
        let clip = action(at: next)
        if clip != current {
            var offset = 0.0
            if current.moving && clip.moving {
                let phase = ((now - enteredAt) / catalog.duration(current)).truncatingRemainder(dividingBy: 1)
                offset = phase * catalog.duration(clip)
            }
            current = clip
            enteredAt = now - offset
        }
        let index = Int((now - enteredAt) * catalog.fps + 1e-8) % catalog.count(clip)
        return Pose(clip: clip, index: index, mirrored: clip.directional && facingRight)
    }
}

// AppKit uses an upward-positive, global coordinate system. Visible frames
// account for the menu bar and Dock and can have negative origins.
struct Placement {
    private var previous: Sample?
    private var right = true

    mutating func origin(now: Double, point: CGPoint, size: CGFloat, bounds: CGRect) -> CGPoint? {
        guard bounds.width >= size && bounds.height >= size else { return nil }
        // Reserve extra room for wide pointers near the menu bar, where
        // vertical clamping can put the character beside the entire tool.
        let top = min(1, max(0, (point.y + size - bounds.maxY) / size))
        let gap: CGFloat = 10 + 12 * top
        let oldSide = right
        if right && point.x + gap + size > bounds.maxX {
            right = false
        } else if !right && point.x + gap + size + 18 <= bounds.maxX {
            right = true
        }
        if !right && point.x - gap - size < bounds.minX && point.x + gap + size <= bounds.maxX {
            right = true
        }
        let tx = right ? point.x + gap : point.x - gap - size
        let ty = point.y - size * 0.1
        var x = tx
        var y = ty
        if let last = previous, right == oldSide, now >= last.time, now - last.time < 0.45 {
            let limit = size * 0.35
            let damping = exp(-(now - last.time) / 0.038)
            x += min(limit, max(-limit, (last.position.x - tx) * damping))
            y += min(limit, max(-limit, (last.position.y - ty) * damping))
        }
        x = right ? max(x, tx) : min(x, tx)
        x = min(max(x.rounded(), bounds.minX), bounds.maxX - size)
        y = min(max(y.rounded(), bounds.minY), bounds.maxY - size)
        if x - 8 < point.x && point.x < x + size + 8 && y - 8 < point.y && point.y < y + size + 8 {
            if point.y + gap + size <= bounds.maxY {
                y = point.y + gap
            } else if point.y - gap - size >= bounds.minY {
                y = point.y - gap - size
            } else {
                return nil
            }
        }
        let result = CGPoint(x: x, y: y)
        previous = Sample(time: now, position: result)
        return result
    }
}
