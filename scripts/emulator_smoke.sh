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

# poll for the process (game may start slowly, esp. under TCG + ARM translation)
PID=""
for i in $(seq 1 24); do
  sleep 5
  PID=$(adb shell pidof "$PKG" | tr -d '\r' || true)
  if [ -n "$PID" ]; then
    echo "process running after ~$((i * 5)) s: $PID"
    break
  fi
done
if [ -z "$PID" ]; then
  echo "FAIL: process never appeared within 120 s"
  adb logcat -d | tail -200 || true
  exit 1
fi

sleep 30
PID2=$(adb shell pidof "$PKG" | tr -d '\r' || true)
if [ -z "$PID2" ]; then
  echo "FAIL: process died within 50 s of start"
  adb logcat -d | tail -300 || true
  exit 1
fi
echo "process still alive: $PID2"

echo "focused window:"
adb shell dumpsys window 2>/dev/null | grep -m1 mCurrentFocus || true

if adb logcat -d -s AndroidRuntime:E 2>/dev/null | grep -q "$PKG"; then
  echo "FAIL: fatal exception for $PKG in logcat"
  adb logcat -d -s AndroidRuntime:E | head -60 || true
  exit 1
fi

echo "SMOKE TEST OK: $PKG installed, launched and alive"
