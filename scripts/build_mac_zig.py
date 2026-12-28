"""Rebuild the video and native UI components and localize the pinned upstream Mac kit."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BUILD = '176.2'
VERSION = f'2026.12.27.{BUILD}-93818d72'
NAME = 'NBT-AndroidAuto-Installer-176-93818d72-python'
DIGEST = 'c3821266b6c0ed56a2bab564c028a413f33e0a5d7a9d84b6a8bd93f0b61c1cbd'
ARTIFACT = 'repos/valinet/nbt-aacp/actions/artifacts/17979984341/zip'
# test/waze-miles branched before the native service, Wi-Fi and 6WB fixes.
STABLE_NAME = 'NBT-AndroidAuto-Installer-2026.12.27.174-f564d09d-python'
STABLE_DIGEST = '3705e41507d7f0ba7d6106dfa90c798afbf41fa2316fac969eb04b87eed92512'
STABLE_URL = f'https://github.com/valinet/nbt-aacp/releases/download/v2026.12.27.174-f564d09d/{STABLE_NAME}.zip'
APP = f'NBT-AACP-{BUILD}'
PY = sys.executable


def run(*cmd, **kwargs):
    subprocess.run(cmd, check=True, **kwargs)


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify prerequisites without downloading')
    parser.add_argument('--imports', action='store_true', help='Use verified import indexes instead of device libraries other than libc')
    args = parser.parse_args()
    indexed = args.imports or os.getenv('NBT_RU20_IMPORTS') == '1'
    if sys.platform != 'darwin' or subprocess.check_output(['zig','version']).strip()!=b'0.15.2':
        sys.exit('Requires macOS and Zig 0.15.2 (see BUILD.ru.md)')
    import elftools, PyInstaller, tkinter, paramiko, _cffi_backend, _tkinter
    if not (3,4) <= tuple(map(int,paramiko.__version__.split('.')[:2])) < (4,):
        sys.exit('Use paramiko>=3.4,<4')
    for binary in (Path(PY).resolve(), _cffi_backend.__file__, _tkinter.__file__):
        if set(subprocess.check_output(['lipo','-archs',binary]).split()) != {b'x86_64',b'arm64'}:
            sys.exit(f'Use universal2 Python and dependencies: {binary}')
    required = ['local/emu6/lib/libc.so.3'] + ['build/deps/'+p for p in
        ('reference','ffmpeg','ffmpeg-config/objects.txt','lwip','monocypher','opus','faad2','mbedtls-3.6.7')]
    required.extend(str(Path(os.environ.get('NBT_ZLIB_HEADERS','local/zlib'))/n) for n in ('zlib.h','zconf.h'))
    if not indexed:
        required += ['local/emu6/lib/libcpp-ne.so.4','local/hmi-libs/libAppFramework.A.so',
                     'local/hmi-libs/libCoreFramework.A.so','local/psdz-nbt/libz.so.2']
        required += ['local/emu6/lib/libm.so.2','local/emu6/lib/libsocket.so.3','local/psdz-nbt/libusbdi.so.2']
    missing = [p for p in required if not Path(p).exists()]
    if not any(Path('build/deps/ffmpeg-asm').glob('libavcodec_*.o')):
        missing.append('build/deps/ffmpeg-asm')
    if missing:
        sys.exit('Missing files (see BUILD.ru.md): '+', '.join(missing))
    print('NBT AACP prerequisites OK. Link mode:', 'import indexes' if indexed else 'device libraries',flush=True)
    run(PY,'-B','scripts/check_ru.py')
    for name, digest in ((NAME, DIGEST), (STABLE_NAME, STABLE_DIGEST)):
        kit = ROOT / 'build' / (name + '.zip')
        if not kit.exists():
            if args.check:
                print('Not cached:', kit)
                continue
            with tempfile.TemporaryDirectory(dir='build') as temp:
                path = Path(temp) / kit.name
                if name == NAME:
                    # GitHub Actions wraps the installer ZIP in a second ZIP.
                    if not shutil.which('gh'):
                        sys.exit(f'Provide {kit} or install and authenticate GitHub CLI')
                    with tempfile.TemporaryFile() as wrapper:
                        run('gh', 'api', ARTIFACT, stdout=wrapper)
                        with zipfile.ZipFile(wrapper) as z:
                            path.write_bytes(z.read(kit.name))
                else:
                    run('curl','-fLsS','--retry','2','--proto','=https','--proto-redir','=https',STABLE_URL,'-o',path)
                if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                    sys.exit(f'Wrong SHA-256: {path.name}')
                path.replace(kit)
        if hashlib.sha256(kit.read_bytes()).hexdigest() != digest:
            sys.exit(f'Wrong SHA-256: {kit}')
    if args.check:
        return
    work=Path(tempfile.mkdtemp(dir=ROOT/'build',prefix='nbt-'))
    print(work,flush=True)
    with zipfile.ZipFile(ROOT / 'build' / (NAME + '.zip')) as z:
        z.extractall(work)
    with (work/'compile.log').open('w') as log:
        run(PY,'-B','scripts/zig_nbt_build.py',stdout=log)
    obj=Path((work/'compile.log').read_text().splitlines()[0])
    run(PY,'-B','scripts/zig_nbt/link_tests.py',obj,*(['--imports'] if indexed else []))
    run(PY,'-B','src/idrive/make_aa_entry_resources.py',work/'res')
    run(PY,'-B','scripts/package_nbt.py',work/NAME,obj,work)
    package=work/'package'
    run(PY,'-B',package/'test_installer_guard.py')
    run(PY,'-m','PyInstaller','--target-architecture','universal2','--windowed','--onedir',
        '--name',APP,'--add-data',str(package/'payload')+':payload','--specpath','build',
        package/'nbt_aa_installer.py',cwd=work)
    app=work/'dist'/(APP+'.app')
    run(PY,'-B','scripts/mac_bundle.py',app)
    run(app/'Contents/MacOS'/APP,'--cli','install','--method','usb','--drive',work,'--dry-run')
    archive=work/f'{APP}-macOS-Universal.zip'
    run('ditto','-c','-k','--keepParent','--sequesterRsrc',app,archive)
    print(archive)


if __name__ == '__main__':
    main()
