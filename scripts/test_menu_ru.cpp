// SPDX-License-Identifier: GPL-3.0-only
#include <cassert>
#include "../src/idrive/settings.hpp"
#include "../src/idrive/devices.hpp"
using namespace settings;
static const char* label(const char* key) {
    static const struct { const char *en,*ru; } entries[]={
#include "../src/idrive/ru_menu.inc"
    };
    if(!strcmp(key,"MINI"))return key;
    for(unsigned i=0;i<sizeof(entries)/sizeof(entries[0]);i++)
        if(!strcmp(key,entries[i].en))return entries[i].ru;
    fprintf(stderr,"Untranslated: %s\n",key);
    abort();
}
int main() {
    for(int i=0;i<kChoiceCount;i++){
        const Choice& c=kChoices[i];
        label(c.name);
        for(int j=0;j<c.n;j++){
            unsigned short w[160];
            devices::utf16(label(c.shown[j]),w,160);
            assert(w[0]>0 && (w[0]>=0x400 || (i==kBtChoice && j==1 && !strcmp(label(c.shown[j]),"Android Auto и CarPlay")) || !strcmp(c.shown[j],"MINI") || !strcmp(c.shown[j],"Legacy")));
            label(c.titles[j]);
            if(c.about)label(c.about[j]);
            else assert(i==kBtChoice);
        }
    }
    for(int i=0;i<kForwardCount;i++){
        label(kForwards[i].title);
        label(kForwards[i].about);
    }
    label(kOverlayRowName);
    assert(!strcmp(label(kChoices[0].shown[1]),"При запуске"));
    assert(!strcmp(label(kChoices[kLayoutChoice].name),"Режим экрана"));
    assert(!strcmp(label(kChoices[kLayoutChoice].shown[0]),"Весь экран"));
    assert(!strcmp(label(kChoices[kOverlayChoice].shown[3]),"Нет"));
    assert(!strcmp(kChoices[kAudioSourceChoice].values[1],"f6"));
    assert(!strcmp(label(kChoices[kAudioSourceChoice].shown[1]),"Legacy"));
    assert(!strcmp(label(kChoices[kVolumeChoice].shown[0]),"Стандартный"));
    puts("Native choices: captions, UTF-16 values, help, button actions and F6 OK");
}
