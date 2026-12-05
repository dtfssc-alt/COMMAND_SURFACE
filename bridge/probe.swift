import Foundation
import CoreMIDI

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
        let bytes: [UInt8] = [0xBF, number, value]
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
    print("COMMAND SURFACE Probe v0.0.3 — channel 16")
    print("p=play s=stop x=tuner c=cycle r=rewind f=forward a=pause q=quit")
    print("Use an empty disposable project. Explicit input only.")
    while let line = readLine() {
        let s = line.trimmingCharacters(in: .whitespacesAndNewlines)
        if s == "q" { break }
        let delayed = s.hasPrefix("d ")
        let key = delayed ? String(s.dropFirst(2)) : s
        guard let cc: UInt8 = ["p":20,"s":21,"x":22,"c":23,"r":24,"f":25,"a":26][key] else { print("Unknown input"); continue }
        if delayed { print("Sending once in 5 seconds"); Thread.sleep(forTimeInterval: 5) }
        try probe.sendCC(cc, 127)
        Thread.sleep(forTimeInterval: 0.06)
        try probe.sendCC(cc, 0)
        print("Sent CC \(cc) press/release; Logic response not verified.")
    }
} catch {
    fputs("Probe error: \(error)\n", stderr)
    exit(1)
}
