/* Dashboard camera card. Read only the lower right of the decoded luma plane.
 * Keep these metres separate from the route's turn distance and Waze's limit. */
#ifndef NBT_YANDEX_CAMERA_H
#define NBT_YANDEX_CAMERA_H
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include "nbt_screen_nav_digits.h"

struct yc_box { int l, t, r, b; };

static int yc_digit(const uint8_t *y, int pitch, struct yc_box b)
{
    const int w = b.r-b.l+1, h = b.b-b.t+1;
    if (w*5 < h || w*10 > h*9) return -1;
    float score[10] = {0};
    for (int one = 0; one <= 1; ++one) {
        float grid[96], sum = 0, norm = 0;
        const int span = one && w*5 < h*3 ? (h*3+2)/5 : w;
        for (int j = 0; j < 96; ++j) {
            const int x = b.l - (span-w)/2 + ((j%8)*2+1)*span/16;
            const int row = b.t + ((j/8)*2+1)*h/24;
            grid[j] = y[row*pitch+x];
            sum += grid[j];
        }
        for (int j = 0; j < 96; ++j) {
            grid[j] -= sum/96;
            norm += grid[j]*grid[j];
        }
        if (norm < 96*10*10) continue;
        for (int i = 0; i < 80; ++i) {
            if ((i%10 == 1) != one) continue;
            float dot = 0, tn = 0;
            for (int j = 0; j < 96; ++j) {
                float v = sn_digit[i][j];
                dot += grid[j]*v;
                tn += v*v;
            }
            float s = dot/(float)sqrt(norm*tn);
            if (s > score[i%10]) score[i%10] = s;
        }
    }
    int best = 0;
    for (int i = 1; i < 10; ++i) if (score[i] > score[best]) best = i;
    float next = 0;
    for (int i = 0; i < 10; ++i) if (i != best && score[i] > next) next = score[i];
    return score[best] >= 0.53f && score[best]-next >= 0.045f ? best : -1;
}

/* A single isolated baseline with 1..3 digits and a shorter, two-stem Cyrillic м.
 * Reject extra glyphs (especially km, time and speed), rather than reading a suffix. */
static int yc_metres(const uint8_t *y, int pitch, int w, int cx, int cy, int r, int cutoff)
{
    struct yc_box a[4];
    int n = 0, on = 0;
    for (int x = cx + w/10; x < w-w/100; ++x) {
        int t = cy+2*r, b = 0;
        for (int j = cy-3*r/2; j <= cy+3*r/2; ++j) {
            if (y[j*pitch+x] < cutoff) continue;
            if (j < t) t = j;
            b = j;
        }
        if (!b) { on = 0; continue; }
        if (!on) {
            if (n == 4) return 0;
            a[n++] = (struct yc_box){x,t,x,b};
            on = 1;
        }
        struct yc_box *p = a+n-1;
        p->r = x;
        if (t < p->t) p->t = t;
        if (b > p->b) p->b = b;
    }
    if (n < 2) return 0;
    struct yc_box m = a[n-1];
    const int h = a[0].b-a[0].t+1, mh = m.b-m.t+1, mw = m.r-m.l+1;
    if (h < 6 || h*3 < r*2 || h*2 > r*3 || mh*2 < h || mh >= h ||
        mw*3 < mh*2 || mw*2 > mh*3 || m.l-a[n-2].r > h ||
        m.r < w*85/100 || m.r-cx > w/3 || m.l < 2) return 0;
    int left = 0, right = 0, middle = 0;
    for (int j = m.t; j <= m.b; ++j) {
        left += y[j*pitch+m.l+mw/8] >= cutoff;
        right += y[j*pitch+m.r-mw/8] >= cutoff;
        middle += y[j*pitch+(m.l+m.r)/2] >= cutoff;
    }
    if (left*2 < mh || right*2 < mh || !middle || middle == mh) return 0;
    int value = 0;
    for (int i = 0; i < n-1; ++i) {
        if (abs(a[i].b-m.b) > h/4+1 || abs(a[i].t-a[0].t) > h/5 ||
            (i && a[i].l-a[i-1].r > h/2+1)) return 0;
        const int digit = yc_digit(y,pitch,a[i]);
        if (digit < 0 || (!i && !digit)) return 0;
        value = value*10+digit;
    }
    return value;
}

/* Locate a white disc from its unbroken top and bottom, then require a dark
 * camera body with two solid sides, a lighter lens and a clear white border. */
static int yc_read(const uint8_t *y, int pitch, int w, int h)
{
    if (!y || pitch < w || w < 200 || h < 100 || w > 4096 || h > 2048) return 0;
    const int minr = h/40 > 5 ? h/40 : 5, maxr = h/14;
    for (int t = h*7/10; t < h-minr*2; ++t) {
        for (int x = w/2; x < w*83/100; ++x) {
            if (y[t*pitch+x] < 202) continue;
            int l = x;
            while (x < w && y[t*pitch+x] >= 202) ++x;
            if (x-l < minr || x-l > 2*maxr) continue;
            int cx = (l+x-1)/2, top = t;
            while (top > t-minr && y[(top-1)*pitch+cx] >= 202) --top;
            if (top < t-minr/3 || top < minr || y[(top-1)*pitch+cx] >= 202) continue;
            for (int r = minr; r <= maxr && top+5*r/2 < h && cx+2*r < w; ++r) {
                int cy = top+r;
#define YC_AT(dx,dy) y[(cy+(dy))*pitch+cx+(dx)]
                if (YC_AT(0,r-1)<202 || YC_AT(0,r+1)>=202 ||
                    YC_AT(0,-r*3/4)<202 || YC_AT(0,r*3/4)<202 ||
                    YC_AT(-r*4/5,0)<202 || YC_AT(r*4/5,0)<202 ||
                    YC_AT(-r-2,0)>=202 || YC_AT(r+2,0)>=202) continue;
                int dark = 0, lens = 0;
                for (int j = -r/4; j <= r/4; ++j) {
                    dark += YC_AT(-r/2,j)<198;
                    dark += YC_AT(r/2,j)<198;
                    for (int i = -r/3; i <= r/3; ++i) lens += YC_AT(i,j)>=202;
                }
                if (dark*4 < 6*(2*(r/4)+1) || !lens || lens*4 > 3*(2*(r/4)+1)*(2*(r/3)+1)) continue;
#undef YC_AT
                int m = yc_metres(y,pitch,w,cx,cy,r,211);
                if (m) return m;
            }
        }
    }
    return 0;
}
#endif
