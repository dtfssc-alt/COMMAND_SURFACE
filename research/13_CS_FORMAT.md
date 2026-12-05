# CS container format research
2026-12-05 JST. User-supplied Logic configuration inspected locally; raw file is not committed.
- 95992 bytes, MROF + uint32 little endian (95984 = size-8) + FCSS.
- At offset 12, consecutive 4-byte tag + LE32 payload length + payload. Exact traversal to EOF with no padding in sample. RDAF 577, RGSC 20, UDOM 17, other 14.
- RDAF class candidate payload byte 2 == 9: 57 records. In this sample all parse at offset 46 as one-byte tag, one-byte length, data, final zero tag. Tags 1=MIDI, 2=control name, 3=Japanese command label, 7=OSC address, 16=16-byte UUID candidate, observed only; semantics not fully verified.
- LE32 payload offsets 6..9: 28 distinct command number candidates. Eight exact Japanese labels match the provided TSV: play 3, pause 4, stop 5, record 7, rewind 10, forward 11, cycle 15, tuner 1299. Play/stop numbers agree across manually created and existing controller records.
- Dedicated zone record immediately precedes three command records. Group scoping, port index fields, flags, references, UUID handling and unknown invariants need further verification. Not all RDAF records are command assignments. No claim that rebuilding lengths alone is sufficient.
- Next: obtain wider ID map through read-only app resources or controlled sample exports, compare a single added assignment; never overwrite existing configuration during discovery. No user private source file or device identifiers committed.
- Local container byte inspection executed; committed scanner is a read-only reproduction, not separately executed in this turn. Main/formal SAVE unchanged.
