#!/bin/bash
# Builds the Mac connector, ica_bridge, for Apple silicon and Intel into build/ica_bridge.
# Needs the Xcode command line tools (xcode-select --install). Uses Apple's frameworks only.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
xcrun clang -fobjc-arc -O2 -Wall -mmacosx-version-min=11.0 -arch arm64 -arch x86_64 \
  -framework Foundation -framework ImageCaptureCore \
  ica_bridge.m -o build/ica_bridge
echo "Built $(pwd)/build/ica_bridge"
