"""Check the exact CarPlay media format mask offered with each Wi-Fi preference."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
src = (root/'src/carplay/cp_airplay.c').read_text()
defines = ''.join(line+'\n' for line in src.splitlines() if line.startswith('#define F_W_MEDIA_'))
start = src.rindex('        if (w) {', 0, src.index('format(list, 102, "media"'))
body = src[start:src.index('\n        }',start)+10]
code = r'''
#include <assert.h>
#include <string.h>
#include <unistd.h>
#include <stdio.h>
#define OEM_DIR ""
static unsigned long long offer;
static void format(int list,int stream,const char* type,unsigned long long mask,int input){
    assert(stream==102 && !strcmp(type,"media") && input==0);
    offer=mask;
}
''' + defines + '''
static unsigned long long formats(int w){
    int list=0;
    offer=0;
''' + body + '''
    return offer;
}
int main(void){
    assert(formats(0)==0 && formats(1)==0xc00000ULL);
    assert(fclose(fopen("carplay.alac","w"))==0);
    assert(formats(0)==0);
#ifdef CP_ALT
    assert(formats(1)==0xd40000ULL);
#else
    assert(formats(1)==0xc00000ULL);
#endif
    assert(unlink("carplay.alac")==0 && formats(1)==0xc00000ULL);
}
'''
with tempfile.TemporaryDirectory() as work:
    Path(work,'offer.c').write_text(code)
    for flags in ([], ['-DCP_ALT']):
        subprocess.run([os.environ.get('CC','cc'),*flags,'offer.c','-o','offer'],cwd=work,check=True)
        subprocess.run(['./offer'],cwd=work,check=True)
print('Wireless CarPlay music: AAC by default, AAC + ALAC on opt-in with a decoder, AAC after reset.')
