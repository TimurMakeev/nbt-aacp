"""Experimental offline Zig/Clang build. Never writes to installer/payload or connects to a vehicle."""
import argparse
import hashlib
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import time
import shutil
import subprocess
import sys
import tempfile

import build_qnx as q


ROOT = Path(__file__).resolve().parents[1]
DEPS = Path('build/deps')
PORT = Path('scripts/zig_nbt')
SSL = Path('build/openssl-3.5.10')
C_HEADERS = ('stdio.h stdlib.h string.h strings.h assert.h inttypes.h math.h ctype.h malloc.h '
             'alloca.h time.h errno.h sys/types.h unistd.h sys/time.h sys/stat.h sys/param.h sys/mman.h fcntl.h pthread.h dlfcn.h signal.h sched.h sys/resource.h sys/neutrino.h sys/select.h sys/wait.h dirent.h devctl.h').split()


def inc(*paths):
    return ['-I' + p.as_posix() for p in paths]


def check_x86_archive(path):
    """Reject thin archives, wrong CPUs and mixed host objects before linking.

    An ELF32 header alone cannot distinguish QNX from other i386 targets.
    """
    count = 0
    with path.open('rb') as f:
        end = path.stat().st_size
        if f.read(8) != b'!<arch>\n':
            raise ValueError('expected a regular ar archive')
        while f.tell() < end:
            header = f.read(60)
            if len(header) != 60 or header[58:] != b'`\n':
                raise ValueError('invalid ar member header')
            name = header[:16].rstrip()
            size = int(header[48:58])
            after = f.tell() + size + size % 2
            if size < 0 or after > end:
                raise ValueError('invalid ar member size')
            if name not in (b'/', b'//', b'/SYM64/'):
                data = f.read(min(20, size))
                if len(data) != 20 or data[:7] != b'\x7fELF\x01\x01\x01' or data[16:] != b'\x01\0\x03\0':
                    raise ValueError('expected an ELF32 little-endian i386 relocatable object')
                count += 1
            f.seek(after)
    if not count:
        raise ValueError('no object files')
    return count


