import UIKit
import WebKit
import AVFoundation
import MediaPlayer

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        window = UIWindow(frame: UIScreen.main.bounds)
        window?.rootViewController = WebViewController()
        window?.makeKeyAndVisible()
        return true
    }
}

final class WebViewController: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    static let site = "https://hitari311.github.io/testravetogether/"
    static let siteHost = "hitari311.github.io"
    private var web: WKWebView!
    private var usedFallback = false
    private var routeTimer: Timer?

    // mic from the phone, sound to Bluetooth headphones in full quality (no call mode)
    private func applyRoute() {
        let s = AVAudioSession.sharedInstance()
        if s.category != .playAndRecord || s.categoryOptions.contains(.allowBluetooth) || !s.categoryOptions.contains(.allowBluetoothA2DP) {
            try? s.setCategory(.playAndRecord, mode: .default, options: [.allowBluetoothA2DP, .defaultToSpeaker])
        }
        if let mic = s.availableInputs?.first(where: { $0.portType == .builtInMic }), s.preferredInput?.portType != .builtInMic {
            try? s.setPreferredInput(mic)
        }
    }

    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }

    override func loadView() {
        let cfg = WKWebViewConfiguration()
        cfg.allowsInlineMediaPlayback = true
        cfg.mediaTypesRequiringUserActionForPlayback = []
        cfg.allowsPictureInPictureMediaPlayback = true
        if #available(iOS 15.4, *) { cfg.preferences.isElementFullscreenEnabled = true }
        cfg.websiteDataStore = .default()
        let ucc = WKUserContentController()
        ucc.add(self, name: "dw")
        // what the website can ask the app for
        let bridge = """
        window.DWiOS = {
          bgPlay: function (on, title) { window.webkit.messageHandlers.dw.postMessage({ op: 'bgPlay', on: !!on, title: String(title || '') }); },
          fetchBase64: function (url, id) { window.webkit.messageHandlers.dw.postMessage({ op: 'fetchBase64', url: String(url), id: String(id) }); },
          keepMediaRoute: function (on) { window.webkit.messageHandlers.dw.postMessage({ op: 'route', on: !!on }); },
          keepAwake: function (on) { window.webkit.messageHandlers.dw.postMessage({ op: 'awake', on: !!on }); },
          setBrightness: function (v) { window.webkit.messageHandlers.dw.postMessage({ op: 'bright', v: Number(v) }); },
          brightness: __DW_BRIGHT__
        };
        """
        ucc.addUserScript(WKUserScript(source: bridge.replacingOccurrences(of: "__DW_BRIGHT__", with: String(format: "%.3f", Double(UIScreen.main.brightness))), injectionTime: .atDocumentStart, forMainFrameOnly: true))
        cfg.userContentController = ucc
        web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = self
        web.uiDelegate = self
        let bg = UIColor(red: 11 / 255, green: 10 / 255, blue: 18 / 255, alpha: 1)
        web.isOpaque = false
        web.backgroundColor = bg
        web.scrollView.backgroundColor = bg
        web.allowsBackForwardNavigationGestures = false
        if #available(iOS 16.4, *) { web.isInspectable = true }
        view = web
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .moviePlayback)
        let v = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1"
        let b = Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "1"
        if let url = URL(string: Self.site + "?app=ios&v=\(v).\(b)") {
            web.load(URLRequest(url: url, cachePolicy: .reloadRevalidatingCacheData, timeoutInterval: 20))
        }
    }

    // no internet or the site is down: use the copy inside the app
    private func fallback() {
        guard !usedFallback, let u = Bundle.main.url(forResource: "index", withExtension: "html") else { return }
        usedFallback = true
        // Load it under the site's address, not file://: Google refuses an API key limited to
        // the site when the request names no website, and the mic is only allowed for the site.
        if let html = try? String(contentsOf: u, encoding: .utf8), let base = URL(string: Self.site + "?app=ios&offline=1") {
            web.loadHTMLString(html, baseURL: base)
        } else {
            web.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent())
        }
    }
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { fallback() }
    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse, decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        if navigationResponse.isForMainFrame, let r = navigationResponse.response as? HTTPURLResponse, r.statusCode >= 400, !usedFallback {
            decisionHandler(.cancel); fallback(); return
        }
        decisionHandler(.allow)
    }
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }

    // DriveWatch stays in the app; every other link opens in Safari
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { decisionHandler(.allow); return }
        let scheme = url.scheme ?? ""
        if action.targetFrame == nil { UIApplication.shared.open(url); decisionHandler(.cancel); return }
        if !(action.targetFrame?.isMainFrame ?? true) || ["file", "about", "blob", "data"].contains(scheme) { decisionHandler(.allow); return }
        if url.host == Self.siteHost && !(url.query ?? "").contains("browser=1") { decisionHandler(.allow); return }
        if scheme == "http" || scheme == "https" || scheme == "mailto" { UIApplication.shared.open(url) }
        decisionHandler(.cancel)
    }
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let u = action.request.url, u.scheme == "https" || u.scheme == "http" { UIApplication.shared.open(u) }
        return nil
    }
    // microphone for voice chat, only for DriveWatch itself
    @available(iOS 15.0, *)
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(origin.host == Self.siteHost && type == .microphone ? .grant : .deny)
    }
    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "Cancel", style: .cancel) { _ in completionHandler(false) })
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
        present(a, animated: true)
    }
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
        present(a, animated: true)
    }

    func userContentController(_ ucc: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame, let d = message.body as? [String: Any], let op = d["op"] as? String else { return }
        switch op {
        case "bgPlay":
            // keep playing with the screen off or in another app
            let on = d["on"] as? Bool ?? false
            let title = String((d["title"] as? String ?? "").prefix(120))
            try? AVAudioSession.sharedInstance().setActive(on, options: on ? [] : [.notifyOthersOnDeactivation])
            MPNowPlayingInfoCenter.default().nowPlayingInfo = on ? [MPMediaItemPropertyTitle: title, MPMediaItemPropertyArtist: "DriveWatch"] : nil
        case "bright":
            // swipe on the left of the player; iOS puts it back when the app closes
            if let v = d["v"] as? Double { UIScreen.main.brightness = CGFloat(max(0.01, min(1, v))) }
        case "awake":
            UIApplication.shared.isIdleTimerDisabled = d["on"] as? Bool ?? false
        case "route":
            routeTimer?.invalidate(); routeTimer = nil
            if d["on"] as? Bool ?? false {
                applyRoute()
                routeTimer = Timer.scheduledTimer(withTimeInterval: 1.5, repeats: true) { [weak self] _ in self?.applyRoute() }
            } else {
                try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .moviePlayback)
            }
        case "fetchBase64":
            // subtitle downloads from subdl.com (the site blocks browsers)
            let id = (d["id"] as? String ?? "").filter { $0.isLetter || $0.isNumber }
            guard let s = d["url"] as? String, let url = URL(string: s), url.scheme == "https",
                  let host = url.host, host == "subdl.com" || host.hasSuffix(".subdl.com") else { return }
            var req = URLRequest(url: url, timeoutInterval: 20)
            req.setValue("DriveWatch", forHTTPHeaderField: "User-Agent")
            URLSession.shared.dataTask(with: req) { data, resp, _ in
                let code = (resp as? HTTPURLResponse)?.statusCode ?? 0
                let b64 = (code == 200 && data != nil && data!.count < 20_000_000) ? "'" + data!.base64EncodedString() + "'" : "null"
                let js = "window.__dwCb&&window.__dwCb['\(id)']&&window.__dwCb['\(id)'](\(b64),\(code))"
                DispatchQueue.main.async { self.web.evaluateJavaScript(js, completionHandler: nil) }
            }.resume()
        default: break
        }
    }
}
