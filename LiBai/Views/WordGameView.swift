import SwiftUI

/// Hear a word in Mandarin, tap the matching picture.
struct WordGameView: View {
    let stop: Stop
    let onFinish: () -> Void
    @EnvironmentObject private var speech: SpeechService
    @State private var index = 0
    @State private var options: [Word] = []
    @State private var wrong: Set<Word> = []
    @State private var solved = false
    @State private var shakes: CGFloat = 0

    private var target: Word { stop.poem.words[index] }

    var body: some View {
        VStack(spacing: 16) {
            ProgressView(value: Double(index), total: Double(stop.poem.words.count)).tint(.jade)
            Spacer()
            Button { speech.speak(target.hanzi) } label: {
                Image(systemName: "speaker.wave.3.fill")
                    .font(.system(size: 34))
                    .foregroundColor(.white)
                    .frame(width: 84, height: 84)
                    .background(Color.jade, in: Circle())
            }
            .accessibilityLabel(L("recite.listen"))

            // The written word is the reward for a right answer, not a hint.
            VStack(spacing: 2) {
                Text(target.pinyin).foregroundColor(.inkMuted)
                Text(target.hanzi).font(.system(size: 44, weight: .medium)).foregroundColor(.ink)
            }
            .opacity(solved ? 1 : 0)
            .accessibilityHidden(!solved)

            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 14) {
                ForEach(options, id: \.self, content: optionCard)
            }
            .modifier(Shake(animatableData: shakes))
            Spacer()
        }
        .padding(20)
        .onAppear(perform: setUp)
    }

    private func optionCard(_ word: Word) -> some View {
        Button { choose(word) } label: {
            VStack(spacing: 6) {
                Image("word_\(word.image)")
                    .resizable()
                    .scaledToFit()
                    .frame(width: 92, height: 92)
                    .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
                    .accessibilityHidden(true)
                Text(word.meaning.text)
                    .font(.subheadline)
                    .foregroundColor(.ink)
                    .lineLimit(1)
                    .minimumScaleFactor(0.6)
            }
            .card(padding: 10)
            .overlay(RoundedRectangle(cornerRadius: 20)
                .stroke(Color.jade, lineWidth: solved && word == target ? 4 : 0))
            .opacity(wrong.contains(word) ? 0.35 : 1)
        }
        .buttonStyle(.plain)
        .disabled(solved || wrong.contains(word))
    }

    private func setUp() {
        let others = Journey.allWords.filter { $0.hanzi != target.hanzi }
        options = (others.shuffled().prefix(3) + [target]).shuffled()
        wrong = []
        solved = false
        speech.speak(target.hanzi)
    }

    private func choose(_ word: Word) {
        guard word == target else {
            wrong.insert(word)
            haptic(.error)
            withAnimation(.linear(duration: 0.4)) { shakes += 1 }
            speech.speak(target.hanzi)
            return
        }
        haptic(.success)
        withAnimation { solved = true }
        speech.speak(target.hanzi) {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6, execute: next)
        }
    }

    private func next() {
        guard index + 1 < stop.poem.words.count else { return onFinish() }
        index += 1
        setUp()
    }
}
