import PDFKit; import AppKit
// pdfpng <pdf> <prefixo> <largura>: cada página vira PNG com fundo branco
let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1]))!
let pre = CommandLine.arguments[2]; let W = Double(CommandLine.arguments[3])!
print("paginas", doc.pageCount)
for i in 0..<doc.pageCount {
  let p = doc.page(at: i)!; let b = p.bounds(for: .cropBox); let s = W / Double(b.width)
  let w = Int(W), h = Int(Double(b.height) * s)
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  let ctx = NSGraphicsContext(bitmapImageRep: rep)!; NSGraphicsContext.current = ctx
  let cg = ctx.cgContext; cg.setFillColor(NSColor.white.cgColor); cg.fill(CGRect(x: 0, y: 0, width: w, height: h))
  cg.scaleBy(x: CGFloat(s), y: CGFloat(s)); cg.translateBy(x: -b.origin.x, y: -b.origin.y); p.draw(with: .cropBox, to: cg)
  NSGraphicsContext.current = nil
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(pre)-\(i+1).png"))
}
