# Local CoreMIDI probe 0.0.1
Research only; not the final bridge. Source has not been compiled or executed on macOS yet.
From repository root on Mac:
```sh
xcrun swiftc bridge/probe.swift -o /tmp/command-surface-probe
/tmp/command-surface-probe
```
Use a disposable empty Logic project. In Logic's Key Commands Edit window choose a command, Learn New Assignment, send the matching p/s/x from Terminal. If learning requires focus, use delayed d p / d s / d x and return to Logic. Turn learning off after each assignment. Check the captured source and message; CC press/release may produce two events depending on Logic's learn behavior. If unsuitable, stop and document. With learning off, try normal sends, then delayed sends and switch to Finder. Verify playback/stop and a harmless non-transport command (e.g. a navigation command), no unexpected notes or changes, no duplicate execution. Remove only experimental assignments afterwards. Do not overwrite existing assignments. No record test by default.

## v003 SAVE / latest accepted research tools
- probe.swift v0.0.3: p/s/x/c/r/f/a, q; d prefix sends once after 5s. Mac built from identical embedded Swift in COMMAND_SURFACE_prepare7_v001.py. Known nil-comparison warning. No network.
- COMMAND_SURFACE_verify_v001.py: original rewind reproduction with local history files; read-only.
- COMMAND_SURFACE_assign_v002.py: offline assignment engine; default checks local history. --prepare-current is specifically the historical five-to-seven experiment, requires Logic closed and five known assignments, creates separate files only. Do not use it as a generic live installer or rerun against the current seven-command state.
- generate_rewind_test.py, COMMAND_SURFACE_assign_v001.py, COMMAND_SURFACE_prepare7_v001.py: preserved exact historical sources. prepare7 uses v001, not the current engine.
- Private .cs files remain on the user's Mac; never commit them. See research/15_ASSIGNMENT_ENGINE.md.
