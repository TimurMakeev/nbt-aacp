/* SPDX-License-Identifier: GPL-3.0-only */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <assert.h>
enum { NOTICE_BG=1, NOTICE_EDGE=2, NOTICE_CORNER=3 };
#define say(...) ((void)0)
static long long now_ms(void){return 0;}
#include "../src/android_auto/decoder/nbt_notice.h"
int main(int argc, char **argv) {
    assert(notice_font_load(argc>1 ? argv[1] : "src/android_auto/decoder/nbt_notice.font")==0);
    const char* text="АЯаяЁё";
    const int expected[]={95,126,127,158,159,160};
    for(int i=0;i<6;i++)assert(notice_next(&text)==expected[i]);
    assert(!*text);
    for(int look=0;look<=1;look++)for(int width=800;width<=1280;width+=480)
        for(int state=NOTICE_CHECKING;state<=NOTICE_VALIDATED;state++) {
            g_notice.state=state;
            for(int t=120;t>=0;t-=10){
                g_notice.secs=t;
                assert(notice_draw(look,width,480)==0);
                assert(g_notice.w<=width && g_notice.x>=0);
                int ink[3]={0};
                for(int y=0;y<g_notice.h;y++)for(int x=0;x<g_notice.w;x++)
                    if(g_notice.ink[y*g_notice.w+x]){
                        assert(x>=20 && x<g_notice.w-20);
                        int row=(y-NOTICE_PAD_Y)/(g_notice.font_h+NOTICE_GAP);
                        assert(row>=0 && row<3);
                        ink[row]++;
                    }
                assert(ink[0]>500 && ink[1]>500 && ink[2]>500);
            }
        }
    notice_free();
    puts("Russian notice: two states, both backgrounds, 800 and 1280 OK");
}
