/* Included only by cp_input.c. The input thread owns the contact. */
#include "../map_state.h"

static struct {
    long long session, last;
    struct MapTarget target;
    int kind, ox, oy, base, down, x, y;
} g_map;
static long long map_blocked_until, map_last_tap;

static void map_touch(int down,int x,int y)
{
    unsigned char report[5]={down,x,x>>8,y,y>>8};
    airplay_hid(HID_MAP,report,sizeof(report));
    g_map.down=down;
    g_map.x=x;
    g_map.y=y;
}

static void map_cancel(void)
{
    if (g_map.down && g_map.session==airplay_map_session())
        map_touch(0,g_map.x,g_map.y);
    memset(&g_map,0,sizeof(g_map));
}

/* Lifting a finger, another input, stale coordinates or a lost end packet
 * must all terminate a drag, even if the FIFO falls silent. */
static int map_ready(long long now, struct MapTarget* t)
{
    int vh=g_opt.view_height>0 && g_opt.view_height<=g_opt.height ? g_opt.view_height : g_opt.height;
    if (!g_map.session || g_map.session!=airplay_map_session() || now<map_blocked_until ||
        g_call_status || access(MAP_OPTION,F_OK) || !access(MAP_HIDDEN,F_OK) ||
        file_read(MAP_TARGET,t,sizeof(*t))!=(int)sizeof(*t) ||
        !map_fresh(t,now) || t->at<g_map.session || t->at<map_blocked_until ||
        t->w!=g_opt.width || (t->h!=vh && t->h!=g_opt.height) || t->minus>=vh)
        return 0;
    return !g_map.kind || (now-g_map.last<=350 && abs(t->x-g_map.target.x)<=3 &&
        abs(t->plus-g_map.target.plus)<=4 && abs(t->minus-g_map.target.minus)<=4);
}

static void map_poll(void)
{
    struct MapTarget t;
    if (g_map.kind && !map_ready(ms_now(),&t)) map_cancel();
}

static int map_bound(int v,int lo,int hi) { return v<lo ? lo : v>hi ? hi : v; }

static void map_line(const char* line)
{
    long long at, now=ms_now();
    int kind, phase, x, y, scale, fingers;
    struct MapTarget t;
    if (sscanf(line,"G %d %d %d %d %d %d %lld",&kind,&phase,&x,&y,&scale,&fingers,&at)!=7 ||
        at>now || now-at>180 || (kind!=3 && kind!=5 && kind!=6) ||
        (phase!=1 && phase!=2 && phase!=4) || x<0 || x>4094 || y<0 || y>4094 ||
        scale<0 || scale>255 || (fingers!=(kind==3 ? 1 : 2) && !(phase==4 && !fingers))) {
        map_cancel();
        return;
    }
    if (phase==1) {
        map_cancel();
        g_map.session=airplay_map_session();
        if (!map_ready(now,&t)) { map_cancel(); return; }
        g_map.kind=kind;
        g_map.target=t;
        g_map.ox=x;
        g_map.oy=y;
        g_map.base=100;
        g_map.last=now;
        say("map: C43 gesture %d",kind);
        return;
    }
    if (kind!=g_map.kind || !map_ready(now,&t) || airplay_event_backlog()>WHEEL_BACKLOG) {
        map_cancel();
        return;
    }
    g_map.last=now;
    if (kind==3 && phase==2) {
        int h=g_opt.view_height>0 && g_opt.view_height<t.h ? g_opt.view_height : t.h;
        int cx=t.w/2, cy=h/2;
        int dx=x-g_map.ox, dy=y-g_map.oy;
        if (!g_map.down) {
            /* Wait for a deliberate drag. A resting finger must not drop a pin. */
            if ((abs(dx)<=30 && abs(dy)<=30) ||
                (abs(dx)*t.w<12*4096 && abs(dy)*h<12*4096)) return;
            map_touch(1,cx,cy);
        }
        int px=map_bound(cx+dx*t.w/4096,t.w/4,t.x-t.w/10);
        int py=map_bound(cy-dy*h/4096,h/6,h*5/6);
        if (px!=g_map.x || py!=g_map.y) map_touch(1,px,py);
    } else if (kind!=3 && scale!=255) {
        /* BMW scale starts at 100. Limit the beta to one step per report
         * and never queue extra taps against an old frame. */
        int delta=scale-g_map.base;
        if (abs(delta)>=20 && now-map_last_tap>=120) {
            int row=delta>0 ? t.plus : t.minus;
            map_touch(1,t.x,row);
            usleep(32000);
            if (g_map.session==airplay_map_session()) map_touch(0,t.x,row);
            else { map_cancel(); return; }
            map_last_tap=now;
            g_map.base=scale;
        }
    }
    if (phase==4) map_cancel();
}
