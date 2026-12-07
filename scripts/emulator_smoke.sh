#!/usr/bin/env bash
# Smoke test: install the mod on the emulator, launch it, verify it stays alive.
# Usage: emulator_smoke.sh <apk> <package> <activity>
set -euo pipefail

APK="$1"
PKG="$2"
ACT="$3"

adb wait-for-device
echo "device: $(adb shell getprop ro.product.model | tr -d '\r') | android $(adb shell getprop ro.build.version.release | tr -d '\r')"
adb install -r "$APK"
adb shell am start -n "$PKG/$ACT"

sleep 20
PID=$(adb shell pidof "$PKG" | tr -d '\r' || true)
if [ -z "$PID" ]; then
  echo "FAIL: process not running after launch"
  adb logcat -d | tail -200 || true
  exit 1
fi
echo "process running: $PID"

sleep 30
PID2=$(adb shell pidof "$PKG" | tr -d '\r' || true)
if [ -z "$PID2" ]; then
  echo "FAIL: process died within 50 s"
  adb logcat -d | tail -300 || true
  exit 1
fi
echo "process still alive after ~50 s: $PID2"

echo "focused window:"
adb shell dumpsys window 2>/dev/null | grep -m1 mCurrentFocus || true

if adb logcat -d -s AndroidRuntime:E 2>/dev/null | grep -q "$PKG"; then
  echo "FAIL: fatal exception for $PKG in logcat"
  adb logcat -d -s AndroidRuntime:E | head -60 || true
  exit 1
fi

echo "SMOKE TEST OK: $PKG installed, launched and alive"
