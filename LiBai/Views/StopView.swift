import SwiftUI

struct StopView: View {
    let stop: Stop
    @EnvironmentObject private var progress: ProgressStore
    @EnvironmentObject private var speech: SpeechService
    @State private var activity: Activity?

    var body: some View {
        ScrollView {
            VStack(spacing: 18) {
                StopArt(stop: stop)
                    .frame(width: 200, height: 200)
                    .overlay(Circle().stroke(Color.jade.opacity(0.5), lineWidth: 3))
                VStack(spacing: 4) {
                    Text(stop.placePinyin).foregroundColor(.inkMuted)
                    Text(stop.place).font(.largeTitle.bold()).foregroundColor(.ink)
                    Text(L("stop.yearAge", String(stop.year), stop.age))
                        .font(.subheadline)
                        .foregroundColor(.inkMuted)
                }
                Text(stop.story.text)
                    .font(.system(.body, design: .rounded))
                    .foregroundColor(.ink)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .card()
                poemCard
                ForEach(Activity.allCases, id: \.self, content: activityButton)
            }
            .padding(20)
        }
        .paperBackground()
        .navigationTitle(stop.placeName.text)
        .navigationBarTitleDisplayMode(.inline)
        .onDisappear { speech.stop() }
        .fullScreenCover(item: $activity) { activity in
            ActivityContainer(stop: stop, activity: activity)
        }
    }

    private var poemCard: some View {
        VStack(spacing: 10) {
            Text(stop.poem.titlePinyin).font(.caption).foregroundColor(.inkMuted)
            Text(stop.poem.title).font(.title2.bold()).foregroundColor(.ink)
            ForEach(stop.poem.lines, id: \.self) { line in
                Text(line.text).font(.title3).foregroundColor(.ink)
            }
            Button {
                speech.speak(stop.poem.fullText, id: stop.id, clip: stop.id)
            } label: {
                Label(L("stop.listenPoem"), systemImage: "speaker.wave.2.fill")
            }
            .buttonStyle(BigButtonStyle(color: .jade))
        }
        .card()
    }

    private func activityButton(_ item: Activity) -> some View {
        Button {
            speech.stop()
            activity = item
        } label: {
            HStack(spacing: 14) {
                Image(systemName: item.symbol)
                    .font(.system(size: 24))
                    .foregroundColor(.white)
                    .frame(width: 52, height: 52)
                    .background(item.color, in: Circle())
                VStack(alignment: .leading, spacing: 2) {
                    Text(L("activity.\(item.rawValue).title")).font(.headline).foregroundColor(.ink)
                    Text(L("activity.\(item.rawValue).subtitle"))
                        .font(.subheadline)
                        .foregroundColor(.inkMuted)
                        .multilineTextAlignment(.leading)
                }
                Spacer()
                Image(systemName: progress.isDone(item, at: stop) ? "star.fill" : "star")
                    .foregroundColor(.gold)
            }
            .card()
        }
        .buttonStyle(.plain)
    }
}

extension Activity: Identifiable {
    var id: String { rawValue }

    var symbol: String {
        switch self {
        case .recite: return "mic.fill"
        case .words: return "ear.fill"
        case .puzzle: return "puzzlepiece.fill"
        }
    }

    var color: Color {
        switch self {
        case .recite: return .cinnabar
        case .words: return .jade
        case .puzzle: return .gold
        }
    }
}

/// Shared frame for every activity: close button, then a finish screen.
struct ActivityContainer: View {
    let stop: Stop
    let activity: Activity
    @EnvironmentObject private var progress: ProgressStore
    @EnvironmentObject private var speech: SpeechService
    @Environment(\.dismiss) private var dismiss
    @State private var finished = false

    var body: some View {
        NavigationStack {
            Group {
                if finished {
                    FinishedView { dismiss() }
                } else {
                    switch activity {
                    case .recite: ReciteView(stop: stop, onFinish: finish)
                    case .words: WordGameView(stop: stop, onFinish: finish)
                    case .puzzle: PuzzleGameView(stop: stop, onFinish: finish)
                    }
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .paperBackground()
            .navigationTitle(L("activity.\(activity.rawValue).title"))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button { dismiss() } label: { Image(systemName: "xmark") }
                        .accessibilityLabel(L("common.close"))
                }
            }
        }
        .onDisappear { speech.stop() }
    }

    private func finish() {
        progress.complete(activity, at: stop)
        haptic(.success)
        withAnimation { finished = true }
    }
}
