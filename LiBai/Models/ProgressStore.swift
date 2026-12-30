import Foundation

enum Activity: String, CaseIterable, Codable, Hashable {
    case recite, words, puzzle
}

/// Each finished activity earns one star. Stored locally only.
final class ProgressStore: ObservableObject {
    /// Two of three, so a child who skips one activity is never stuck.
    static let starsToUnlockNext = 2
    private static let key = "progress.v1"

    /// Opens every stop, for marketing screenshots. Set to false to test
    /// unlocking. App Store (Release) builds always keep the locks.
    #if DEBUG
    private static let unlockAll = true
    #else
    private static let unlockAll = false
    #endif

    @Published private(set) var completed: [String: Set<Activity>] {
        didSet {
            if let data = try? JSONEncoder().encode(completed) {
                UserDefaults.standard.set(data, forKey: Self.key)
            }
        }
    }

    init() {
        completed = UserDefaults.standard.data(forKey: Self.key)
            .flatMap { try? JSONDecoder().decode([String: Set<Activity>].self, from: $0) } ?? [:]
    }

    func isDone(_ activity: Activity, at stop: Stop) -> Bool {
        completed[stop.id]?.contains(activity) ?? false
    }

    func stars(at stop: Stop) -> Int { completed[stop.id]?.count ?? 0 }

    var totalStars: Int { Journey.stops.reduce(0) { $0 + stars(at: $1) } }

    func isUnlocked(_ stop: Stop) -> Bool { Self.unlockAll || isEarned(stop) }

    private func isEarned(_ stop: Stop) -> Bool {
        guard let index = Journey.stops.firstIndex(of: stop), index > 0 else { return true }
        return stars(at: Journey.stops[index - 1]) >= Self.starsToUnlockNext
    }

    /// The furthest stop reached: where Li Bai stands on the map.
    var currentStop: Stop { Journey.stops.last(where: isEarned) ?? Journey.stops[0] }

    func complete(_ activity: Activity, at stop: Stop) {
        completed[stop.id, default: []].insert(activity)
    }

    func reset() { completed = [:] }
}
