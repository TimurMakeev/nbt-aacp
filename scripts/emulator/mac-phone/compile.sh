#!/bin/bash
set -eu
src=$1
old=$2
zig=$(command -v zig)
libcxx=$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve().parent / "lib/libcxx/include")' "$zig")
lifetime=("$old"/plugin-*-plugin_lifetime.o)
if [[ ! -d "$libcxx" || ! -d "$old/import-index" || ${#lifetime[@]} != 1 || ! -f "${lifetime[0]}" ]]; then
    echo "Expected Zig with libc++ and one RU.26 build directory with --imports" >&2
    exit 1
fi
export ZIG_GLOBAL_CACHE_DIR="$PWD/zig-cache"
"$zig" c++ -std=gnu++11 -nostdinc++ -fno-exceptions -fno-rtti -I "$libcxx" -D_LIBCPP_ABI_VERSION=1 -D_LIBCPP_ABI_NAMESPACE=__nbt -D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST -D_LIBCPP_HAS_THREADS=1 \
    -D_LIBCPP_HAS_THREAD_API_PTHREAD=1 -D_LIBCPP_HAS_MONOTONIC_CLOCK=1 -D_LIBCPP_HAS_LOCALIZATION=0 -D_LIBCPP_HAS_WIDE_CHARACTERS=0 -D_LIBCPP_HAS_FILESYSTEM=0 -D_LIBCPP_HAS_RANDOM_DEVICE=0 -D_LIBCPP_HAS_UNICODE=0 -D_LIBCPP_HAS_TIME_ZONE_DATABASE=0 -D_LIBCPP_HAS_TERMINAL=0 \
    -target x86-freestanding-none -march=i686 -mno-sse -mno-sse2 -O2 -fPIC -mstack-alignment=16 -mstackrealign -fno-strict-aliasing \
    -fno-stack-protector -fno-builtin -fno-sanitize=all -ffunction-sections -fdata-sections \
    -D__QNXNTO__ -D__unix__ -D__LITTLE_ENDIAN__=1 -D_QNX_SOURCE -Werror=implicit-function-declaration -ferror-limit=24 \
    -I"$src/scripts/zig_nbt" -I"$old/include" -fuse-cxa-atexit -fno-omit-frame-pointer -c src/idrive/aa_entry_plugin.cpp -o entry.o
"$zig" ld.lld -m elf_i386 -s --gc-sections --no-undefined --hash-style=sysv -z norelro --no-rosegment -shared \
    -soname libNbtAndroidAutoMain.so entry.o "${lifetime[0]}" --fini=nbt_plugin_fini \
    "$old/import-index/libAppFramework.A.so" "$old/import-index/libCoreFramework.A.so" \
    "$old/import-index/libcpp-ne.so.4" --as-needed "$old/import-index/libm.so.2" "$old/libc.so.3" -o libNbtAndroidAutoMain.so
