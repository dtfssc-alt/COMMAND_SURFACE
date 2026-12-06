import Foundation
import CoreMIDI

struct Map: Decodable {
    let port: String
    let channel: Int
    let signals: [String: [UInt8]]
}
struct ProbeError: Error { let message: String }
func check(_ s: OSStatus, _ label: String) throws {
    if s != noErr { throw ProbeError(message: "\(label): \(s)") }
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
    func send(_ bytes: [UInt8]) throws {
        var list = MIDIPacketList()
        let status = withUnsafeMutablePointer(to: &list) { ptr -> OSStatus in
            let start = MIDIPacketListInit(ptr)
            return bytes.withUnsafeBufferPointer { buf in
                _ = MIDIPacketListAdd(ptr, MemoryLayout<MIDIPacketList>.size, start, 0, buf.count, buf.baseAddress!)
                return MIDIReceived(source, ptr)
            }
        }
        try check(status, "send")
    }
}
let aliases = ["p": "3", "s": "5", "a": "4", "r": "10", "f": "11", "c": "15", "x": "1299", "b": "14", "m": "474", "g": "1291"]
do {
    guard CommandLine.arguments.count == 2 else { throw ProbeError(message: "usage: swift probe.swift mapping.json") }
    let m = try JSONDecoder().decode(Map.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
    guard m.port == "COMMAND SURFACE Probe Input", m.channel == 16, m.signals.count == 2174,
          Set(m.signals.values).count == 2174,
          m.signals.values.allSatisfy({ $0.count == 3 && $0[0] == 191 && $0[1] < 120 && $0[2] > 0 && $0[2] <= 127 }),
          aliases.values.allSatisfy({ m.signals[$0] != nil }) else { throw ProbeError(message: "invalid mapping") }
    let probe = try Probe()
    print("COMMAND SURFACE Fixed Probe v0.0.1 — 2174 signals; 10 test commands; one CC message per command")
    print("p=play s=stop a=pause r=rewind f=forward c=cycle x=tuner b=restart m=metronome g=count-in q=quit")
    print("Use an empty project. No messages until you type a command.")
    while let line = readLine() {
        let key = line.trimmingCharacters(in: .whitespacesAndNewlines)
        if key == "q" { break }
        guard let id = aliases[key], let bytes = m.signals[id] else { print("Unknown input"); continue }
        try probe.send(bytes)
        print("Sent ID \(id), CC \(bytes[1]), value \(bytes[2]); Logic response not verified.")
    }
} catch { fputs("FAIL: \(error)\n", stderr); exit(1) }
