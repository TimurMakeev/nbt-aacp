/* Neutrino's i386 libc exports unsigned 64-bit remainder. Clang also
 * needs the signed form. Use unsigned magnitude even for INT64_MIN. */
#include <stdint.h>
extern uint64_t __umoddi3(uint64_t a, uint64_t b);
int64_t __moddi3(int64_t a, int64_t b)
{
    uint64_t x = (uint64_t)a, y = (uint64_t)b;
    int64_t r = (int64_t)__umoddi3(a < 0 ? 0 - x : x, b < 0 ? 0 - y : y);
    return a < 0 ? -r : r;
}
