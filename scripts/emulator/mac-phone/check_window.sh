set -eu
cd "$(dirname "$0")"
python3 check_window.py
clang -O2 -arch x86_64 -fobjc-arc -framework Cocoa -framework QuartzCore Check.m -o Check
./Check >check.log 2>&1
grep 'PASS' check.log
