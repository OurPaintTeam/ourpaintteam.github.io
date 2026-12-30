# OurPaint Desktop WebAssembly

The ImGui CAD embedded in ../lab.html uses the same native geometry and solver code as the Desktop release, compiled for visitors’ browsers.

## v0.3.0

- Desktop: 6eb5e218f25881c3f6b90c647861bddfdbd23835 (`v0.3.0`)
- DCM: 6559d61fb37964bd4c8a1b2deefdab910d89606b
- Math: a0bfd773e324787ac627442af81aff1922ca1afe
- Emscripten: 4.0.10

Clone the tag recursively into an isolated source tree. Apply `desktop-web-v030.patch` from the Desktop directory and `math-web-v030.patch` from `third_party/DCM/math`. The patches adapt only the browser integration and build configuration; the solver sources come from the pinned release. Source the Emscripten environment and run `build-desktop-web-v030.sh` with the patched source tree, dependency directory and new build directory.

Dependency notices are in LICENSES.txt. The earlier v0.2.0 browser builds and patches remain available for comparison.
