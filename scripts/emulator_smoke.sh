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
for i in $(seq 1 60); do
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

# --- CS:GO roulette overlay: tap OPEN CASE (bottom-right decor button) and
# survive spin -> tick phase -> reveal (gold frame + case-open sound) ---
wm=$(adb shell wm size | tr -d '\r')
W=$(echo "$wm" | awk '{print $NF}' | cut -d x -f1)
H=$(echo "$wm" | awk '{print $NF}' | cut -d x -f2)
TX=$((W - 110)); TY=$((H - 245))
echo "tapping OPEN CASE at ${TX}x${TY} (screen ${W}x${H})"
adb shell input tap "$TX" "$TY"
sleep 3
adb shell pidof "$PKG" >/dev/null || { echo "FAIL: died right after OPEN CASE tap (overlay start)"; adb logcat -d | tail -300 || true; exit 1; }
sleep 7
adb shell pidof "$PKG" >/dev/null || { echo "FAIL: died during spin/tick phase"; adb logcat -d | tail -300 || true; exit 1; }
sleep 12
adb shell pidof "$PKG" >/dev/null || { echo "FAIL: died during reveal phase"; adb logcat -d | tail -300 || true; exit 1; }
echo "roulette cycle survived (tap -> spin -> reveal)"

echo "focused window:"
adb shell dumpsys window 2>/dev/null | grep -m1 mCurrentFocus || true

if adb logcat -d -s AndroidRuntime:E 2>/dev/null | grep -q "$PKG"; then
  echo "FAIL: fatal exception for $PKG in logcat"
  adb logcat -d -s AndroidRuntime:E | head -60 || true
  exit 1
fi

echo "SMOKE TEST OK: $PKG installed, launched and alive"
