/* io-pkt, Neutrino i386. The request lengths are part of the ABI.
 * Based on the NetBSD BPF interface, checked against the local Intel
 * io-pkt-v4 and io-pkt-v6-hc request numbers. No device I/O here. */
#pragma once
#include "net_nbt.h"
struct ifaddrs {
    struct ifaddrs *ifa_next;
    char *ifa_name;
    unsigned ifa_flags;
    struct sockaddr *ifa_addr, *ifa_netmask, *ifa_dstaddr;
    void *ifa_data;
};
int getifaddrs(struct ifaddrs **);
void freeifaddrs(struct ifaddrs *);
struct sockaddr_dl {
    uint8_t sdl_len, sdl_family;
    uint16_t sdl_index;
    uint8_t sdl_type, sdl_nlen, sdl_alen, sdl_slen;
    char sdl_data[12];
};
#define AF_LINK 18
#define LLADDR(d) ((unsigned char *)(d)->sdl_data + (d)->sdl_nlen)
struct ifreq { char ifr_name[16]; struct sockaddr_storage ifr_addr; };
struct bpf_hdr {
    struct timeval bh_tstamp;
    uint32_t bh_caplen, bh_datalen;
    uint16_t bh_hdrlen;
};
struct bpf_stat { uint64_t bs_recv, bs_drop, bs_capt, reserved[13]; };
_Static_assert(sizeof(struct ifreq) == 144 && sizeof(struct bpf_stat) == 128, "io-pkt sizes");
_Static_assert(offsetof(struct bpf_hdr,bh_hdrlen) == 16 && sizeof(struct timeval) == 8, "io-pkt time");
#define DLT_EN10MB 1
#define BIOCGBLEN 0x40044266u
#define BIOCSBLEN 0xc0044266u
#define BIOCGDLT 0x4004426au
#define BIOCSETIF 0x8090426cu
#define BIOCSRTIMEOUT 0x8008426du
#define BIOCGSTATS 0x4080426fu
#define BIOCIMMEDIATE 0x80044270u
#define BIOCSHDRCMPLT 0x80044275u
#define BIOCSSEESENT 0x80044279u
