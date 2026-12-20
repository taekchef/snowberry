// Cross-platform tests for the exact Swift used in the macOS release.
import Foundation

@main enum MotionTests {
    static func main() throws {
        let path = URL(fileURLWithPath: CommandLine.arguments[1])
        let data = try Data(contentsOf: path)
        let catalog = try Catalog(data: data)
        precondition((try? Catalog(data: Data("{}".utf8))) == nil)
        precondition(catalog.fps == 20 && Clip.allCases.count == 48)
        precondition(catalog.groups.map(\.title) == ["跟随", "常用", "调整", "拖放", "工具"])
        precondition(catalog.groups.map { $0.clips.count } == [16, 11, 8, 5, 8])
        let menu = catalog.groups.flatMap(\.clips)
        precondition(menu.count == 48 && Set(menu) == Set(Clip.allCases))
        precondition(Set(menu.map { catalog.action($0) }).count == 48)
        precondition(catalog.menuEdge == 48 && Set(menu.map { catalog.icon($0) }) == Set(0..<48))
        precondition(CompanionSize.allCases.map(\.rawValue) == [40, 48, 64, 80, 96])
        precondition(CompanionSize.standard.points == 64 && Spacing.standard.points == 8)
        precondition(Spacing.allCases.map(\.rawValue) == [4, 8, 16])
        precondition(catalog.action(.text) == "翻自然图鉴")
        precondition(catalog.action(.zoomIn) == "凑近看看")
        let corrupt = String(decoding: data, as: UTF8.self)
            .replacingOccurrences(of: "\"vertical-text\"", with: "\"unknown\"")
        precondition((try? Catalog(data: Data(corrupt.utf8))) == nil)
        var damaged = try JSONSerialization.jsonObject(with: data) as! [String: Any]
        var damagedClips = damaged["clips"] as! [String: [String: Any]]
        damagedClips["tug"]?["icon"] = catalog.icon(.walk)
        damaged["clips"] = damagedClips
        let duplicateIcon = try JSONSerialization.data(withJSONObject: damaged)
        precondition((try? Catalog(data: duplicateIcon)) == nil)

        var motion = Motion(catalog)
        func at(_ t: Double, _ x: Double = 0, held: Bool = false, secondary: Bool = false) -> Pose {
            motion.sample(now: t, point: CGPoint(x: x, y: 10), held: held, secondary: secondary)
        }
        precondition(at(0).clip == .arrow)
        precondition(at(0.02, 4).clip == .walk)
        precondition(at(0.04, 7).mirrored)
        precondition(at(0.06, 6).mirrored)
        precondition(at(0.08, 0).mirrored)
        precondition(at(0.10, -75).clip == .run)
        precondition(at(0.12, -160).clip == .run)
        precondition(!at(0.14, -165).mirrored)
        precondition(at(0.24, -165).clip == .brake)
        precondition(at(0.46, -165).clip == .brake)
        precondition(at(0.72, -165).clip == .brake)
        precondition(at(1, -165).clip == .arrow)
        // Suspend or display reconfiguration should never trigger a sprint.
        precondition(at(2, 1400).clip == .arrow)

        motion = Motion(catalog)
        precondition(at(0, held: true).clip == .arrow)
        precondition(at(0.04).clip == .arrow)
        // A press under 100 ms should not flash the grab pose before a tap.
        precondition(at(0.1, held: true).clip == .arrow)
        precondition(at(0.15, held: true).clip == .arrow)
        precondition(at(0.16).clip == .joy)
        precondition(at(0.22, held: true).clip == .joy)
        precondition(at(0.28).clip == .shy)
        precondition(at(0.35, held: true).clip == .shy)
        precondition(at(0.41).clip == .dance)
        precondition(at(0.82, held: true).clip == .dance)
        precondition(at(0.91).clip == .joy)
        precondition(at(1, 20).clip == .walk)
        precondition(at(1.2, 20, held: true).clip == .walk)
        precondition(at(1.25, 28, held: true).clip == .grabbing)
        precondition(at(1.3, 80, held: true).clip == .tug)
        precondition(at(1.4, 80).clip == .land)
        precondition(at(1.5, 80, secondary: true).clip == .context)
        precondition(at(1.55, 80).clip == .context)
        precondition(at(1.75, 80, held: true).clip == .context)
        precondition(at(1.84, 80, held: true).clip == .context)
        precondition(at(1.86, 80, held: true).clip == .grab)
        precondition(at(2.1, 80, held: true).clip == .grabbing)
        precondition(at(2.2, 80).clip == .person)
        precondition(at(2.3, 80, held: true).clip == .person)
        precondition(at(2.35, 80).clip == .joy)
        precondition(at(2.75, 80, held: true).clip == .joy)
        precondition(at(2.80, 80) == Pose(clip: .joy, index: 0, mirrored: false))

        motion = Motion(catalog)
        var idle: [Clip] = []
        for i in 0...750 {
            let pose = at(Double(i)/20)
            if pose.clip != idle.last { idle.append(pose.clip) }
            precondition((0..<catalog.count(pose.clip)).contains(pose.index))
            precondition(!pose.mirrored)
        }
        precondition(idle == [.arrow, .curious, .inspect, .sing, .dance, .arrow, .nap])
        precondition(at(37.51, 0.5).clip == .nap)
        precondition(at(37.52, 6).clip == .walk)
        for clip in menu {
            motion.preview(clip, now: 40, point: CGPoint(x: 0, y: 10))
            for i in 0..<catalog.count(clip) {
                // The menu's mouse-up must not look like an extra click.
                let pose = at(40 + Double(i)/20, held: i == 0)
                precondition(pose.clip == clip && pose.index == i)
            }
            precondition(at(40 + catalog.duration(clip) + 0.001).clip == .arrow)
        }
        // Moving the pointer during playback keeps the requested action.
        motion.preview(.zoomOut, now: 50, point: CGPoint(x: 0, y: 10))
        precondition(at(50, 0).clip == .zoomOut)
        precondition(at(50.02, 110).clip == .zoomOut)
        precondition(at(50.05, 175, held: true).clip == .zoomOut)
        precondition(at(50.09, 175).clip == .joy)
        testDrag(catalog)
        testHeadings(catalog)
        testRestart(catalog)
        testQuietPointer(catalog)
        testSwingTurns(catalog)
        testTempo(catalog)
        testSuspension()

        // Cross each edge and direction at arbitrary fractional pointer points.
        var placements = testLowerCorners(catalog)
        for bounds in [CGRect(x: -1800, y: 20, width: 1440, height: 850),
                       CGRect(x: 0, y: -1015, width: 1600, height: 980),
                       CGRect(x: 40, y: 120, width: 360, height: 720)] {
            for edge in CompanionSize.allCases.map(\.points) {
                for spacing in Spacing.allCases {
                    var follow = Placement(), drag = Placement()
                    for i in 0..<2400 {
                        let time = Double(i) / 60
                        let pointer = CGPoint(x: bounds.midX + bounds.width * sin(time) * 0.52,
                                              y: bounds.midY + bounds.height * cos(time * 2) * 0.54)
                        let clip: Clip = (i % 180 < 92) ? .tug : (i % 180 < 140 ? .land : .arrow)
                        let ordinary = follow.origin(now: time, point: pointer, size: edge,
                                                     bounds: bounds, spacing: spacing)
                        let dragging = drag.origin(now: time, point: pointer, size: edge,
                                                   bounds: bounds, spacing: spacing, clip: clip)
                        for output in [ordinary, dragging] {
                            precondition(output != nil)
                            let rect = CGRect(origin: output!, size: CGSize(width: edge, height: edge))
                            precondition(bounds.contains(rect))
                            let inset = 0.01 - spacing.points
                            precondition(!rect.insetBy(dx: inset, dy: inset).contains(pointer))
                            placements += 1
                        }
                    }
                }
            }
        }
        var follow = Placement()
        precondition(follow.origin(now: 0, point: .zero, size: 96, bounds: .zero) == nil)
        let tiny = CGRect(x: 0, y: 0, width: 96, height: 96)
        precondition(follow.origin(now: 1, point: CGPoint(x: 50, y: 50), size: 96, bounds: tiny) == nil)
        print("Swift OK · \(Clip.allCases.count) clips, 8 directions, click/drag, gait transitions, \(placements) placements")
    }

