# Verification report

## Native builds — executed

CI run `48454437103` (workflow "Cassette 90 Native Builds", commit `28b1f03`) finished with both
jobs green. The run publishes `Cassette90-Windows-x64-VST3.zip` and
`Cassette90-macOS-Universal-AU.zip` as artifacts, and `publish-release` attaches the same two ZIPs
to a `cassette90-build-<run>` GitHub release so they can be downloaded without a GitHub login.

### Windows x64 VST3 (`windows-2022`, Visual Studio 17 2022, x64)
- `Tools/verify_package.py`: PASS.
- Configure and compile of `CassetteDSPTests` and `Cassette90_VST3`: success.
- `ctest -C Release`: 1/1 passed.
- PE header of `Cassette 90.vst3/Contents/x86_64-win/Cassette 90.vst3` inspected: `MZ` signature and
  machine `0x8664` (AMD64) confirmed; the job fails otherwise.
- Complete bundle archived to `dist/Cassette90-Windows-x64-VST3.zip`.

### macOS universal AU (`macos-15`, `CMAKE_OSX_ARCHITECTURES=arm64;x86_64`, deployment target 11.0)
- `Tools/verify_package.py`: PASS.
- Configure and compile of `CassetteDSPTests` and `Cassette90_AU`: success.
- `ctest -C Release`: 1/1 passed.
- `lipo -archs` on the component executable reports `x86_64 arm64`; both slices are asserted
  individually and `lipo -verify_arch arm64 x86_64` agrees.
- Ad-hoc signature applied (`codesign --force --deep --sign -`) and verified
  (`codesign --verify --deep --strict`).
- `auval -v aufx Cs90 Dapr` ran on the runner and passed (no "auval unavailable" warning was
  emitted, and the validation step reported success).
- Complete bundle archived to `dist/Cassette90-macOS-Universal-AU.zip` *before* auval runs, so a
  validation problem on a future runner cannot destroy the deliverable.

### Defects fixed to reach these builds
1. `CMakeLists.txt` declared `LANGUAGES CXX` only, while JUCE modules compile vendored C sources
   (zlib, FLAC, Ogg/Vorbis, native file dialogs). On the macOS configure step CMake aborted with
   "Cannot determine link language"; the Visual Studio generator tolerated it, which is why the bug
   looked macOS-only. Now `LANGUAGES C CXX`. Reproduced and confirmed with a minimal project.
2. The workflow invoked `lipo -verify_arch arm64 x86_64 "<path>"`. `lipo` treats every argument of
   `-verify_arch` as an architecture name, so the trailing path was parsed as an arch and the check
   failed a binary that was universal all along. Slice verification now parses `lipo -archs`, with
   lipo's own verdict kept as a diagnostic using file-first ordering.
3. AU validation no longer gates packaging: the bundle is signed, zipped and uploaded first, and
   every `auval` output line is echoed as a workflow annotation so a failure stays diagnosable
   without the raw step log.
4. `PluginEditor::resized` placed the invisible controls a few pixels away from the artwork that
   `paint()` draws: rotary hit areas were centred at y=430 instead of the drawn 438, and the wear
   slider spanned 515..1126 while the thumb travels 527..1114, so the draggable thumb lagged the
   drawn one. Bounds now follow `Documentation/layout.json`.
5. The editor repainted the 3072×2048 panel at 30 Hz even with the reels stopped and no input. The
   timer now skips repainting once the reels have fully parked and resumes on the next movement.

## Local checks (Linux, no GUI toolchain)
- GNU C++ 12, CMake 4.5.1: `-DCASSETTE_DSP_ONLY=ON` Release build and CTest 1/1 passed; the same test
  binary also ran clean under `-fsanitize=address,undefined` (24 checks, no reports).
- `Source/PluginProcessor.cpp` and `Source/PluginEditor.cpp` compile with `-fsyntax-only -Wall
  -Wextra` against the pinned JUCE 8.0.6 headers, which catches API drift without a Linux GUI stack.
- The editor's draw math was replayed against the shipped PNGs: compositing panel, reels, glass,
  knobs and thumb at the defaults reproduces `Documentation/Assembled_Preview.jpg`.
- `Tools/verify_package.py`: PASS.

## Still not verified
- No DAW scan, automation, session recall, real-time CPU/latency measurement, listening test or
  in-host screenshot has been performed; the plugin has not been loaded in a host by this project.
- The macOS AU is ad-hoc signed for testing only, not Developer ID signed or notarized; commercial
  distribution needs appropriate JUCE licensing and Apple signing/notarization.
- The Windows bundle is unsigned, so Windows SmartScreen/host scanners may warn on first use.
- DSP limitations: modelled rather than measured tape response; no oversampling, so strong saturation
  can alias. Hiss is intentional at high Wear. Fixed latency ≈9 ms aligns the centre of the modulated
  wet path with dry; delay excursions are intentional. Automated tests are not a guarantee of no
  clicks under all host conditions. No preset browser was added because the approved panel has no
  preset controls.
