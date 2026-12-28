"""RU.26 import list based on RU.24 and the official #169 binaries.
RU.26 uses spawn and strrchr from the local libc.so.3, both already used by other RU.25 programs.
The Zig build uses libm cos for aa_heading.h, also imported by the #169 decoder.
RU.24 also uses the UTF-16 updateModel overload exported by libAppFramework.A.so.
Only symbol names are kept here. Link-only indexes must never enter a payload.
"""
import io,json,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
reference=json.loads(Path(__file__).with_name('imports22.json').read_text())

def metadata(p):
    elf=ELFFile(io.BytesIO(p.read_bytes()))
    if elf['e_machine']!='EM_386' or elf.elfclass!=32: raise ValueError(p)
    d=next(x for x in elf.iter_segments() if x['p_type']=='PT_DYNAMIC')
    return ({t.needed for t in d.iter_tags('DT_NEEDED')},
            {s.name for s in d.iter_symbols() if s.name and s['st_shndx']=='SHN_UNDEF'},
            {s.name for s in d.iter_symbols() if s['st_shndx']!='SHN_UNDEF'})
def prepare(dest):
    libs={n:set(names) for n,names in reference['interfaces'].items()}
    dest.mkdir(exist_ok=True,parents=True)
    for lib,names in libs.items():
        if not names:raise ValueError(lib)
        src=dest/(lib+'.s')
        src.write_text('.text\n'+''.join('.globl {0}\n.type {0},@function\n{0}:\nud2\n'.format(n) for n in sorted(names)))
        subprocess.run(['zig','cc','-target','x86-freestanding-none','-c',src,'-o',src.with_suffix('.o')],check=True)
        subprocess.run(['zig','ld.lld','-m','elf_i386','-shared','-soname',lib,src.with_suffix('.o'),'-o',dest/lib],check=True)
        if metadata(dest/lib)[2]!=names:raise ValueError(lib)
    return libs


def audit(folder):
    count=0
    for name,expected in reference['programs'].items():
        deps,symbols,_=metadata(folder/name)
        unknown=symbols-set(expected['symbols'])
        if deps!=set(expected['libraries']) or unknown:
            raise ValueError((name,deps,unknown))
        count+=len(symbols)
    print(f'Checked {count} dynamic imports across six programs')
