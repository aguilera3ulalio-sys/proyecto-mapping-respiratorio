// Junta los cuadros PNG que saca Movie Render Queue con la narracion y escribe
// un MP4 (H.264 + AAC) usando solo AVFoundation, que ya viene con macOS.
//
// Uso: swift armar_video.swift <carpeta_cuadros> <narracion.m4a|-> <salida.mp4>
// Con "-" en lugar del audio escribe solo el video (mas confiable en videos largos);
// el audio se le pega despues con pegar_audio.swift.
import AVFoundation
import AppKit

let args = CommandLine.arguments
let carpeta = URL(fileURLWithPath: args[1])
let conAudio = args[2] != "-"
let audioURL = URL(fileURLWithPath: conAudio ? args[2] : "/dev/null")
let salida = URL(fileURLWithPath: args[3])
let fps: Int32 = 30

let cuadros = try FileManager.default.contentsOfDirectory(at: carpeta, includingPropertiesForKeys: nil)
    .filter { ["png", "jpg", "jpeg"].contains($0.pathExtension.lowercased()) }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }
guard !cuadros.isEmpty else { fatalError("no hay cuadros en \(carpeta.path)") }
print("cuadros:", cuadros.count)

try? FileManager.default.removeItem(at: salida)
let escritor = try AVAssetWriter(outputURL: salida, fileType: .mp4)
let w = 1920, h = 1080
let video = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: w, AVVideoHeightKey: h,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 5_000_000],
])
let adaptador = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: video, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
    kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h,
])
let audio = AVAssetWriterInput(mediaType: .audio, outputSettings: [
    AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: 48000,
    AVNumberOfChannelsKey: 1, AVEncoderBitRateKey: 192_000,
])
escritor.add(video)
if conAudio { escritor.add(audio) }
escritor.startWriting()
escritor.startSession(atSourceTime: .zero)

// AVAssetWriter quiere audio y video intercalados, asi que cada pista se
// alimenta en su propia cola cuando el escritor pide mas datos.
let grupo = DispatchGroup()

// Video: cada PNG se dibuja en un buffer y se agrega en su tiempo
let espacio = CGColorSpaceCreateDeviceRGB()
var siguiente = 0
grupo.enter()
video.requestMediaDataWhenReady(on: DispatchQueue(label: "video")) {
    while video.isReadyForMoreMediaData {
        if siguiente >= cuadros.count {
            video.markAsFinished(); grupo.leave(); return
        }
        let i = siguiente; siguiente += 1
        guard let img = NSImage(contentsOf: cuadros[i])?.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
        var pb: CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil, adaptador.pixelBufferPool!, &pb)
        CVPixelBufferLockBaseAddress(pb!, [])
        let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pb!), width: w, height: h, bitsPerComponent: 8,
                            bytesPerRow: CVPixelBufferGetBytesPerRow(pb!), space: espacio,
                            bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
        ctx.setFillColor(.black); ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
        ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
        CVPixelBufferUnlockBaseAddress(pb!, [])
        adaptador.append(pb!, withPresentationTime: CMTime(value: CMTimeValue(i), timescale: fps))
        if i % 300 == 0 { print("video", i) }
    }
}

if conAudio {
// Audio: leo el WAV y lo paso al codificador AAC, cortado a la duracion del video
let duracionVideo = CMTime(value: CMTimeValue(cuadros.count), timescale: fps)
let activo = AVURLAsset(url: audioURL)
let lector = try AVAssetReader(asset: activo)
lector.timeRange = CMTimeRange(start: .zero, duration: duracionVideo)
let salidaAudio = AVAssetReaderTrackOutput(track: activo.tracks(withMediaType: .audio)[0],
                                           outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM])
lector.add(salidaAudio)
lector.startReading()
grupo.enter()
audio.requestMediaDataWhenReady(on: DispatchQueue(label: "audio")) {
    while audio.isReadyForMoreMediaData {
        guard let muestra = salidaAudio.copyNextSampleBuffer() else {
            audio.markAsFinished(); grupo.leave(); return
        }
        audio.append(muestra)
    }
}

}
grupo.wait()
let listo = DispatchSemaphore(value: 0)
escritor.finishWriting { listo.signal() }
listo.wait()
print(escritor.status == .completed ? "ok \(salida.path)" : "error \(String(describing: escritor.error))")
