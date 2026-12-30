import SwiftUI

struct SettingsView: View {
    @EnvironmentObject private var progress: ProgressStore
    @EnvironmentObject private var language: LanguageStore
    @Environment(\.dismiss) private var dismiss
    @AppStorage("showPinyin") private var showPinyin = true
    @AppStorage("slowSpeech") private var slowSpeech = true
    @State private var confirmReset = false

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Toggle(L("settings.pinyin"), isOn: $showPinyin)
                    Toggle(L("settings.slow"), isOn: $slowSpeech)
                }
                Section {
                    Picker(selection: $language.selected) {
                        Text(L("settings.followSystem", LanguageStore.name(of: LanguageStore.systemLanguage)))
                            .tag(String?.none)
                        ForEach(LanguageStore.supported, id: \.code) { item in
                            Text(item.name).tag(String?.some(item.code))
                        }
                    } label: {
                        // The globe helps when the current language is unreadable.
                        Label(L("settings.languageRow"), systemImage: "globe")
                    }
                    .pickerStyle(.navigationLink)
                } footer: {
                    Text(L("settings.language"))
                }
                Section {
                    Button(L("settings.reset"), role: .destructive) { confirmReset = true }
                }
            }
            .navigationTitle(L("settings.title"))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button(L("common.ok")) { dismiss() }
                }
            }
            .confirmationDialog(L("settings.resetConfirm"), isPresented: $confirmReset, titleVisibility: .visible) {
                Button(L("settings.reset"), role: .destructive) { progress.reset() }
                Button(L("common.cancel"), role: .cancel) {}
            }
        }
    }
}
