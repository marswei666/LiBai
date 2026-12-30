import SwiftUI

/// Tap shuffled characters in the right order to rebuild each line.
struct PuzzleGameView: View {
    private struct Tile: Identifiable {
        let id: Int
        let character: String
    }

    let stop: Stop
    let onFinish: () -> Void
    @EnvironmentObject private var speech: SpeechService
    @State private var index = 0
    @State private var tiles: [Tile] = []
    @State private var used: Set<Int> = []
    @State private var shakes: CGFloat = 0

    private var line: PoemLine { stop.poem.lines[index] }
    private var isSolved: Bool { !tiles.isEmpty && used.count == tiles.count }

    var body: some View {
        VStack(spacing: 28) {
            ProgressView(value: Double(index), total: Double(stop.poem.lines.count)).tint(.jade)
            Spacer()
            Text(line.meaning.text)
                .foregroundColor(.inkMuted)
                .multilineTextAlignment(.center)
            HStack(spacing: 4) {
                ForEach(Array(line.characters.enumerated()), id: \.offset) { position, character in
                    VStack(spacing: 2) {
                        Text(line.syllables[position])
                            .font(.system(size: 13))
                            .foregroundColor(.inkMuted)
                            .lineLimit(1)
                            .minimumScaleFactor(0.6)
                        Text(position < used.count ? character : " ")
                            .font(.system(size: 28, weight: .medium))
                            .foregroundColor(.ink)
                            .frame(maxWidth: .infinity, minHeight: 46)
                            .background(Color.white, in: RoundedRectangle(cornerRadius: 10))
                    }
                    .frame(maxWidth: 52)
                }
            }
            .modifier(Shake(animatableData: shakes))
            Button {
                speech.speak(line.text, clip: "\(stop.id)_\(index + 1)")
            } label: {
                Label(L("puzzle.hint"), systemImage: "speaker.wave.2.fill")
            }
            .font(.headline)
            .disabled(isSolved)

            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 12), count: 4), spacing: 12) {
                ForEach(tiles) { tile in
                    Button { tap(tile) } label: {
                        Text(tile.character)
                            .font(.system(size: 32, weight: .medium))
                            .foregroundColor(.white)
                            .frame(maxWidth: .infinity, minHeight: 64)
                            .background(Color.cinnabar, in: RoundedRectangle(cornerRadius: 16))
                    }
                    .disabled(used.contains(tile.id))
                    .opacity(used.contains(tile.id) ? 0.15 : 1)
                }
            }
            Spacer()
        }
        .padding(20)
        .onAppear(perform: setUp)
    }

    private func setUp() {
        used = []
        tiles = line.characters.enumerated().map { Tile(id: $0.offset, character: $0.element) }.shuffled()
    }

    private func tap(_ tile: Tile) {
        guard !isSolved else { return }
        guard tile.character == line.characters[used.count] else {
            haptic(.error)
            withAnimation(.linear(duration: 0.4)) { shakes += 1 }
            return
        }
        withAnimation { _ = used.insert(tile.id) }
        guard isSolved else { return }
        haptic(.success)
        speech.speak(line.text, clip: "\(stop.id)_\(index + 1)") {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5, execute: next)
        }
    }

    private func next() {
        guard index + 1 < stop.poem.lines.count else { return onFinish() }
        index += 1
        setUp()
    }
}
