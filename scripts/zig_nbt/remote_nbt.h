/* Minimal Neutrino 6.5/i386 interfaces used by the local build.
 * Sizes are explicit, including QNX's trailing padding. Unused portions
 * remain opaque. See the 6.5 SchedCtl and /proc reference tables. */
#pragma once
#include "process_nbt.h"
#ifdef __cplusplus
extern "C" {
#endif
#define SIGWINCH 20
#define S_ISSOCK(m) (((m)&0xf000)==0xc000)
typedef unsigned nfds_t;
void sync(void);
int pause(void);
typedef int64_t off64_t;
#define PROT_NONE 0
#define MAP_TYPE 15
#define MAP_FIXED 0x10
#define MAP_LAZY 0x80
#define MAP_STACK 0x1000
#define MAP_NOINIT 0x4000
#define MAP_PHYS 0x10000
#define MAP_ANON 0x80000
#define NOFD (-1)
void *mmap64(void *, size_t, int, int, int, off64_t);
int mem_offset64(const void *,int,size_t,off64_t *,size_t *);

typedef struct {
    pid_t pid;
    unsigned char before_count[100];
    uint32_t num_threads, timer_count;
    uint64_t start_time, utime, stime;
    unsigned char child_times[16];
    uint8_t priority, unused[119];
} procfs_info;
typedef struct {
    pid_t pid;
    pthread_t tid;
    unsigned char reason[8];
    uint64_t ip, sp, stkbase, tls;
    uint32_t stksize;
    unsigned char before_sutime[116];
    uint64_t sutime;
    unsigned char unused[48];
} procfs_status;
#define DCMD_PROC_INFO 0x41100801u
#define DCMD_PROC_TIDSTATUS 0xc0e00807u
#define SCHED_APS_QUERY_PARMS 200
#define SCHED_APS_QUERY_PARTITION 204
#define SCHED_APS_PARTITION_STATS 207
#define APS_INIT_DATA(ptr) memset((ptr),0,sizeof(*(ptr)))
typedef struct {
    uint64_t per_ms, windowsize_cycles, windowsize2_cycles, windowsize3_cycles;
    uint32_t policy[3];
    uint16_t num_partitions;
    unsigned char unused[18];
} sched_aps_info;
typedef struct {
    uint64_t budget[2];
    char name[16];
    int16_t parent;
    uint16_t budget_percent;
    unsigned char reserved[36];
    int16_t id;
    unsigned char pad[6];
} sched_aps_partition_info;
typedef struct {
    uint64_t run_time_cycles, critical, run_time_cycles_w2, critical2, run_time_cycles_w3, critical3;
    unsigned char reserved[24];
    int16_t id;
    unsigned char pad[6];
} sched_aps_partition_stats;
int SchedCtl(int, void *, size_t);
#ifdef __cplusplus
}
#define NBT_SIZE static_assert
#else
#define NBT_SIZE _Static_assert
#endif
NBT_SIZE(sizeof(procfs_info)==272 && sizeof(procfs_status)==224, "procfs record length");
NBT_SIZE(sizeof(sched_aps_info)==64 && sizeof(sched_aps_partition_info)==80 &&
         sizeof(sched_aps_partition_stats)==80, "APS record length");
#undef NBT_SIZE
