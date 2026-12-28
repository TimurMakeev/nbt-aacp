// SPDX-License-Identifier: GPL-3.0-only
// Compact details for the right column in iDrive. Web settings keep full descriptions.
#ifndef NBT_RU_CHOICES_HPP
#define NBT_RU_CHOICES_HPP
#include "settings.hpp"

namespace ruchoices {
// CDS vehicle.language (BMW): 14 = Russian, 2/3 = UK/US English.
// Keep the last valid choice on a missing or invalid CDS response.
inline bool useRussian(double language,bool previous) {
    if(!(language>=1 && language<255) || language!=(int)language)return previous;
    return language==14;
}
struct Row {
    const char* title; const char* detail;
    Row(const char* t,const char* d):title(t),detail(d) {}
};
inline Row forward(unsigned index,bool ru) {
    switch(settings::kForwards[index].flag) {
    case settings::kFlagMediaPhone: return Row("MEDIA",ru?"Музыка":"Music");
    case settings::kFlagTelCp: return Row("TEL",ru?"Набор номера":"Dialler");
    case settings::kFlagNavPhone: return Row("NAV",ru?"Навигация":"Navigation");
    case settings::kFlagPushHome: return Row(ru?"Удержание шайбы":"Long press",ru?"Главный экран":"Home screen");
    default: return Row(settings::kForwards[index].title,settings::kForwards[index].about);
    }
}
inline const char* detail(const settings::Choice& choice,unsigned index,bool ru) {
    static const struct { unsigned base; const char* value; const char* en; const char* ru; } rows[]={
        {4000,"never","Manual","Вручную"}, {4000,"startup","iDrive startup","Старт iDrive"}, {4000,"always","On connection","При подключении"},
        {4020,"auto","Vehicle setting","По автомобилю"}, {4020,"left","Driver on left","Левый руль"}, {4020,"right","Driver on right","Правый руль"},
        {4040,"auto","Headlights","По свету фар"}, {4040,"day","Light mode","Всегда светлое"}, {4040,"night","Dark mode","Всегда тёмное"},
        {4060,"f3","F3","F3"}, {4060,"f6","F6","F6"},
        {4080,"bmw","BMW style","Как в BMW"}, {4080,"compact","At the top","Сверху"}, {4080,"off","No indicator","Без индикатора"},
        {4100,"full","1280×480","1280×480"}, {4100,"split","800×480 + iDrive","800×480 + iDrive"}, {4100,"mini","Side margins","Поля по краям"},
        {4140,"trip","Trip and fuel","Путь и расход"}, {4140,"vehicle","Vehicle data","Данные авто"},
        {4140,"all","Large widget","Большой виджет"}, {4140,"none","No widget","Без виджета"},
        {4160,"back","Back to iDrive","Назад в iDrive"}, {4160,"menu","iDrive menu","Меню iDrive"},
        {4160,"fav8","Favourite 8","Избранное № 8"}, {4160,"none","Stay in session","Остаться в сеансе"}
    };
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);++i)
        if(choice.base==rows[i].base && !strcmp(choice.values[index],rows[i].value))return ru?rows[i].ru:rows[i].en;
    return "";
}
}
#endif
