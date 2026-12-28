/* libc++ for application-owned containers only. Never pass these objects
 * to the BMW C++ interface. Use the guest's operators new and delete. */
#include <string>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>

_LIBCPP_BEGIN_NAMESPACE_STD
template class basic_string<char>;
template string operator+ <char, char_traits<char>, allocator<char>>(const char *, const string &);

[[noreturn]] void __libcpp_verbose_abort(const char *format, ...) noexcept
{
    va_list ap;
    va_start(ap, format);
    vfprintf(stderr, format, ap);
    va_end(ap);
    abort();
}
_LIBCPP_END_NAMESPACE_STD
