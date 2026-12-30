import Foundation
import AppKit
struct Row: Decodable {
    let name: String
    let note: String
    let section: String
    let time: Double
    let metrics: [[String]]
}
let args = CommandLine.arguments
let root = URL(fileURLWithPath:args[1])
let data = try Data(contentsOf:root.appendingPathComponent("panels.json"))
let rows = try JSONDecoder().decode([Row].self,from:data)
func rgb(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat)->NSColor {
    return NSColor(srgbRed:r/255,green:g/255,blue:b/255,alpha:1)
}
let ink=rgb(13,38,42), line=rgb(49,78,81), muted=rgb(170,194,195)
let paper=rgb(252,250,241), gold=rgb(244,165,86), mint=rgb(157,230,213)
func rect(_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ color:NSColor) {
    color.setFill()
    NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()
}
func draw(_ value:String,_ x:Int,_ y:Int,_ size:CGFloat,_ color:NSColor,_ width:CGFloat,_ digits:Bool=false){
    let font=digits ? NSFont.monospacedDigitSystemFont(ofSize:size,weight:.medium) : NSFont.systemFont(ofSize:size,weight:.medium)
    let style:[NSAttributedString.Key:Any]=[.foregroundColor:color,.font:font]
    let label=value as NSString
    precondition(label.size(withAttributes:style).width<width,value)
    label.draw(at:NSPoint(x:x,y:y),withAttributes:style)
}
for (i,row) in rows.enumerated(){
    try autoreleasepool {
        let image=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1440,pixelsHigh:150,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:image)
        rect(0,0,1440,150,ink)
        rect(0,146,1440,4,line)
        rect(0,146,1440*row.time,4,gold)
        draw(row.section,40,99,18,gold,515)
        draw(row.name,38,54,32,paper,525)
        draw(row.note,40,18,20,muted,525)
        for (j,m) in row.metrics.enumerated(){
            let x=583+j*213
            rect(Double(x),32,1,78,line)
            draw(m[0],x+23,82,20,muted,184)
            draw(m[1],x+22,33,30,j==0 ? mint:paper,184,true)
        }
        NSGraphicsContext.restoreGraphicsState()
        let dest=root.appendingPathComponent(String(format:"%05d.png",i))
        try image.representation(using:.png,properties:[:])!.write(to:dest)
    }
}
