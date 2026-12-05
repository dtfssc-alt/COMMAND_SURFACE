import Foundation
import CoreMIDI

// Local-only research tool. No network, keyboard injection, or automatic recording.
enum ProbeError: Error { case midi(String, OSStatus) }
func check(_ status: OSStatus, _ operation: String) throws {
    if status != noErr { throw ProbeError.midi(operation, status) }
}
final class Probe {
    private var client: MIDIClientRef = 0
    private var source: MIDIEndpointRef = 0
    init() throws {
        try check(MIDIClientCreate("COMMAND SURFACE Probe" as CFString, nil, nil, &client), "client")
        do { try check(MIDISourceCreate(client, "COMMAND SURFACE Probe Input" as CFString, &source), "source") }
        catch { MIDIClientDispose(client); throw error }
    }
    deinit { if source != 0 { MIDIEndpointDispose(source) }; if client != 0 { MIDIClientDispose(client) } }
    func sendCC(_ number: UInt8, _ value: UInt8) throws {
        var list = MIDIPacketList()
        let bytes: [UInt8] = [0xBF, number, value] // MIDI channel 16
        let status = withUnsafeMutablePointer(to: &list) { ptr -> OSStatus in
            let start = MIDIPacketListInit(ptr)
            return bytes.withUnsafeBufferPointer { buf in
                guard MIDIPacketListAdd(ptr, MemoryLayout<MIDIPacketList>.size, start, 0, buf.count, buf.baseAddress!) != nil else { return -1 }
                return MIDIReceived(source, ptr)
            }
        }
        try check(status, "send CC")
    }
}
do {
    let probe = try Probe()
    print("COMMAND SURFACE Probe v0.0.1 — virtual MIDI source, channel 16")
    print("Assign CC 20 = play, 21 = stop, 22 = a harmless non-transport command in Logic manually.")
    print("Enter p/s/x to send; d p / d s / d x to send once after 5 seconds; q to exit.")
    print("Use an empty disposable project. No command is sent until you explicitly type one.")
    while let line = readLine() {
        let s = line.trimmingCharacters(in: .whitespacesAndNewlines)
        if s == "q" { break }
        let delayed = s.hasPrefix("d ")
        let key = delayed ? String(s.dropFirst(2)) : s
        guard let cc: UInt8 = ["p":20,"s":21,"x":22][key] else { print("Unknown input"); continue }
        if delayed { print("Sending once in 5 seconds; switch focus to Finder."); Thread.sleep(forTimeInterval: 5) }
        try probe.sendCC(cc, 127)
        Thread.sleep(forTimeInterval: 0.06)
        try probe.sendCC(cc, 0)
        print("Sent CC \(cc) press/release; Logic response not verified.")
    }
} catch {
    fputs("Probe error: \(error)\n", stderr)
    exit(1)
}
