// Extract high-resolution observations with the macOS media frameworks.
// The filename is clipNumber_milliseconds.jpg, using the actual decoded time.
import AVFoundation
import AppKit

let args = CommandLine.arguments
if args.count < 4 { fatalError("swift 01_frames.swift materials output-directory width [clip ...]") }
let root = URL(fileURLWithPath: args[1],isDirectory:true)
let dest = URL(fileURLWithPath: args[2],isDirectory:true)
try FileManager.default.createDirectory(at: dest, withIntermediateDirectories:true)
let width = Int(args[3])!
let wanted = args.dropFirst(4).compactMap { Int($0) }
for (n, strideMS) in [(138,300),(130,400),(134,450),(124,550)] {
    if !wanted.isEmpty && !wanted.contains(n) { continue }
    let asset = AVURLAsset(url: root.appendingPathComponent("DJI_0\(n).MP4"))
    let duration = Int((asset.duration.seconds * 1000).rounded(.down))
    let gen = AVAssetImageGenerator(asset:asset)
    gen.appliesPreferredTrackTransform = true
    gen.maximumSize = CGSize(width:width,height:width)
    gen.requestedTimeToleranceBefore = CMTime(seconds:0.01,preferredTimescale:60000)
    gen.requestedTimeToleranceAfter = CMTime(seconds:0.04,preferredTimescale:60000)
    print("Extracting",n,duration,asset.tracks.map{($0.mediaType.rawValue,$0.naturalSize.width,$0.naturalSize.height,$0.nominalFrameRate)})
    var schedule = Array(stride(from:0, to:duration-140, by:strideMS))
    schedule.append(duration-40)
    for t in schedule {
      do {try autoreleasepool {
        var timestamp = CMTime.zero
        let img = try gen.copyCGImage(at:CMTime(value:Int64(t),timescale:1000), actualTime:&timestamp)
        let jpg = NSBitmapImageRep(cgImage:img).representation(using:.jpeg, properties:[.compressionFactor:0.965])!
        let filename = String(format:"%03d_%05d.jpg", n, Int((timestamp.seconds*1000).rounded()))
        try jpg.write(to:dest.appendingPathComponent(filename))
      }} catch { print("Frame error",n,t,error) }
    }
    print("Done",n,schedule.count)
}
