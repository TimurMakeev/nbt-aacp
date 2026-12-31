"""Regression cases for earlier iDrive screenshots: mojibake, empty leading column, duplicate OPTION."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1] / 'src/idrive'
plugin = (root/'aa_entry_plugin.cpp').read_text()
xml = ET.parse(root/'NbtAndroidAuto.xml')
options = xml.findall(".//optionComponents/button[@action='704']")
assert len(options)==1 and options[0].get('id')=='829'
assert xml.find(".//terminalUI[@id='13']/optionComponents/button") is options[0]
assert xml.find(".//hmiState[@id='9071']/components/button[@id='9079']").get('action')=='704'
assert xml.find(".//hmiAction[@id='704']").get('target')=='40'
assert xml.find(".//hmiState[@id='64']") is None
for model in [4008,4028,4048,4068,4108,4128,4148,4168,4171]:
    assert xml.find(f".//raListModel[@id='{model}']").get('modelType')==('Tick' if model==4128 else 'Choice')
assert xml.find(".//list[@id='4127'][@model='4128'][@action='4129']/properties/property[@id='6']").get('value')=='41,*'
for model in [4001,4021,4041,4061,4101,4121,4141,4161,4151]:
    assert xml.find(f".//raListModel[@id='{model}']").get('modelType')=='Language'
for model in ['kDrModel+i','kLogModel[i]','kAboutSlotModel[i]']:
    assert 'updateLabel('+model+',' in plugin
language = plugin[plugin.index('bool cdsNum('):plugin.index('// one write in place, whole')]
language = language.replace('"/fs/ram3/nbt-aa-cluster-ru"', '"cluster-ru"')
assert 'cdsAddPropertyChangedEventHandler(lang,0,dl)' in plugin
assert 'cdsRemovePropertyChangedEventHandler(lang)' in plugin
methods = plugin[plugin.index('    void updateLabel('):plugin.index('    // a device list: per row')]
source = r'''
#include <cassert>
#include <vector>
#include <map>
#include "ru_choices.hpp"
#include "devices.hpp"
#include "dr_page.hpp"
using namespace settings;
typedef std::vector<unsigned short> Wide;
static Wide wide(const unsigned short* p) {
    const unsigned short* end=p;
    while(*end)++end;
    return Wide(p,end);
}
const unsigned g_markOn=101,g_markOff=102,g_tickOn=201,g_tickOff=202;
struct Cell { virtual ~Cell(){} };
struct TextCell:Cell { Wide text; };
struct PictureCell:Cell { unsigned id; explicit PictureCell(unsigned i):id(i){} };
TextCell* textCell(const char* label) {
    unsigned short s[160];
    TextCell* cell=new TextCell;
    cell->text=wide(devices::utf16(label,s,160));
    return cell;
}
namespace bmw {
template<class T> struct BasicString {
    Wide value;
    explicit BasicString(const T* p):value(wide(p)){}
};
struct Variant { Cell* obj; Variant():obj(0){} ~Variant(){delete obj;} };
template<class K,class V> struct Map:std::map<K,V>{};
struct DataTableBase {
    Map<unsigned,Variant>* data;
    unsigned columns;
    DataTableBase(Map<unsigned,Variant>* d,unsigned n):data(d),columns(n) {}
    ~DataTableBase(){delete[] data;}
};
}
void plog(const char*,int){}
void touch(const char* path){FILE* f=fopen(path,"w");assert(f);fclose(f);}
void cdsText(const bmw::BasicString<unsigned short>& t,char* out,size_t size){
    assert(t.value.size()<size);
    for(size_t i=0;i<t.value.size();i++)out[i]=(char)t.value[i];
    out[t.value.size()]=0;
}
''' + language + r'''
void sendLanguage(const char* json){
    unsigned short w[96];
    bmw::BasicString<unsigned short> data(devices::utf16(json,w,96));
    assert(onMenuLanguage(0,data));
}
struct App {
    unsigned model;
    unsigned icons[kForwardCount];
    Wide value,rows[kForwardCount][2];
    void updateModel(unsigned m,const bmw::BasicString<unsigned short>& t){model=m;value=t.value;}
    void updateModel(unsigned m,const bmw::DataTableBase& table) {
        model=m;
        const bool choice=m==kForwardListModel || (m>=4008 && m<=4168 && (m-4008)%20==0);
        const bool connections=m==4001 || m==4121;
        assert(table.columns==(choice && m!=4128?3u:connections?1u:2u));
        if(connections || m==4128)for(unsigned r=0;r<kForwardCount;++r)rows[r][1].clear();
        const unsigned n=table.data[0].size();
        assert(n>0 && n<=kForwardCount);
        for(unsigned c=1;c<table.columns;++c)assert(table.data[c].size()==n);
        for(unsigned r=0;r<n;++r){
            if(choice){
                PictureCell* icon=dynamic_cast<PictureCell*>(table.data[0][r].obj);
                assert(icon && icon->id);
                icons[r]=icon->id;
            }
            for(unsigned c=0;c<table.columns-choice;++c){
                TextCell* text=dynamic_cast<TextCell*>(table.data[c+choice][r].obj);
                assert(text && !text->text.empty() && text->text.size()<=(m==4128?30u:20u));
                rows[r][c]=text->text;
                assert(rows[r][c][0]!='[');
            }
        }
    }
};
struct Entry {
    App* app;
    int shownOverlayRow,shownForwards;
    bool menuRu;
    bool forwardTicked(int r){return (r%2)==0;}
''' + methods + r'''
};
int main(){
    assert(!g_menuRu);
    sendLanguage("{\"language\":14}");
    assert(g_menuRu && !access(kClusterRu,F_OK));
    sendLanguage("{\"error\":400}");
    assert(g_menuRu && !access(kClusterRu,F_OK));
    App a; Entry e={&a,-1,-1,g_menuRu};
    char lines[drpage::kLines][drpage::kWidth];
    drpage::lines("","0.012 1\n",0,false,lines,true);
    e.updateLabel(3120,lines[0]);
    const unsigned short ready[]={0x413,0x43e,0x442,0x43e,0x432,0x43e,0};
    assert(a.model==3120 && a.value==wide(ready));
    e.updateLabel(1098,"Запись");assert(a.value[0]==0x417 && a.value.size()==6);
    e.updateLabel(1041,"Слот A");assert(a.value[0]==0x421 && a.value.size()==6);
    for(int i=0;i<kChoiceCount;i++){
        const Choice& ch=kChoices[i];
        for(int v=0;v<ch.n;v++){
            e.rowTable(ch.name,ch.shown[v],ch.base+1);
            unsigned short w[160];
            if(ch.base==4000 || ch.base==4120){
                const char* title=ch.base==4000?"Автооткрытие":"Звонки по Bluetooth";
                assert(a.rows[0][0]==wide(devices::utf16(title,w,160)));
                assert(a.rows[0][1].empty());
            }else{
                assert(a.rows[0][1]==wide(devices::utf16(e.menuCaption(ch.shown[v]),w,160)));
            }
            e.choiceTable(ch,v);
            assert(a.model==ch.base+8);
            if(i==kBtChoice){
                assert(ch.n==2 && !strcmp(ch.values[0],"auto") && !strcmp(ch.values[1],"always"));
                assert(a.rows[0][0]==wide(devices::utf16("Только Android Auto",w,160)));
                assert(a.rows[1][0]==wide(devices::utf16("Android Auto и CarPlay",w,160)));
                assert(a.rows[0][1].empty() && a.rows[1][1].empty());
            }
            for(int r=0;r<ch.n;r++)assert(a.icons[r]==(r==v?g_markOn:g_markOff));
        }
    }
    e.choiceTable(kChoices[kLayoutChoice],0);
    assert(a.model==4108 && a.rows[0][0][0]==0x412 && a.rows[0][1][4]==0xd7);
    e.forwardRows();
    for(int r=0;r<kForwardCount;r++)assert(a.icons[r]==(r%2==0?g_tickOn:g_tickOff));
    unsigned short w[160];
    assert(a.rows[3][0]==wide(devices::utf16("MENU",w,160)));
    assert(a.rows[3][1]==wide(devices::utf16("Главный экран",w,160)));
    assert(ruchoices::useRussian(14,false));
    assert(!ruchoices::useRussian(2,true) && !ruchoices::useRussian(3,true));
    assert(ruchoices::useRussian(0,true) && ruchoices::useRussian(255,true));
    assert(!ruchoices::useRussian(14.5,false));
    sendLanguage("{\"language\":2}");
    assert(!g_menuRu);
    assert(access(kClusterRu,F_OK)!=0);
    e.menuRu=g_menuRu;
    for(int i=0;i<kChoiceCount;i++){
        const Choice& ch=kChoices[i];
        for(int v=0;v<ch.n;v++){
            e.rowTable(ch.name,ch.shown[v],ch.base+1);
            assert(a.model==ch.base+1);
            for(size_t k=0;k<a.rows[0][0].size();++k)assert(a.rows[0][0][k]<0x400);
            unsigned short w[160];
            if(ch.base==4000 || ch.base==4120){
                const char* title=ch.base==4000?"Auto-open":"Keep Bluetooth";
                assert(a.rows[0][0]==wide(devices::utf16(title,w,160)));
                assert(a.rows[0][1].empty());
            }else{
                assert(a.rows[0][1]==wide(devices::utf16(ch.shown[v],w,160)));
            }
            e.choiceTable(ch,v);
            for(int r=0;r<ch.n;r++){
                assert(a.icons[r]==(r==v?g_markOn:g_markOff));
                for(int c=0;c<2;++c)for(size_t k=0;k<a.rows[r][c].size();++k)
                    assert(a.rows[r][c][k]<0x400);
            }
        }
    }
    e.shownForwards=-1;
    e.forwardRows();
    for(int r=0;r<kForwardCount;r++)for(int c=0;c<2;++c)
        for(size_t k=0;k<a.rows[r][c].size();++k)assert(a.rows[r][c][k]<0x400);
    e.shownOverlayRow=-1;
    e.overlayRow();
    assert(a.model==kOverlayRow+1 && a.rows[0][0][0]=='O');
    puts("EN/RU UTF-16 labels, native selection marks and button checkboxes, one OPTION action and direct settings OK");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'ui.cpp'
    path.write_text(source)
    exe=path.with_suffix('.exe')
    subprocess.run([os.environ.get('CXX','c++'),'-std=gnu++98','-I',root,path,'-o',exe],check=True)
    subprocess.run([exe],cwd=tmp,check=True)
