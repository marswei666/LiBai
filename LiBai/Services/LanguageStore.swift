import Foundation

/// Language of the interface and explanations. Follows the phone until the
/// user picks one in Settings. Poems are always read in Mandarin regardless.
final class LanguageStore: ObservableObject {
    static let shared = LanguageStore()

    /// Each name is written in its own language so it can always be found.
    static let supported: [(code: String, name: String)] = [
        ("en", "English"), ("ja", "日本語"), ("fr", "Français"), ("es", "Español"),
        ("zh-Hans", "简体中文"), ("zh-Hant", "繁體中文"),
    ]
    private static let key = "appLanguage"

    /// nil means "follow the phone".
    @Published var selected: String? {
        didSet {
            UserDefaults.standard.set(selected, forKey: Self.key)
            bundle = Self.bundle(for: current)
        }
    }

    private(set) var bundle: Bundle

    var current: String { selected ?? Self.systemLanguage }

    static var systemLanguage: String { Bundle.main.preferredLocalizations.first ?? "en" }

    static func name(of code: String) -> String {
        supported.first { $0.code == code }?.name ?? code
    }

    private init() {
        let saved = UserDefaults.standard.string(forKey: Self.key)
            .flatMap { code in Self.supported.contains { $0.code == code } ? code : nil }
        selected = saved
        bundle = Self.bundle(for: saved ?? Self.systemLanguage)
    }

    private static func bundle(for code: String) -> Bundle {
        Bundle.main.path(forResource: code, ofType: "lproj").flatMap(Bundle.init(path:)) ?? .main
    }
}
