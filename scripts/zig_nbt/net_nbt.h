/* BSD socket declarations for the private QNX i386 test runtime.
 * Do not include with the receiver's lwIP socket interface. */
#pragma once
#include "posix_nbt.h"
#ifdef __cplusplus
extern "C" {
#endif
struct pollfd { int fd; short events, revents; };
#define POLLIN 0x01
#define POLLOUT 0x04
#define POLLERR 0x08
#define POLLHUP 0x10
int poll(struct pollfd *, unsigned, int);
typedef uint32_t socklen_t;
typedef uint8_t sa_family_t;
typedef uint32_t in_addr_t;
struct in_addr { in_addr_t s_addr; };
struct in6_addr { uint8_t s6_addr[16]; };
struct sockaddr_in6 {
    uint8_t sin6_len;
    sa_family_t sin6_family;
    uint16_t sin6_port;
    uint32_t sin6_flowinfo;
    struct in6_addr sin6_addr;
    uint32_t sin6_scope_id;
};
struct sockaddr_storage {
    uint8_t ss_len;
    sa_family_t ss_family;
    uint8_t pad[126];
} __attribute__((aligned(8)));
struct sockaddr { uint8_t sa_len; sa_family_t sa_family; char sa_data[14]; };
struct sockaddr_un { uint8_t sun_len; sa_family_t sun_family; char sun_path[104]; };
struct sockaddr_in {
    uint8_t sin_len;
    sa_family_t sin_family;
    uint16_t sin_port;
    struct in_addr sin_addr;
    uint8_t sin_zero[8];
};
struct addrinfo {
    int ai_flags, ai_family, ai_socktype, ai_protocol;
    socklen_t ai_addrlen;
    char *ai_canonname;
    struct sockaddr *ai_addr;
    struct addrinfo *ai_next;
};
#define AF_UNSPEC 0
#define AF_UNIX 1
#define AF_INET 2
#define SOCK_STREAM 1
#define SOCK_DGRAM 2
#define IPPROTO_TCP 6
#define IPPROTO_UDP 17
#define INADDR_LOOPBACK 0x7f000001u
#define INADDR_ANY 0u
#define INET_ADDRSTRLEN 16
#define TCP_NODELAY 1
#define SOL_SOCKET 0xffff
#define SO_REUSEADDR 4
#define SO_SNDBUF 0x1001
#define SO_RCVBUF 0x1002
#define SO_RCVTIMEO 0x1006
#define SO_ERROR 0x1007
#define SO_TYPE 0x1008
#define MSG_PEEK 2
#define AI_PASSIVE 1
#define SHUT_RD 0
#define SHUT_WR 1
#define SHUT_RDWR 2
#define htobe64(x) __builtin_bswap64((uint64_t)(x))
#define be64toh(x) __builtin_bswap64((uint64_t)(x))
uint32_t htonl(uint32_t); uint32_t ntohl(uint32_t);
uint16_t htons(uint16_t); uint16_t ntohs(uint16_t);
in_addr_t inet_addr(const char *);
int inet_pton(int,const char *,void *);
const char *inet_ntop(int,const void *,char *,socklen_t);
int getaddrinfo(const char *,const char *,const struct addrinfo *,struct addrinfo **);
void freeaddrinfo(struct addrinfo *);
int socket(int,int,int); int socketpair(int,int,int,int *);
int accept(int,struct sockaddr *,socklen_t *);
int bind(int,const struct sockaddr *,socklen_t);
int listen(int,int); int connect(int,const struct sockaddr *,socklen_t);
int getpeername(int,struct sockaddr *,socklen_t *);
int getsockname(int,struct sockaddr *,socklen_t *);
int getsockopt(int,int,int,void *,socklen_t *);
int setsockopt(int,int,int,const void *,socklen_t);
ssize_t send(int,const void *,size_t,int);
ssize_t recv(int,void *,size_t,int);
ssize_t recvfrom(int,void *,size_t,int,struct sockaddr *,socklen_t *);
ssize_t sendto(int,const void *,size_t,int,const struct sockaddr *,socklen_t);
int shutdown(int,int);
#ifdef __cplusplus
}
#endif
