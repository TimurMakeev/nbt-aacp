#ifndef NBT_MAP_STATE_H
#define NBT_MAP_STATE_H
/* Local IPC only. All three readers use the same QNX ABI and monotonic clock. */
#define MAP_OPTION "/var/opt/hmi/data/rw/NbtAndroidAutoRT/carplay.mapgestures"
#define MAP_SESSION "/fs/ram3/nbt-aa-map-touch"
#define MAP_TARGET "/fs/ram3/nbt-aa-map-buttons"
#define MAP_HIDDEN "/fs/ram3/nbt-aa-hidden"
struct MapTarget {
    long long at;
    int w, h, x, plus, minus;
};
static inline int map_fresh(const struct MapTarget* t, long long now)
{
    return now >= t->at && now - t->at <= 1250 &&
           t->w >= 480 && t->w <= 4096 && t->h >= 240 && t->h <= 2048 &&
           t->x >= t->w * 3 / 4 && t->x < t->w - 8 &&
           t->plus >= 8 && t->minus > t->plus + 16 && t->minus < t->h - 8;
}
#endif
