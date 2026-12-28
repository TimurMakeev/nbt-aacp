/* POSIX terminal interface for the i386 guest. */
#pragma once
#include "posix_nbt.h"
#ifdef __cplusplus
extern "C" {
#endif
struct winsize { uint16_t ws_row, ws_col, ws_xpixel, ws_ypixel; };
#define TIOCSWINSZ 0x80087467u
#define O_NOCTTY 004000
struct termios {
    uint32_t c_iflag, c_oflag, c_cflag, c_lflag;
    uint8_t c_cc[40];
    uint32_t reserved[3], c_ispeed, c_ospeed;
};
#define ICRNL 256
#define IXON 1024
#define OPOST 1
#define ONLCR 4
#define ISIG 1
#define ICANON 2
#define ECHO 8
#define ECHOE 16
#define ECHOK 32
#define IEXTEN 32768
#define VERASE 2
#define VINTR 0
#define VEOF 4
#define VSUSP 10
#define TCSANOW 1
int tcgetattr(int,struct termios *);
int tcsetattr(int,int,const struct termios *);
int tcsetsid(int,pid_t);
int tcsetpgrp(int,pid_t);
extern char **environ;
#ifdef __cplusplus
}
#endif
