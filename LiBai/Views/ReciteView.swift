import SwiftUI

/// Listen to a line in Mandarin, record yourself, compare the two.
struct ReciteView: View {
    let stop: Stop
    let onFinish: () -> Void
    @EnvironmentObject private var speech: SpeechService
    @StateObject private var recorder = VoiceRecorder()
    @State private var index = 0
    @State private var hasListened = false

    private var line: PoemLine { stop.poem.lines[index] }

    var body: some View {
        VStack(spacing: 24) {
            ProgressView(value: Double(index), total: Double(stop.poem.lines.count)).tint(.jade)
            Spacer()
            VStack(spacing: 14) {
                PinyinLine(line: line, highlight: speech.spokenRange)
                Text(line.meaning.text)
                    .foregroundColor(.inkMuted)
                    .multilineTextAlignment(.center)
            }
            .card()
            Button(action: listen) {
                Label(L("recite.listen"), systemImage: "speaker.wave.2.fill")
            }
            .buttonStyle(BigButtonStyle(color: .jade))
            .disabled(recorder.isRecording)

            Button {
                if recorder.isRecording {
                    recorder.finish()
                } else {
                    speech.stop()
                    recorder.start()
                }
            } label: {
                Label(L(recorder.isRecording ? "recite.stop" : "recite.record"),
                      systemImage: recorder.isRecording ? "stop.fill" : "mic.fill")
            }
            .buttonStyle(BigButtonStyle())

            Button {
                speech.stop()
                recorder.play()
            } label: {
                Label(L("recite.playback"), systemImage: "play.fill")
            }
            .buttonStyle(BigButtonStyle(color: .gold))
            .disabled(!recorder.hasRecording)
            .opacity(recorder.hasRecording ? 1 : 0.35)
            Spacer()
            Button(L("common.next"), action: next)
                .font(.headline)
                .disabled(!hasListened || recorder.isRecording)
        }
        .padding(20)
        .onAppear(perform: listen)
        .onDisappear { recorder.discard() }
        .alert(L("recite.micDenied"), isPresented: $recorder.permissionDenied) {
            Button(L("common.ok"), role: .cancel) {}
        }
    }

    private func listen() {
        recorder.stopPlaying()
        speech.speak(line.text, clip: "\(stop.id)_\(index + 1)") { hasListened = true }
    }

    private func next() {
        speech.stop()
        recorder.discard()
        guard index + 1 < stop.poem.lines.count else { return onFinish() }
        index += 1
        hasListened = false
        listen()
    }
}
