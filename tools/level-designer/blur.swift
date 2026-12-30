// Map art: the chapter's hero level picture, blurred, as the menu and game background.
// usage: swift blur.swift <in.png> <out.png> [radius]
import Foundation
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: blur.swift in.png out.png [radius]"); exit(1) }
let radius = args.count > 3 ? Double(args[3])! : 14
guard let input = CIImage(contentsOf: URL(fileURLWithPath: args[1])) else { print("cannot read \(args[1])"); exit(1) }
// Clamp the edges first so the blur doesn't pull in transparent black at the borders.
let blurred = input.clampedToExtent()
    .applyingFilter("CIGaussianBlur", parameters: [kCIInputRadiusKey: radius])
    .cropped(to: input.extent)
let context = CIContext()
guard let cg = context.createCGImage(blurred, from: input.extent),
      let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: args[2]) as CFURL, UTType.png.identifier as CFString, 1, nil)
else { print("cannot write \(args[2])"); exit(1) }
CGImageDestinationAddImage(dest, cg, nil)
exit(CGImageDestinationFinalize(dest) ? 0 : 1)
