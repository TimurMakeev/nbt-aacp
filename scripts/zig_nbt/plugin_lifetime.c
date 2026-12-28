/* Each instance of the iDrive DSO owns its C++ termination callbacks.
 * Neutrino's dynamic loader calls DT_FINI before it unmaps the plugin. */
extern void __cxa_finalize(void *);
__attribute__((visibility("hidden"))) void *__dso_handle = &__dso_handle;
__attribute__((visibility("hidden"))) void nbt_plugin_fini(void) {
    __cxa_finalize(__dso_handle);
}
