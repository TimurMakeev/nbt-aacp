import sys
from pathlib import Path
src=Path('base.cpp').read_text()
def sub(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
# Keep the snapshot's VM hooks, but render settings rows with the car plugin.
plugin=Path(sys.argv[1])
car=plugin.read_text()
def method(code,name):
 start=code.index('    void '+name+'(')
 return code[start:code.index('\n    }',start)+6]
for name in ('rowTable','choiceTable'):
 sub(method(src,name),method(car,name))
# Keep the VM's legacy flags and slots while matching the car's Multimedia opt-in.
root=Path('src/idrive')
(root/'ru_menu.inc').write_bytes(plugin.with_name('ru_menu.inc').read_bytes())
settings=(root/'settings.hpp').read_text()
current=plugin.with_name('settings.hpp').read_text()
sub('if(flagSet(kFlagMediaListOff))return phonePage;', 'if(!flagSet(kFlagMediaList))return phonePage;')
for before, after in [('kFlagMediaListOff,false', 'kFlagMediaList,true'),
                      ('kFlagMediaListOff', 'kFlagMediaList'),
                      ('multimedia-list.off', 'multimedia-list.on')]:
 assert settings.count(before)==1 and after in current
 settings=settings.replace(before,after)
def bt_labels(code):
 return code[code.index('const char* const kBt',code.index('kBtValues[]')):code.index('const char* const kOverlayValues[]')]
settings=settings.replace(bt_labels(settings),bt_labels(current))
def bt_choice(code):
 line, = [line for line in code.splitlines() if '{"maintain-bt-on",' in line]
 return line
settings=settings.replace(bt_choice(settings),bt_choice(current))
(root/'settings.hpp').write_text(settings)
for name in ['kStepFile','kNoPicture']:
 sub('const char* const '+name+'=','const char* '+name+'=')
sub('unsigned readStatus(bool* running) {','''#include "vm_phone.inc"
unsigned readStatus(bool* running) {
    if(demo::phase!=demo::Idle)return demo::status(running);''')
# Feed the native TerminalUI video layer with a simulated decoder.
sub('decoded()&&decoderMode()?*yes:*no','decoded()&&(demo::phase==demo::Ready || decoderMode())?*yes:*no')
sub('        app->triggerEvent(kEvOpenApp);','''        // Prime video before navigation so the transition sees the video page.
        if(demo::phase==demo::Ready){projectionLayer();holdView("demo: prepare fullscreen");}
        app->triggerEvent(kEvOpenApp);''')
sub('        // car 2026-12-17: at R,', '''        // Some VM transitions (connection page, MENU) send visible(false)
        // without focus(false). Release only the slot that just disappeared.
        if(!visible){
            // The VM may omit focus(false) on BACK. Record the same exit as
            // holdFocus before the preview decides whether to auto-open.
            const bool hadFocus=(e->focusMask & (1u<<s->idx))!=0;
            e->focusMask&=~(1u<<s->idx);
            if(hadFocus && !e->holdFocused() && demo::phase==demo::Ready &&
               access(kHidden,F_OK)!=0){
                g_aaLeftMs=now_ms();
                demo::attempts=0;
                e->showUntilMs=e->showRetryAtMs=0;
                plog("demo: leaving projection on visibility loss",0);
            }
            if(!e->holdVisible()){
                e->waitSince=0;
                e->visible(kFallbackLabel,false);
                demo::report(false);
            }
        }
        // car 2026-12-17: at R,''')
sub('    oeDeferredTick();   // deferred','''    bool request=demo::tick();
    if(unlink("/fs/ram3/demo-options")==0 && demo::phase==demo::Ready &&
       e->holdFocused() && e->holdVisible() && !e->menuMask && !e->preview.focused &&
       !g_keyOff && !g_pdcActive && g_gear!=kGearReverse && g_appOver!=1 &&
       access(kHidden,F_OK)!=0){
        demo::attempts=0;
        e->showUntilMs=e->showRetryAtMs=0;
        static bmw::Parcel* off=new bmw::Parcel(false);
        e->app->setProperty(kHoldState,kTuiFullscreenProperty,*off);
        plog("demo: OPTION opens settings",0);
        e->app->triggerEvent(9173);
    }
    if(request){
        if(e->preview.focused){
            e->preview.automatic=true;
            e->preview.sentAt=0;
            e->preview.armed=false;
            unlink(kLeave);
        }else if(!e->holdFocused()){
            demo::put(kShowRequest,"back");
        }
    }
    oeDeferredTick();   // deferred''')
sub('    app->post(this,250);   // 250 ms: show requests','''    demo::report(e->holdFocused() && e->holdVisible());
    if(demo::attempts && now_ms()>=demo::nextOpen && now_ms()-e->lastHoldMs>=1100 &&
       !g_keyOff && !g_pdcActive && g_gear!=kGearReverse && g_appOver!=1 &&
       access(kLeave,F_OK)!=0 && Entry::decoded()){
        --demo::attempts;
        demo::nextOpen=now_ms()+1500;
        if(e->holdVisible() && e->holdFocused())unlink(kHidden);
        else e->hold("demo: first frame ready, open projection",false);
    }
    app->post(this,250);   // 250 ms: show requests''')
sub('    app->addHandler(9075,onOpenApp);','    app->addHandler(9075,onOpenApp);\n    app->addHandler(9171,onOpenApp);')
p=Path('src/idrive')
(p/'aa_entry_plugin.cpp').write_text(src)
(p/'vm_phone.inc').write_bytes(Path('vm_phone.inc').read_bytes())
runtime=Path('console_runtime.py').read_text()
runtime=runtime.replace('            def serial_reader():','''            def serial_reader():
                demo_tail=b""''').replace('                            serial_log.write(data)','''                            serial_log.write(data)
                            demo_tail+=data
                            while b'\\n' in demo_tail:
                                row,demo_tail=demo_tail.split(b'\\n',1)
                                m=re.fullmatch(rb'@@PHONE:([0-7]):([0-2]):([01])@@',row.strip())
                                if m:
                                    tmp=logs/'demo.tmp'
                                    tmp.write_bytes(b' '.join(m.groups()))
                                    tmp.replace(logs/'demo.txt')
                            demo_tail=demo_tail[-128:]''')
runtime=runtime.replace("                    if line == ':iphone':phone_check()", """                    if line.startswith(':demo '):
                        action=line[6:]
                        if action in ('connect','disconnect','loss','recover','cycle','open'):
                            send_guest('echo '+action+' > /fs/ram3/demo-phone')
                    elif line == ':iphone':phone_check()""")
Path('runtime.py').write_text(runtime)
