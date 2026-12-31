"""Link and audit NBT video, Android Auto, HMI, controller and web components."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
import subprocess
from elftools.elf.elffile import ELFFile
from link_runtime import index_runtime
import imports22

USB_HASH = 'd24b193de5bb90ced833c013d270f3f549b8e0f0cf1790202bfc9392299c5ac1'


def check(binary, shared):
    with binary.open('rb') as f:
        elf=ELFFile(f)
        if elf['e_machine']!='EM_386' or elf.elfclass!=32 or elf['e_type']!=('ET_DYN' if shared else 'ET_EXEC'):
            raise ValueError('Wrong target: '+binary.name)
        interp=[s.get_interp_name() for s in elf.iter_segments() if s['p_type']=='PT_INTERP']
        if interp != ([] if shared else ['/usr/lib/ldqnx.so.2']):
            raise ValueError('Wrong interpreter: '+binary.name)
        dyn=next(s for s in elf.iter_segments() if s['p_type']=='PT_DYNAMIC')
        deps={t.needed for t in dyn.iter_tags('DT_NEEDED')}
        allowed = {'libc.so.3','libm.so.2','libsocket.so.3','libcpp-ne.so.4','libusbdi.so.2'}
        if binary.name == 'nbt_remote':
            if 'libz.so.2' not in deps:
                raise ValueError('Missing QNX zlib')
            allowed.add('libz.so.2')
        if binary.name in ('libNbtAndroidAuto.so', 'libNbtAndroidAutoMain.so'):
            symbols = list(elf.get_section_by_name('.dynsym').iter_symbols())
            if not any(s.name == 'pluginAppInfo' and s['st_size'] == 20 and
                       s['st_shndx'] != 'SHN_UNDEF' for s in symbols):
                raise ValueError('Missing iDrive plugin export')
            frameworks = {'libAppFramework.A.so', 'libCoreFramework.A.so'}
            if not frameworks <= deps:
                raise ValueError('Missing BMW framework')
            allowed |= frameworks
        if 'libc.so.3' not in deps or deps - allowed:
            raise ValueError(f'Unexpected runtime libraries {deps}')
    print(binary.name,sorted(deps),hashlib.sha256(binary.read_bytes()).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--zig',default='zig')
    parser.add_argument('--imports',action='store_true',help='Use link-only indexes')
    args=parser.parse_args()
    base=Path('build/zig-nbt').resolve()
    work=args.folder.resolve()
    if work.parent!=base:
        raise SystemExit('Use the output directory from scripts/zig_nbt_build.py')
    os.environ['ZIG_GLOBAL_CACHE_DIR']=str(base/'cache')
    libs=Path('local/emu6/lib')
    out = work/'programs'
    records=json.loads((work/'results.json').read_text(encoding='utf-8'))
    if any(r['error'] or Path(r['source']).stem.endswith('_test') for r in records):
        parser.error('Incomplete device build or unexpected test object')
    out.mkdir()
    def obj(name):
        found=[row['obj'] for row in records if Path(row['source']).stem==name and not row['error']]
        if len(found)!=1:
            raise ValueError('Missing or ambiguous compiled input: '+name)
        return work/found[0]
    def group(name):
        rows = [r for r in records if r['group'] == name]
        if not rows or any(r['error'] for r in rows):
            raise ValueError('Missing or incomplete source group: '+name)
        return [work/r['obj'] for r in rows]
    def run(*cmd):
        subprocess.run([args.zig,*cmd],check=True)
    libc = work / 'libc.so.3'
    if not libc.exists():
        index_runtime(libs/'libc.so.3',libc)
    use_index = args.imports
    if use_index:
        libs=work/'import-index'
        imports22.prepare(libs)
    def link(name, *inputs, shared=False):
        target=out/name
        flags=['-shared','-soname',name] if shared else [
            '-e','_start','--image-base=0x08048000','--dynamic-linker=/usr/lib/ldqnx.so.2',obj('start_i386'),obj('moddi3')]
        run('ld.lld','-m','elf_i386','-s','--gc-sections','--no-undefined','--hash-style=sysv','-z','norelro',
            '--no-rosegment',*flags,*inputs,'--as-needed',libs/'libm.so.2',libc,'-o',target)
        check(target,shared)
    usb = libs/'libusbdi.so.2' if use_index else Path('local/psdz-nbt/libusbdi.so.2')
    def carplay():
        if not use_index and hashlib.sha256(usb.read_bytes()).hexdigest() != USB_HASH:
            raise ValueError('USB library mismatch')
        libs_cp = ['lwip','monocypher','opus','faad','avcodec','avutil','mbedtls','mbedx509','mbedcrypto']
        objects = group('carplay')
        if any('mirror' in path.name for path in objects):
            raise ValueError('Recompile the NBT CarPlay group without mirroring')
        link('nbt_carplay',*group('carplay-pipe'),*objects,
             *(work/('lib'+lib+'.a') for lib in libs_cp),usb,libs/'libsocket.so.3')
        _, imports, _ = imports22.metadata(out/'nbt_carplay')
        if 'spawn' not in imports or imports & {'fork', 'vfork', 'popen'}:
            raise ValueError('CarPlay USB must use QNX spawn after starting threads')
        data = (out/'nbt_carplay').read_bytes()
        if b'videoPlayback negotiated' in data or any(
                token in data for token in (b'--mirror', b'_raop._tcp.local', b'airplay-mirror.on')):
            raise ValueError('Unexpected CarPlay feature set')
        if b'--video-selftest' in data:
            raise ValueError('Unexpected emulator self-test in nbt_carplay')
    carplay()
    link('native_service',obj('nbt_native_service'),*group('service-pipe'))
    link('nbt_decoder',obj('nbt_decoder'),work/'libavcodec.a',work/'libavutil.a')
    hmi = libs if use_index else Path('local/hmi-libs')
    link('libNbtAndroidAutoMain.so',obj('aa_entry_plugin'),obj('plugin_lifetime'),'--fini=nbt_plugin_fini',
         hmi/'libAppFramework.A.so',hmi/'libCoreFramework.A.so',libs/'libcpp-ne.so.4',shared=True)
    cpp = ['--defsym=main=_Z4mainiPPc',obj('cxx_runtime'), libs/'libcpp-ne.so.4']
    link('nbt_knob',obj('nbt_knob'),obj('dsi_client'),obj('client'),obj('ccs_input'),*cpp)
    tls = [work/('lib'+lib+'.a') for lib in ('mbedtls','mbedx509','mbedcrypto')]
    net = [usb,libs/'libsocket.so.3']
    link('oneplus_native',*group('android'),*group('aa-core'),obj('sys_arch'),
         *[p for p in group('carplay') if p.stem.endswith('-wifi_link')],
         work/'liblwip.a',*tls,*net,*cpp[1:])
    zlib = libs/'libz.so.2' if use_index else Path('local/psdz-nbt/libz.so.2')
    if not use_index and hashlib.sha256(zlib.read_bytes()).hexdigest() != 'b7a3aa5ccf9d58d735f8b47633cbe1d734faf96e4bf811ee1932853137b999e0':
        raise ValueError('Incorrect zlib for NBT')
    link('nbt_remote',obj('nbt_remote'),obj('dsi_client'),obj('client'),*cpp,*tls,libs/'libsocket.so.3',zlib)
    imports22.audit(out)
if __name__=='__main__':main()
