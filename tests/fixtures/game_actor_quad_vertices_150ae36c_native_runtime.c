/* Owned freestanding Linux i386 fixture IO; no 32-bit libc installation needed. */
#include "native_runtime.h"
static int syscall3(int n, unsigned a, unsigned b, unsigned c) {
    __asm__ volatile("int $0x80" : "+a"(n) : "b"(a), "c"(b), "d"(c) : "memory");
    return n;
}
static FILE input, error_file = {2};
FILE *stderr = &error_file;
void *native_copy(void *out, const void *in, unsigned n) {
    unsigned i; for (i = 0; i < n; ++i) ((unsigned char *)out)[i] = ((const unsigned char *)in)[i];
    return out;
}
void *memset(void *out, int value, unsigned n) {
    unsigned i; for (i = 0; i < n; ++i) ((unsigned char *)out)[i] = value; return out;
}
int memcmp(const void *a, const void *b, unsigned n) {
    unsigned i; for (i = 0; i < n; ++i) if (((const unsigned char *)a)[i] != ((const unsigned char *)b)[i]) return 1;
    return 0;
}
void *malloc(unsigned n) {
    static unsigned char heap[8192]; static unsigned used; void *out;
    n = (n + 3) & ~3u; if (n > sizeof(heap) - used) return (void *)0;
    out = heap + used; used += n; return out;
}
void free(void *unused) { (void)unused; }
__attribute__((noreturn)) void exit(int value) {
    syscall3(1, value, 0, 0); __builtin_unreachable();
}
FILE *fopen(const char *path, const char *mode) {
    int fd = syscall3(5, (unsigned)path, 0, 0); (void)mode;
    if (fd < 0) return (void *)0; input.fd = fd; return &input;
}
unsigned fread(void *out, unsigned size, unsigned count, FILE *file) {
    unsigned used = 0, bytes = size * count; int n;
    while (used < bytes) {
        n = syscall3(3, file->fd, (unsigned)out + used, bytes - used);
        if (n == -4) continue; if (n <= 0) break; used += (unsigned)n;
    }
    return size ? used / size : 0;
}
int fclose(FILE *file) { return syscall3(6, file->fd, 0, 0); }
int fgetc(FILE *file) { unsigned char byte; return fread(&byte, 1, 1, file) == 1 ? byte : EOF; }
static int format(int fd, const char *fmt, __builtin_va_list ap) {
    char out[512], reverse[32]; unsigned used = 0, i, value, base, n;
    for (i = 0; fmt[i] && used < sizeof(out) - 32; ++i) {
        if (fmt[i] != '%') { out[used++] = fmt[i]; continue; }
        ++i; while (fmt[i] >= '0' && fmt[i] <= '9') ++i;
        if (fmt[i] == '%') { out[used++] = '%'; continue; }
        base = fmt[i] == 'x' ? 16 : 10; value = __builtin_va_arg(ap, unsigned); n = 0;
        do { reverse[n++] = "0123456789abcdef"[value % base]; value /= base; } while (value);
        while (n) out[used++] = reverse[--n];
    }
    return syscall3(4, fd, (unsigned)out, used);
}
int printf(const char *fmt, ...) {
    int n; __builtin_va_list ap; __builtin_va_start(ap, fmt); n = format(1, fmt, ap); __builtin_va_end(ap); return n;
}
int fprintf(FILE *file, const char *fmt, ...) {
    int n; __builtin_va_list ap; __builtin_va_start(ap, fmt); n = format(file->fd, fmt, ap); __builtin_va_end(ap); return n;
}
int fesetround(int mode) {
    unsigned csr = 0x1F80u | ((unsigned)mode << 13);
    __asm__ volatile("ldmxcsr %0" :: "m"(csr) : "memory"); return 0;
}
int feclearexcept(int mask) {
    unsigned csr; __asm__ volatile("stmxcsr %0" : "=m"(csr)); csr &= ~(unsigned)mask;
    __asm__ volatile("ldmxcsr %0" :: "m"(csr) : "memory"); return 0;
}
__attribute__((naked,noreturn,used,externally_visible)) void _start(void) {
    __asm__ volatile("xorl %ebp,%ebp\nmovl %esp,%edx\nandl $-16,%esp\nsubl $8,%esp\nleal 4(%edx),%eax\npushl %eax\npushl (%edx)\ncall main\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n");
}
