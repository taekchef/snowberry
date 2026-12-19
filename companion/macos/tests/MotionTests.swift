// Cross-platform tests for the exact Swift used in the macOS release.
import Foundation

@main enum MotionTests {
    static func main() throws {
        let path = URL(fileURLWithPath: CommandLine.arguments[1])
        let data = try Data(contentsOf: path)
        let catalog = try Catalog(data: data)
        precondition((try? Catalog(data: Data("{}".utf8))) == nil)
        precondition(catalog.fps == 20 && Clip.allCases.count == 15)

        var motion = Motion(catalog)
        func at(_ t: Double, _ x: Double = 0, held: Bool = false, secondary: Bool = false) -> Pose {
            motion.sample(now: t, point: CGPoint(x: x, y: 10), held: held, secondary: secondary)
        }
        precondition(at(0).clip == .arrow)
        precondition(at(0.02, 4).clip == .walk)
        precondition(at(0.04, 7).mirrored)
        precondition(at(0.06, 6).mirrored)
        precondition(!at(0.08, 0).mirrored)
        precondition(at(0.10, -75).clip == .run)
        precondition(at(0.12, -160).clip == .run)
        precondition(at(0.22, -160).clip == .brake)
        precondition(at(0.46, -160).clip == .brake)
        precondition(at(0.72, -160).clip == .brake)
        precondition(at(1, -160).clip == .arrow)
        // Suspend or display reconfiguration should never trigger a sprint.
        precondition(at(2, 1400).clip == .arrow)

        motion = Motion(catalog)
        precondition(at(0, held: true).clip == .arrow)
        precondition(at(0.04).clip == .arrow)
        precondition(at(0.1, held: true).clip == .grab)
        precondition(at(0.16).clip == .joy)
        precondition(at(0.22, held: true).clip == .grab)
        precondition(at(0.28).clip == .shy)
        precondition(at(0.35, held: true).clip == .grab)
        precondition(at(0.41).clip == .dance)
        precondition(at(0.82, held: true).clip == .grab)
        precondition(at(0.91).clip == .joy)
        precondition(at(1, 20).clip == .walk)
        precondition(at(1.2, 20, held: true).clip == .grab)
        precondition(at(1.25, 28, held: true).clip == .grabbing)
        precondition(at(1.3, 80, held: true).clip == .grabbing)
        precondition(at(1.4, 80).clip == .person)
        precondition(at(1.5, 80, secondary: true).clip == .context)
        precondition(at(1.55, 80).clip == .context)
        precondition(at(1.75, 80, held: true).clip == .grab)
        precondition(at(2.1, 80, held: true).clip == .grabbing)
        precondition(at(2.2, 80).clip == .person)

        motion = Motion(catalog)
        var idle: [Clip] = []
        for i in 0...750 {
            let pose = at(Double(i)/20)
            if pose.clip != idle.last { idle.append(pose.clip) }
            precondition((0..<catalog.count(pose.clip)).contains(pose.index))
            precondition(!pose.mirrored)
        }
        precondition(idle == [.arrow, .curious, .inspect, .sing, .dance, .arrow, .nap])
        precondition(at(37.52, 6).clip == .walk)
        for clip in Clip.allCases {
            motion.preview(clip, now: 40, point: CGPoint(x: 0, y: 10))
            for i in 0..<catalog.count(clip) {
                let pose = at(40 + Double(i)/20)
                precondition(pose.clip == clip && pose.index == i)
            }
        }

        // Cross each edge and direction at arbitrary fractional pointer points.
        var placements = 0
        for bounds in [CGRect(x: -1800, y: 20, width: 1440, height: 850),
                       CGRect(x: 0, y: -1015, width: 1600, height: 980),
                       CGRect(x: 40, y: 120, width: 360, height: 720)] {
            for edge: CGFloat in [48, 64, 96] {
                var follow = Placement()
                for i in 0..<2400 {
                    let time = Double(i) / 60
                    let pointer = CGPoint(x: bounds.midX + bounds.width * sin(time) * 0.52,
                                          y: bounds.midY + bounds.height * cos(time * 2) * 0.54)
                    let output = follow.origin(now: time, point: pointer, size: edge, bounds: bounds)
                    precondition(output != nil)
                    let rect = CGRect(origin: output!, size: CGSize(width: edge, height: edge))
                    precondition(bounds.contains(rect))
                    precondition(!rect.insetBy(dx: -7.99, dy: -7.99).contains(pointer))
                    placements += 1
                }
            }
        }
        var follow = Placement()
        precondition(follow.origin(now: 0, point: .zero, size: 96, bounds: .zero) == nil)
        let tiny = CGRect(x: 0, y: 0, width: 96, height: 96)
        precondition(follow.origin(now: 1, point: CGPoint(x: 50, y: 50), size: 96, bounds: tiny) == nil)
        print("Swift OK · \(Clip.allCases.count) clips, clicks, drag, pause, idle and \(placements) placements")
    }
}
