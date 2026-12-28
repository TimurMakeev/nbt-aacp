set -eu
app="NBT RU.26 Демо телефона 1.5.9.app"
python3 host.py
clang -O2 -arch x86_64 -fobjc-arc -framework Cocoa -framework QuartzCore Demo.m -o "$app/Contents/MacOS/NBTClassic"
codesign --force -s - "$app"
codesign --verify --strict --deep "$app"
