#!/usr/bin/env python3
"""Prepare offline seven-command candidate and compile a local MIDI probe on Mac."""
import importlib.util
import sys
import subprocess
from pathlib import Path
import tempfile
import hashlib

SWIFT = r'''import Foundation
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
'''

def main():
    folder=Path.home()/'Downloads'
    engine=folder/'COMMAND_SURFACE_assign_v001.py'
    spec=importlib.util.spec_from_file_location('assignment_engine',engine)
    module=importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode=True
    spec.loader.exec_module(module)
    module.check(folder)
    src=folder/'Logic_CS_rewind_test.cs'; dest=folder/'COMMAND_SURFACE_seven_candidate_v001.cs'
    old=src.read_bytes()
    expected={3:20,5:21,1299:22,15:23,10:24,11:25,4:26}
    result=module.build(old,[(11,25,'forward','早送り'),(4,26,'pause','一時停止')])
    module.require(module.layout(result)[3]==expected,'mapping mismatch')
    if dest.exists():
        previous=dest.read_bytes()
        module.require(module.normalized_addition(old,previous,2)==module.normalized_addition(old,result,2),'existing candidate differs')
        module.require(module.layout(previous)[3]==expected,'existing candidate mapping mismatch')
        result=previous
    else:
        with dest.open('xb') as f: f.write(result)
    module.require(src.read_bytes()==old,'source changed')
    print('Candidate:',dest,'bytes:',len(result), 'SHA256:',hashlib.sha256(result).hexdigest(),flush=True)
    work=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_7_'))
    swift=work/'probe.swift'; swift.write_text(SWIFT,encoding='utf-8')
    probe=folder/'COMMAND_SURFACE_probe_v003'
    subprocess.run(['xcrun','swiftc',str(swift),'-o',str(work/'probe')],check=True)
    # Never overwrite a prior executable.
    with probe.open('xb') as f: f.write((work/'probe').read_bytes())
    probe.chmod(0o700)
    print('Probe:',probe)
    print('READY — live Logic preferences unchanged; no MIDI sent.')

if __name__=='__main__':
    try: main()
    except Exception as e: print('FAIL:',e); sys.exit(1)
