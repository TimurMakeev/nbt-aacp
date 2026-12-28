"""Exercise the RU connection page with the actual decoder and camera gates."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
from test_hold_labels import run

decoder = Path(__file__).resolve().parents[1]/'src/android_auto/decoder'
code = (decoder/'nbt_decoder.c').read_text()

def section(start, end):
    a = code.index(start)
    return code[a:code.index(end, a)].replace('/fs/ram3/', '')

# Use the production camera-file parser in the temporary working directory.
header = (decoder/'nbt_sn_readback.h').read_text().replace('/fs/ram3/', '')
common = r'''
#include <errno.h>
''' + header + r'''
#define HIDDEN_FILE kHidden
struct {int bench;} g_opt;
struct {int ready;} g_car;
struct {long long last_picture,last_alive,away_at;int stale_said;} g_win;
int g_side,g_bmw_video,g_bmw_heard=1,key_requests;
void stream_back(){assert(false);}
void key_wanted(){++key_requests;}
''' + section('static void connection_picture(int available)', 'static void window_policy(void)') + section(
    'static int side_camera(void)', '/* I420 -> NV12') + section(
    'static void nal_unit(const uint8_t* nal, size_t len)\n{', '    const int mark = len') + r'''
    assert(false); // only feed keep-alives here
}
''' + section('static void decode(uint8_t* data, size_t size)\n{', '    if (!g_dec && decoder_open()') + r'''
    // Stand in for a successful decode past the camera guard.
    g_win.last_picture=clockMs;
    connection_picture(1);
}
void heartbeat(){
    clockMs+=1000;nal_unit((const uint8_t*)CP_ALIVE,sizeof(CP_ALIVE)-1);tick();
}
void gear(int value){
    FILE* f=fopen(GEAR_FILE,"w");assert(f);fprintf(f,"%d",value);fclose(f);
}
'''

run(common + r'''
int main(){
    init();status=5;stage("ready");connection_picture(0);
    focus(true);app.dispatch();heartbeat();
    assert(!entry.decoded()&&!app.opened); // no first picture
    focus(false);decode(0,0);clockMs+=5100;
    assert(picture_stale(clockMs,g_win.last_picture,0,5000));
    g_win.stale_said=1;connection_picture(0);
    focus(true);app.dispatch();assert(!app.opened);
    heartbeat();heartbeat();
    assert(g_win.last_alive==clockMs && entry.decoded() && app.opened==1);
    g_win.last_picture=0;connection_picture(0);heartbeat();
    assert(!entry.decoded() && app.opened==1); // stream released or EOF
    puts("A keep-alive restores a still only within its decoded session");
}
''')
run(common + r'''
int main(){
    init();status=5;stage("ready");connection_picture(0);touch(kHidden);
    gear(3);g_sideFile=true;pdcFile(PDC_SIDE);g_side=1;
    side_camera();assert(g_side==2); // camera opened before first frame
    g_bmw_video=1;focus(true);app.dispatch();
    assert(!access(kConnecting,F_OK) && !g_sideFile && car_value(PDC_FILE)==2);
    clockMs+=5000;side_camera();assert(g_side==2); // BMW still owns video
    g_bmw_video=0;gear(GEAR_REVERSE);side_camera();assert(g_side==2);
    gear(3);pdcFile(PDC_ON);side_camera();assert(g_side==2);
    g_sideFile=true;pdcFile(PDC_SIDE);side_camera();assert(g_side==2);
    g_pdcActive=true;sideClosed();assert(g_sideFile && car_value(PDC_FILE)==PDC_SIDE);
    g_pdcActive=false;sideClosed();assert(!g_sideFile && car_value(PDC_FILE)==2);
    focus(false);side_camera();assert(g_side==2);
    focus(true);app.dispatch();side_camera();
    assert(g_side==0 && !access(kHidden,F_OK) && !app.opened);
    decode(0,0);tick();assert(!key_requests && app.opened==1);
    assert(!access(kHidden,F_OK)); // keys still belong to iDrive until focus
    puts("Hidden preview accepts its first frame only after camera release");
}
''')