    static func testLowerCorners(_ catalog: Catalog) -> Int {
        var count = 0
        for origin in [CGPoint.zero, CGPoint(x: -1580, y: -890)] {
            let bounds = CGRect(origin: origin, size: CGSize(width: 1366, height: 768))
            for size in CompanionSize.allCases.map(\.points) {
                for spacing in Spacing.allCases {
                    for right in [false, true] {
                        for diagonal in [false, true] {
                            for release in [false, true] {
                                count += testCrossing(catalog, bounds: bounds, size: size, spacing: spacing,
                                                      right: right, diagonal: diagonal, release: release)
                            }
                        }
                    }
                }
            }
        }
        // On a very narrow screen a diagonal approach can consume the
        // remaining side clearance before the upward crossing finishes.
        let narrow = CGRect(x: -360, y: -768, width: 360, height: 768)
        for pace in [3, 4] {
            var follow = Placement()
            var previous: CGPoint?
            for i in 0..<100 {
                let y = CGFloat(max(0, 252 - pace*i))
                let point = CGPoint(x: narrow.maxX - min(180, y + 32), y: narrow.minY + y)
                let origin = follow.origin(now: Double(i)/60, point: point, size: 96,
                                           bounds: narrow, spacing: .far, clip: .tug)!
                let rect = CGRect(origin: origin, size: CGSize(width: 96, height: 96))
                precondition(narrow.contains(rect))
                precondition(!rect.insetBy(dx: -15.99, dy: -15.99).contains(point))
                if let last = previous {
                    precondition(hypot(origin.x - last.x, origin.y - last.y) <= 20)
                }
                previous = origin
                count += 1
            }
        }
        return count
    }

