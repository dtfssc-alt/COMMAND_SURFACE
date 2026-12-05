# Local CoreMIDI probe 0.0.1
Research only; not the final bridge. Source has not been compiled or executed on macOS yet.
From repository root on Mac:
```sh
xcrun swiftc bridge/probe.swift -o /tmp/command-surface-probe
/tmp/command-surface-probe
```
Use a disposable empty Logic project. In Logic's Key Commands Edit window choose a command, Learn New Assignment, send the matching p/s/x from Terminal. If learning requires focus, use delayed d p / d s / d x and return to Logic. Turn learning off after each assignment. Check the captured source and message; CC press/release may produce two events depending on Logic's learn behavior. If unsuitable, stop and document. With learning off, try normal sends, then delayed sends and switch to Finder. Verify playback/stop and a harmless non-transport command (e.g. a navigation command), no unexpected notes or changes, no duplicate execution. Remove only experimental assignments afterwards. Do not overwrite existing assignments. No record test by default.
