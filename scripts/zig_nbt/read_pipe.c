/* One sequential reader per process. On Neutrino 6.5,
 * fork() fails once CarPlay has started its watch and USB threads. */
#include <unistd.h>
#include <stdio.h>
#include <errno.h>
#include <string.h>
#include <fcntl.h>
#include <spawn.h>
#include <sys/wait.h>

static FILE *reader;
static pid_t child;

FILE *nbt_read_open(const char *command, const char *mode)
{
#ifdef NBT_SERVICE_PIPE
    /* native_service passes fixed USB commands or a pidin query with a numeric PID. */
    const char *path = "/bin/sh";
    char *args[] = {"sh", "-c", (char *)command, NULL};
#else
    const char *path = "/bin/pidin";
    char *args[] = {"pidin", "arg", NULL};
    if (!command || strcmp(command, "pidin arg")) { errno = EINVAL; return NULL; }
#endif
    struct inheritance inh = {0};
    int ends[2], saved;
    if (!command || !mode || strcmp(mode, "r")) {
        errno = EINVAL;
        return NULL;
    }
    if (reader) { errno = EBUSY; return NULL; }
    if (pipe(ends)) return NULL;
    if (fcntl(ends[0], F_SETFD, FD_CLOEXEC) < 0 || !(reader = fdopen(ends[0], "r"))) {
        saved = errno;
        close(ends[0]);
        close(ends[1]);
        errno = saved;
        return NULL;
    }
    int map[] = {STDIN_FILENO, ends[1], STDERR_FILENO};
    child = spawn(path, 3, map, &inh, args, NULL);
    saved = errno;
    close(ends[1]);
    if (child < 0) {
        fclose(reader);
        reader = NULL;
        errno = saved;
        return NULL;
    }
    return reader;
}

int nbt_read_close(FILE *f)
{
    int status;
    pid_t rc;
    if (!f || f != reader) { errno = EINVAL; return -1; }
    int failed = fclose(reader);
    int saved = errno;
    reader = NULL;
    do { rc = waitpid(child, &status, 0); } while (rc < 0 && errno == EINTR);
    if (failed) { errno = saved; return -1; }
    return rc == child ? status : -1;
}