    // At 60 Hz, approach a lower corner at 2 pt/tick, dwell, then retrace.
    // Release mid-crossing on alternate runs, while the body is to the side.
    static func testCrossing(_ catalog: Catalog, bounds: CGRect, size: CGFloat, spacing: Spacing,
                             right: Bool, diagonal: Bool, release: Bool) -> Int {
        var follow = Placement(), motion = Motion(catalog)
        var previous: CGPoint?
        var releaseAt: Int?
        var crossedUp = false, crossedDown = false
        let gap = spacing.points
        for i in 0..<360 {
            let now = Double(i) / 60
            let distance = CGFloat(min(120, max(0, 120 - i, i - 180))) * 2
            let inset = diagonal ? max(1, distance - 10) : size / 2 + 12
            let point = CGPoint(x: right ? bounds.maxX - inset : bounds.minX + inset,
                                y: bounds.minY + distance + 1)
            let pose = motion.sample(now: now, point: point, held: i > 0 && releaseAt == nil)
            let origin = follow.origin(now: now, point: point, size: size, bounds: bounds,
                                       spacing: spacing, clip: pose.clip)!
            let rect = CGRect(origin: origin, size: CGSize(width: size, height: size))
            precondition(bounds.contains(rect))
            if let last = previous {
                precondition(hypot(origin.x - last.x, origin.y - last.y) <= 16)
            }
            previous = origin
            if let at = releaseAt, i >= at && i < at + 48 { precondition(pose.clip == .land) }
            if point.y > rect.minY - gap && point.y < rect.maxY + gap {
                precondition(right ? rect.maxX + gap <= point.x : rect.minX - gap >= point.x)
                if i <= 120 {
                    crossedUp = true
                    if release && releaseAt == nil {
                        precondition(pose.clip == .tug)
                        releaseAt = i + 1
                    }
                } else {
                    crossedDown = true
                }
            }
            if i == 179 { precondition(rect.minY - gap >= point.y) }
            if i == 359 {
                precondition(rect.maxY + gap <= point.y)
                if !release { precondition(rect.midX == point.x) }
            }
        }
        precondition(crossedUp && crossedDown && (releaseAt != nil) == release)
        return 360
    }

