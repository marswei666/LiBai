import AVFoundation

/// Records the child's reading of one line and plays it back.
/// A single temporary file is reused; nothing leaves the device.
final class VoiceRecorder: NSObject, ObservableObject, AVAudioPlayerDelegate {
    @Published private(set) var isRecording = false
    @Published private(set) var isPlaying = false
    @Published private(set) var hasRecording = false
    @Published var permissionDenied = false

    private let url = FileManager.default.temporaryDirectory.appendingPathComponent("reading.m4a")
    private var recorder: AVAudioRecorder?
    private var player: AVAudioPlayer?

    func start() {
        AVAudioSession.sharedInstance().requestRecordPermission { granted in
            DispatchQueue.main.async {
                if granted { self.beginRecording() } else { self.permissionDenied = true }
            }
        }
    }

    private func beginRecording() {
        discard()
        let session = AVAudioSession.sharedInstance()
        let settings: [String: Any] = [
            AVFormatIDKey: kAudioFormatMPEG4AAC,
            AVSampleRateKey: 44_100,
            AVNumberOfChannelsKey: 1,
        ]
        do {
            try session.setCategory(.playAndRecord, options: [.defaultToSpeaker, .allowBluetoothA2DP])
            try session.setActive(true)
            let recorder = try AVAudioRecorder(url: url, settings: settings)
            isRecording = recorder.record(forDuration: 20)
            self.recorder = recorder
        } catch {
            isRecording = false
        }
    }

    func finish() {
        guard isRecording else { return }
        recorder?.stop()
        recorder = nil
        isRecording = false
        hasRecording = true
    }

    func play() {
        guard hasRecording else { return }
        try? AVAudioSession.sharedInstance().setCategory(.playback)
        player = try? AVAudioPlayer(contentsOf: url)
        player?.delegate = self
        isPlaying = player?.play() ?? false
    }

    func stopPlaying() {
        player?.stop()
        player = nil
        isPlaying = false
    }

    func discard() {
        recorder?.stop()
        recorder = nil
        isRecording = false
        stopPlaying()
        hasRecording = false
        try? FileManager.default.removeItem(at: url)
    }

    func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        DispatchQueue.main.async {
            if player === self.player { self.isPlaying = false }
        }
    }
}
