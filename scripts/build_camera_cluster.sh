#!/bin/bash
# Optional RU.26 step after zig_nbt/link_tests.py --imports, before package_ru26.py.
# Run from the repository root with the same Zig and Python environment.
# bash scripts/build_camera_cluster.sh <zig work directory> <original payload/slot/nbt_cluster>
set -eu
old=${1:?missing zig work directory}
stock=${2:?missing original cluster}
test -f "$old/programs/nbt_decoder"
test -f "$stock"
tmp=$(mktemp -d "$old/camera.XXXXXXXX")
libcxx=$(python3 -c 'from pathlib import Path; import shutil; print(Path(shutil.which("zig")).resolve().parent/"lib/libcxx/include")')
python3 - "$stock" "$tmp" <<'PYTHON'
"""Retain the local RU.26 fallback arrow resources when rebuilding nbt_cluster."""
import sys,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
p=Path(sys.argv[1]); data=p.read_bytes()
f=ELFFile(p.open('rb'))
def off(a):
 return next(f.address_offsets(a),None)
def item(pos):
 a,b,n=struct.unpack_from('<III',data,pos)
 name,raw=off(a),off(b)
 if name is None or raw is None or not data.startswith(b'gvStyleDB/',name):return None
 path=data[name:data.index(b'\0',name)].decode('ascii')
 assert n>0 and raw+n<=len(data) and '..' not in path and set(path)<=set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-/')
 return path,data[raw:raw+n]
needle=b'gvStyleDB/manifest.xar\0'
seg=next(s for s in f.iter_segments() if s['p_type']=='PT_LOAD' and needle in s.data())
addr=seg['p_vaddr']+seg.data().index(needle)
i=data.index(struct.pack('<I',addr))
while item(i-12):i-=12
files={}
while item(i):
 name,blob=item(i);files[name]=blob;i+=12
assert data[i:i+12]==bytes(12) and len(files)>10
print(len(files),sum(map(len,files.values())))
tmp=Path(sys.argv[2])
with (tmp/'gv_builtin.h').open('w') as o:
 print('struct GvBuiltin {const char* path;const unsigned char* data;unsigned n;};',file=o)
 for j,(k,v) in enumerate(files.items()):
  print('static const unsigned char kGv%d[]={%s};'%(j,','.join(map(str,v))),file=o)
 print('static const GvBuiltin kGvBuiltin[]={' + ''.join('{"%s",kGv%d,%d},'%(k,j,len(v)) for j,(k,v) in enumerate(files.items()))+'{0,0,0}};',file=o)

sys.path.insert(0,"scripts/zig_nbt")
import imports22
# These three libm entries are used by the original cluster, outside the six-program index.
extra = {"hypot","fmin","fmax"}
assert extra <= imports22.metadata(p)[1]
imports22.reference["interfaces"] = {"libm.so.2": imports22.reference["interfaces"]["libm.so.2"] + sorted(extra)}
imports22.prepare(tmp/"index")
PYTHON
 zig c++ -std=gnu++11 -nostdinc++ -fno-exceptions -fno-rtti -I "$libcxx" -D_LIBCPP_ABI_VERSION=1 \
    -D_LIBCPP_ABI_NAMESPACE=__nbt -D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST \
    -D_LIBCPP_HAS_THREADS=1 -D_LIBCPP_HAS_THREAD_API_PTHREAD=1 -D_LIBCPP_HAS_MONOTONIC_CLOCK=1 \
    -D_LIBCPP_HAS_LOCALIZATION=0 -D_LIBCPP_HAS_WIDE_CHARACTERS=0 -D_LIBCPP_HAS_FILESYSTEM=0 \
    -D_LIBCPP_HAS_RANDOM_DEVICE=0 -D_LIBCPP_HAS_UNICODE=0 -D_LIBCPP_HAS_TIME_ZONE_DATABASE=0 \
    -D_LIBCPP_HAS_TERMINAL=0 -target x86-freestanding-none -march=i686 -mno-sse -mno-sse2 -O2 -fPIC \
    -mstack-alignment=16 -mstackrealign -fno-strict-aliasing -fno-stack-protector -fno-builtin \
    -fno-sanitize=all -ffunction-sections -fdata-sections -D__QNXNTO__ -D__unix__ -D__LITTLE_ENDIAN__=1 \
    -D_QNX_SOURCE -Werror=implicit-function-declaration -ferror-limit=24 -Iscripts/zig_nbt \
    -I"$old/include" -Isrc/android_auto/knob/ref -D__QNX__ -DNBT_VERSION_INFO -DGV_BUILTIN -I"$tmp" -c \
    src/android_auto/knob/nbt_cluster.cpp -o "$tmp/cluster.o"
 zig ld.lld -m elf_i386 -s --gc-sections --no-undefined --hash-style=sysv -z norelro --no-rosegment \
    -e _start --image-base=0x08048000 --dynamic-linker=/usr/lib/ldqnx.so.2 "$old"/support-*start_i386.o \
    "$old"/support-*moddi3.o "$tmp/cluster.o" "$old"/control-*client.o "$old"/control-*ccs_input.o \
    --defsym=main=_Z4mainiPPc "$old"/cxx-*runtime.o "$old"/import-index/libcpp-ne.so.4 --as-needed \
    "$tmp/index/libm.so.2" "$old"/libc.so.3 -o "$tmp/nbt_cluster"
python3 - "$tmp/nbt_cluster" "$old/programs" <<'PYTHON'
import sys
from pathlib import Path
sys.path.insert(0,"scripts/zig_nbt")
from link_tests import check
from imports22 import metadata
p=Path(sys.argv[1])
programs=Path(sys.argv[2])
check(p,False)
deps,symbols,_=metadata(p)
available=set().union(*(metadata(Path("local/emu6/lib")/lib)[2] for lib in deps))
if symbols-available:
    raise ValueError(symbols-available)
if b"/fs/ram3/nbt-aa-camera" not in (programs/"nbt_decoder").read_bytes():
    raise ValueError("Rebuild nbt_decoder with camera support first")
p.replace(programs/p.name)
PYTHON
