/* Freestanding compile tests only. Standard C declarations for the NBT x86 ABI.
 * Do not substitute Linux, Windows or host-test device structures. */
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <stdarg.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef int ssize_t;
typedef struct { unsigned state; unsigned short pending; unsigned short length; } mbstate_t;
typedef int pid_t;
typedef unsigned time_t;
typedef struct nbt_file FILE;
extern FILE _Stdout, _Stdin, _Stderr;
#define stdout (&_Stdout)
#define stdin (&_Stdin)
#define stderr (&_Stderr)
#define EOF (-1)
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#define EXIT_SUCCESS 0
#define EXIT_FAILURE 1
#define BUFSIZ 1024
int printf(const char *,...); int fprintf(FILE *, const char *,...);
int vfprintf(FILE *,const char *,va_list); int vprintf(const char *,va_list);
int snprintf(char *,size_t,const char *,...); int sprintf(char *,const char *,...);
int vsnprintf(char *,size_t,const char *,va_list); int vsprintf(char *,const char *,va_list);
int sscanf(const char *,const char *,...); int fscanf(FILE *,const char *,...);
int fflush(FILE *); int puts(const char *); int fputs(const char *,FILE *);
int putchar(int); int fputc(int,FILE *); int fgetc(FILE *); int getc(FILE *); int putc(int,FILE *);
FILE *fopen(const char *,const char *); int fclose(FILE *); long ftell(FILE *); int fseek(FILE *,long,int);
FILE *freopen(const char *,const char *,FILE *);
int feof(FILE *); int ferror(FILE *); void rewind(FILE *); void perror(const char *);
size_t fread(void *,size_t,size_t,FILE *); size_t fwrite(const void *,size_t,size_t,FILE *);
char *fgets(char *,int,FILE *); int remove(const char *); int rename(const char *,const char *);
void *malloc(size_t); void *calloc(size_t,size_t); void *realloc(void *,size_t); void free(void *);
int posix_memalign(void **,size_t,size_t); void *memalign(size_t,size_t);
void exit(int) __attribute__((noreturn)); void _exit(int) __attribute__((noreturn));
void abort(void) __attribute__((noreturn));
int abs(int); long labs(long); long long llabs(long long); int atoi(const char *); double atof(const char *);
typedef struct { int quot, rem; } div_t;
typedef struct { long quot, rem; } ldiv_t;
typedef struct { long long quot, rem; } lldiv_t;
div_t div(int,int); ldiv_t ldiv(long,long); lldiv_t lldiv(long long,long long);
long atol(const char *); long long atoll(const char *); int rand(void); void srand(unsigned);
long strtol(const char *,char **,int); unsigned long strtoul(const char *,char **,int);
long long strtoll(const char *,char **,int); unsigned long long strtoull(const char *,char **,int);
double strtod(const char *,char **); float strtof(const char *,char **); char *getenv(const char *);
void qsort(void *,size_t,size_t,int (*)(const void *, const void *));
void *bsearch(const void *,const void *,size_t,size_t,int (*)(const void *,const void *));
void *memcpy(void *,const void *,size_t); void *memmove(void *,const void *,size_t);
void *memset(void *,int,size_t); int memcmp(const void *,const void *,size_t); void *memchr(const void *,int,size_t);
char *strcpy(char *,const char *); char *strncpy(char *,const char *,size_t); char *strdup(const char *);
char *strchr(const char *,int); char *strrchr(const char *,int); char *strstr(const char *,const char *);
char *strcat(char *,const char *); char *strncat(char *,const char *,size_t); size_t strlen(const char *);
char *strtok(char *,const char *); char *strtok_r(char *,const char *,char **); char *strerror(int);
int strcmp(const char *,const char *); int strncmp(const char *,const char *,size_t);
int strcasecmp(const char *,const char *); int strncasecmp(const char *,const char *,size_t);
size_t strspn(const char *,const char *); size_t strcspn(const char *,const char *); char *strpbrk(const char *,const char *);
int isupper(int); int islower(int); int isdigit(int); int isspace(int); int isalpha(int); int isalnum(int);
int isprint(int); int isxdigit(int); int tolower(int); int toupper(int); int iscntrl(int); int ispunct(int);
int isgraph(int); int isblank(int);
time_t time(time_t *); double difftime(time_t,time_t);
int *__get_errno_ptr(void);
#define errno (*__get_errno_ptr())
#define alloca(n) __builtin_alloca(n)
#define assert(c) ((c) ? (void)0 : abort())
#define PRId64 "lld"
#define PRIi64 "lli"
#define PRIu64 "llu"
#define PRIx64 "llx"
#define PRIX64 "llX"
#define PRId32 "d"
#define PRIu32 "u"
#define PRIx32 "x"
#define PRIX32 "X"
#define PRId16 "d"
#define PRIu16 "u"
#define PRIu8 "u"
#define SCNd64 "lld"
#define SCNu64 "llu"
#define PRIdPTR "d"
#define PRIuPTR "u"
#define PRIxPTR "x"
#define M_PI 3.14159265358979323846
#define M_PI_2 1.57079632679489661923
#define M_SQRT2 1.41421356237309504880
#define M_LN2 0.69314718055994530942
#define M_SQRT1_2 0.70710678118654752440
#define HUGE_VAL __builtin_huge_val()
#define HUGE_VALF __builtin_huge_valf()
#define NAN __builtin_nanf("")
#define INFINITY __builtin_inff()
#define FP_NAN 0
#define FP_INFINITE 1
#define FP_ZERO 2
#define FP_SUBNORMAL 3
#define FP_NORMAL 4
#ifndef __cplusplus
#define isnan(x) __builtin_isnan(x)
#define isinf(x) __builtin_isinf(x)
#define isfinite(x) __builtin_isfinite(x)
#define signbit(x) __builtin_signbit(x)
#endif
#define NBT_UNARY(x) double x(double); float x##f(float)
NBT_UNARY(sin); NBT_UNARY(cos); NBT_UNARY(tan); NBT_UNARY(asin); NBT_UNARY(acos);
NBT_UNARY(atan); NBT_UNARY(sinh); NBT_UNARY(cosh); NBT_UNARY(tanh); NBT_UNARY(fabs);
NBT_UNARY(exp); NBT_UNARY(exp2); NBT_UNARY(log); NBT_UNARY(log2); NBT_UNARY(log10);
NBT_UNARY(round); NBT_UNARY(trunc); NBT_UNARY(floor); NBT_UNARY(ceil); NBT_UNARY(sqrt);
NBT_UNARY(cbrt); NBT_UNARY(rint); NBT_UNARY(erf); NBT_UNARY(expm1); NBT_UNARY(log1p);
#undef NBT_UNARY
#define NBT_BINARY(x) double x(double,double); float x##f(float,float)
NBT_BINARY(pow); NBT_BINARY(atan2); NBT_BINARY(fmod); NBT_BINARY(copysign); NBT_BINARY(hypot);
NBT_BINARY(fmax); NBT_BINARY(fmin);
#undef NBT_BINARY
double ldexp(double,int); float ldexpf(float,int); double frexp(double,int *); float frexpf(float,int *);
long lrint(double); long lrintf(float); long long llrint(double); long long llrintf(float);
long lround(double); long lroundf(float); long long llround(double); long long llroundf(float);
int close(int); ssize_t read(int,void *,size_t); ssize_t write(int,const void *,size_t); int unlink(const char *);
unsigned sleep(unsigned); int usleep(unsigned); int getpid(void);
#ifdef __cplusplus
}
#endif
