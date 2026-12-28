/* cc -std=c99 -Wall test_map_buttons_host.c && ./a.out */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "nbt_map_buttons.h"

static unsigned char pixels[1280*480];
static void draw(int w, int x, int row, int r, int plus, int night)
{
    for (int j=-2*r;j<=2*r;j++)
        for (int i=-2*r;i<=2*r;i++) {
            int stroke=(abs(i)<=r && abs(j)<=1) || (plus && abs(i)<=1 && abs(j)<=r);
            pixels[(row+j)*w+x+i]=(stroke==night ? 220 : 35)+(i*j%6);
        }
}

int main(void)
{
    struct MapTarget t={0};
    for (int w=800;w<=1280;w+=480) for (int night=0;night<=1;night++)
        for (int r=6;r<=14;r++) {
            int x=w-50, upper=140, lower=upper+6*r;
            memset(pixels,130,sizeof(pixels));
            assert(!map_buttons(pixels,w,480,&t));
            draw(w,x,upper,r,1,night);
            assert(!map_buttons(pixels,w,480,&t));
            draw(w,x,lower,r,1,night);
            assert(!map_buttons(pixels,w,480,&t));
            draw(w,x,lower,r,0,night);
            assert(map_buttons(pixels,w,480,&t));
            assert(abs(t.x-x)<=1 && abs(t.plus-upper)<=1 && abs(t.minus-lower)<=1);
            draw(w,x,upper,r,0,night);
            assert(!map_buttons(pixels,w,480,&t));
        }
    for (int i=0;i<20;i++) {
        for (size_t j=0;j<sizeof(pixels);j++) pixels[j]=rand()&255;
        assert(!map_buttons(pixels,1280,480,&t));
    }
    puts("Map button pairs, both themes, two widths and negative frames OK");
}
