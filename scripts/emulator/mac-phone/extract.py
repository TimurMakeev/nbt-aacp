import sys,struct
from pathlib import Path
src, = Path(sys.argv[1]).glob('outputs/NBT * USB Русский 1.4.5.app/Contents/Resources/graphics-bridge/nbt-bridge.ifs')
data=src.read_bytes()
assert data[:8]==b'imagefs\x06'
size,end,pos=struct.unpack_from('<III',data,8)
assert size==len(data)
while pos+4<end:
 n=struct.unpack_from('<H',data,pos)[0]
 assert n>0
 if n>32 and data[pos+32:pos+n].split(b'\0')[0]==b'libnbt_graphics_controller.so':
  start,length=struct.unpack_from('<II',data,pos+24)
  result=data[start:start+length]
  assert len(result)==length and result[:4]==b'\x7fELF'
  dest=Path('libnbt_graphics_controller.so')
  if dest.exists():assert dest.read_bytes()==result
  else: dest.write_bytes(result)
  break
 pos+=n
else:raise RuntimeError('No matching bridge')
