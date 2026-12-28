/* cc -std=c99 test_yandex_camera_host.c -lm && ./a.out */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "nbt_yandex_camera.h"

static uint8_t frame[480][1296];
static void card(int width, int icon, const char *text, int metres, int font)
{
    memset(frame, 55, sizeof frame);
    int x0 = width*72/100;
    for (int j=-23; j<=23; ++j)
        for (int i=-23; i<=23; ++i) {
            int d = i*i+j*j;
            if (icon && d<=400) frame[425+j][x0+i] = 235;
            if (icon == 1 && ((abs(i)<=13 && abs(j)<=9) || (abs(i)<=5 && j>=-12 && j<0)))
                frame[425+j][x0+i] = d<=42 && d>12 ? 235 : 20;
        }
    int x = width*95/100;
    if (metres) {
        for (int j=0; j<16; ++j)
            for (int i=0; i<16; ++i)
                if (i<3 || i>=13 || abs(j-(8-abs(i-8))*3/2)<2) frame[421+j][x+i] = 235;
    }
    x -= 6 + (int)strlen(text)*19;
    while (*text) {
        const signed char *digit = sn_digit[font*10+*text++-'0'];
        for (int j=0; j<24; ++j)
            for (int i=0; i<16; ++i)
                if (digit[(j/2)*8+i/2]>0) frame[413+j][x+i] = 235;
        x+=19;
    }
}
int main(void)
{
    const char* values[] = {"5","30","50","80","100","150","240","350","650","999"};
    for (int width=800; width<=1280; width+=480) {
        for (int f=0; f<8; ++f)
            for (int k=0; k<10; ++k) {
                card(width,1,values[k],1,f);
                int n=yc_read(&frame[0][0],1296,width,480);
                assert(n==atoi(values[k]));
            }
        for (int i=0; i<5; ++i) {
            card(width,i==0?0:i==1?2:1,i==3?"015":i==4?"1000":"50",i!=2,0);
            assert(!yc_read(&frame[0][0],1296,width,480));
        }
    }
    return 0;
}
