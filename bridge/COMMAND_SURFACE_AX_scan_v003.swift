import Foundation
import AppKit
import ApplicationServices

// Read only: no AX actions, attribute writes, keystrokes, MIDI, or setting-file edits.
func attr(_ e: AXUIElement, _ key: String) -> CFTypeRef? {
    var v: CFTypeRef?
    return AXUIElementCopyAttributeValue(e, key as CFString, &v) == .success ? v : nil
}
func str(_ e: AXUIElement, _ key: String) -> String {
    guard let v = attr(e, key) else { return "" }
    if let s = v as? String { return s }
    if let n = v as? NSNumber { return n.stringValue }
    if let s = v as? NSAttributedString { return s.string }
    return ""
}
func elems(_ e: AXUIElement, _ key: String) -> [AXUIElement] {
    guard let v = attr(e, key) else { return [] }
    return v as? [AXUIElement] ?? []
}
func role(_ e: AXUIElement) -> String { str(e, "AXRole") }
func clean(_ s: String) -> String {
    String(s.replacingOccurrences(of: "\n", with: " ").replacingOccurrences(of: "\t", with: " ").prefix(240))
}
func summary(_ e: AXUIElement, depth: Int = 0) -> String {
    var parts: [String] = []
    for key in ["AXTitle", "AXValue", "AXDescription", "AXIdentifier"] {
        let v = clean(str(e, key))
        if !v.isEmpty && !parts.contains(v) { parts.append(v) }
    }
    if depth < 3 {
        for child in elems(e, "AXChildren").prefix(12) {
            let s = summary(child, depth: depth + 1)
            if !s.isEmpty && !parts.contains(s) { parts.append(s) }
        }
    }
    return parts.joined(separator: " | ")
}
print("COMMAND SURFACE AX marker scan v0.0.3 — read only")
guard AXIsProcessTrusted() else {
    print("ACCESSIBILITY NOT GRANTED. Enable Terminal (or the executing app) in System Settings > Privacy & Security > Accessibility, then retry.")
    exit(2)
}
guard let logic = NSWorkspace.shared.runningApplications.first(where: { $0.bundleIdentifier == "com.apple.logic10" || $0.localizedName == "Logic Pro" }) else {
    print("Logic Pro is not running.")
    exit(3)
}
let app = AXUIElementCreateApplication(logic.processIdentifier)
_ = AXUIElementSetMessagingTimeout(app, 2)
// Wait for the actual window, not a fixed delay. Never activate or modify Logic.
let deadline = ProcessInfo.processInfo.systemUptime + 90
var found: AXUIElement? = nil
var lastTitles: [String] = []
var lastCount = 0
while ProcessInfo.processInfo.systemUptime < deadline {
    let windows = elems(app, "AXWindows")
    lastCount = windows.count
    lastTitles = windows.map { clean(str($0, "AXTitle")) }
    found = windows.first { w in
        let t = str(w, "AXTitle")
        return t.contains("キーコマンド") || t.lowercased().contains("key command")
    }
    if found != nil { break }
    Thread.sleep(forTimeInterval: 0.5)
}
guard let window = found else {
    print("TIMEOUT: key-command window was not detected within 90 seconds.")
    print("Logic windows: \(lastCount)")
    for t in lastTitles { print("Window title: \(t)") }
    exit(4)
}
print("Key-command window detected.")
print("WINDOW: \(clean(str(window, "AXTitle")))")
var containers: [AXUIElement] = []
var visited = 0
func walk(_ e: AXUIElement, depth: Int) {
    guard depth <= 9 && visited < 300 else { return }
    visited += 1
    let r = role(e)
    if r == "AXTable" || r == "AXOutline" || r == "AXList" {
        containers.append(e)
        return
    }
    if r == "AXRow" || r == "AXCell" { return }
    for c in elems(e, "AXChildren").prefix(60) { walk(c, depth: depth + 1) }
}
walk(window, depth: 0)
print("CONTAINERS: \(containers.count), traversed: \(visited)")

guard let table = containers.first(where: { t in
    elems(t, "AXColumns").contains(where: { str($0, "AXIdentifier") == "idMIDI" || summary($0) == "idMIDI" })
}) else {
    print("FAIL: idMIDI column not found.")
    exit(5)
}
let rows = elems(table, "AXRows")
let columns = elems(table, "AXColumns")
guard let midiIndex = columns.firstIndex(where: { str($0, "AXIdentifier") == "idMIDI" || summary($0) == "idMIDI" }),
      let commandIndex = columns.firstIndex(where: { str($0, "AXIdentifier") == "idCommand" || summary($0) == "idCommand" }) else {
    print("FAIL: columns not identified.")
    exit(6)
}
print("Rows: \(rows.count), command column: \(commandIndex), MIDI column: \(midiIndex)")
let marker = try! NSRegularExpression(pattern: "CSID_[0-9]{4,}")
var matches = 0
var readable = 0
for (i, row) in rows.enumerated() {
    let cells = elems(row, "AXChildren").filter { role($0) == "AXCell" }
    guard cells.count > max(midiIndex, commandIndex) else { continue }
    readable += 1
    let midi = summary(cells[midiIndex])
    if marker.firstMatch(in: midi, range: NSRange(midi.startIndex..., in: midi)) != nil {
        let command = summary(cells[commandIndex])
        print("MARKER row \(i): \(command) || \(midi)")
        matches += 1
    }
    if i > 0 && i % 500 == 0 { print("Scanned \(i) rows") }
}
print("Readable command rows: \(readable), marker rows: \(matches)")
if readable != 2176 { print("NOTE: command row count differs from expected 2176; check filters and expanded groups.") }
print("DONE — read only; no MIDI, no setting changes.")
