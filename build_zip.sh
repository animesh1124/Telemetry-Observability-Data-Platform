#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="$ROOT_DIR/build"
ZIP_PATH="$BUILD_DIR/telemetry_observability_platform.zip"

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/package"

cp -r "$ROOT_DIR/src" "$BUILD_DIR/package/"
cp "$ROOT_DIR/requirements.txt" "$BUILD_DIR/package/"
cp "$ROOT_DIR/README.md" "$BUILD_DIR/package/"

(cd "$BUILD_DIR/package" && zip -r "$ZIP_PATH" .)

echo "Created: $ZIP_PATH"
