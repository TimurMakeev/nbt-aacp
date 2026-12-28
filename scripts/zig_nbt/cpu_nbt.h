/* Read-only x86 system page fields for audio and memory statistics. */
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
struct nbt_entry { uint16_t offset, entry_size; };
struct nbt_page {
    uint16_t size, total, type, num_cpu;
    struct nbt_entry system, asinfo, other[8], strings;
};
struct asinfo_entry {
    uint64_t start, end;
    uint16_t owner, name;
    uint32_t unused[3];
};
struct nbt_names { char data[1]; };
extern const struct nbt_page *_syspage_ptr;
static inline const struct asinfo_entry *nbt_asinfo(void)
{
    return (const struct asinfo_entry *)((const char *)_syspage_ptr + _syspage_ptr->asinfo.offset);
}
static inline const struct nbt_names *nbt_strings(void)
{
    return (const struct nbt_names *)((const char *)_syspage_ptr + _syspage_ptr->strings.offset);
}
#ifdef __cplusplus
}
#endif
struct nbt_cpu_prefix { uint32_t id, mhz, flags; };
static inline const struct nbt_cpu_prefix *nbt_cpuinfo(void)
{
    const uint16_t *page = (const uint16_t *)_syspage_ptr;
    static const struct nbt_cpu_prefix unavailable = {0, 0, 0};
    /* First four words are the header. Each directory entry consists
       of the section offset and length in bytes. cpuinfo is entry 4. */
    if (!page || page[0] < 28 || !page[3] || page[12] < page[0] ||
        page[13] < sizeof(unavailable) || (unsigned)page[12] + page[13] > page[1])
        return &unavailable;
    return (const struct nbt_cpu_prefix *)((const unsigned char *)page + page[12]);
}
#define SYSPAGE_ENTRY(name) nbt_##name()
#define X86_CPU_SIMD (1u << 11)
#define X86_CPU_FXSR (1u << 12)