    static func testSuspension() {
        let bounds = CGRect(x: -1200, y: -200, width: 1200, height: 800)
        let point = CGPoint(x: -640, y: 400)
        let ordinary = CGPoint(x: -632, y: 320)
        let below = CGPoint(x: -672, y: 318)
        var follow = Placement()
        func step(_ i: Int, _ clip: Clip) -> CGPoint {
            follow.origin(now: Double(i) / 60, point: point, size: 64,
                          bounds: bounds, clip: clip)!
        }
        precondition(step(0, .arrow) == ordinary)
        precondition(step(1, .land) == ordinary) // A vertical sprint has no suspended anchor.
        var last = ordinary
        for i in 2...24 {
            let next = step(i, .tug)
            precondition((0...8).contains(last.x - next.x))
            precondition((below.y...ordinary.y).contains(next.y))
            last = next
        }
        precondition(last == below)
        for i in 25...72 { precondition(step(i, .land) == below) }
        for i in 73...96 {
            let next = step(i, .arrow)
            precondition((0...8).contains(next.x - last.x))
            precondition((below.y...ordinary.y).contains(next.y))
            last = next
        }
        precondition(last == ordinary)
        // The spring yields the same anchor after 100 ms at different refresh rates.
        var anchors = Set<String>()
        for hz in [40, 60, 120] {
            follow = Placement()
            _ = step(0, .arrow)
            var anchor = point
            for i in 1...(hz/10) {
                anchor = follow.origin(now: Double(i)/Double(hz), point: point,
                                       size: 64, bounds: bounds, clip: .tug)!
            }
            precondition(anchor.x > below.x && anchor.x < ordinary.x)
            anchors.insert("\(anchor.x),\(anchor.y)")
        }
        precondition(anchors.count == 1)
        // With the bottom of the screen in the way, hang above and retain
        // the anchor on release. A large berry needs a larger vertical gap.
        for edge in CompanionSize.allCases.map(\.points) {
            follow = Placement()
            let cursor = CGPoint(x: -640, y: -190)
            let offset: CGFloat = edge >= 80 ? 24 : 18
            for i in 0..<10 {
                let result = follow.origin(now: Double(i)/60, point: cursor, size: edge,
                                           bounds: bounds, clip: i < 5 ? .tug : .land)
                precondition(result == CGPoint(x: cursor.x - edge / 2, y: cursor.y + offset))
            }
        }
    }

    static func testDrag(_ catalog: Catalog) {
        for sign: CGFloat in [-1, 1] {
            var tracking = Motion(catalog)
            func step(_ time: Double, _ x: CGFloat, held: Bool = true) -> Pose {
                tracking.sample(now: time, point: CGPoint(x: sign * x, y: 320), held: held)
            }
            precondition(step(0, 0, held: false).clip == .arrow)
            precondition(step(0.01, 0).clip == .arrow)
            precondition(step(0.04, 6).clip == .grabbing)
            precondition(step(0.08, 23.99).clip == .grabbing)
            let hanging = step(0.1, 24)
            precondition(hanging.clip == .tug && hanging.mirrored == (sign > 0))
            precondition(step(0.14, 4).clip == .tug)
            precondition(step(0.17, 0).clip == .tug)
            precondition(step(0.2, 0, held: false) == Pose(clip: .land, index: 0, mirrored: false))
            for i in 1..<catalog.count(.land) {
                let pose = step(0.2 + Double(i)/20, 0, held: false)
                precondition(pose.clip == .land && pose.index == i)
            }
            precondition(step(1.01, 0, held: false).clip == .arrow)
            precondition(step(1.1, 0).clip == .arrow)
            precondition(step(1.2, 14).clip == .grabbing)
            precondition(step(1.3, 14, held: false).clip == .person)
        }
    }

