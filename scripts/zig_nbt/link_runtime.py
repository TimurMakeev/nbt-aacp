"""Give LLD a local section index for an ELF32 DSO whose exports only have PT_DYNAMIC metadata."""
from pathlib import Path
import struct
import sys
import io
from elftools.elf.elffile import ELFFile


def index_runtime(source, dest):
    data = source.read_bytes()
    elf = ELFFile(io.BytesIO(data))
    if (elf.elfclass, elf.little_endian, elf['e_type'], elf['e_machine']) != (32, True, 'ET_DYN', 'EM_386'):
        raise ValueError('Expected an i386 shared library')
    dyn = next(s for s in elf.iter_segments() if s['p_type'] == 'PT_DYNAMIC')
    fields = {t.entry.d_tag: t.entry.d_val for t in dyn.iter_tags()}
    if fields['DT_SYMENT'] != 16 or elf.get_section_by_name('.dynsym'):
        raise ValueError('Expected stripped ELF32 metadata')
    strings = bytearray(b'\0')
    sections = [bytes(40)]
    def add(name, kind, flags, address, offset, length, link=0, info=0, alignment=4, stride=0):
        sections.append(struct.pack('<10I',len(strings),kind,flags,address,offset,length,link,info,alignment,stride))
        strings.extend(name.encode()+b'\0')
    def at(address):
        return next(elf.address_offsets(address))
    syms = list(dyn.iter_symbols())
    strtab, symtab = fields['DT_STRTAB'], fields['DT_SYMTAB']
    add('.dynstr',3,2,strtab,at(strtab),fields['DT_STRSZ'],alignment=1)
    add('.dynsym',11,2,symtab,at(symtab),16*len(syms),1,1,4,16)
    add('.dynamic',6,3,dyn['p_vaddr'],dyn['p_offset'],dyn['p_filesz'],1,0,4,8)
    # Keep the original section numbers of exported symbols. Only their
    # dynamic values are used. No symbol definitions are added or changed.
    for index in range(4,1+max(s['st_shndx'] for s in syms if isinstance(s['st_shndx'],int))):
        group = [s for s in syms if s['st_shndx'] == index]
        if not group:
            sections.append(bytes(40))
            continue
        lo = min(s['st_value'] for s in group)
        hi = max(s['st_value']+s['st_size'] for s in group)
        offset = next(elf.address_offsets(lo),None)
        flags = 6 if any(s['st_info']['type']=='STT_FUNC' for s in group) else 3
        add('.exports%d'%index,8 if offset is None else 1,flags,lo,offset or 0,hi-lo,alignment=1)
    add('.shstrtab',3,0,0,len(data),len(strings)+len('.shstrtab')+1,alignment=1)
    image = bytearray(data) + strings
    image.extend(bytes(-len(image)%4))
    struct.pack_into('<I',image,32,len(image))
    struct.pack_into('<HHH',image,46,40,len(sections),len(sections)-1)
    image.extend(b''.join(sections))
    result=ELFFile(io.BytesIO(image)).get_section_by_name('.dynsym')
    if [(s.name,s.entry) for s in result.iter_symbols()] != [(s.name,s.entry) for s in syms]:
        raise ValueError('Export verification failed')
    with dest.open('xb') as f:
        f.write(image)
    print(source.name, len(syms),'verified symbols, link-only copy',dest)


if __name__ == '__main__':
    index_runtime(Path(sys.argv[1]),Path(sys.argv[2]))
