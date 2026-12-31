/* Minimal i386 declarations for testing against the local Neutrino runtime.
 * No host libc headers, syscall emulation or replacement library functions. */
#pragma once
#include "portable.h"
#ifdef __cplusplus
extern "C" {
#endif
#define _POSIX_VERSION 200112L
#define _POSIX_THREAD_SAFE_FUNCTIONS 200112L
#define EXDEV 18
#define EILSEQ 88
#define EPERM 1
#define SIGINT 2
#define SIGHUP 1
#define SIGTERM 15
#define SIGILL 4
#define SIGABRT 6
#define SIGFPE 8
#define SIGKILL 9
#define SIGBUS 10
#define SIGSEGV 11
#define SIGPIPE 13
#define SIGALRM 14
#define SIGUSR1 16
#define SIGUSR2 17
#define SIGCHLD 18
#define SIG_DFL ((void (*)(int))0)
#define SIG_IGN ((void (*)(int))1)
#define WNOHANG 64
#define WIFEXITED(s) (((s)&255)==0)
#define WEXITSTATUS(s) (((s)>>8)&255)
#define SCHED_FIFO 1
#define SCHED_RR 2
#define PATH_MAX 1024
typedef int sig_atomic_t;
void (*signal(int,void (*)(int)))(int);
int raise(int);
int kill(pid_t,int); unsigned alarm(unsigned);
pid_t waitpid(pid_t,int *,int); int sched_yield(void);
int isascii(int); FILE *fdopen(int,const char *);
int pipe(int *); int ftruncate(int,long); int shm_open(const char *,int,unsigned);
int chmod(const char *,unsigned); int shm_unlink(const char *);
int devctl(int,int,void *,size_t,int *);
int ioctl(int,unsigned long,...);
typedef int suseconds_t;
typedef unsigned useconds_t;
typedef struct nbt_dir DIR;
struct dirent { uint64_t number, offset; uint16_t record_size, name_size; char d_name[1]; };
DIR *opendir(const char *); int closedir(DIR *); struct dirent *readdir(DIR *);
#define ENOENT 2
#define ESRCH 3
#define EINTR 4
#define EIO 5
#define ENXIO 6
#define EBADF 9
#define ECHILD 10
#define EAGAIN 11
#define EWOULDBLOCK EAGAIN
#define ENOMEM 12
#define EACCES 13
#define EFAULT 14
#define EBUSY 16
#define EEXIST 17
#define ENODEV 19
#define ENOTDIR 20
#define EISDIR 21
#define EINVAL 22
#define ENFILE 23
#define EMFILE 24
#define EFBIG 27
#define ENOSPC 28
#define EPIPE 32
#define EDOM 33
#define ERANGE 34
#define ENOTSUP 48
#define EDEADLK 45
#define ENODATA 61
#define ETIME 62
#define ECOMM 70
#define EPROTO 71
#define ENAMETOOLONG 78
#define EOVERFLOW 79
#define ENOSYS 89
#define EOPNOTSUPP 103
#define EINPROGRESS 236
#define EALREADY EBUSY
#define ENOTSOCK 238
#define EDESTADDRREQ 239
#define EMSGSIZE 240
#define ENOPROTOOPT 242
#define EPROTONOSUPPORT 243
#define EAFNOSUPPORT 247
#define EADDRINUSE 248
#define EADDRNOTAVAIL 249
#define ENETDOWN 250
#define ENETUNREACH 251
#define ECONNABORTED 253
#define ECONNRESET 254
#define ENOBUFS 255
#define EISCONN 256
#define ENOTCONN 257
#define ESHUTDOWN 258
#define ETIMEDOUT 260
#define ECONNREFUSED 261
#define EHOSTUNREACH 265
#define EOK 0
#define O_RDONLY 0
#define O_WRONLY 1
#define O_RDWR 2
#define O_APPEND 8
#define O_NONBLOCK 128
#define O_CREAT 256
#define O_TRUNC 512
#define O_EXCL 1024
#define F_GETFD 1
#define F_SETFD 2
#define F_GETFL 3
#define F_SETFL 4
#define FD_CLOEXEC 1
#define F_OK 0
#define X_OK 1
#define W_OK 2
#define R_OK 4
#define STDIN_FILENO 0
#define STDOUT_FILENO 1
#define STDERR_FILENO 2
#define _SC_PAGESIZE 11
#define _SC_NPROCESSORS_ONLN 91
#define MAP_SHARED 1
#define MAP_PRIVATE 2
#define MAP_FAILED ((void *)-1)
#define PROT_READ 256
#define PROT_WRITE 512
#define PROT_EXEC 1024
#define CLOCK_REALTIME 0
#define CLOCK_THREAD_CPUTIME_ID 4
#define WIFSIGNALED(x) (((x)&255)!=0 && ((x)&0xff00)==0)
#define WTERMSIG(x) ((x)&127)
#define RLIMIT_CORE 4
struct rlimit { unsigned rlim_cur, rlim_max; };
int setrlimit(int,const struct rlimit *);
int execl(const char *,const char *,...);
FILE *popen(const char *,const char *);
int pclose(FILE *);
int symlink(const char *,const char *);
ssize_t readlink(const char *,char *,size_t);
int gethostname(char *,size_t);
int dup(int);
unsigned umask(unsigned);
typedef struct { void *base; size_t length; } iov_t;
#define SETIOV(io,p,n) do { (io)->base=(p); (io)->length=(n); } while (0)
int devctlv(int,int,int,int,const iov_t *,const iov_t *,int *);
static inline uint64_t ClockCycles(void) { return __builtin_ia32_rdtsc(); }
#define CLOCK_MONOTONIC 2
#define CLOCKS_PER_SEC 1000000
typedef unsigned mode_t;
typedef long off_t;
typedef unsigned clock_t;
typedef int clockid_t;
struct timeval { time_t tv_sec; int tv_usec; };
struct timespec { time_t tv_sec; long tv_nsec; };
struct tm {
    int tm_sec, tm_min, tm_hour, tm_mday, tm_mon, tm_year, tm_wday, tm_yday, tm_isdst;
    long tm_gmtoff;
    const char *tm_zone;
};
typedef uint32_t dev_t;
typedef uint32_t ino_t;
struct stat {
    ino_t st_ino;
    uint32_t high_inode;
    off_t st_size;
    uint32_t high_size;
    dev_t st_dev, st_rdev;
    uint32_t st_uid, st_gid;
    time_t st_mtime, st_atime, st_ctime;
    mode_t st_mode;
    uint32_t blocks[6];
};
#define S_ISREG(m) (((m)&0xf000)==0x8000)
#define S_IRWXU 0700
#define S_IRWXG 0070
#define S_IRWXO 0007
#define S_ISFIFO(m) (((m)&0xf000)==0x1000)
int lstat(const char *,struct stat *);
#define S_ISDIR(m) (((m)&0xf000)==0x4000)
int stat(const char *,struct stat *); int fstat(int,struct stat *); int mkdir(const char *,mode_t);
int fcntl(int,int,...); int open(const char *,int,...); int access(const char *,int);
struct utimbuf;
int utime(const char *,const struct utimbuf *);
ssize_t pread(int,void *,size_t,off_t);
ssize_t pwrite(int,const void *,size_t,off_t);
off_t lseek(int,off_t,int); int fseeko(FILE *,off_t,int); off_t ftello(FILE *);
int fileno(FILE *); int isatty(int); int fsync(int); void sync(void); int mkstemp(char *); long sysconf(int);
int strerror_r(int,char *,size_t); void setbuf(FILE *,char *); int atexit(void (*)(void));
void *mmap(void *,size_t,int,int,int,off_t); int munmap(void *,size_t); int mprotect(void *,size_t,int);
int clock_gettime(clockid_t,struct timespec *); clock_t clock(void);
int gettimeofday(struct timeval *,void *); int nanospin_ns(unsigned long); int nanosleep(const struct timespec *,struct timespec *);
struct tm *gmtime(const time_t *); struct tm *localtime(const time_t *);
struct tm *gmtime_r(const time_t *,struct tm *); struct tm *localtime_r(const time_t *,struct tm *);
time_t mktime(struct tm *); size_t strftime(char *,size_t,const char *,const struct tm *);
typedef int pthread_t;
typedef struct { unsigned state, owner; } pthread_mutex_t;
typedef struct { unsigned state, owner; } pthread_cond_t;
typedef struct { int complete; pthread_mutex_t lock; } pthread_once_t;
/* Opaque storage passed by pointer to pthread_attr_init/destroy only. */
typedef union { uint64_t align; unsigned char storage[192]; } pthread_attr_t;
#define PTHREAD_CREATE_DETACHED 1
int pthread_attr_init(pthread_attr_t *); int pthread_attr_destroy(pthread_attr_t *);
int pthread_attr_setstacksize(pthread_attr_t *,size_t);
int pthread_attr_setdetachstate(pthread_attr_t *,int);
struct sched_param { int sched_priority; unsigned ancillary[15]; };
int pthread_getschedparam(pthread_t,int *,struct sched_param *);
int pthread_setschedparam(pthread_t,int,const struct sched_param *);
#define RTLD_LAZY 1
#define RTLD_GLOBAL 256
#define _IOLBF 1
#define _IONBF 2
#define SSIZE_MAX 2147483647
int setvbuf(FILE *,char *,int,size_t);
int truncate(const char *,long);
pid_t fork(void); int execv(const char *,char *const *); int setpgid(pid_t,pid_t);
pid_t setsid(void);
int dup2(int,int); int setenv(const char *,const char *,int); int unsetenv(const char *);
int chdir(const char *); unsigned geteuid(void); int mkfifo(const char *,mode_t);
unsigned getuid(void); unsigned getgid(void); unsigned getegid(void);
void clearerr(FILE *);
int getppid(void); int rmdir(const char *); int system(const char *);
char *getcwd(char *,size_t);
#ifndef FD_SETSIZE
#define FD_SETSIZE 256
typedef struct { uint32_t words[FD_SETSIZE/32]; } fd_set;
#define FD_ZERO(set) ((void)memset((set),0,sizeof(fd_set)))
#define FD_SET(n,set) ((void)((set)->words[(n)/32] |= 1U << ((n)%32)))
#define FD_ISSET(n,set) (((set)->words[(n)/32] >> ((n)%32)) & 1)
#define FD_CLR(n,set) ((void)((set)->words[(n)/32] &= ~(1U << ((n)%32))))
int select(int,fd_set *,fd_set *,fd_set *,struct timeval *);
#endif
typedef struct { int fields[8]; } pthread_mutexattr_t;
typedef int pthread_key_t;
#define PTHREAD_MUTEX_RECURSIVE 2
int pthread_key_create(pthread_key_t *,void (*)(void *));
int pthread_key_delete(pthread_key_t);
static inline int pthread_equal(pthread_t a,pthread_t b) { return a == b; }
void pthread_exit(void *) __attribute__((noreturn));
int pthread_setspecific(pthread_key_t,const void *);
void *pthread_getspecific(pthread_key_t);
int pthread_mutexattr_init(pthread_mutexattr_t *);
int pthread_mutexattr_settype(pthread_mutexattr_t *,int);
int pthread_mutexattr_destroy(pthread_mutexattr_t *);
typedef struct { int fields[8]; } pthread_condattr_t;
#define PTHREAD_MUTEX_INITIALIZER {0x80000000u,0xffffffffu}
#define PTHREAD_COND_INITIALIZER {0xfffffffbu,0xffffffffu}
#define PTHREAD_ONCE_INIT {0,PTHREAD_MUTEX_INITIALIZER}
int pthread_condattr_init(pthread_condattr_t *);
int pthread_condattr_destroy(pthread_condattr_t *);
int pthread_condattr_setclock(pthread_condattr_t *,clockid_t);
int pthread_create(pthread_t *,const pthread_attr_t *,void *(*)(void *),void *);
pthread_t pthread_self(void); int pthread_join(pthread_t,void **); int pthread_detach(pthread_t);
int pthread_cancel(pthread_t); int pthread_once(pthread_once_t *,void (*)(void));
int pthread_mutex_init(pthread_mutex_t *,const pthread_mutexattr_t *);
int pthread_mutex_lock(pthread_mutex_t *); int pthread_mutex_unlock(pthread_mutex_t *);
int pthread_mutex_trylock(pthread_mutex_t *); int pthread_mutex_destroy(pthread_mutex_t *);
int pthread_cond_init(pthread_cond_t *,const pthread_condattr_t *); int pthread_cond_destroy(pthread_cond_t *);
int pthread_cond_wait(pthread_cond_t *,pthread_mutex_t *);
int pthread_cond_timedwait(pthread_cond_t *,pthread_mutex_t *,const struct timespec *);
int pthread_cond_signal(pthread_cond_t *); int pthread_cond_broadcast(pthread_cond_t *);
void *dlopen(const char *,int); void *dlsym(void *,const char *); int dlclose(void *); char *dlerror(void);
#define RTLD_NOW 2
#define RTLD_LOCAL 512
#ifdef __cplusplus
}
#endif
