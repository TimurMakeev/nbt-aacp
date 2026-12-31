"""Run knob exits and decoder window policy against a simulated monotonic clock."""
# SPDX-License-Identifier: GPL-3.0-only
from test_hold_labels import root, run

aa = root.parent / 'android_auto'
knob = (aa/'knob/nbt_knob.cpp').read_text()
decoder = (aa/'decoder/nbt_decoder.c').read_text()

def section(code, start, end):
    a = code.index(start)
    return code[a:code.index(end, a)].replace('/fs/ram3/', '')

run(r'''
#include <stdint.h>
#include <pthread.h>
struct {pthread_mutex_t lock; pthread_cond_t posted;} g_box = {
    PTHREAD_MUTEX_INITIALIZER, PTHREAD_COND_INITIALIZER
};
#define HIDDEN_FILE "nbt-aa-hidden"
#define BEHIND_FILE "nbt-aa-behind"
struct {int shown; long long last_picture, last_alive, away_at, hide_from, refresh_at;
        int behind, stale_said;} g_win;
struct {int ready;} g_car;
struct {long stale_ms;} g_opt;
struct {int on;} g_notice;
int g_bmw_video, g_notice_started, camera;
unsigned char g_rekeyBit;
const char* g_rekeyName;
long long g_rekeyAt;
long long nowMs(){return clockMs;}
int camera_coming(long long){return camera;}
bool session_running(long long){return true;}
bool debug_interaction(long long){return false;}
bool picture_stale(long long,long long,long long,long){return false;}
void panel_policy(){}
void notice_apply(long long){assert(false);}
void connection_picture(int){assert(false);}
void window_set(int){}
void flagsChanged(){}
void say(const char*,...){}
''' + section(knob, 'void leaveForIdrive(', '// main thread, every loop: a BACK') + section(
    decoder, 'static int exit_frame(', '/* ---- decoding ---- */') + r'''
void start(){
    unlink(kExitFrame);unlink(HIDDEN_FILE);unlink(BEHIND_FILE);
    camera=0;g_car.ready=1;g_win.last_picture=clockMs;window_policy_locked();
    assert(g_win.shown==1&&!g_win.behind);
}
void step(int ms,int shown,int behind=0){
    clockMs+=ms;window_policy_locked();
    assert(g_win.shown==shown&&(!shown||g_win.behind==behind));
}
int main(){
    start();leaveForIdrive(2,"BACK");
    assert(!access(HIDDEN_FILE,F_OK)); // keys stop at once
    step(0,1);step(401,1); // old policy exposed the underlying page here
    touch(BEHIND_FILE);step(250,1); // focus lost before visibility
    unlink(BEHIND_FILE);unlink(kExitFrame);step(1,0);
    start();leaveForIdrive(2,"BACK");step(0,1);step(1499,1);step(1,0);
    start();leaveForIdrive(1,"MENU");step(0,1);step(3001,1);step(999,0);
    for(int i=1;i<=2;++i){
        start();leaveForIdrive(2,"BACK");step(0,1);camera=i;step(1,0);
        camera=0;step(1,0); // never bring a hidden picture back
    }
    start();touch(HIDDEN_FILE);step(0,1);step(400,0);
    start();touch(HIDDEN_FILE);touch(BEHIND_FILE);step(1,1,1); // popup
    start();leaveForIdrive(2,"BACK");touch(kExitFrame);step(0,1);step(400,0);
    puts("BACK/MENU slow exit, visibility, timeout, cameras, popup and malformed marker OK");
}
''')
