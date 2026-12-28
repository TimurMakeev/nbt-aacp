#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
root=$(cd "${1:?Specify the nbt-hu-mac directory}" && pwd)
objects=$(cd "${2:?Specify the Zig object directory}" && pwd)
templates=("$root"/outputs/NBT-*-Phone-Demo-1.5.4-source.zip)
[[ ${#templates[@]} == 1 && -f "${templates[0]}" ]] || { echo "Expected one phone demo 1.5.4 source archive" >&2; exit 1; }
base=${templates[0]}
digest=a6c78e44ae06af48978cac51318b0d8660cb52523ce9608e7ab466dc18fafb6c
echo "$digest  $base" | shasum -a 256 -c -
mkdir -p "$repo/build"
work=$(mktemp -d "$repo/build/mac-phone.XXXXXXXX")
echo "Build directory: $work"
cd "$work"
# Use only the original VM templates and guest headers from the local snapshot.
unzip -q "$base" base.cpp USB.m package-ru.py console_runtime.py NbtAndroidAuto.xml \
    'src/*' -x src/idrive/aa_entry_plugin.cpp src/idrive/vm_phone.inc
patch -p1 -F0 < "$here/options.patch"
cp "$here"/*.inc "$here"/*.py "$here"/{compile,buildhost,check_window}.sh .
app="NBT AACP Демо телефона 1.5.9.app"
python3 extract.py "$root"
python3 guest.py "$repo/src/idrive/aa_entry_plugin.cpp"
bash compile.sh "$repo" "$objects"
python3 -B "$repo/src/idrive/make_aa_entry_resources.py" resources
python3 prepare.py "$root"
python3 assemble.py "$root" "$app"
bash buildhost.sh
ditto -c -k --keepParent --sequesterRsrc "$app" NBT-AACP-Phone-Demo-1.5.9-Mac.zip
echo "$work/$app"
