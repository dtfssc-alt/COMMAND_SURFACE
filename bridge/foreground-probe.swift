import Foundation
import AppKit
import CoreGraphics
import ApplicationServices

// Research-only: explicit local input; no network or MIDI; never activates Logic.
let logicID = "com.apple.logic10"
struct Binding {
    let key: CGKeyCode
    let flags: CGEventFlags
}
let commands: [String: Binding] = [
    "bounce-region": Binding(key: 11, flags: .maskControl),
    "cycle": Binding(key: 8, flags: []),
    "locators": Binding(key: 32, flags: []),
    "save": Binding(key: 1, flags: .maskCommand)
]
func send(_ name: String) {
    guard let binding = commands[name] else { print("Unknown or unverified command"); return }
    guard AXIsProcessTrusted() else { print("Accessibility permission missing; no event sent"); return }
    guard let app = NSWorkspace.shared.frontmostApplication, app.bundleIdentifier == logicID else {
        print("Logic not frontmost; refused"); return
    }
    // Do not send to text-entry fields, dialogs, or unknown focus contexts.
    let ax = AXUIElementCreateApplication(app.processIdentifier)
    var focused: CFTypeRef?
    guard AXUIElementCopyAttributeValue(ax, kAXFocusedUIElementAttribute as CFString, &focused) == .success,
          let focused = focused, CFGetTypeID(focused) == AXUIElementGetTypeID() else {
        print("Focused UI unknown; refused"); return
    }
    let element = unsafeBitCast(focused, to: AXUIElement.self)
    var role: CFTypeRef?
    guard AXUIElementCopyAttributeValue(element, kAXRoleAttribute as CFString, &role) == .success,
          let roleName = role as? String,
          ["AXLayoutArea", "AXGroup", "AXScrollArea", "AXWindow", "AXOutline", "AXTable"].contains(roleName) else {
        print("Focus role not allowed; refused"); return
    }
    var modal: CFTypeRef?
    var window: CFTypeRef?
    guard AXUIElementCopyAttributeValue(ax, kAXFocusedWindowAttribute as CFString, &window) == .success,
          let window = window, CFGetTypeID(window) == AXUIElementGetTypeID() else {
        print("Window unknown; refused"); return
    }
    let win = unsafeBitCast(window, to: AXUIElement.self)
    guard AXUIElementCopyAttributeValue(win, kAXModalAttribute as CFString, &modal) == .success,
          let isModal = modal as? Bool, !isModal else {
        print("Modal state unknown or modal window; refused"); return
    }
    guard let down = CGEvent(keyboardEventSource: nil, virtualKey: binding.key, keyDown: true),
          let up = CGEvent(keyboardEventSource: nil, virtualKey: binding.key, keyDown: false) else {
        print("Event creation failed"); return
    }
    down.flags = binding.flags
    up.flags = binding.flags
    guard NSWorkspace.shared.frontmostApplication?.processIdentifier == app.processIdentifier else {
        print("Focus changed; refused"); return
    }
    // Target PID, not system-wide keyboard stream. Actual Logic behavior unverified.
    down.postToPid(app.processIdentifier)
    up.postToPid(app.processIdentifier)
    print("Posted key pair to Logic PID; execution not verified")
}
print("COMMAND SURFACE foreground probe v0.0.1")
print("Disposable Logic project only. Verify current shortcuts and keyboard layout first.")
print("Commands: bounce-region, cycle, locators, save. Type d <command> for five-second delay; q exits.")
while let line = readLine() {
    let s = line.trimmingCharacters(in: .whitespacesAndNewlines)
    if s == "q" { break }
    if s.hasPrefix("d ") {
        print("Switch to Logic or Finder for the test.")
        Thread.sleep(forTimeInterval: 5)
        send(String(s.dropFirst(2)))
    } else { send(s) }
}
