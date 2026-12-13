from pathlib import Path

GROUP = "group.com.eqapp.player.taeiiz"
EXTENSION_BUNDLE = "com.eqapp.player.taeiiz.ShareExtension"

# App Group entitlements shared by the containing app and the share extension.
Path("EQApp.entitlements").write_text("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>com.apple.security.application-groups</key><array><string>""" + GROUP + """</string></array></dict></plist>
""")
Path("ShareExtension").mkdir(exist_ok=True)
Path("ShareExtension/ShareExtension.entitlements").write_text("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>com.apple.security.application-groups</key><array><string>""" + GROUP + """</string></array></dict></plist>
""")
Path("ShareExtension/Info.plist").write_text("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleDisplayName</key><string>EQApp</string>
<key>NSExtension</key><dict>
  <key>NSExtensionAttributes</key><dict>
    <key>NSExtensionActivationRule</key><dict>
      <key>NSExtensionActivationSupportsWebURLWithMaxCount</key><integer>1</integer>
      <key>NSExtensionActivationSupportsText</key><true/>
    </dict>
  </dict>
  <key>NSExtensionPointIdentifier</key><string>com.apple.share-services</string>
  <key>NSExtensionPrincipalClass</key><string>$(PRODUCT_MODULE_NAME).ShareViewController</string>
</dict>
</dict></plist>
""")

Path("ShareExtension/ShareViewController.swift").write_text(r'''import UIKit
import UniformTypeIdentifiers

final class ShareViewController: UIViewController {
    private let groupID = "group.com.eqapp.player.taeiiz"
    private let titleLabel = UILabel()
    private let detailLabel = UILabel()
    private var receivedURL: URL?

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .secondarySystemBackground
        titleLabel.text = "ส่งลิงก์ไปยัง EQApp"
        titleLabel.font = .boldSystemFont(ofSize: 20)
        titleLabel.textAlignment = .center
        detailLabel.text = "กำลังอ่านลิงก์ที่แชร์…"
        detailLabel.font = .systemFont(ofSize: 15)
        detailLabel.textAlignment = .center
        detailLabel.numberOfLines = 0
        let done = UIButton(type: .system)
        done.setTitle("เสร็จสิ้น", for: .normal)
        done.titleLabel?.font = .boldSystemFont(ofSize: 17)
        done.addTarget(self, action: #selector(finish), for: .touchUpInside)
        let stack = UIStackView(arrangedSubviews: [titleLabel, detailLabel, done])
        stack.axis = .vertical
        stack.spacing = 18
        stack.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 24),
            stack.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -24),
            stack.centerYAnchor.constraint(equalTo: view.centerYAnchor)
        ])
        readSharedURL()
    }

    private func readSharedURL() {
        let providers = (extensionContext?.inputItems as? [NSExtensionItem] ?? [])
            .flatMap { $0.attachments ?? [] }
        guard let provider = providers.first(where: {
            $0.hasItemConformingToTypeIdentifier(UTType.url.identifier)
                || $0.hasItemConformingToTypeIdentifier(UTType.plainText.identifier)
        }) else {
            detailLabel.text = "ไม่พบลิงก์ในรายการแชร์"
            return
        }
        let type = provider.hasItemConformingToTypeIdentifier(UTType.url.identifier)
            ? UTType.url.identifier : UTType.plainText.identifier
        provider.loadItem(forTypeIdentifier: type, options: nil) { [weak self] item, error in
            let candidate: URL?
            if let url = item as? URL {
                candidate = url
            } else if let text = item as? String {
                candidate = URL(string: text.trimmingCharacters(in: .whitespacesAndNewlines))
            } else if let data = item as? Data, let text = String(data: data, encoding: .utf8) {
                candidate = URL(string: text.trimmingCharacters(in: .whitespacesAndNewlines))
            } else {
                candidate = nil
            }
            DispatchQueue.main.async {
                guard let self else { return }
                guard error == nil, let url = candidate,
                      let scheme = url.scheme?.lowercased(), scheme == "https",
                      let host = url.host?.lowercased(),
                      ["youtube.com", "www.youtube.com", "m.youtube.com",
                       "music.youtube.com", "youtu.be"].contains(host) else {
                    self.detailLabel.text = "ลิงก์นี้ไม่ใช่ URL ของ YouTube ที่รองรับ"
                    return
                }
                self.receivedURL = url
                self.detailLabel.text = "รับลิงก์สำเร็จแล้ว เปิด EQApp เพื่อดำเนินการต่อ"
            }
        }
    }

    @objc private func finish() {
        guard let url = receivedURL,
              let defaults = UserDefaults(suiteName: groupID) else {
            extensionContext?.completeRequest(returningItems: nil)
            return
        }
        var pending = defaults.stringArray(forKey: "pendingYouTubeShareURLs") ?? []
        pending.append(url.absoluteString)
        defaults.set(pending, forKey: "pendingYouTubeShareURLs")
        defaults.synchronize()
        extensionContext?.completeRequest(returningItems: nil)
    }
}
''')

project = Path("project.yml")
s = project.read_text()
s = s.replace(
'''    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: com.eqapp.player.taeiiz
        TARGETED_DEVICE_FAMILY: "1"
        ASSETCATALOG_COMPILER_APPICON_NAME: AppIcon
''',
'''    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: com.eqapp.player.taeiiz
        CODE_SIGN_ENTITLEMENTS: EQApp.entitlements
        TARGETED_DEVICE_FAMILY: "1"
        ASSETCATALOG_COMPILER_APPICON_NAME: AppIcon
  EQAppShareExtension:
    type: app-extension
    platform: iOS
    sources:
      - ShareExtension
    info:
      path: ShareExtension/Info.plist
    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: com.eqapp.player.taeiiz.ShareExtension
        CODE_SIGN_ENTITLEMENTS: ShareExtension/ShareExtension.entitlements
        TARGETED_DEVICE_FAMILY: "1"
        SKIP_INSTALL: YES
''')
if "EQAppShareExtension:" not in s:
    raise SystemExit("Could not add Share Extension target to project.yml")
project.write_text(s)

# Allow the app to consume links delivered by the share extension.
app_state = Path("App/AppState.swift")
s = app_state.read_text()
anchor = "    @Published var selectedTab: AppTab = .library"
if anchor not in s:
    raise SystemExit("AppState selectedTab anchor not found")
s = s.replace(anchor, anchor + '''
    @Published var incomingSharedURL: URL?

    func consumeSharedYouTubeLinks() {
        guard let defaults = UserDefaults(suiteName: "''' + GROUP + '''") else { return }
        var pending = defaults.stringArray(forKey: "pendingYouTubeShareURLs") ?? []
        guard !pending.isEmpty else { return }
        let next = pending.removeFirst()
        defaults.set(pending, forKey: "pendingYouTubeShareURLs")
        defaults.synchronize()
        if let url = URL(string: next) { incomingSharedURL = url }
    }
''', 1)
app_state.write_text(s)

# Check the shared inbox when the app returns to the foreground.
root = Path("UI/Common/RootTabView.swift")
s = root.read_text()
if "import UIKit" not in s:
    s = s.replace("import SwiftUI", "import SwiftUI\\nimport UIKit", 1)
anchor = "        .frame(maxWidth: .infinity, maxHeight: .infinity)\\n        .tint(.cyan)"
if anchor not in s:
    raise SystemExit("RootTabView lifecycle anchor not found")
s = s.replace(anchor, '''        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .onAppear { appState.consumeSharedYouTubeLinks() }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.didBecomeActiveNotification)) { _ in
            appState.consumeSharedYouTubeLinks()
        }
        .tint(.cyan)''', 1)
root.write_text(s)

# Load the shared YouTube page inside the existing YouTube Music web tab.
web = Path("UI/Web/YouTubeWebTab.swift")
s = web.read_text()
anchor = "    func goHome() {"
if anchor not in s:
    raise SystemExit("WebController goHome anchor not found")
s = s.replace(anchor, '''    func loadSharedURL(_ url: URL) {
        guard ["youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"].contains(url.host?.lowercased() ?? "") else { return }
        webView.load(URLRequest(url: url))
        didLoadHome = true
    }

''' + anchor, 1)
web.write_text(s)

# Show an actionable prompt when a link arrives; do not attempt to extract media from YouTube.
library = Path("UI/Library/LibraryView.swift")
s = library.read_text()
s = s.replace("    @EnvironmentObject private var player: PlayerViewModel", "    @EnvironmentObject private var player: PlayerViewModel\\n    @EnvironmentObject private var appState: AppState\\n    @EnvironmentObject private var web: WebController", 1)
anchor = "        .overlay { libraryImportOverlay }"
if anchor not in s:
    raise SystemExit("LibraryView overlay anchor not found")
s = s.replace(anchor, '''        .overlay { libraryImportOverlay }
        .onChange(of: appState.incomingSharedURL) { url in
            guard let url else { return }
            section = .youtube
            web.loadSharedURL(url)
            appState.incomingSharedURL = nil
        }
        .alert("ได้รับลิงก์ YouTube แล้ว", isPresented: Binding(
            get: { appState.incomingSharedURL != nil },
            set: { if !$0 { appState.incomingSharedURL = nil } }
        )) {
            Button("เปิดในแท็บ YouTube") {
                if let url = appState.incomingSharedURL {
                    section = .youtube
                    web.loadSharedURL(url)
                }
                appState.incomingSharedURL = nil
            }
            Button("ไว้ภายหลัง", role: .cancel) { appState.incomingSharedURL = nil }
        } message: {
            Text("ลิงก์ถูกส่งจากเมนูแชร์แล้ว การดาวน์โหลดเสียงจะทำได้เฉพาะแหล่งที่อนุญาตให้ดาวน์โหลด")
        }''', 1)
library.write_text(s)

print("EQApp YouTube Share Extension patch applied")
