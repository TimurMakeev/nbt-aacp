/* Startup for freestanding test executables on x86 Neutrino. */
#include <stdlib.h>
extern void _init_libc(int, char **, char **, void *, void *);
extern int main(int, char **);
void *__dso_handle __attribute__((visibility("hidden"))) = &__dso_handle;
typedef void (*init_fn)(void);
extern init_fn __init_array_start[], __init_array_end[];
__attribute__((noreturn,used)) void nbt_start(unsigned *stack, void *cleanup)
{
    int argc = (int) stack[0];
    char **argv = (char **)(stack + 1);
    char **env = argv + argc + 1, **end = env;
    while (*end) ++end;
    _init_libc(argc, argv, env, end + 1, cleanup);
    for (init_fn *p = __init_array_start; p < __init_array_end; ++p) (*p)();
    exit(main(argc, argv));
}
__asm__(".text\n.globl _start\n_start:\n"
        "movl %esp,%eax\nandl $-16,%esp\nsubl $8,%esp\n"
        "pushl %edx\npushl %eax\ncall nbt_start\nud2\n");
