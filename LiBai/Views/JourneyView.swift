import SwiftUI

/// Li Bai's life as a winding path. Deliberately an illustrated route and not a
/// real map: no borders are drawn, which avoids map-compliance problems.
struct JourneyView: View {
    @EnvironmentObject private var progress: ProgressStore
    @EnvironmentObject private var language: LanguageStore
    @State private var showSettings = false

    private let rowHeight: CGFloat = 184

    var body: some View {
        NavigationStack {
            ScrollViewReader { proxy in
                ScrollView {
                    ZStack(alignment: .top) {
                        RouteShape(count: Journey.stops.count, rowHeight: rowHeight)
                            .stroke(Color.jade.opacity(0.45),
                                    style: StrokeStyle(lineWidth: 6, lineCap: .round, dash: [2, 14]))
                        VStack(spacing: 0) {
                            ForEach(Array(Journey.stops.enumerated()), id: \.element.id) { index, stop in
                                row(stop, index: index).id(stop.id)
                            }
                        }
                    }
                    .padding(.vertical, 24)
                }
                .onAppear { proxy.scrollTo(progress.currentStop.id, anchor: .center) }
            }
            .id(language.current) // rebuild every stop when the language changes
            .paperBackground()
            .navigationTitle(L("journey.title"))
            .navigationBarTitleDisplayMode(.inline)
            .navigationDestination(for: Stop.self) { StopView(stop: $0) }
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    // Not a Label: toolbars may drop a Label's title.
                    HStack(spacing: 4) {
                        Image(systemName: "star.fill").foregroundColor(.gold)
                        Text("\(progress.totalStars)").font(.headline).foregroundColor(.ink)
                    }
                        .fixedSize()
                        .padding(.horizontal, 6)
                        .accessibilityElement(children: .ignore)
                        .accessibilityLabel(L("stars.count", progress.totalStars))
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button { showSettings = true } label: { Image(systemName: "gearshape") }
                        .accessibilityLabel(L("settings.title"))
                }
            }
            .sheet(isPresented: $showSettings) { SettingsView() }
        }
    }

    private func row(_ stop: Stop, index: Int) -> some View {
        GeometryReader { geometry in
            StopNode(stop: stop,
                     isUnlocked: progress.isUnlocked(stop),
                     isCurrent: progress.currentStop == stop,
                     stars: progress.stars(at: stop))
                .position(x: geometry.size.width * RouteShape.x(index), y: rowHeight / 2)
        }
        .frame(height: rowHeight)
    }
}

struct RouteShape: Shape {
    let count: Int
    let rowHeight: CGFloat

    static func x(_ index: Int) -> CGFloat { index.isMultiple(of: 2) ? 0.3 : 0.7 }

    func path(in rect: CGRect) -> Path {
        var path = Path()
        var previous = CGPoint.zero
        for index in 0..<count {
            let point = CGPoint(x: rect.width * Self.x(index), y: rowHeight * (CGFloat(index) + 0.5))
            if index == 0 {
                path.move(to: point)
            } else {
                let middle = (previous.y + point.y) / 2
                path.addCurve(to: point,
                              control1: CGPoint(x: previous.x, y: middle),
                              control2: CGPoint(x: point.x, y: middle))
            }
            previous = point
        }
        return path
    }
}

private struct StopNode: View {
    let stop: Stop
    let isUnlocked: Bool
    let isCurrent: Bool
    let stars: Int

    var body: some View {
        NavigationLink(value: stop) {
            VStack(spacing: 4) {
                icon
                    .frame(width: 88, height: 88)
                    .background(isUnlocked ? Color.white : Color(white: 0.90), in: Circle())
                    .overlay(Circle().stroke(isCurrent ? Color.cinnabar : Color.jade.opacity(0.5),
                                             lineWidth: isCurrent ? 4 : 2))
                caption
                    .opacity(isUnlocked ? 1 : 0.5)
                    .padding(.horizontal, 6)
                    // Opaque, so the route never runs through the text.
                    .background(Color.paper)
            }
            .frame(width: 160)
        }
        .buttonStyle(NodeButtonStyle())
        .disabled(!isUnlocked)
        .accessibilityHint(isUnlocked ? "" : L("journey.locked"))
    }
    /// Locked stops show a faded preview, so children see what is coming.
    private var icon: some View {
        StopArt(stop: stop)
            .saturation(isUnlocked ? 1 : 0)
            .opacity(isUnlocked ? 1 : 0.35)
            .overlay {
                if !isUnlocked {
                    Image(systemName: "lock.fill").font(.system(size: 26)).foregroundColor(.ink)
                }
            }
    }

    /// Chinese readers get pinyin, since a translated name would repeat the title.
    private var subtitle: String {
        LanguageStore.shared.current.hasPrefix("zh") ? stop.placePinyin : stop.placeName.text
    }

    private var caption: some View {
        VStack(spacing: 4) {
            Text(stop.place)
                .font(.headline)
                .foregroundColor(.ink)
            Text(subtitle)
                .font(.caption)
                .foregroundColor(.inkMuted)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
            StarRow(count: stars)
        }
    }
}

/// Unlike .plain, does not make locked stops see-through.
private struct NodeButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.scaleEffect(configuration.isPressed ? 0.95 : 1)
    }
}
