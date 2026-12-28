"""Exercise the production native connection page using a recording HMI."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[1]/'src/idrive'
plugin=(root/'aa_entry_plugin.cpp').read_text()

def section(a,b):
    start=plugin.index(a)
    return plugin[start:plugin.index(b,start)].replace('/fs/ram3/', '')

source=r'''
#include <cassert>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
namespace bmw {
struct Runnable {virtual void run()=0;};
struct Parcel {bool on; Parcel(bool b):on(b){} void readBool(bool& x)const{x=on;}};
struct TextID {unsigned id; TextID(unsigned i):id(i){}};
}
long long clockMs=10000,g_driverLeftMs=0,g_aaLeftMs=0;
long long now_ms(){return clockMs;}
long now_s(){return clockMs/1000;}
void plog(const char*,int=0){}
bool g_keyOff,g_pdcActive,g_sideFile;
const char* const kPdcFile="nbt-aa-pdc";
''' + section('void pdcFile(int st)', '// iDrive opens its front side cameras') + section(
    'void sideClosed()', '// still "on" although') + r'''
int g_gear=3,kGearReverse=2,kPropVisible=3,g_phoneKind=2;
const char *kLeave="leave", *kCameraFile="camera", *kHidden="hidden", *kRequest="request";
int g_appOver=0;
enum {kTxtRunning=5,kTxtStarting=4,kTxtNoPhone=3,kTxtServiceDown=8,kEvOpenApp=785,kHoldState=13,kTuiFullscreenProperty=13};
unsigned status=3;
unsigned readStatus(bool* r){*r=status==kTxtRunning;return status;}
void touch(const char* file){fclose(fopen(file,"w"));}
unsigned launches;
void launchService(){++launches;}
class Entry;
''' + section('const unsigned kPreviewState=', '// --- the pages') + section('class PreviewPage :', 'class TargetPoll :') + r'''
struct App {
    bmw::Runnable* job;
    bool visible[10000],fullscreen;
    unsigned caption,opened,waits;
    void post(bmw::Runnable* r,unsigned delay){assert(!delay&&!job);job=r;}
    void dispatch(){assert(job);bmw::Runnable* r=job;job=0;r->run();}
    void updateModel(unsigned id,const bmw::TextID& text){assert(id==761);caption=text.id;}
    void updateModel(unsigned,const char* data){assert(data[0]!=' ');}
    void setProperty(unsigned id,unsigned prop,const bmw::Parcel& p){
        if(prop==13){assert(id==13);fullscreen=p.on;return;}
        if(prop==8){assert(id==41 && !p.on);return;}  // no spinner inset
        assert(id<10000&&prop==3);visible[id]=p.on;
    }
    void triggerEvent(unsigned event){
        if(event==kEvOpenApp)opened++;
        else {assert(event==kEvConnect);waits++;}
    }
} app;
struct Entry {
    App *app;
    bool stopping,active,running;
    long long waitSince,showUntilMs,showRetryAtMs,lastHoldMs,lastFocusMs;
    int shownStepping;unsigned shownText;
    char shownStep[160];
    long window,lastAutoHold;unsigned holds;
    PreviewPage preview;
    struct Target {void start(){}} target;
    void verify(){}
    void projectionLayer(){}
    bool holdFocused(){return active;}
''' + section('    void hold(const char* why', '    // "Listen to audio": the main source') + section(
    '    void holdView(', '    // Our page on the screen without the focus') + section(
    '    void showStep(unsigned text)', '    // the menu pages: models') + r'''
} entry;
''' + section('void PreviewPage::button(', 'void TargetPoll::run()') + r'''
PreviewPage& page=entry.preview;
void focus(bool on){assert(PreviewPage::focus(&page,bmw::Parcel(on)));}
void preview(bool on){assert(PreviewPage::visibility(&page,bmw::Parcel(on)));}
void tick(){page.refresh(status,status==5);}
void stage(const char* text){
    FILE* f=fopen(kStepFile,"w");assert(f);fputs(text,f);fclose(f);
    tick();
}
void init(){page.e=&entry;entry.app=&app;app.visible[41]=true;}
void passive(){
    assert(!app.visible[9072]);
    assert(app.visible[41]!=app.visible[1084]);
    assert(!app.visible[1085]||app.visible[1084]);
    assert(access(kConnecting,F_OK)!=0);
}
'''
labels=r'''
int main(){
    init();passive();
    focus(true);assert(app.caption==8137 && app.visible[41]);
    app.dispatch();assert(!app.opened && !access(kConnecting,F_OK));
    g_phoneKind=0;tick();assert(app.caption==8136);
    focus(false);preview(true);tick();assert(app.caption==8136);
    focus(true);app.dispatch();assert(app.caption==8136);
    assert(app.visible[41]);
    status=5;g_phoneKind=2;
    const struct { unsigned id; const char* raw; } stages[]={
#define STEP(id,raw,en,ru) {id,raw},
#include "connection_steps.inc"
#undef STEP
    };
    for(unsigned i=0;i<sizeof(stages)/sizeof(stages[0]);++i){
        stage(stages[i].raw);
        assert(app.caption==stages[i].id && app.visible[41] && !app.visible[1084] && !app.visible[1085]);
    }
    stage("Wireless: Wi-Fi some-name ready");assert(app.caption==8112);
    stage("Connecting");assert(!app.visible[41] && app.visible[1084] && !app.visible[1085]);
    stage("Wireless CarPlay waiting for the iPhone");assert(app.visible[1084]&&app.visible[1085]);
    focus(false);passive();focus(true);app.dispatch();assert(app.visible[1084]&&app.visible[1085]);
    stage("Tap Trust on the iPhone");assert(app.caption==8126);
    touch(kNoPicture);stage("ready");assert(app.caption==8137&&!app.opened);
    unlink(kNoPicture);tick();assert(app.opened==1&&app.caption==8124);
    focus(false);passive();
    puts("Native status: all steps without spinner inset, disconnected, decoder gate, unknown steps and blur OK");
}
'''

def run(main):
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'connection.cpp'
        path.write_text(source+main)
        exe=path.with_suffix('.exe' if os.name=='nt' else '')
        subprocess.run([os.environ.get('CXX','c++'),'-std=gnu++98','-I',root,'-I',root.parent/'android_auto/decoder',path,'-o',exe],check=True)
        subprocess.run([exe],cwd=folder,check=True)

if __name__=='__main__':
    run(labels)
