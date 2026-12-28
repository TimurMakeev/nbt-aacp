// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Valentin Radu
//
// dr_page.hpp - the grey lines of iDrive's page Advanced > Dead reckoning (page 61, user 2026-12-15): what nbt_carplay
// learned of the wheels and the yaw rate (cp_dr.c), or how far the learning is. Free text, as on the logging page.
//   ram    /fs/ram3/nbt-aa-dr (key=value, cp_loc_feed.c), "" = none: the current session's (live), or the last one's
//          since the head unit's start
//   kept   carplay/wheel-scale in the package: "<m per tick> <sign>", learned=, changed=, updates= ("" = none)
//   keptAt that file's time, for the first version's file, which has no dates
// Pure, host-tested (test_dr_page_host.cpp).
#ifndef NBT_DR_PAGE_HPP
#define NBT_DR_PAGE_HPP

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

namespace drpage {

enum { kLines = 6, kWidth = 160 };

// the text after "key=" at a line's start, 0 = none
inline const char* find(const char* text, const char* key) {
    const size_t n = strlen(key);
    for (const char* p = text; p; p = strchr(p, '\n'), p = p ? p + 1 : 0)
        if (!strncmp(p, key, n) && p[n] == '=') return p + n + 1;
    return 0;
}
inline double num(const char* text, const char* key) { const char* p = find(text, key); return p ? atof(p) : 0; }
inline bool is(const char* text, const char* key, const char* v) {
    const char* p = find(text, key);
    return p && !strncmp(p, v, strlen(v)) && (p[strlen(v)] == '\n' || !p[strlen(v)]);
}

// "15 Dec 2026, 18:52" in iDrive's time zone, with "UTC" where that is not known (the unit's clock runs in UTC)
inline void date(double utc, char* out, size_t size, bool ru) {
    static const char* const mon[] = {"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"};
    static const char* const months[] = {"янв","фев","мар","апр","май","июн","июл","авг","сен","окт","ноя","дек"};
    const time_t t = (time_t)utc;
    struct tm l, u;
    memset(&l, 0, sizeof(l));
    memset(&u, 0, sizeof(u));
    localtime_r(&t, &l);
    gmtime_r(&t, &u);
    snprintf(out, size, "%d %s %d, %02d:%02d%s", l.tm_mday, (ru ? months : mon)[(unsigned)l.tm_mon % 12], l.tm_year + 1900, l.tm_hour,
             l.tm_min, l.tm_hour == u.tm_hour && l.tm_min == u.tm_min ? " UTC" : "");
}

// the lines, an empty one is hidden; true = there is something to reset
inline bool lines(const char* ram, const char* kept, double keptAt, bool live, char out[kLines][kWidth], bool ru = false) {
    char d[48];
    double scale = 0;
    int sign = 0;
    for (int i = 0; i < kLines; ++i) out[i][0] = 0;
    const bool have = sscanf(kept, "%lf %d", &scale, &sign) == 2 && scale > 0.0001 && scale < 1 && (sign == 1 || sign == -1);
    if (live && is(ram, "state", "learning")) {
        const int p = (int)num(ram, "paths"), pn = (int)num(ram, "paths_need"), t = (int)num(ram, "turns"),
                  tn = (int)num(ram, "turns_need");
        snprintf(out[0], kWidth, (ru ? "Калибровка, %d %%" : "Status: learning, %d %%"), (pn > 0 ? 50 * p / pn : 0) + (tn > 0 ? 50 * t / tn : 0));
        snprintf(out[1], kWidth, (ru ? "1. Прямые участки по 100 м — %d из %d%s" : "Step 1: steady stretches of 100 m: %d of %d%s"), p, pn, p >= pn ? (ru ? ", готово" : ", done") : "");
        snprintf(out[2], kWidth, (ru ? "2. Повороты — %d из %d%s" : "Step 2: bends: %d of %d%s"), t, tn, t >= tn ? (ru ? ", готово" : ", done") : "");
        snprintf(out[3], kWidth, "%s", p >= pn && t >= tn ? (ru ? "Слишком большой разброс. Сохраняйте скорость" : "The stretches still differ too much: drive on steadily") :
                 p < pn && t < tn ? (ru ? "Нужны прямые участки и повороты на скорости выше 18 км/ч" : "Drive above 18 km/h: straight at a steady speed, and bends") :
                 p < pn ? (ru ? "Двигайтесь прямо с постоянной скоростью выше 18 км/ч" : "Drive straight above 18 km/h at a steady speed") : (ru ? "Осталось пройти повороты на скорости выше 18 км/ч" : "Take some bends above 18 km/h"));
        snprintf(out[4], kWidth, "%s", (ru ? "До конца калибровки не отключайте CarPlay" : "Keep CarPlay connected until it is ready"));
        return p > 0 || t > 0;
    }
    if (!have) {
        snprintf(out[0], kWidth, "%s", (ru ? "Калибровка не выполнена" : "Status: not learned yet"));
        snprintf(out[1], kWidth, "%s", (ru ? "Для начала подключите CarPlay и начните движение" : "Connect CarPlay and drive to start learning"));
        return false;
    }
    if (live && is(ram, "state", "active")) snprintf(out[0], kWidth, "%s", (ru ? "Навигация без GPS активна" : "Status: in use, no GPS at the moment"));
    else if (live && is(ram, "state", "waiting"))
        snprintf(out[0], kWidth, (ru ? "Калибровка завершена, %s" : "Status: learned, but %s"), is(ram, "why", "no yaw rate") ? (ru ? "нет данных о повороте" : "no yaw rate from the car") :
                                                                                           (ru ? "нет данных от колёс" : "no wheel data from the car"));
    else snprintf(out[0], kWidth, "%s", (ru ? "Готово" : "Status: ready"));
    const double learned = num(kept, "learned") > 0 ? num(kept, "learned") : keptAt, changed = num(kept, "changed");
    const int updates = (int)num(kept, "updates");
    if (learned > 0) date(learned, d, sizeof(d), ru);
    snprintf(out[1], kWidth, (ru ? "Калибровка — %s" : "Learned: %s"), learned > 0 ? d : (ru ? "дата неизвестна" : "date not known"));
    if (updates <= 0) snprintf(out[2], kWidth, "%s", (ru ? "Изменений нет" : "Last changed: never"));
    else {
        if (changed > 0) date(changed, d, sizeof(d), ru);
        snprintf(out[2], kWidth, (ru ? "Изменено %s (обновлений %d%s)" : "Last changed: %s (%d update%s)"), changed > 0 ? d : (ru ? "дата неизвестна" : "date not known"), updates, ru || updates == 1 ? "" : "s");
    }
    const double confirmed = num(ram, "confirmed");
    if (confirmed > 0) date(confirmed, d, sizeof(d), ru);
    snprintf(out[3], kWidth, (ru ? "Проверка — %s" : "Last confirmed: %s"), confirmed > 0 ? d : (ru ? "после запуска не проводилась" : "not since the last restart"));
    const int checks = (int)num(ram, "checks");
    if (checks > 0)
        snprintf(out[4], kWidth, (ru ? "Отклонение %.0f м на %.0f м (проверок %d%s)" : "Accuracy: %.0f m off after %.0f m (%d check%s)"), num(ram, "off"), num(ram, "off_after"), checks,
                 ru || checks == 1 ? "" : "s");
    else snprintf(out[4], kWidth, "%s", (ru ? "После запуска точность не измерялась" : "Accuracy: not measured since the last restart"));
    if (num(ram, "gone_m") > 0)
        snprintf(out[5], kWidth, (ru ? "Без GPS отклонение %.0f м на %.0f м" : "Last time without GPS: %.0f m off after %.0f m"), num(ram, "gone_off"), num(ram, "gone_m"));
    return true;
}

}   // namespace drpage

#endif
