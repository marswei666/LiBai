import Foundation

/// Text translated per language in journey.json, shown in the app's language.
struct LocalizedText: Decodable, Hashable {
    private let values: [String: String]

    init(from decoder: Decoder) throws {
        values = try decoder.singleValueContainer().decode([String: String].self)
    }

    var text: String {
        values[LanguageStore.shared.current] ?? values["en"] ?? ""
    }
}

struct Stop: Decodable, Identifiable, Hashable {
    let id: String
    let year: Int
    let age: Int
    let place: String
    let placePinyin: String
    let placeName: LocalizedText
    let story: LocalizedText
    let poem: Poem
}

struct Poem: Decodable, Hashable {
    let title: String
    let titlePinyin: String
    let lines: [PoemLine]
    let words: [Word]

    var fullText: String { lines.map(\.text).joined() }
}

struct PoemLine: Decodable, Hashable {
    let text: String
    let pinyin: String
    let meaning: LocalizedText

    /// Characters without punctuation, one per pinyin syllable.
    var characters: [String] { text.filter { !$0.isPunctuation }.map(String.init) }
    var syllables: [String] { pinyin.split(separator: " ").map(String.init) }
}

struct Word: Decodable, Hashable {
    let hanzi: String
    let pinyin: String
    /// Asset catalog picture `word_<image>`, drawn by tools/draw_words.py.
    let image: String
    let meaning: LocalizedText
}

enum Journey {
    static let stops: [Stop] = {
        guard let url = Bundle.main.url(forResource: "journey", withExtension: "json") else {
            fatalError("journey.json is missing from the app bundle")
        }
        do {
            return try JSONDecoder().decode([Stop].self, from: Data(contentsOf: url))
        } catch {
            fatalError("journey.json is invalid: \(error)")
        }
    }()

    static let allWords: [Word] = stops.flatMap(\.poem.words)
}

/// Localized UI string with optional format arguments.
func L(_ key: String, _ args: CVarArg...) -> String {
    let format = LanguageStore.shared.bundle.localizedString(forKey: key, value: nil, table: nil)
    return args.isEmpty ? format : String(format: format, arguments: args)
}
