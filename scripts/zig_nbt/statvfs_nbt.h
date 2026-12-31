#pragma once
#include "posix_nbt.h"
#ifdef __cplusplus
extern "C" {
#endif
struct statvfs {
    uint32_t f_bsize, f_frsize, f_blocks, high_blocks, f_bfree, high_free, f_bavail;
    uint32_t opaque[64];
};
int statvfs(const char *,struct statvfs *);
#ifdef __cplusplus
}
#endif
