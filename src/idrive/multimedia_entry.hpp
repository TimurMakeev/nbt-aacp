// SPDX-License-Identifier: GPL-3.0-only
// GraphicalContext describes the screen *before* navigation. Multimedia
// may already be the active app while its controller asks for an entry
// state. Never replace the command bound to the CarPlay / Android Auto row.
#ifndef NBT_MULTIMEDIA_ENTRY_HPP
#define NBT_MULTIMEDIA_ENTRY_HPP
#include <fcntl.h>
#include <unistd.h>

namespace multimedia {
const char* const kContext="/fs/ram3/nbt-aa-main-menu";
const unsigned kMainMenu=0x35a; // HMIControl GraphicalContext, docs/PARKING-RETURN.md

// Called under the knob's screen mutex only when entering/leaving home.
// One byte in RAM. No polling, persistent writes or new MOST subscription.
static inline void publish(bool home) {
    int fd=open(kContext,O_WRONLY|O_CREAT,0644);
    if(fd<0)return;
    const bool ok=write(fd,home?"1":"0",1)==1;
    close(fd);
    if(!ok)unlink(kContext);
}
static inline int context() {
    int fd=open(kContext,O_RDONLY);
    if(fd<0)return -1;
    char c=0;
    int n=read(fd,&c,1);
    close(fd);
    return n==1&&(c=='0'||c=='1')?c-'0':-1;
}
}
#endif