    static func testHeadings(_ catalog: Catalog) {
        let paths: [(CGFloat, CGFloat, Clip, Bool)] = [
            (1, 0, .walk, true), (1, 1, .climb, true), (0, 1, .rise, false),
            (-1, 1, .climb, false), (-1, 0, .walk, false), (-1, -1, .glide, false),
            (0, -1, .dive, false), (1, -1, .glide, true)
        ]
        for (dx, dy, clip, mirror) in paths {
            var motion = Motion(catalog)
            func step(_ t: Double, _ distance: CGFloat) -> Pose {
                let point = CGPoint(x: -400 + dx * distance, y: -30 + dy * distance)
                return motion.sample(now: t, point: point, held: false)
            }
            precondition(step(0, 0).clip == .arrow)
            precondition(step(0.04, 6) == Pose(clip: clip, index: 0, mirrored: mirror))
            let fast = step(0.06, 100)
            precondition(fast.clip == (dy == 0 ? .run : clip))
            let stopped = step(0.17, 100)
            precondition(stopped.clip == (dx == 0 ? .land : .brake))
            precondition(stopped.mirrored == mirror)
        }
        // Test both sides of the exact angular boundaries on a fresh gesture.
        for (dx, dy, expected): (Double, Double, Clip) in [
            (10, 4.1, .walk), (10, 4.2, .climb), (4.2, 10, .climb), (4.1, 10, .rise)
        ] {
            var motion = Motion(catalog)
            _ = motion.sample(now: 0, point: .zero, held: false)
            let pose = motion.sample(now: 0.05, point: CGPoint(x: dx, y: dy), held: false)
            precondition(pose.clip == expected)
        }
        var motion = Motion(catalog)
        _ = motion.sample(now: 0, point: .zero, held: false)
        for i in 1...60 {
            let point = CGPoint(x: i.isMultiple(of: 2) ? -0.5 : 0.5, y: Double(i)*5)
            let pose = motion.sample(now: Double(i)/60, point: point, held: false)
            precondition(pose.clip == .rise && !pose.mirrored)
        }
        // 26.6° from vertical is just past the normal boundary but still
        // inside the hysteresis region for an established vertical stride.
        for i in 1...30 {
            let point = CGPoint(x: Double(i)*3, y: 300 + Double(i)*6)
            let pose = motion.sample(now: 1 + Double(i)/60, point: point, held: false)
            precondition(pose.clip == .rise)
        }
    }

    static func testRestart(_ catalog: Catalog) {
        // Just past the 90 ms stop, the first diagonal must face away from
        // the previous walk. Hold for 100, 117 or 133 ms at 60 Hz.
        for sign: CGFloat in [-1, 1] {
            for pause in 6...8 {
                var motion = Motion(catalog)
                for i in 0...(8 + pause) {
                    let point = CGPoint(x: sign * CGFloat(min(i, 8)) * 4, y: 0)
                    let pose = motion.sample(now: Double(i)/60, point: point, held: false)
                    if i == 8 + pause { precondition(pose.clip == .arrow) }
                }
                for i in 1...8 {
                    let point = CGPoint(x: sign * CGFloat(32 - 3*i), y: sign * CGFloat(3*i))
                    let pose = motion.sample(now: Double(8 + pause + i)/60, point: point, held: false)
                    precondition(pose.clip == (sign > 0 ? .climb : .glide))
                    precondition(pose.mirrored == (sign < 0))
                }
            }
            // Slow vertical travel with a one-point wobble on each side.
            for period in 1...4 {
                for speed: CGFloat in [0.5, 1, 2] {
                    var motion = Motion(catalog)
                    for i in 0..<90 {
                        let point = CGPoint(x: (i/period).isMultiple(of: 2) ? 1 : -1,
                                            y: sign * speed * CGFloat(i))
                        let pose = motion.sample(now: Double(i)/60, point: point, held: false)
                        if speed * CGFloat(i) <= 2 { precondition(pose.clip == .arrow) }
                        else { precondition(pose.clip == (sign > 0 ? .rise : .dive)) }
                        precondition(!pose.mirrored)
                    }
                }
            }
        }
    }

    static func testQuietPointer(_ catalog: Catalog) {
        for amplitude: CGFloat in [0.5, 1] {
            var motion = Motion(catalog)
            for i in 0...10 {
                let p = CGPoint(x: 99, y: 100 + 4*i)
                let pose = motion.sample(now: Double(i)*0.016, point: p, held: false)
                if i == 10 { precondition(pose.clip == .rise) }
            }
            for i in 1...400 {
                let x = 100 + (i.isMultiple(of: 2) ? -amplitude : amplitude)
                let pose = motion.sample(now: Double(10+i)*0.016,
                                         point: CGPoint(x: x, y: 140), held: false)
                if i >= 16 && i < 360 { precondition(pose.clip == .arrow, "stationary pointer") }
                if i == 400 { precondition(pose.clip == .curious, "idle time") }
            }
            for i in 1...20 {
                let p = CGPoint(x: 100, y: 140-i)
                let pose = motion.sample(now: Double(410+i)*0.016, point: p, held: false)
                if i == 20 { precondition(pose.clip == .dive, "slow restart") }
            }
        }
    }

