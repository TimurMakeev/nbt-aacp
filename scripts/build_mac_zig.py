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
BUILD = '218.1'
VERSION = f'2026.12.31.{BUILD}-409113f3'
NAME = 'NBT-AndroidAuto-Installer-218-409113f3-python'
DIGEST = '58b248cdfe3dc5bd344d147a421d890f7cc51d32108a9d5231e019e53ae38b30'
ARTIFACT = 'repos/valinet/nbt-aacp/actions/artifacts/18336483561/zip'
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
    for name, digest, artifact in [(NAME, DIGEST, ARTIFACT)]:
        kit = ROOT / 'build' / (name + '.zip')
        if not kit.exists():
            if args.check:
                print('Not cached:', kit)
                continue
            if not shutil.which('gh'):
                sys.exit(f'Provide {kit} or install and authenticate GitHub CLI')
            with tempfile.TemporaryFile() as wrapper:
                run('gh', 'api', artifact, stdout=wrapper)
                with zipfile.ZipFile(wrapper) as z:
                    data = z.read(kit.name)
            if hashlib.sha256(data).hexdigest() != digest:
                sys.exit(f'Wrong SHA-256: {kit.name}')
            kit.write_bytes(data)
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
    if indexed:
        run('bash','scripts/build_camera_cluster.sh',obj,work/NAME/'payload/slot/nbt_cluster')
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
