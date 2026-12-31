"""Check the real steering-wheel list builders and UTF-16BE payload in both languages."""
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / 'src/android_auto/knob'
knob = (root / 'nbt_knob.cpp').read_text()
plugin = (root / '../../idrive/aa_entry_plugin.cpp').read_text()
assert '/fs/ram3/nbt-aa-cluster-ru' in plugin and '/fs/ram3/nbt-aa-cluster-ru' in knob


def section(start, end):
    a = knob.index(start, knob.index('// nbt_knob sends the cluster'))
    return knob[a:knob.index(end, a)].replace('/fs/ram3/', '')


source = r'''
#include "kombi_list.hpp"
#include "title_wait.hpp"
#include "song_list.hpp"
long long g_skipMs = 0;
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <unistd.h>
long long nowMs(){return 0;}
std::string rt(const char* name){return name;}
''' + section('enum Kind {', 'pthread_mutex_t g_mx') + section('struct List {', 'std::string rt(') + section('void begin(Kind', '// a command for the iPhone') + section('int overlayMode()', '// switches the overlay') + section('void menuList(unsigned', '// --- the steering wheel') + r'''
void row(unsigned i,const char* text,const char* action) {
    assert(g_cur.rows.at(i).text==text && g_cur.act.at(i)==action);
    std::vector<uint8_t> bytes;
    kombi::putText(bytes, g_cur.rows[i].text);
    // All test strings are BMP, so none may be dropped or truncated.
    size_t units=0;
    for(const unsigned char* p=(const unsigned char*)text;*p;++p)
        if((*p & 0xc0)!=0x80)++units;
    assert(bytes.size()==units*2);
}
int main(){
    ringList();row(1,"Accept","accept");
    touchFile("nbt-aa-cluster-ru",0);
    ringList();row(0,"Неизвестный номер","");row(1,"Принять","accept");row(2,"Отклонить","reject");
    g_call.name="Мама";g_call.number="+123";
    dialList();row(1,"Набор номера…","");row(2,"Завершить","hangup");
    callList();row(0,"Мама","");row(1,"+123","");row(2,"Завершить","hangup");
    assert(g_cur.focus==3);
    endedList();row(1,"Вызов завершён","");
    phoneList(true);row(0,"Повторный набор","redial");row(1,"Телефон","phoneapp");row(2,"Избранное недоступно","");
    touchFile("nbt-cp-recents",0);
    phoneList(false);row(2,"Нет недавних вызовов","");
    touchFile("nbt-cp-recents","1\t+123\tAlex\n");
    phoneList(false);row(0,"Alex","dial +123");
    menuList(0);row(0,"Замер средней скорости","avg");row(1,"Поездка","mode 0");row(2,"Автомобиль","mode 1");
    row(3,"Скрыть","mode 2");row(4,"Крупный виджет","mode 3");row(5,"Смещение выкл.","alt");
    touchFile("nbt-aa-avgspeed",0);touchFile("nbt-aa-avgspeed-now","49\n");
    menuList(0);row(0,"Средняя 49 км/ч","avg");
    unlink("nbt-aa-cluster-ru");
    callList();row(0,"Мама","");row(2,"Hang up","hangup");
    menuList(0);row(0,"Average 49 km/h","avg");row(1,"Trip","mode 0");
    puts("Cluster calls, phone lists, overlay, EN/RU and UTF-16BE OK");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'kombi.cpp'
    path.write_text(source)
    exe = path.with_suffix('.exe')
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++11', '-I', root, path, '-o', exe], check=True)
    subprocess.run([exe], cwd=tmp, check=True)
