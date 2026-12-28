/* Partial i386 test ABI. Storage beyond the accessed fields is opaque.
 * Only use these interfaces in the isolated Neutrino guest. */
#pragma once
#include "posix_nbt.h"
#ifdef __cplusplus
extern "C" {
#endif
int pathmgr_symlink(const char *,const char *);
int pathmgr_unlink(const char *);
struct statvfs {
    uint32_t f_bsize, f_frsize, f_blocks, high_blocks, f_bfree, high_free, f_bavail;
    uint32_t opaque[64];
};
int statvfs(const char *,struct statvfs *);
typedef struct { uint32_t bits[2]; } sigset_t;
struct sigaction { void (*sa_handler)(int); int sa_flags; sigset_t sa_mask; uint32_t opaque[12]; };
typedef uint32_t sigjmp_buf[128];
struct inheritance {
    unsigned flags;
    int pgroup;
    sigset_t sigmask, sigdefault;
    uint32_t opaque[48];
};
#define SPAWN_SETGROUP 1
#define SPAWN_SETSIGMASK 2
#define SPAWN_SETSIGDEF 4
#define SPAWN_NOZOMBIE 8192
#define SPAWN_NEWPGROUP 0
int spawn(const char *,int,const int *,const struct inheritance *,char *const[],char *const[]);
int sigfillset(sigset_t *);
int sigemptyset(sigset_t *);
int sigaction(int,const struct sigaction *,struct sigaction *);
int sigsetjmp(sigjmp_buf,int) __attribute__((returns_twice));
void siglongjmp(sigjmp_buf,int) __attribute__((noreturn));
typedef struct { uint64_t vaddr,size; unsigned flags; uint8_t opaque[28]; } procfs_mapinfo;
typedef struct { uint64_t vaddr; char path[1]; uint8_t padding[7]; } procfs_debuginfo;
#define DCMD_PROC_MAPINFO (0x40000802u | (sizeof(procfs_mapinfo) << 16))
#define DCMD_PROC_MAPDEBUG_BASE (0x40000803u | (sizeof(procfs_debuginfo) << 16))
#define S_IFREG 0100000
#define S_IFCHR 0020000
#define _FTYPE_ANY 0
#define _RESMGR_FLAG_BEFORE 1
#define _RESMGR_DETACH_ALL 0
#define _RESMGR_CONNECT_NFUNCS 8
#define _RESMGR_IO_NFUNCS 26
#define _IO_FLAG_RD 1
#define _IO_FLAG_WR 2
typedef struct nbt_dispatch dispatch_t;
typedef struct nbt_context dispatch_context_t;
typedef struct { int rcvid; struct { uint32_t node, source; pid_t pid; pthread_t tid; } info; } resmgr_context_t;
typedef struct { struct { uint32_t prefix[5], ioflag; } connect; } io_open_t;
typedef struct { uint64_t opaque[64]; } iofunc_attr_t;
typedef iofunc_attr_t RESMGR_HANDLE_T;
typedef struct {
    unsigned nfuncs;
    int (*open)(resmgr_context_t *,io_open_t *,RESMGR_HANDLE_T *,void *);
    void (*unlink)(void), (*rename)(void), (*mknod)(void), (*readlink)(void),
         (*link)(void), (*unblock)(void), (*mount)(void);
} resmgr_connect_funcs_t;
typedef struct { unsigned nfuncs; void (*ops[_RESMGR_IO_NFUNCS])(void); } resmgr_io_funcs_t;
typedef struct { unsigned flags, nparts_max, msg_max_size, opaque[5]; } resmgr_attr_t;
dispatch_t *dispatch_create(void);
int dispatch_destroy(dispatch_t *);
dispatch_context_t *dispatch_context_alloc(dispatch_t *);
void dispatch_context_free(dispatch_context_t *);
dispatch_context_t *dispatch_block(dispatch_context_t *);
int dispatch_handler(dispatch_context_t *);
int dispatch_timeout(dispatch_t *,const struct timespec *);
void iofunc_func_init(unsigned,resmgr_connect_funcs_t *,unsigned,resmgr_io_funcs_t *);
void iofunc_attr_init(iofunc_attr_t *,mode_t,iofunc_attr_t *,void *);
int resmgr_attach(dispatch_t *,resmgr_attr_t *,const char *,int,unsigned,
                  const resmgr_connect_funcs_t *,const resmgr_io_funcs_t *,RESMGR_HANDLE_T *);
int resmgr_detach(dispatch_t *,int,unsigned);
#ifdef __cplusplus
}
#endif
