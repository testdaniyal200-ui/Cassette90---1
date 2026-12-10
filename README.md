# D.A PRODUCTION — Cassette 90 / Mixtape Label

Native C++/JUCE source project. **This is a source candidate, not an installed or host-verified release.**

## Product
Three automatable parameters (stable IDs): Wear `wear` (0–10, default 2.5), Warmth `warmth` (0–10, default 3.5), Mix `mix` (0–100%, default 70%). Double-click resets defaults. The reel graphics use actual input activity and host transport state. No additional panel controls were introduced. Resizable 3:2 native editor, starting at 960×640; logical design 1536×1024, with 3072×2048 fixed-panel master. Moving parts are separate transparent 2× raster assets.

## Build and installation
Extract the ZIP into a new repository, with `CMakeLists.txt` and `.github` at the repository root. Push to `main`/`master`, or select **Actions → Cassette 90 Native Builds → Run workflow**. The workflow pins JUCE 8.0.6 and builds two independent jobs. Download the respective artifact, then extract the inner plugin ZIP. Preserve the entire bundle.

Windows (Visual Studio 2022, CMake 3.22+):
```powershell
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release --target CassetteDSPTests Cassette90_VST3
ctest --test-dir build -C Release --output-on-failure
```
Copy `Cassette 90.vst3` (whole bundle) to `C:\Program Files\Common Files\VST3\` and rescan your DAW.

macOS (Xcode command line tools, CMake 3.22+):
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release '-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64' -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0
cmake --build build --config Release --target CassetteDSPTests Cassette90_AU
ctest --test-dir build -C Release --output-on-failure
```
Copy `Cassette 90.component` to `~/Library/Audio/Plug-Ins/Components/`. Rescan and restart the host if necessary. Validate with `auval -v aufx Cs90 Dapr`. Runner uses ad-hoc signing for testing, not Developer ID distribution signing. Commercial distribution requires appropriate JUCE licensing, platform signing/notarization and license review; see https://juce.com/legal/.

## Independent DSP checks (no JUCE/network needed)
```bash
cmake -S . -B dsp-build -DCASSETTE_DSP_ONLY=ON -DCMAKE_BUILD_TYPE=Release
cmake --build dsp-build --config Release
ctest --test-dir dsp-build -C Release --output-on-failure
python Tools/verify_package.py
```

## Artwork and runtime
`Artwork/` contains the separate stationary masters. `Assets/` contains the composed stationary panel and independent dynamic parts. The approved reference is stored for comparison only under Documentation, not included in the embedded artwork. `Tools/generate_artwork.py` regenerates each layer procedurally using Pillow, NumPy and system fonts (font files are not included); environment variables `CASSETTE_SCRIPT`, `CASSETTE_COND`, `CASSETTE_BOLD`, `CASSETTE_REG` can point to installed font files. See `Documentation/layout.json`, `asset_manifest.json`, and `Assembled_Preview.jpg`. No reference cropping or reference pixels are used by the generator. `panel.png` contains stationary graphics only, with no fixed knobs, reel hubs or slider thumb. CMake embeds the runtime PNGs as binary data, so no external resource directories are required at runtime.

## Verification status
See `Documentation/Verification.md` for the full report.

- DSP tests (Linux, Release) and `Tools/verify_package.py` pass, and the DSP test binary is clean
  under AddressSanitizer/UBSan.
- Native CI builds are now executed and green (run `48454437103`, workflow "Cassette 90 Native
  Builds"): the Windows job produces `Cassette90-Windows-x64-VST3.zip` after confirming an AMD64
  (`0x8664`) PE inside the bundle, and the macOS job produces `Cassette90-macOS-Universal-AU.zip`
  after confirming `x86_64 arm64` slices, an ad-hoc signature and a passing `auval -v aufx Cs90 Dapr`.
  Both ZIPs are attached to a `cassette90-build-<run>` GitHub release as well as to the run's
  artifacts.
- Not yet done: loading the plugin in a real DAW (scan, automation, session recall, CPU/latency
  measurement, listening test), and Developer ID signing/notarization for the AU - the CI signature
  is ad-hoc, for testing only. The Windows bundle is unsigned.
- The procedural visual reconstruction preserves the reference composition but is not pixel-identical
  and does not fully reproduce its photorealistic wear, brush lettering or molded surface depth.
  Approve the actual assembled preview separately before commercial release.
