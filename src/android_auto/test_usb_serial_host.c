/* Host regression test for native_service. Run in an isolated temporary directory.
 * cc -std=gnu99 src/android_auto/test_usb_serial_host.c -o test_usb_serial && ./test_usb_serial */
#include <assert.h>
#include "nbt_devices.h"
#undef NBT_USB_DIR
#define NBT_USB_DIR "usb"
static FILE* fake_usb(const char*, const char*);
#define popen fake_usb
#define pclose fclose
#define main native_service_main
#include "nbt_native_service.c"
#undef main
#undef pclose
#undef popen

static unsigned vid = 0x18d1, pid = 0x2d00, addr = 4;
static const char* number = "TEST123";
static int plain, verbose;

static FILE* fake_usb(const char* command, const char* mode)
{
    static char output[1024];
    const char* usb = "LD_LIBRARY_PATH=/lib:/usr/lib:/opt/sys/lib usb";
    assert(!strncmp(command, usb, strlen(usb)));
    const char* flags = command + strlen(usb);
    if (strcmp(flags, " -v")) {
        char expected[64];
        snprintf(expected, sizeof(expected), " -vvv -b 0 -d %u", addr);
        assert(!strcmp(flags, expected));
        ++verbose;
    } else {
        ++plain;
    }
    snprintf(output, sizeof(output),
             "USB 0\nDevice Address : 2\nVendor : 0x2357\nProduct : 0x012e\nSerial Number : WIFI\n"
             "Device Address : %u\nVendor : 0x%04x\nProduct : 0x%04x (Test Phone)\nSerial Number : %s\n",
             addr, vid, pid, strcmp(flags, " -v") ? number : "N/A");
    return fmemopen(output, strlen(output), mode);
}

static void scan(int type, const char* id)
{
    int bus = -1, device = -1;
    assert(find_phone(&bus, &device) == type);
    assert(g_stick_present && g_scan_n == 1 && !strcmp(g_scan[0].id, id));
    if (type != PHONE_NONE)
        assert(bus == 0 && device == (int)addr && !strcmp(found_id, id));
}

int main(void)
{
    char dir[] = "/tmp/nbt-usb-XXXXXX";
    assert(mkdtemp(dir) && !chdir(dir) && !mkdir("usb", 0700));
    scan(PHONE_NONE, "TEST123");
    assert(plain == 1 && verbose == 1 && !access("usb/TEST123", F_OK));
    FILE* tick = fopen("usb/TEST123.on", "w");
    assert(tick && !fclose(tick));
    for (int i = 0; i < 5; ++i) {
        ++addr;
        vid = 0x0e8d;
        pid = 0x2000 + i;
        scan(PHONE_NORMAL, "TEST123");
        ++addr;
        vid = 0x18d1;
        pid = 0x2d00 + (i % 2);
        scan(PHONE_ACCESSORY, "TEST123");
    }
    number = "N/A";
    scan(PHONE_ACCESSORY, "TEST123"); /* last normal phone switched into AOA */
    g_switched_id[0] = 0; /* next session starts directly in accessory mode */
    ++addr;
    number = "TEST456";
    scan(PHONE_NONE, "TEST456"); /* different phone with the same VID/PID */
    assert(plain == 13 && verbose == 7 && !access("usb/TEST456", F_OK));
    ++addr;
    number = "N/A";
    scan(PHONE_NONE, "v18d1p2d00");
    assert(!unlink("usb/v18d1p2d00") && !unlink("usb/TEST456") && !unlink("usb/TEST123.on"));
    assert(!unlink("usb/TEST123") && !rmdir("usb") && !chdir("/") && !rmdir(dir));
    puts("USB replug, mode switch, tick isolation and VID/PID fallback passed");
    return 0;
}
