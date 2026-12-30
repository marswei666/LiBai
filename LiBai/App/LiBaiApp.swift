import SwiftUI

@main
struct LiBaiApp: App {
    @StateObject private var progress = ProgressStore()
    @StateObject private var speech = SpeechService()

    var body: some Scene {
        WindowGroup {
            JourneyView()
                .environmentObject(progress)
                .environmentObject(speech)
                .environmentObject(LanguageStore.shared)
                .tint(.cinnabar)
                .preferredColorScheme(.light)
        }
    }
}
