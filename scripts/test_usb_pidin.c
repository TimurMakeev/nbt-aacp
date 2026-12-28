/* Host regression test. The QNX spawn call is simulated with posix_spawn and
 * the signal function only records requests. No system process is signalled.
 * cc -std=gnu99 -pthread -Isrc/carplay/test_usb_stub -Isrc/carplay scripts/test_usb_pidin.c -o /tmp/test_usb_pidin
 */
#include <assert.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <spawn.h>
#include <unistd.h>
#include <sys/wait.h>

struct inheritance { int flags; };
static int failure;
static int terms;
static pid_t received[4];
static pid_t spawn(const char *path, int count, const int *map, const struct inheritance *inherit,
                   char *const args[], char *const env[])
{
    assert(!strcmp(path, "/bin/pidin") && !strcmp(args[0], "pidin") && !strcmp(args[1], "arg") && !args[2]);
    assert(count == 3 && !inherit->flags && map[0] == 0 && map[2] == 2 && !env);
    if (failure == 1) { errno = EACCES; return -1; }
    char *fixture =
        "  1 io-audio -dipod busno=0,devno=1\n"
        "  71100 /opt/mm/bin/io-fs-media -dipod,transport=usb:busno=0:devno=1\n"
        "  71101 io-audio -dipod busno=0,devno=1,other\n"
        "  71102 io-audio -dipod busno=0,devno=10\n"
        "  71103 io-audio -dipod busno=1,devno=1\n"
        "  71104 another io-audio -dipod busno=0,devno=1\n"
        "  71105 io-audio -dother busno=0,devno=1";
    char *argv[] = {"echo", fixture, NULL};
    char *empty[] = {NULL};
    posix_spawn_file_actions_t act;
    assert(!posix_spawn_file_actions_init(&act));
    assert(!posix_spawn_file_actions_adddup2(&act, map[1], 1));
    pid_t pid;
    assert(!posix_spawn(&pid, failure == 2 ? "/usr/bin/false" : "/bin/echo", &act, NULL, argv, empty));
    assert(!posix_spawn_file_actions_destroy(&act));
    return pid;
}
#include "zig_nbt/read_pipe.c"

static int record_signal(pid_t pid, int sig)
{
    if (!sig) return -1;
    assert(sig == SIGTERM && terms < 4);
    received[terms++] = pid;
    return 0;
}
#define kill record_signal
#define popen nbt_read_open
#define pclose nbt_read_close
#define main transfers_test
#include "../src/carplay/test_usb_host.c"
#undef main
#undef kill
#undef popen
#undef pclose

int main(void)
{
    assert(!nbt_read_open("unrelated", "r") && errno == EINVAL);
    failure = 1;
    assert(!end_ipod_handlers(0, 1) && !terms);
    assert(strstr(g_log, "pidin did not run:") && strstr(g_log, "errno "));
    failure = 2;
    assert(!end_ipod_handlers(0, 1) && !terms);
    assert(strstr(g_log, "pidin failed (wait status"));
    failure = 0;
    assert(!end_ipod_handlers(0, 2) && !terms);
    assert(end_ipod_handlers(0, 1) == 2 && terms == 2);
    assert(received[0] == 71100 && received[1] == 71101);
    assert(!reader && waitpid(-1, NULL, WNOHANG) == -1 && errno == ECHILD);
    puts("PASS: spawn, failures, retries, exact iPod handlers, other USB devices, child cleanup");
    return 0;
}
