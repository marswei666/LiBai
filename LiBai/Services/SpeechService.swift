import AVFoundation

/// Reads Chinese aloud, always in Mandarin (zh-CN) whatever the UI language is.
/// If the bundle has a recording named `clip`.m4a it is played instead of the
/// synthesized voice, so studio recordings can be added without code changes.
final class SpeechService: NSObject, ObservableObject {
    @Published private(set) var speakingID: String?
    /// UTF-16 range of the text being spoken now (synthesized voice only).
    @Published private(set) var spokenRange: NSRange?

    private let synthesizer = AVSpeechSynthesizer()
    private var utterance: AVSpeechUtterance?
    private var player: AVAudioPlayer?
    private var onFinish: (() -> Void)?

    private let voice: AVSpeechSynthesisVoice? = {
        let mandarin = AVSpeechSynthesisVoice.speechVoices().filter { $0.language == "zh-CN" }
        return mandarin.max { $0.quality.rawValue < $1.quality.rawValue }
            ?? AVSpeechSynthesisVoice(language: "zh-CN")
    }()

    override init() {
        super.init()
        synthesizer.delegate = self
    }

    func speak(_ text: String, id: String? = nil, clip: String? = nil, onFinish: (() -> Void)? = nil) {
        stop()
        // .playback keeps the voice audible when the ring switch is on silent.
        try? AVAudioSession.sharedInstance().setCategory(.playback)
        try? AVAudioSession.sharedInstance().setActive(true)
        speakingID = id ?? text
        self.onFinish = onFinish

        if let clip, let url = Bundle.main.url(forResource: clip, withExtension: "m4a"),
           let player = try? AVAudioPlayer(contentsOf: url) {
            self.player = player
            player.delegate = self
            player.play()
            return
        }
        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = voice
        let slow = UserDefaults.standard.object(forKey: "slowSpeech") as? Bool ?? true
        utterance.rate = AVSpeechUtteranceDefaultSpeechRate * (slow ? 0.7 : 0.9)
        self.utterance = utterance
        synthesizer.speak(utterance)
    }

    func stop() {
        utterance = nil
        onFinish = nil
        player?.stop()
        player = nil
        synthesizer.stopSpeaking(at: .immediate)
        speakingID = nil
        spokenRange = nil
    }

    private func finished() {
        let callback = onFinish
        utterance = nil
        player = nil
        onFinish = nil
        speakingID = nil
        spokenRange = nil
        callback?()
    }
}

extension SpeechService: AVSpeechSynthesizerDelegate, AVAudioPlayerDelegate {
    // Callbacks from an utterance that was replaced are ignored by identity.
    func speechSynthesizer(_ s: AVSpeechSynthesizer, willSpeakRangeOfSpeechString range: NSRange, utterance: AVSpeechUtterance) {
        DispatchQueue.main.async {
            if utterance === self.utterance { self.spokenRange = range }
        }
    }

    func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        DispatchQueue.main.async {
            if utterance === self.utterance { self.finished() }
        }
    }

    func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        DispatchQueue.main.async {
            if player === self.player { self.finished() }
        }
    }
}
