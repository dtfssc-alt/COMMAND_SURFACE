# R04 — Logic execution routes / local probe
2026-12-05 JST
## Verified public documentation
- Apple: MIDI/controller message assignments to key commands: https://support.apple.com/en-jo/guide/logicpro/lgcp41ff6979/mac
- Apple: assign controller buttons: https://support.apple.com/en-kw/guide/logicpro/ctls71c31056/mac
- Apple: Mackie Control transport behavior: https://support.apple.com/ja-jp/guide/logicpro-css/ctls72228156/mac
- Apple: supported control surface profiles: https://support.apple.com/en-gb/guide/logicpro-css/ctls036b3e21/mac
- Apple: key commands window overview (10.7): https://support.apple.com/en-asia/guide/logicpro/lgcp32e85cd9/10.7/mac/11.0
- TouchOSC Logic integration: https://hexler.net/touchosc/manual/setup-logic
## Design
A: CoreMIDI virtual source + Logic Learn New Assignment. Documented arbitrary key-command assignment mechanism; whether all intended commands work out of focus, source filtering, persistence, and automation of assignments remain unknown. First test.
B: Mackie Control. Documented transport behavior; useful separate fallback/feedback route, not an assumed universal arbitrary command API. Stop/repeated play may have different behavior from desired command.
C: OSC / Logic Remote private protocol. No confirmed complete public command-ID interface. Do not claim compatibility. Investigate after A.
D: Keyboard injection excluded as primary route by user requirement.
GUI command identifier != Logic assignment != MIDI address. Maintain separate mapping and host capability. No network required for initial A test.
## Local test source
bridge/probe.swift (version 0.0.1, uncompiled here). macOS CoreMIDI only. Virtual source named COMMAND SURFACE Probe Input; channel 16 CC 20/21/22, values 127 then 0. These are our arbitrary probe addresses, NOT Apple standard mappings. User assigns manually in Logic once during the experiment, not intended final workflow. No network listener, no automatic record, no changes to Logic settings by program. Control values may affect instruments if routed normally; use empty disposable project and verify port/assignment. Build using xcrun swiftc; no Xcode GUI needed if CLI tools available. Test foreground and Finder foreground with delayed one-shot, then verify persistence and absence of duplicate activation. Do not execute tests while user is away. No actual Logic success claim.
## Catalog
Need exact current Logic export sample later. Web docs are supporting source only, not complete identifiers. No screenshots required for research.
