/* SPDX-License-Identifier: GPL-3.0-only
 * Local fragmented transport, reopen and slow FIFO tests.
 * cc -O1 -fsanitize=address,undefined -pthread scripts/test_screen_fifo.c -o /tmp/screen-fifo
 */
#include <assert.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include "../src/carplay/cp_screen.c"

struct cp_options g_opt;
volatile int g_stop;
static int pair[2];
void say(const char* fmt, ...) {}
void cp_step(int rank,const char* fmt, ...) {}
void hexdump(const char* name,const void* data,unsigned n) {}
void cp_reached(int step) {}
void airplay_key_frame(void) {}

void sleep_ms(unsigned ms) { usleep(1000*ms); }
unsigned get16(const unsigned char* p) { return p[0]*256+p[1]; }
unsigned get32le(const unsigned char* p) { return p[0]+256u*p[1]+65536u*p[2]+16777216u*p[3]; }
long long ms_now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000LL+t.tv_nsec/1000000;
}
void nonce_counter(unsigned char n[12],unsigned long long count) { abort(); }
int aead_open(const unsigned char *k,const unsigned char *n,const unsigned char *a,unsigned an,
              const unsigned char *in,unsigned size,unsigned char *out) { abort(); }
int net_tcp_listen(unsigned short port,unsigned short* bound) { *bound=1000;return 99; }
int net_accept(int fd,struct net_addr* peer,int timeout) { peer->port=42;return pair[1]; }
int net_recv(int fd,void* data,int n,int timeout) { return read(fd,data,n>13?13:n); }
void net_close(int fd) { if(fd!=99) close(fd); }
void net_shutdown(int fd) { shutdown(fd,SHUT_RDWR); }
enum { FRAMES=12000 };
static void* send_frames(void* unused) {
    unsigned char msg[135]={7};
    msg[131]=3;
    msg[132]=0x41;
    for(int i=0;i<FRAMES;i++) {
        msg[133]=i>>8;msg[134]=i;
        for(int pos=0;pos<135;) {
            int n=write(pair[0],msg+pos,135-pos);
            if(n<=0) return NULL;
            pos+=n;
        }
    }
    shutdown(pair[0],SHUT_WR);
    return NULL;
}
int main(void) {
    alarm(30);
    char path[]="/tmp/nbt-screen-XXXXXX";
    int tmp=mkstemp(path);
    assert(tmp>=0);close(tmp);assert(!unlink(path));assert(!mkfifo(path,0600));
    g_opt.fifo=path;
    for(int pass=0;pass<2;pass++) {
        int reader=open(path,O_RDONLY|O_NONBLOCK);
        assert(reader>=0 && !socketpair(AF_UNIX,SOCK_STREAM,0,pair));
        unsigned short port;
        assert(!screen_open((unsigned char[32]){0},&port));
        pthread_t sender;
        assert(!pthread_create(&sender,NULL,send_frames,NULL));
        sleep_ms(90);
        {
            for(int i=0;i<FRAMES;i++) {
                unsigned char pkt[13], want[13]={0,0,0,1,0x41,i>>8,i,0,0,0,1,9,0xf0};
                for(int pos=0;pos<13;) {
                    int n=read(reader,pkt+pos,13-pos);
                    if(n<=0) { sleep_ms(1);continue; }
                    pos+=n;
                }
                assert(!memcmp(pkt,want,13));
            }
        }
        screen_close();
        pthread_join(sender,NULL);
        close(reader);close(pair[0]);
    }
    assert(!unlink(path));
    puts("Screen FIFO OK: 24000 ordered frames, fragmented reads, slow FIFO, reopen");
}
