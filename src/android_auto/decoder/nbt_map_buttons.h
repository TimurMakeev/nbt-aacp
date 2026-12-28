#ifndef NBT_MAP_BUTTONS_H
#define NBT_MAP_BUTTONS_H
#include "../../map_state.h"

/* Candidate horizontal strokes in the right quarter of a full-screen map.
 * Sample both axes and the surrounding button face. In either theme the
 * two strokes must have the same polarity, size and centre column. */
static int map_glyph(const unsigned char* y, int w, int x, int row, int r, int plus, int polarity)
{
    const unsigned char* p = y + row*w + x;
    const int ink = *p;
    const int bg = p[-r-3];
    if ((ink-bg)*polarity < 85) return 0;
    for (int j=-3; j<=3; ++j) {
        for (int i=-3; i<=3; ++i) {
            int v = p[(j*r/2)*w + i*r/2];
            int stroke = (!j && i>=-1 && i<=1) || (plus && !i && j>=-1 && j<=1);
            if ((i==2 || i==-2) && !j) continue; /* anti-aliased ends */
            if ((j==2 || j==-2) && !i && plus) continue;
            if (stroke ? (v-bg)*polarity < 65 : (v-bg > 45 || bg-v > 45)) return 0;
        }
    }
    return 1;
}

static int map_buttons(const unsigned char* y, int w, int h, struct MapTarget* t)
{
    if (!y || w<480 || w>4096 || h<240 || h>2048) return 0;
    int found=0;
    for (int row=h/9; row<h*4/5; ++row) {
        const unsigned char* line=y+row*w;
        for (int a=w*3/4; a<w-16; ++a) {
            int edge=line[a]-line[a-2];
            if (edge>-85 && edge<85) continue;
            int sign=edge>0 ? 1 : -1;
            int b=a+1;
            while (b<w && b-a<=40 && (line[b]-line[a-2])*sign>60) ++b;
            int r=(b-a)/2, x=(a+b-1)/2;
            if (r<5 || r>20 || x+2*r>=w || row<2*r || row+2*r>=h ||
                !map_glyph(y,w,x,row,r,1,sign)) continue;
            for (int m=row+4*r; m<=row+11*r && m+2*r<h; ++m) {
                if (!map_glyph(y,w,x,m,r,0,sign)) continue;
                if (found && (abs(t->x-x)>3 || abs(t->plus-row)>5 || abs(t->minus-m)>5))
                    return 0; /* ambiguous pairs */
                if (!found) {
                    t->x=x; t->plus=row; t->minus=m; t->w=w; t->h=h;
                    found=1;
                }
                break;
            }
        }
    }
    return found;
}
#endif
