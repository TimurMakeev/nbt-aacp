"""Give the universal PyInstaller launcher its own Local Network identity."""
import hashlib
import plistlib
import subprocess
import sys
import uuid
from pathlib import Path

from macholib.MachO import MachO
from macholib.mach_o import LC_UUID


def prepare(app):
    info = app / 'Contents/Info.plist'
    meta = plistlib.loads(info.read_bytes())
    name = meta['CFBundleExecutable']
    exe = app / 'Contents/MacOS' / name
    meta['NSLocalNetworkUsageDescription'] = (
        'Для проверки связи и установки обновления на BMW NBT через кабель Ethernet (ENET).')
    meta['CFBundleIdentifier'] = 'local.nbt.' + name.lower()
    info.write_bytes(plistlib.dumps(meta))

    # PyInstaller copies the bootloader LC_UUID into unrelated app versions.
    # Only update the 16 bytes of LC_UUID, preserving all file offsets.
    data = bytearray(exe.read_bytes())
    digest = hashlib.sha256(data).hexdigest()
    for arch in MachO(str(exe)).headers:
        offset = arch.offset + arch.header._size_
        count = 0
        for load, cmd, _ in arch.commands:
            if load.cmd == LC_UUID:
                if load.cmdsize != 24 or data[offset+8:offset+24] != cmd.uuid:
                    raise ValueError('Invalid LC_UUID')
                key = f'{name}/{digest}/{arch.header.cputype}'
                data[offset+8:offset+24] = uuid.uuid5(uuid.NAMESPACE_URL, key).bytes
                count += 1
            offset += load.cmdsize
        if count != 1:
            raise ValueError('Expected one LC_UUID per architecture')
    exe.write_bytes(data)
    subprocess.run(['codesign', '--force', '--sign', '-', str(app)], check=True)
    subprocess.run(['codesign', '--verify', '--deep', '--strict', '--all-architectures', str(app)], check=True)


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
