// Le pega la narracion (AAC) a un video sin recomprimir la imagen.
// Uso: swift pegar_audio.swift <video.mp4> <narracion.m4a> <salida.mp4>
import AVFoundation
let a = CommandLine.arguments
let video = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let audio = AVURLAsset(url: URL(fileURLWithPath: a[2]))
let out = URL(fileURLWithPath: a[3])
try? FileManager.default.removeItem(at: out)
let comp = AVMutableComposition()
let sem = DispatchSemaphore(value: 0)
Task {
    let vt = try await video.loadTracks(withMediaType: .video)[0]
    let at = try await audio.loadTracks(withMediaType: .audio)[0]
    let dur = try await video.load(.duration)
    let range = CMTimeRange(start: .zero, duration: dur)
    try comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!.insertTimeRange(range, of: vt, at: .zero)
    let adur = try await audio.load(.duration)
    try comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!.insertTimeRange(CMTimeRange(start: .zero, duration: CMTimeMinimum(dur, adur)), of: at, at: .zero)
    // Passthrough deja el video intacto; el audio WAV se guarda como PCM dentro del .mov
    let ex = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetPassthrough)!
    ex.outputURL = out; ex.outputFileType = .mp4
    await ex.export()
    print(ex.status == .completed ? "ok" : "error: \(String(describing: ex.error))")
    sem.signal()
}
sem.wait()
