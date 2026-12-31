"""Simulate the home screen and a subsequent explicit row click on both OE sources."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
IDRIVE = ROOT/'src/idrive'

def section(text, start, end):
    a = text.index(start)
    return text[a:text.index(end, a)]

def main():
    knob = (ROOT/'src/android_auto/knob/nbt_knob.cpp').read_text()
    plugin = (IDRIVE/'aa_entry_plugin.cpp').read_text()
    code = r'''
#include <assert.h>
#include <pthread.h>
#include <time.h>
#include "settings.hpp"
#include "multimedia_entry.hpp"
int g_appOver=0;
using namespace settings;
namespace nbt {namespace most {
struct View {unsigned dst,op,fkt,len; unsigned char data[4];};
}}
unsigned g_selfDev=12, g_scr=0, g_scrChanges=0;
bool g_scrKnown=false;
pthread_mutex_t g_scrMx=PTHREAD_MUTEX_INITIALIZER;
''' + section(knob,'void onScrStatus(', '// main thread: the notification registration') + r'''
void screen(unsigned id){
    nbt::most::View m={12,12,512,4,{0,0,(unsigned char)(id>>8),(unsigned char)id}};
    onScrStatus(m,0);
}
bool frameReady=true;
struct {bool focused; long long lastFocusMs,showUntilMs;
    bool decoded(){return frameReady;}
    bool holdFocused(){return focused;}} entry;
struct {bool on;} g_cs;
long long now_ms(){return 10000;}
bool g_pdcActive,g_oeMacroSavedHold,g_callUp,g_oeAppMgrHooked,g_oeLeaveBack;
long long g_pdcReturnUntil,g_oeSrcChangeMs,g_oeLeaveBackAtMs,g_driverLeftMs;
int g_oeAudioF6,g_oeSelStateId=0x269,g_oeCmdId=4,appId;
const char *kShowRequest="show",*kRedirect="redirect";
int getApp(void*){return appId;}
unsigned long g_oeAppMgrObj=1,g_oeOrigGetActiveApp=(unsigned long)getApp;
unsigned long g_oeOrigGetBestState,g_oeOrigGetBestStateImpl;
unsigned long g_oeHoldHmiId=3333,g_oePreviewHmiId=7171,g_oeSelObj=1,registered,navigated;
long g_oeSelBase,g_oeSvcCtxOff,g_oeSvcBspOff;
pthread_mutex_t g_oeMu=PTHREAD_MUTEX_INITIALIZER;
void plog(const char*,int){}
void oeEnsureDeferredLocked(){}
void addRow(unsigned long,int cmd,unsigned long target,int){assert(cmd==4);registered=target;}
unsigned long g_oeAdd=(unsigned long)addRow;
void oeNavigate(void*,long,unsigned long target,int,int){navigated=target;}
''' + section(plugin,'static unsigned long oeRowTargetLocked()', 'static void oeSetParentLocked()') + section(plugin,'static unsigned long oeEntryTarget(', 'static void oeHookSvcProvChanged(') + r'''
void expect(unsigned long target){
    assert(oeHookGetBestState(0,0,0,0)==target);
    assert(oeHookGetBestStateImpl(0,0)==target);
    for(int force=0;force<2;++force){
        registered=navigated=0;
        oeHookRequestBestState(0,0,1,force);
        assert(navigated==target && registered==7171);
    }
}
int main(){
    int row=0;
    while(row<kBoxCount && kBoxes[row].action!=3931)++row;
    assert(row<kBoxCount && kBoxes[row].model==3932 && !boxTicked(row));
    boxSet(row,true);
    assert(boxTicked(row) && flagSet(kFlagAlac) && !flagSet(kFlagMediaList));
    resetAll();
    assert(!boxTicked(row));
    row=0;
    while(row<kBoxCount && kBoxes[row].action!=3402)++row;
    assert(row<kBoxCount && kBoxes[row].model==3403 && !boxTicked(row));
    for(int i=0;i<kBoxCount;++i)assert(kBoxes[i].action!=912);
    ramFile("carplay.mapgestures",true);
    assert(!boxTicked(row) && greyed(3404) && greyed(3408));
    boxSet(row,true);
    assert(!greyed(3404) && !greyed(3408));
    assert(boxTicked(row) && flagSet(kFlagTouchCursor) && !flagSet(kFlagTouchpad));
    boxSet(row,false);
    assert(!boxTicked(row) && !flagSet(kFlagTouchpad));
    resetAll();
    assert(access("carplay.mapgestures",F_OK)!=0);
    row=0;
    while(row<kBoxCount && kBoxes[row].action!=3921)++row;
    assert(row<kBoxCount && kBoxes[row].model==3922 && !boxTicked(row));
    screen(858); expect(3333);
    ramFile("multimedia-list.off",true); // disabled on older versions
    assert(!boxTicked(row)); expect(3333);
    boxSet(row,true); assert(boxTicked(row)); expect(0x269);
    resetAll();
    assert(!boxTicked(row) && access("multimedia-list.off",F_OK)!=0);
    expect(3333);
    for(g_oeAudioF6=0;g_oeAudioF6<2;++g_oeAudioF6){
        choiceSet(kChoices[kAudioSourceChoice],g_oeAudioF6);
        screen(858);
        assert(!boxTicked(row)); expect(3333);
        frameReady=false;expect(7171);
        boxSet(row,true); assert(boxTicked(row));
        expect(0x269);
        screen(0x269);expect(7171);  // selected, still waiting
        g_pdcActive=true;expect(3333);g_pdcActive=false;
        frameReady=true;expect(3333);  // a decoded picture is available
        oeHookRequestBestState(0,0,0,0); // preview without a click
        assert(registered==7171 && navigated==7171);
        g_oePreviewHmiId=0; // previous resources
        oeHookRequestBestState(0,0,0,0);
        assert(registered==3333 && navigated==3333);
        g_oePreviewHmiId=7171;
        screen(65535); expect(3333);
        screen(858); expect(0x269);
        entry.focused=true; assert(oeEntryTarget(3333)==3333); entry.focused=false;
        for(int i=0;i<2;i++){
            const char* path=i==0?kShowRequest:kRedirect;
            ramFile(path,true); expect(3333); ramFile(path,false);
        }
        g_pdcActive=true; expect(3333); g_pdcActive=false;
        g_appOver=1; expect(3333); g_appOver=0;
        g_oeMacroSavedHold=true; expect(3333); g_oeMacroSavedHold=false;
        g_pdcReturnUntil=10001; expect(3333); g_pdcReturnUntil=0;
        g_callUp=true; expect(3333); g_callUp=false;
        g_cs.on=true; expect(3333); g_cs.on=false;
        entry.showUntilMs=10001; expect(3333); entry.showUntilMs=0;
        g_oeSelStateId=-1; expect(3333);
        g_oeSelStateId=777; expect(777); // use resolved state, no fixed ID
        g_oeSelStateId=0x269;
        unlink(multimedia::kContext); expect(3333);
        g_oeAppMgrHooked=true;
        appId=0; expect(0x269); appId=14; expect(0x269); appId=1; expect(3333);
        g_oeAppMgrHooked=false;
        boxSet(row,false); assert(!boxTicked(row));
        expect(3333);
        assert(choiceGet(kChoices[kAudioSourceChoice])==g_oeAudioF6);
        screen(0x269);
    }
    puts("Multimedia: Home, explicit row, F3/F6, callbacks, cameras, calls and fallback OK");
}
'''
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)
        for header in ['settings.hpp','multimedia_entry.hpp']:
            text=(IDRIVE/header).read_text().replace('/fs/ram3/', '').replace('/var/opt/hmi/data/rw/NbtAndroidAutoRT/', './')
            (out/header).write_text(text)
        (out/'test.cpp').write_text(code)
        subprocess.run([os.environ.get('CXX','c++'),'-std=gnu++98','-pthread','test.cpp','-o','test'],cwd=d,check=True)
        subprocess.run([out/('test.exe' if os.name=='nt' else 'test')],cwd=d,check=True)

if __name__=='__main__':
    main()