def jobs(out):
    w = DEPS
    cp, aa = Path('src/carplay'), Path('src/android_auto')
    mbed = w / 'mbedtls-3.6.7'
    lw = w / 'lwip/src'
    cfg = w / 'ffmpeg-config'
    # The local H.264 checkout may predate ALAC. Stage only missing objects under build/.
    ffconfig = aa / 'decoder/ffmpeg'
    extra = Path('build/ff-extra')
    for line in (ffconfig/'sources.txt').read_text().splitlines():
        if not line or line.startswith('#'): continue
        digest, name = line.split()
        if name not in ('libavcodec/alac.c','libavcodec/alac_data.c','libavcodec/unary.h','libavcodec/alac_data.h'): continue
        source = w/'ffmpeg'/name
        if not source.exists(): source = extra/name
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected FFmpeg source: {source}')
    headers = out / 'include'
    headers_by_name = dict.fromkeys(C_HEADERS, 'posix_nbt.h')
    headers_by_name.update(dict.fromkeys(('sys/socket.h', 'sys/un.h', 'netinet/in.h', 'netinet/tcp.h',
                                         'arpa/inet.h', 'netdb.h', 'endian.h'), 'net_nbt.h'))
    headers_by_name['termios.h'] = 'terminal_nbt.h'
    headers_by_name['sys/sched_aps.h'] = 'remote_nbt.h'
    headers_by_name['sys/syspage.h'] = 'cpu_nbt.h'
    headers_by_name.update(dict.fromkeys(('net/if.h','net/bpf.h','ifaddrs.h','net/if_dl.h'), 'interface_nbt.h'))
    headers_by_name['poll.h'] = 'net_nbt.h'
    headers_by_name['sys/ioctl.h'] = 'posix_nbt.h'
    headers_by_name['syslog.h'] = 'syslog_nbt.h'
    headers_by_name['sys/usbdi.h'] = 'usb_nbt.h'
    headers_by_name.update(dict.fromkeys(('sys/pathmgr.h','sys/procfs.h','sys/dispatch.h',
                                         'sys/iofunc.h','spawn.h','setjmp.h'), 'process_nbt.h'))
    headers_by_name['sys/statvfs.h'] = 'statvfs_nbt.h'
    headers_by_name['utime.h'] = 'posix_nbt.h'
    headers_by_name['uchar.h'] = 'portable.h'
    for name, header in headers_by_name.items():
        dst = headers / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        dst.write_text(f'#include "{header}"\n')
    for name in ('config.h', 'libavutil/avconfig.h', 'libavutil/ffversion.h', 'vdpau/vdpau.h', 'vdpau/vdpau_x11.h'):
        dst = headers / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        src = ffconfig/'config.h' if name == 'config.h' else cfg / (name if name.startswith('vdpau/') else dst.name)
        shutil.copyfile(src, dst)
    ff = inc(w / 'ffmpeg') + ['-DHAVE_AV_CONFIG_H', '-fno-pic', '-fomit-frame-pointer',
                              '-Wno-error=incompatible-function-pointer-types', '-Wno-error=incompatible-pointer-types']
    for name in (ffconfig / 'objects.txt').read_text().split():
        if name.endswith('.c'):
            # The i386 CABAC inline asm needs EBP. Its C callers already align
            # to 16 bytes, so it can omit a separate realignment prologue.
            opts = ['-mno-stackrealign'] if name == 'libavcodec/h264_cabac.c' else []
            source = w / 'ffmpeg' / name
            if not source.exists(): source = extra/name
            if name in ('libavcodec/alac.c','libavcodec/alac_data.c'):
                opts += inc(w/'ffmpeg/libavcodec',extra/'libavcodec')
            yield name.split('/')[0], source, ff + opts
    base = inc(cp, cp/'lwip_port', lw/'include', w/'monocypher/src', w/'monocypher/src/optional',
               w/'opus/include', w/'faad2/include', mbed/'include')
    pipe = ['-Dpopen=nbt_read_open','-Dpclose=nbt_read_close']
    for name in q.CARPLAY:
        yield 'carplay', cp/(name+'.c'), base + (pipe if name=='cp_usb' else []) + (ff + ['-DCP_ALT'] if name in ('cp_alt','cp_codec','cp_airplay') else [])
    for name in q.LWIP:
        yield 'lwip', lw/name, base
    for folder in ('celt','silk','silk/float','src'):
        for p in sorted((w/'opus'/folder).glob('*.c')):
            if p.name not in ('opus_custom_demo.c', 'opus_compare.c', 'opus_demo.c', 'repacketizer_demo.c'):
                yield 'opus', p, inc(*(w/'opus'/n for n in ('include','celt','silk','silk/float'))) + [
                    '-DOPUS_BUILD','-DUSE_ALLOCA','-DHAVE_LRINTF','-DHAVE_LRINT']
    for p in sorted((w/'faad2/libfaad').glob('*.c')):
        yield 'faad', p, inc(w/'faad2/include',w/'faad2/libfaad') + ['-DFIXED_POINT','-DHAVE_INTTYPES_H=1',
            '-DHAVE_MEMCPY=1','-DHAVE_STRING_H=1','-DHAVE_STRINGS_H=1','-DHAVE_SYS_TYPES_H=1',
            '-DHAVE_LRINTF=1','-DPACKAGE_VERSION="2.11.2"']
    for p in ('monocypher.c','optional/monocypher-ed25519.c'):
        yield 'monocypher', w/'monocypher/src'/p, base
    ml = mbed/'library'
    make = (ml/'Makefile').read_text()
    extra, mi = [], inc(ml, mbed/'include') + ['-D_FILE_OFFSET_BITS=64']
    for part in ('everest','p256-m'):
        mf = (mbed/'3rdparty'/part/'Makefile.inc').read_text().replace('$(THIRDPARTY_DIR)','../3rdparty/')
        mi += inc(*(ml/i for i in re.findall(r'-I(\S+)',mf)))
        extra += re.findall(r'(\S+\.o)',mf)
    for group, key in [('mbedcrypto','CRYPTO'),('mbedtls','TLS'),('mbedx509','X509')]:
        for obj in q.makefile_list(make,'OBJS_'+key) + (extra if key == 'CRYPTO' else []):
            yield group, ml/(obj[:-2]+'.c'), mi
    from aa_session_overlay import update_staged_session
    reference = out/'reference'
    shutil.copytree(w/'reference/src', reference)
    # Older cached NBT-AAD trees predate the cursor. Patch only the temporary copy.
    for filename in ('aa_session.cpp', 'sdr_builder.cpp', 'touch_types.hpp'):
        unit = reference / filename
        unit.write_text(unit.read_text())
    patch = 'patches/nbt-aad-zz-touch-cursor.patch'
    apply = ['git', 'apply', '-p3', '--directory=' + str(reference)]
    if subprocess.run([*apply, '--reverse', '--check', patch], stderr=subprocess.DEVNULL).returncode:
        subprocess.run([*apply, patch], check=True)
    shutil.copyfile(aa/'aa_cryptor.hpp', reference/'aa_cryptor.hpp')
    shutil.copyfile(aa/'aa_cryptor_mbedtls.cpp', reference/'aa_cryptor.cpp')
    for p in ('aa_session', 'aa_cryptor', 'audio/audio_acks', 'sdr_builder', 'crash_handler'):
        unit = reference/(p+'.cpp')
        if p == 'aa_session':
            # A staged reference already has the session overlay. #169 expands
            # its log throttling. Apply only that change in the build directory.
            old = """            if (!verbose && (channel == 6 || channel == 9 || channel == 12 || channel == 14 ||
                             channel == AA_CH_SYSTEM_AUDIO)) {"""
            new = """            if (!verbose && (channel == 0 || channel == 6 || channel == 8 || channel == 9 || channel == 10 ||
                             channel == 12 || channel == 14 || channel == AA_CH_SYSTEM_AUDIO)) {"""
            text = unit.read_text()
            if text.count(old) + text.count(new) != 1:
                raise ValueError('Unexpected staged aa_session.cpp logging policy')
            if 'cryptor_.recordsCarryCounter()' not in text:
                text = update_staged_session(text)
            if 'cryptor_.chachaTryMs()' not in text: raise ValueError('Missing session timeout')
            unit.write_text(text.replace(old, new))
        yield 'aa-core', unit, inc(reference, w/'reference/include', mbed/'include')
    for p in ('aa_video_capture.cpp','aa_media_out.cpp','aa_mic.cpp','tls_usb_probe.cpp','oneplus_aoa.c',
              'aa_wifi.c','aa_wifi_tcp.c','aa_bt.c'):
        yield 'android', aa/p, base + inc(reference, w/'reference/include', Path('src/wifi')) + [
            '-DNBT_AA_TLS_HANDSHAKE','-DNBT_AA_CAPTURE','-DNBT_AA_WIFI'] + (
                ['-msse2','-mfpmath=sse','-fomit-frame-pointer'] if p == 'aa_media_out.cpp' else [])
    yield 'services', aa/'nbt_native_service.c', pipe
    yield 'services', aa/'decoder/nbt_decoder.c', inc(mbed/'include',w/'ffmpeg')
    yield 'carplay-pipe', PORT/'read_pipe.c', []
    yield 'service-pipe', PORT/'read_pipe.c', ['-DNBT_SERVICE_PIPE']
    yield 'support', PORT/'moddi3.c', ['-fno-pic']
    yield 'support', PORT/'start_i386.c', ['-fno-pic']

    yield 'cxx', PORT/'cxx_runtime.cpp', []
    yield 'plugin', PORT/'plugin_lifetime.c', []
    yield 'plugin', Path('src/idrive/aa_entry_plugin.cpp'), ['-fuse-cxa-atexit','-fno-omit-frame-pointer']
    (headers/'version_info.h').write_text(time.strftime('#define NBT_COMMIT "d3da94f3"\n#define NBT_COMMIT_DATE "2026-12-31"\n#define NBT_COMPILED_ON "%Y-%m-%d %H:%M UTC"\n',time.gmtime()))
    zlib_headers = Path(os.environ.get('NBT_ZLIB_HEADERS', 'local/zlib'))
    for header in ('zlib.h', 'zconf.h'):
        if (zlib_headers/header).is_file():
            shutil.copyfile(zlib_headers/header, headers/header)
    cxx = inc(aa/'knob/ref',mbed/'include') + ['-DNBT_TLS','-D__QNX__','-DNBT_VERSION_INFO']
    yield 'remote', Path('src/remote/nbt_remote.cpp'), cxx + ['-include','remote_nbt.h']
    for p in ('nbt_knob.cpp','ref/dsi_client.cpp','ref/most/client.cpp',
              'ref/car/ccs_input.cpp'):
        yield 'control', aa/'knob'/p, cxx


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zig',default='zig')
    parser.add_argument('-j', type=int, default=5)
    args=parser.parse_args()
    os.chdir(ROOT)
    zig_path = shutil.which(args.zig)
    if not zig_path:
        raise SystemExit('Zig executable not found')
    cxx_include = Path(zig_path).resolve().parent / 'lib/libcxx/include'
    cxx_flags = ['-I', str(cxx_include), '-D_LIBCPP_ABI_VERSION=1', '-D_LIBCPP_ABI_NAMESPACE=__nbt',
                 '-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST',
                 '-D_LIBCPP_HAS_THREADS=1', '-D_LIBCPP_HAS_THREAD_API_PTHREAD=1',
                 '-D_LIBCPP_HAS_MONOTONIC_CLOCK=1', '-D_LIBCPP_HAS_LOCALIZATION=0',
                 '-D_LIBCPP_HAS_WIDE_CHARACTERS=0', '-D_LIBCPP_HAS_FILESYSTEM=0',
                 '-D_LIBCPP_HAS_RANDOM_DEVICE=0', '-D_LIBCPP_HAS_UNICODE=0',
                 '-D_LIBCPP_HAS_TIME_ZONE_DATABASE=0', '-D_LIBCPP_HAS_TERMINAL=0']
    if not (DEPS / 'ffmpeg-config/objects.txt').is_file():
        raise SystemExit('See BUILD.ru.md to stage build/deps')
    base = Path('build/zig-nbt')
    base.mkdir(exist_ok=True,parents=True)
    out = Path(tempfile.mkdtemp(dir=base)).relative_to(ROOT)
    os.environ['ZIG_GLOBAL_CACHE_DIR']=str((ROOT/base/'cache'))
    print(out,flush=True)
    plans = list(jobs(out))
    if not plans:
        raise SystemExit('No matching sources')
    missing=[str(p) for _,p,_ in plans if not p.is_file()]
    if missing:
        raise SystemExit('Missing staged sources: '+str(missing[:10]))
    def compile_one(item):
        i,(group,p,flags)=item
        obj=out/('%s-%03d-%s.o'%(group,i,p.stem))
        lang = ['c++','-std=gnu++11','-nostdinc++','-fno-exceptions','-fno-rtti',*cxx_flags] if p.suffix=='.cpp' else ['cc','-std=gnu99']
        cmd=[args.zig,*lang,'-target','x86-freestanding-none','-march=i686',*(['-msse'] if p.name=='aa_media_out.cpp' else ['-mno-sse','-mno-sse2']),
             '-O2','-fPIC','-mstack-alignment=16','-mstackrealign','-fno-strict-aliasing','-fno-stack-protector','-fno-builtin','-fno-sanitize=all','-ffunction-sections',
             '-fdata-sections','-DMBEDTLS_GCM_LARGE_TABLE','-D__QNXNTO__','-D__unix__','-D__LITTLE_ENDIAN__=1','-D_QNX_SOURCE','-Werror=implicit-function-declaration',
             '-ferror-limit=24',*inc(PORT,out/'include'),*flags,'-c',str(p),'-o',str(obj)]
        r=subprocess.run(cmd,capture_output=True)
        log=r.stderr.decode(errors='replace')
        if log:
            obj.with_suffix('.log').write_text(log,encoding='utf8')
        if not r.returncode:
            head=obj.read_bytes()[:20]
            if head[:6]!=b'\x7fELF\x01\x01' or head[16:]!=b'\x01\x00\x03\x00':
                raise ValueError(obj)
        error=next((x.split('error: ')[-1] for x in log.splitlines() if 'error:' in x),'compiler failed')
        return dict(group=group,source=p.as_posix(),obj=obj.name,error=error if r.returncode else '')
    results=[]
    with ThreadPoolExecutor(args.j) as pool:
        for i,row in enumerate(pool.map(compile_one,enumerate(plans)),1):
            results.append(row)
            if i%100==0:print(i,len(plans),flush=True)
    (out/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    groups=defaultdict(list)
    for row in results:
        groups[row['group']].append(row)
    for name,rows in groups.items():
        errors=Counter(r['error'] for r in rows if r['error'])
        print(name,len(rows)-sum(errors.values()),'/',len(rows),errors.most_common(2),flush=True)
        if errors or name not in ('opus','faad','lwip','plist','monocypher','mbedcrypto','mbedtls','mbedx509','libavcodec','libavutil','crypto'):
            continue
        members=[out/r['obj'] for r in rows]
        if name.startswith('libav'):
            members.extend(sorted((DEPS/'ffmpeg-asm').glob(name+'_*.o')))
        archive = out/('libplist-2.0.a' if name == 'plist' else (name if name.startswith('lib') else 'lib'+name)+'.a')
        for start in range(0,len(members),120):
            subprocess.run([args.zig,'ar','rcs',archive,*members[start:start+120]],check=True)
        if check_x86_archive(archive)!=len(members):
            raise ValueError(archive)
    print('Compiled %d/%d translation units. No installer generated.' %
          (sum(not r['error'] for r in results),len(results)))
    return int(any(r['error'] for r in results))


if __name__=='__main__':
    sys.exit(main())
