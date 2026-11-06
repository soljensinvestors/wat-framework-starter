// Órbita — isla flotante en el notch del Mac para monitorear Claude Code en vivo:
// ventana de 5 h, límite semanal, sesiones abiertas y la constelación de agentes.
//
// Datos: el mod tools/orbita/sensor/ escribe ~/.claude/orbita/sessions/<id>.json desde cada
// sesión de Claude Code; esta app los lee cada segundo y se los pasa a island.html.
//
// Instalar:  tools/orbita/install.sh          → compila, arranque automático y sensor (todo junto)
// Compilar:  tools/orbita/build.sh            → ~/Applications/Orbita.app
// Correr:    open ~/Applications/Orbita.app   (se cierra con el botón ⏻ del panel)
// Demo:      open ~/Applications/Orbita.app --args --demo   (datos simulados, para mostrarla)
// QA visual: Orbita.app/Contents/MacOS/Orbita --snapshot <png> <pill|live|agent|open|real> [segundos]
import Cocoa
import WebKit

final class IslandPanel: NSPanel {
    // Nunca toma el teclado: lo que escribís sigue yendo a VS Code.
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

@MainActor
final class Orbita: NSObject, NSApplicationDelegate, WKScriptMessageHandler, WKNavigationDelegate {
    static let size = NSSize(width: 800, height: 620)
    static let home = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".claude/orbita")
    static let sessionsDir = home.appendingPathComponent("sessions")
    static let historyFile = home.appendingPathComponent("history.json")

    var panel: IslandPanel!
    var web: WKWebView!
    var hot: [CGRect] = []          // zonas activas, en coordenadas CSS (origen arriba-izquierda)
    var hovering = false
    var loaded = false
    var demo = false
    var snapshot: (path: String, view: String, delay: Double)?
    var cache: [String: (mtime: Date, obj: Any)] = [:]
    var lastSignature = ""

    func applicationDidFinishLaunching(_ note: Notification) {
        parseArgs()
        try? FileManager.default.createDirectory(at: Self.sessionsDir, withIntermediateDirectories: true)

        let cfg = WKWebViewConfiguration()
        cfg.userContentController.add(self, name: "orbita")
        web = WKWebView(frame: NSRect(origin: .zero, size: Self.size), configuration: cfg)
        web.setValue(false, forKey: "drawsBackground")
        web.navigationDelegate = self
        web.isInspectable = true

        panel = IslandPanel(contentRect: NSRect(origin: .zero, size: Self.size),
                            styleMask: [.borderless, .nonactivatingPanel],
                            backing: .buffered, defer: false)
        panel.level = NSWindow.Level(rawValue: NSWindow.Level.mainMenu.rawValue + 3)
        panel.collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        panel.backgroundColor = .clear
        panel.isOpaque = false
        panel.hasShadow = false
        panel.hidesOnDeactivate = false
        panel.isMovable = false
        panel.ignoresMouseEvents = true
        panel.contentView = web
        place()

        NotificationCenter.default.addObserver(forName: NSApplication.didChangeScreenParametersNotification,
                                               object: nil, queue: .main) { [weak self] _ in
            MainActor.assumeIsolated { self?.place(); self?.sendGeometry(boot: false) }
        }

        // Los clics se reenvían al HTML: así funcionan aunque la isla nunca sea la ventana activa.
        NSEvent.addLocalMonitorForEvents(matching: [.leftMouseDown]) { [weak self] ev in
            let window = ev.windowNumber, p = ev.locationInWindow
            let mine = MainActor.assumeIsolated { () -> Bool in
                guard let self, window == self.panel.windowNumber else { return false }
                self.js("Orbita.click(\(p.x),\(Self.size.height - p.y))")
                return true
            }
            return mine ? nil : ev
        }

        let url = Bundle.main.url(forResource: "island", withExtension: "html")!
        web.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        panel.orderFrontRegardless()

        let mouse = Timer(timeInterval: 1.0 / 30, repeats: true) { [weak self] _ in
            MainActor.assumeIsolated { self?.trackMouse() }
        }
        RunLoop.main.add(mouse, forMode: .common)
        let data = Timer(timeInterval: 1.0, repeats: true) { [weak self] _ in
            MainActor.assumeIsolated { self?.pollSessions() }
        }
        RunLoop.main.add(data, forMode: .common)
    }

    // La pantalla con notch si hay una; si no, la principal.
    var screen: NSScreen {
        NSScreen.screens.first { $0.safeAreaInsets.top > 0 } ?? NSScreen.main ?? NSScreen.screens[0]
    }

    func place() {
        let f = screen.frame
        panel.setFrame(NSRect(x: f.midX - Self.size.width / 2, y: f.maxY - Self.size.height,
                              width: Self.size.width, height: Self.size.height), display: true)
    }

