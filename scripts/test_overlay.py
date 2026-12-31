"""Check the real NBT overlay blit and policy against a pixel reference."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
src = (root/'src/android_auto/decoder/nbt_decoder.c').read_text()

def section(start, end):
    i = src.index(start)
    return src[i:src.index(end, i)]

code = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { W=37,H=19 };
static uint8_t pixels[W*H], reference[W*H], tile[11*7];
static struct { uint8_t *frame; int fw,fh,live,upload,dirty,box_in,vol_in,fps_in,notice_in,cur_in; }
    g_sub = {pixels,W,H,1};
''' + section('static void sub_put(', '/* ---- the touchpad cursor') + r'''
static int hide, g_notice_started, g_sub_failed, settings, drawn, volumes;
static long long clock_ms=1000;
static struct { int ok,pages,page,have; long long text_at; } g_panel;
static struct { int shown; } g_win;
#define PANEL_OFF_FILE 1
#define PANEL_PAGE2_FILE 2
#define F_OK 0
#define say(...) ((void)0)
static int access(int file,int mode){return file==1&&hide?0:-1;}
static long long now_ms(void){return clock_ms;}
static void settings_poll(long long now){settings++;}
static void panel_compose(void){drawn++;g_panel.have=1;}
static void box_take(void){g_sub.box_in=0;g_sub.upload=1;}
static void box_put(void){g_sub.box_in=1;g_sub.upload=1;}
static void sub_commit(void){if(g_sub.upload)clock_ms+=9;g_sub.upload=0;}
static void notice_on_top(void){}
static void vol_policy(long long now){volumes++;}
static int palettes, cursors;
static void cursor_policy(long long now){assert(++cursors==volumes && now==clock_ms);}
static void vol_palette_sync(void){assert(++palettes==volumes);}
''' + section('static void panel_policy(void)\n{', '/* ---- the stability notice') + r'''
int main(void){
    for(int i=0;i<sizeof(tile);i++)tile[i]=i+1;
    for(int y=-8;y<H+2;y++)for(int x=-12;x<W+2;x++){
        for(int pass=0;pass<2;pass++){
            sub_put(x,y,11,7,pass?NULL:tile);
            for(int j=0;j<7;j++)for(int i=0;i<11;i++)
                if(x+i>=0 && x+i<W && y+j>=0 && y+j<H)
                    reference[(y+j)*W+x+i]=pass?0:tile[11*j+i];
            assert(!memcmp(reference,pixels,sizeof(pixels)));
        }
    }
    sub_put(0,0,11,7,tile);assert(g_sub.upload);
    g_sub.upload=0;sub_put(0,0,11,7,tile);assert(g_sub.upload);
    tile[76]++;sub_put(0,0,11,7,tile);assert(g_sub.upload && pixels[6*W+10]==tile[76]);
    g_sub.upload=0;g_sub.live=0;sub_put(0,0,11,7,tile);assert(g_sub.upload);
    g_sub.upload=0;g_panel.ok=1;g_win.shown=1;hide=1;
    panel_policy();assert(drawn==1&&settings==1&&!g_sub.box_in);
    hide=0;panel_policy();assert(drawn==1 && g_sub.box_in && settings==1);
    assert(clock_ms==1009);
    panel_policy();assert(drawn==1&&volumes==3&&palettes==3&&cursors==3);
    hide=1;panel_policy();assert(!g_sub.box_in);
    hide=0;panel_policy();assert(drawn==1&&!g_sub.box_in);
    g_win.shown=0;clock_ms+=1100;hide=0;panel_policy();
    assert(settings==2&&drawn==2);
    g_win.shown=1;panel_policy();assert(drawn==2&&g_sub.box_in);
    puts("Overlay: clipping, unchanged pixels, erase, hidden panel, resume and timing OK");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'overlay.c'
    path.write_text(code)
    exe=path.with_suffix('.exe')
    subprocess.run([os.environ.get('CC','cc'),'-std=gnu99','-O1',path,'-o',exe],check=True)
    subprocess.run([exe],cwd=tmp,check=True)
