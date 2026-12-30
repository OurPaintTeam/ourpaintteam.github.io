#!/usr/bin/env bash
# Source emsdk_env.sh for Emscripten 4.0.10 before running.
# Arguments: patched Desktop tree, offline dependency root, build directory.
set -euo pipefail
SRC="$(realpath "${1:?Patched Desktop source tree}")"
DEPS="$(realpath "${2:?Directory with googletest, json, freetype, glm and eigen source dirs}")"
BUILD="${3:?New build directory}"
OUTPUT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
command -v emcmake >/dev/null
unset C_INCLUDE_PATH CPLUS_INCLUDE_PATH CMAKE_INCLUDE_PATH CMAKE_LIBRARY_PATH PKG_CONFIG_PATH PKG_CONFIG_SYSROOT_DIR
emcmake cmake -G Ninja -S "$SRC" -B "$BUILD" \
  -DCMAKE_BUILD_TYPE=Release '-DCMAKE_CXX_FLAGS_RELEASE=-O1 -DNDEBUG' \
  -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST="$DEPS/googletest" \
  -DFETCHCONTENT_SOURCE_DIR_JSON="$DEPS/json" \
  -DFETCHCONTENT_SOURCE_DIR_FREETYPE="$DEPS/freetype" \
  -DFETCHCONTENT_SOURCE_DIR_GLM="$DEPS/glm" \
  -DFETCHCONTENT_SOURCE_DIR_EIGEN="$DEPS/eigen" \
  -DENABLE_MEMCHECK=OFF -DHAVE_UNISTD_H=ON -DHAVE_FCNTL_H=ON
cmake --build "$BUILD" --target ourpaint_imgui -j"${JOBS:-5}"
install -m 0644 "$BUILD/src/app/ourpaint_imgui/ourpaint_imgui.js" "$OUTPUT/ourpaint_imgui-v030.js"
install -m 0644 "$BUILD/src/app/ourpaint_imgui/ourpaint_imgui.wasm" "$OUTPUT/ourpaint_imgui-v030.wasm"