    func notch() -> (width: CGFloat, height: CGFloat) {
        let s = screen
        if let l = s.auxiliaryTopLeftArea, let r = s.auxiliaryTopRightArea, s.safeAreaInsets.top > 0 {
            return (s.frame.width - l.width - r.width, s.safeAreaInsets.top)
        }
        return (0, NSStatusBar.system.thickness)
    }

    func sendGeometry(boot: Bool) {
        let n = notch()
        guard boot else { js("Orbita.geometry({nw:\(n.width),nh:\(n.height)})"); return }
        let history = (try? String(contentsOf: Self.historyFile, encoding: .utf8)) ?? "[]"
        let scene = snapshot.map { "'\($0.view)'" } ?? "null"
        js("Orbita.boot({nw:\(n.width),nh:\(n.height),demo:\(demo),scene:\(scene),history:\(history)})")
    }

    // Fuera de la isla la ventana deja pasar el mouse a lo que esté debajo (barra de menú, apps).
    func trackMouse() {
        let p = NSEvent.mouseLocation, f = panel.frame
        let local = CGPoint(x: p.x - f.minX, y: f.maxY - p.y)
        let inside = hot.contains { $0.contains(local) }
        if panel.ignoresMouseEvents == inside { panel.ignoresMouseEvents = !inside }
        if inside != hovering {
            hovering = inside
            js("Orbita.hover(\(inside))")
        }
    }

    // Lee los archivos del sensor; solo le avisa al HTML cuando algo cambió.
    func pollSessions() {
        guard loaded, !demo else { return }
        let fm = FileManager.default
        guard let names = try? fm.contentsOfDirectory(atPath: Self.sessionsDir.path) else { return }
        var signature = "", items: [Any] = [], partial = false
        for name in names.sorted() where name.hasSuffix(".json") {
            let url = Self.sessionsDir.appendingPathComponent(name)
            guard let mtime = (try? fm.attributesOfItem(atPath: url.path))?[.modificationDate] as? Date else { continue }
            if Date().timeIntervalSince(mtime) > 3 * 86400 { try? fm.removeItem(at: url); continue }
            signature += "\(name)@\(mtime.timeIntervalSince1970);"
            if let c = cache[name], c.mtime == mtime { items.append(c.obj); continue }
            if let d = try? Data(contentsOf: url), let obj = try? JSONSerialization.jsonObject(with: d) {
                cache[name] = (mtime, obj)
                items.append(obj)
            } else {
                partial = true                       // escritura a medias: se reintenta en el próximo ciclo
                if let c = cache[name] { items.append(c.obj) }
            }
        }
        if signature == lastSignature { return }
        lastSignature = partial ? "" : signature
        if let d = try? JSONSerialization.data(withJSONObject: items), let s = String(data: d, encoding: .utf8) {
            js("Orbita.ingest(\(s))")
        }
    }

    func js(_ code: String) { web.evaluateJavaScript(code, completionHandler: nil) }

    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let body = message.body as? [String: Any], let type = body["type"] as? String else { return }
        switch type {
        case "hot":
            let rects = body["rects"] as? [[String: Double]] ?? []
            hot = rects.map { CGRect(x: $0["x"] ?? 0, y: $0["y"] ?? 0, width: $0["w"] ?? 0, height: $0["h"] ?? 0) }
        case "focus":
            if let id = body["bundle"] as? String,
               let app = NSRunningApplication.runningApplications(withBundleIdentifier: id).first {
                app.activate()
            }
        case "save":
            if let text = body["data"] as? String {
                try? text.write(to: Self.historyFile, atomically: true, encoding: .utf8)
            }
        case "quit":
            NSApp.terminate(nil)
        case "log":
            FileHandle.standardError.write("[orbita] \(body["msg"] ?? "")\n".data(using: .utf8)!)
        default:
            break
        }
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        loaded = true
        sendGeometry(boot: true)
        guard let s = snapshot else { return }
        Task { @MainActor in
            if s.view == "real" {
                pollSessions()
                try? await Task.sleep(for: .seconds(0.3))
                js("Orbita.force('open')")
            }
            try? await Task.sleep(for: .seconds(s.delay))
            let img = try? await web.takeSnapshot(configuration: nil)
            if let tiff = img?.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
               let png = rep.representation(using: .png, properties: [:]) {
                try? png.write(to: URL(fileURLWithPath: s.path))
            }
            NSApp.terminate(nil)
        }
    }

    func parseArgs() {
        let a = CommandLine.arguments
        demo = a.contains("--demo")
        guard let i = a.firstIndex(of: "--snapshot"), a.count > i + 1 else { return }
        let view = a.count > i + 2 ? a[i + 2] : "open"
        let delay = a.count > i + 3 ? Double(a[i + 3]) ?? 1.8 : 1.8
        snapshot = (a[i + 1], view, delay)
        demo = view != "real"
    }
}

MainActor.assumeIsolated {
    let app = NSApplication.shared
    let orbita = Orbita()
    app.delegate = orbita
    app.setActivationPolicy(.accessory)
    app.run()
}
