"""Exercise native connection, disconnect and return under a queued dispatcher."""
# SPDX-License-Identifier: GPL-3.0-only
from test_hold_labels import plugin, root, run
import xml.etree.ElementTree as ET

assert 'app->addHandler(kPreviewState,kFocus,onPreview)' in plugin
assert 'app->addHandler(kPreviewState,kVisible,onPreviewVisible)' in plugin
xml=ET.parse(root/'NbtAndroidAuto.xml')
components=xml.find(".//hmiState[@id='9071']/components")
rows=[e.get('id') for e in components if e.find("properties/property[@id='3'][@value='false']") is None]
assert rows==['41','9079'],rows
assert components.find("label[@id='849']") is None
assert xml.find(".//textIdModel[@textId='8139']") is None
assert xml.find(".//textIdModel[@textId='8138']") is None
assert not list(xml.find(".//terminalUI[@id='13']/components"))
assert 'kFallbackLabel' not in plugin
for label in ('41','1084','1085'):
    spinner=components.find("label[@id='%s']/properties/property[@id='8']" % label)
    assert spinner is None or spinner.get('value')=='false',label
run(r'''
int main(){
    init();
    focus(false);tick();assert(!app.job);passive();
    preview(true);tick();passive();
    assert(app.caption==8137 && app.visible[41]);
    status=8;tick();passive();assert(!launches);
    status=5;stage("Wireless CarPlay waiting for the iPhone");
    assert(app.visible[1084]&&app.visible[1085]);
    stage("ready");passive();assert(app.caption==8124 && app.visible[41]);
    assert(!app.job&&!app.opened&&!app.waits&&access(kRequest,F_OK)&&access(kHidden,F_OK));
    preview(false);status=3;preview(true);
    const unsigned caption=app.caption;
    focus(true);assert(app.caption==caption && app.visible[41]);
    focus(false);app.dispatch();passive();assert(!app.opened&&access(kRequest,F_OK));
    preview(false);
    focus(true);focus(true);focus(false);app.dispatch();assert(!app.opened&&access(kRequest,F_OK));
    focus(true);app.dispatch();assert(!app.opened&&!access(kRequest,F_OK)&&!access(kHidden,F_OK));
    status=5;touch(kNoPicture);stage("ready");clockMs+=9000;tick();
    assert(!app.opened&&!app.visible[9072]&&app.visible[41]);
    unlink(kNoPicture);tick();tick();assert(app.opened==1&&!app.visible[9072]);
    focus(true);assert(!app.job);
    clockMs+=799;tick();assert(!app.visible[9072]);
    ++clockMs;tick();assert(app.visible[9072]);
    focus(false);passive();
    entry.active=true;entry.waitInstead(5,true);assert(!app.waits);
    touch(kNoPicture);g_pdcActive=true;entry.waitInstead(5,true);assert(!app.waits);
    app.fullscreen=true;
    g_pdcActive=false;entry.waitInstead(5,true);entry.waitInstead(5,true);
    assert(app.waits==1&&!app.visible[848]&&!app.fullscreen);
    assert(!access(kConnecting,F_OK)&&!access(kHidden,F_OK));
    clockMs+=999;entry.waitInstead(5,true);assert(app.waits==1);
    ++clockMs;entry.waitInstead(5,true);assert(app.waits==2);
    clockMs+=1500;entry.waitInstead(5,true);assert(app.waits==2);
    unlink(kNoPicture);
    // A frame arrived before the HMI changed focus. Do not steal it from
    // reverse, parking, another app, or a driver who has just left.
    for(int i=0;i<5;i++){
        g_pdcActive=i==0;g_gear=i==1?2:3;g_appOver=i==2;g_keyOff=i==3;
        if(i==4)touch(kLeave);
        entry.waitInstead(5,true);
        assert(!app.fullscreen&&!access(kHidden,F_OK)&&entry.waitSince);
    }
    unlink(kLeave);entry.waitInstead(5,true);
    assert(access(kHidden,F_OK)!=0);
    assert(app.fullscreen&&!app.visible[848]&&!entry.waitSince&&access(kConnecting,F_OK));
    touch(kNoPicture);entry.waitInstead(5,true);assert(app.waits==3);
    entry.active=false;entry.waitSince=0;touch(kExitFrame);
    g_aaLeftMs=clockMs;focus(true);app.dispatch();assert(access(kExitFrame,F_OK)!=0);
    assert(!access(kConnecting,F_OK)&&app.visible[41]);
    clockMs+=1500;unlink(kNoPicture);tick();assert(app.opened==2);
    focus(false);passive();
    for(int i=0;i<8;i++){
        clockMs+=2000;
        g_pdcActive=i==0;g_gear=i==1?2:3;g_appOver=i==2;
        g_keyOff=i==3;entry.active=i==4;
        if(i==5)g_pdcActive=g_keyOff=true;
        if(i==6)touch(kLeave);
        if(i==7)g_driverLeftMs=clockMs-100;
        focus(true);app.dispatch();assert(app.opened==2);
        focus(false);g_appOver=0;unlink(kLeave);
        passive();assert(!app.job);
    }
    clockMs+=2000;focus(true);app.dispatch();assert(app.opened==3);
    focus(false);clockMs+=2000;focus(true);entry.stopping=true;
    app.dispatch();assert(app.opened==3);
    puts("Preview: focus, reconnect, one fullscreen transition, BACK, camera, parking, manual fallback OK");
}
''')
