import SwiftUI

extension Color {
    static let ink = Color(red: 0.13, green: 0.15, blue: 0.20)
    static let inkMuted = Color(red: 0.40, green: 0.41, blue: 0.45)
    static let paper = Color(red: 0.97, green: 0.94, blue: 0.87)
    static let cinnabar = Color(red: 0.76, green: 0.29, blue: 0.22)
    static let jade = Color(red: 0.22, green: 0.52, blue: 0.44)
    static let gold = Color(red: 0.88, green: 0.64, blue: 0.20)
}

extension View {
    func card(padding: CGFloat = 16) -> some View {
        self.padding(padding)
            .frame(maxWidth: .infinity)
            .background(Color.white, in: RoundedRectangle(cornerRadius: 20, style: .continuous))
            .shadow(color: Color.ink.opacity(0.08), radius: 8, y: 3)
    }

    func paperBackground() -> some View {
        background(Color.paper.ignoresSafeArea())
    }
}

struct BigButtonStyle: ButtonStyle {
    var color: Color = .cinnabar

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.system(.headline, design: .rounded))
            .foregroundColor(.white)
            .padding(.vertical, 14)
            .padding(.horizontal, 20)
            .frame(maxWidth: .infinity, minHeight: 50)
            .background(color, in: Capsule())
            .scaleEffect(configuration.isPressed ? 0.96 : 1)
    }
}

/// Characters with pinyin above, highlighted as they are spoken.
struct PinyinLine: View {
    let line: PoemLine
    var highlight: NSRange?
    @AppStorage("showPinyin") private var showPinyin = true

    var body: some View {
        HStack(spacing: 2) {
            ForEach(Array(line.characters.enumerated()), id: \.offset) { index, character in
                VStack(spacing: 2) {
                    if showPinyin, index < line.syllables.count {
                        Text(line.syllables[index])
                            .font(.system(size: 14))
                            .foregroundColor(.inkMuted)
                            .lineLimit(1)
                            .minimumScaleFactor(0.6)
                    }
                    Text(character)
                        .font(.system(size: 32, weight: .medium))
                        .foregroundColor(isLit(index) ? .cinnabar : .ink)
                }
                .frame(maxWidth: 52)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(line.text)
    }

    private func isLit(_ index: Int) -> Bool {
        highlight.map { NSLocationInRange(index, $0) } ?? false
    }
}

/// Ink-wash illustration of a stop, drawn by tools/draw_stops.py.
struct StopArt: View {
    let stop: Stop

    var body: some View {
        Image("stop_\(stop.id)")
            .resizable()
            .scaledToFit()
            .clipShape(Circle())
            .accessibilityHidden(true)
    }
}

struct Shake: GeometryEffect {
    var animatableData: CGFloat

    func effectValue(size: CGSize) -> ProjectionTransform {
        ProjectionTransform(CGAffineTransform(translationX: 8 * sin(animatableData * .pi * 4), y: 0))
    }
}

struct StarRow: View {
    let count: Int

    var body: some View {
        HStack(spacing: 2) {
            ForEach(0..<Activity.allCases.count, id: \.self) { index in
                Image(systemName: index < count ? "star.fill" : "star")
                    .foregroundColor(.gold)
            }
        }
        .font(.caption)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(L("stars.count", count))
    }
}

struct FinishedView: View {
    let onClose: () -> Void

    var body: some View {
        VStack(spacing: 20) {
            Image(systemName: "star.fill")
                .font(.system(size: 96))
                .foregroundColor(.gold)
                .accessibilityHidden(true)
            Text(L("finished.title"))
                .font(.system(.largeTitle, design: .rounded).bold())
                .foregroundColor(.ink)
            Text(L("finished.message"))
                .foregroundColor(.inkMuted)
                .multilineTextAlignment(.center)
            Button(L("finished.continue"), action: onClose)
                .buttonStyle(BigButtonStyle())
        }
        .padding(32)
    }
}

func haptic(_ type: UINotificationFeedbackGenerator.FeedbackType) {
    UINotificationFeedbackGenerator().notificationOccurred(type)
}
