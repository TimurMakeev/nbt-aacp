"""Production FIFO parser, surface handoff and NV12 conversion with host stand-ins."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import sys
import tempfile

src = Path(__file__).resolve().parents[1]/'src/android_auto/decoder'
code = (src/'nbt_decoder.c').read_text()

def section(a, b):
    start = code.index(a)
    return code[start:code.index(b, start)]

harness = r'''
#include <assert.h>
#include <stdio.h>
#include <errno.h>
#ifdef _WIN32
#include <io.h>
#include <winsock2.h>
#else
#include <sys/select.h>
#endif
#include "nbt_sn_readback.h"
#define AV_INPUT_BUFFER_PADDING_SIZE 32
#define say(...) ((void)0)
static int g_quit;
static void connection_picture(int value){assert(value==1);}
static struct {int bench;} g_opt={1};
static struct {unsigned long errors,total;} g_stat;
static struct {long long last_picture,last_alive;int stale_said;} g_win;
static long long now_ms(void){return 1234;}
static void window_policy(void){}
static int g_side;
static int side_camera(void){return g_side==1;}
#define unlink(path) ((void)0)
static void stats_maybe(void){}
static unsigned chunk;
static ssize_t input_read(int fd,void *dst,size_t cap){
    return fread(dst,1,cap<chunk?cap:chunk,stdin);
}
#define read input_read
static void decode(uint8_t *p,size_t n);
''' + section('enum { INPUT_SIZE =','static void mark_out') + r'''
static void decode(uint8_t *p,size_t n){
    memset(p+n,0,AV_INPUT_BUFFER_PADDING_SIZE);
    assert(n && fwrite(p,1,n,stdout)==n);
    ++g_stat.total;
    assert(p==g_au);
}
static unsigned marked;
static void sn_post(const void*f,const uint8_t*p,size_t n){
    if(p){assert(n==7 && p[4]==0x65 && p[6]==0x75);marked++;}
}
''' + section('static void mark_out', '/* ---- the boot picture') + r'''
#undef read
enum {HW_HANDLES=20, AV_PIX_FMT_VDPAU=1,AV_PIX_FMT_YUV420P,AV_PIX_FMT_YUVJ420P};
typedef struct {int format,width,height,linesize[3];uint8_t *data[4];} AVFrame;
static AVFrame frames[4], *g_frame;
static void av_frame_unref(AVFrame* f){memset(f,0,sizeof(*f));}
static int av_frame_ref(AVFrame* dst,const AVFrame* src){*dst=*src;return 0;}
struct picture {AVFrame *hw;void *surface;unsigned long number;uint8_t *y,*uv;};
static struct {int writing,showing,newest;struct picture pic[3];} g_box;
static struct {void *surf[HW_HANDLES+1];} g_hw;
static struct {int ready,w,h;} g_car={1,1280,480};
static int shown_rows(int h){return h;}
static int car_stream(int w,int h){abort();}
static void post_picture(int w,int h){
    assert(w==1280 && h==480);
    int slot=g_box.writing;
    g_box.writing=g_box.newest;
    g_box.newest=slot;
}
''' + section('static void to_nv12(', 'static void picture_out(const AVFrame* f);') + section('static void picture_out(const AVFrame* f)\n{','/* ---- Annex B') + r'''
static void buffers(void){
    g_opt.bench=0;
    g_frame=frames+3;
    for(int i=0;i<3;i++)g_box.pic[i].hw=frames+i;
    g_box.showing=2;g_box.newest=1;
    g_hw.surf[1]=frames;
    for(int i=0;i<4096;i++){
        AVFrame *f=g_frame,*on_screen=g_box.pic[g_box.showing].hw;
        f->width=1280;f->height=480;f->format=AV_PIX_FMT_VDPAU;
        f->data[3]=(uint8_t*)(intptr_t)1;
        picture_out(f);
        assert(g_box.pic[g_box.newest].hw!=f && g_box.pic[g_box.showing].hw==on_screen);
        assert(!memcmp(g_box.pic[g_box.newest].hw,f,sizeof(*f)));
        for(int j=0;j<3;j++)assert(g_box.pic[j].hw!=g_frame);
        if(i%3){int old=g_box.showing;g_box.showing=g_box.newest;g_box.newest=old;}
    }
    uint8_t y[60],u[15],v[15],luma[48],uv[24];
    struct picture pic={0};pic.y=luma;pic.uv=uv;
    for(int i=0;i<60;i++)y[i]=i;
    for(int i=0;i<15;i++){u[i]=i;v[i]=99-i;}
    for(int pitch=8;pitch<=10;pitch+=2){
        g_car.w=8;
        AVFrame f={AV_PIX_FMT_YUV420P,8,6,{pitch,5,5},{y,u,v}};
        to_nv12(&f,&pic);
        for(int i=0;i<6;i++)assert(!memcmp(luma+8*i,y+i*pitch,8));
        for(int i=0;i<12;i++){
            int at=i/4*5+i%4;
            assert(uv[2*i]==u[at] && uv[2*i+1]==v[at]);
        }
    }
}
int main(int argc,char **argv){
#ifdef _WIN32
    _setmode(0,_O_BINARY);_setmode(1,_O_BINARY);
#endif
    assert(argc==2);
    chunk=atoi(argv[1]);
    assert(read_session(0)==0);
    fprintf(stderr,"%lu %u %lld\n",g_stat.total,marked,g_win.last_alive);
    buffers();
}
'''

def main():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'parser.c'
        path.write_text(harness)
        exe=path.with_suffix('.exe' if os.name=='nt' else '')
        flags=['-fsanitize=address,undefined','-fno-omit-frame-pointer'] if os.getenv('NBT_SANITIZE') else []
        subprocess.run([os.environ.get('CC','cc'),'-std=gnu99','-O2',*flags,'-I',src,path,'-o',exe],check=True)
        def run(data,chunk):
            proc=subprocess.run([exe,str(chunk)],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            assert not proc.returncode and b'error' not in proc.stderr.lower(),proc.stderr[-1500:]
            return proc.stdout,list(map(int,proc.stderr.split()))
        sc=b'\0\0\0\1'
        aud=sc+b'\x09\xf0'
        head=sc+b'\x67\x80'+sc+b'\x68\xff'
        a=sc+b'\x65\x80\x88'+b'\0\0\1\x41\x40\x77'
        b=sc+b'\x41\x80\x92'
        mark=sc+b'\x1f'+sc+b'\x65\x80\x75'+aud
        data=head+a+aud+sc+b'\x0c'+b+aud+mark+b+aud
        for n in [*range(1,len(data)+1),1024]:
            out,(count,marked,alive)=run(data,n)
            assert (out,count,marked,alive)==(head+a+aud+b+aud+b,3,1,1234),(n,out,count,marked,alive)
        big=sc+b'\x65\x80'+b'\x77'*((1<<20)-6-len(aud))
        assert run(big+aud,1<<20)==(big,[1,0,0])
        assert run(big+aud,4096)[0]==big
        # Run through multiple compactions with non-aligned reads.
        pieces=(head+a+aud+b+aud)*52000
        full=pieces[:-len(aud)]
        for n in [4093,65536,1<<20]:
            out,stats=run(pieces,n)
            assert out==full and stats[0]==104000,stats
        print('FIFO chunks, padding, 1 MiB boundary, marked frames, 4096 hardware frame references and NV12 OK')
        if len(sys.argv)>1:
            ff=sys.argv[1]
            raw=subprocess.check_output([ff,'-v','error','-f','lavfi','-i','testsrc2=size=1280x480:rate=30',
                '-frames:v','90','-c:v','libx264','-bf','0','-g','30','-x264-params','aud=1:slices=4','-f','h264','-'])
            def hashes(video):
                out=subprocess.check_output([ff,'-v','error','-xerror','-f','h264','-i','-','-f','framemd5','-'],input=video)
                return [line for line in out.splitlines() if not line.startswith(b'#')]
            expected=hashes(raw)
            assert len(expected)==90
            for n in [4096,65536,1<<20]:
                out,stats=run(raw,n)
                assert stats[0]==90 and out==raw and hashes(out)==expected,stats
                print('read',n,'frames, marked, alive:',stats[:3])
if __name__=='__main__':
    main()
