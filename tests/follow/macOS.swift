// Convert the shared top-left origin to macOS points, then report top-left again.
import Foundation

@main
enum Replay {
    static func main() throws {
        let url = URL(fileURLWithPath: "frames.json")
        let catalog = try Catalog(data: Data(contentsOf: url))
        while let line = readLine() {
            let header = line.split(separator: " ").map { Int($0)! }
            let height = CGFloat(header[2]), size = CGFloat(header[3])
            let bounds = CGRect(x: 0, y: 0, width: CGFloat(header[1]), height: height)
            let spacing = Spacing(rawValue: header[4])!
            var motion = Motion(catalog)
            var window = Placement()
            for index in 0..<header[0] {
                let row = readLine()!.split(separator: " ").map { Int($0)! }
                let time = Double(index) / Double(header[5])
                let point = CGPoint(x: CGFloat(row[0]), y: height - CGFloat(row[1]))
                let pose = motion.sample(now: time, point: point, held: row[2] != 0)
                let o = window.origin(now: time, point: point, size: size, bounds: bounds,
                                      spacing: spacing, clip: pose.clip)!
                print(pose.clip.rawValue, pose.index, pose.mirrored ? 1 : 0, o.x, height - size - o.y)
            }
        }
    }
}