    static func testSwingTurns(_ catalog: Catalog) {
        precondition(catalog.count(.tug) == 24)
        var phases = Set<Int>()
        // Move the first reversal across a whole 24-frame pendulum cycle.
        for sign: CGFloat in [-1, 1] {
            for turn in 72..<144 {
                var motion = Motion(catalog)
                var facing = sign > 0
                var changes = 0
                for i in 0...(turn + 52) {
                    let x = i <= turn ? i : (i <= turn + 28 ? 2*turn - i : i - 56)
                    let point = CGPoint(x: sign * CGFloat(x) * 6, y: i.isMultiple(of: 2) ? 1 : -1)
                    let pose = motion.sample(now: Double(i)/60, point: point, held: i > 0)
                    if i < 5 { continue }
                    let clock = (i - 5) / 3
                    precondition(pose.clip == .tug)
                    if pose.mirrored != facing {
                        if changes == 0 { phases.insert(clock % 24) }
                        changes += 1
                        facing = pose.mirrored
                    }
                    let offset = facing == (sign > 0) ? 0 : 12
                    precondition(pose.index == (clock + offset) % 24)
                }
                precondition(changes == 2)
            }
        }
        precondition(phases == Set(0..<24))
    }

    static func testTempo(_ catalog: Catalog) {
        precondition(Sensitivity.allCases.map(\.startRunning) == [875, 700, 560])
        precondition(Sensitivity.allCases.map(\.stopRunning) == [556.25, 445, 356])
        precondition(abs(Clip.walk.cadence(speed: 45) - 0.78) < 1e-8)
        precondition(abs(Clip.walk.cadence(speed: 560) - 1.20) < 1e-8)
        precondition(abs(Clip.run.cadence(speed: 445) - 0.90) < 1e-8)
        precondition(abs(Clip.run.cadence(speed: 1650) - 1.26) < 1e-8)
        for mode in Sensitivity.allCases {
            var motion = Motion(catalog, sensitivity: mode)
            var x: CGFloat = 0
            var t = 0.0
            _ = motion.sample(now: t, point: .zero, held: false)
            func travel(speed: Double) -> Clip {
                var result = Clip.arrow
                for _ in 0..<36 {
                    x += speed / 60
                    t += 1.0/60
                    result = motion.sample(now: t, point: CGPoint(x: x, y: 0), held: false).clip
                }
                return result
            }
            precondition(travel(speed: 600) == (mode == .fast ? .run : .walk))
            precondition(travel(speed: 780) == (mode == .easy ? .walk : .run))
            precondition(travel(speed: 1100) == .run)
            precondition(travel(speed: mode.stopRunning + 20) == .run)
            precondition(travel(speed: mode.stopRunning - 20) == .walk)
            precondition(travel(speed: mode.stopRunning + 20) == .walk)
        }
        // The normalized phase should never jump by more than the quantization
        // of a source frame plus one 60 Hz sample, even while changing clips.
        var motion = Motion(catalog)
        var point = CGPoint.zero
        var t = 0.0
        _ = motion.sample(now: t, point: point, held: false)
        var phase: Double?
        var covered = Set<Clip>()
        for (vx, vy): (Double, Double) in [(150, 0), (1000, 0), (430, 430), (0, 410),
                                         (-500, -500), (0, -300), (-1050, 0)] {
            for _ in 0..<26 {
                point.x += vx/60
                point.y += vy/60
                t += 1.0/60
                let pose = motion.sample(now: t, point: point, held: false)
                precondition(pose.clip.moving)
                covered.insert(pose.clip)
                let sample = (Double(pose.index) + 0.5) / Double(catalog.count(pose.clip))
                if let previous = phase {
                    let delta = sample - previous
                    let distance = delta - delta.rounded()
                    precondition(distance > -0.072 && distance < 0.104)
                }
                phase = sample
            }
        }
        precondition(covered == Set([.walk, .run, .rise, .dive, .climb, .glide]))
    }
}
