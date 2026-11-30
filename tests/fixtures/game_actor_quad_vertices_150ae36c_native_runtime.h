#ifndef N101_NATIVE_RUNTIME_H
#define N101_NATIVE_RUNTIME_H
typedef struct { int fd; } FILE;
extern FILE *stderr;
void *native_copy(void *, const void *, unsigned);
void *memset(void *, int, unsigned);
int memcmp(const void *, const void *, unsigned);
void *malloc(unsigned);
void free(void *);
__attribute__((noreturn)) void exit(int);
FILE *fopen(const char *, const char *);
unsigned fread(void *, unsigned, unsigned, FILE *);
int fclose(FILE *);
int fgetc(FILE *);
int printf(const char *, ...);
int fprintf(FILE *, const char *, ...);
#define EOF (-1)
#define FE_TONEAREST 0
#define FE_DOWNWARD 1
#define FE_UPWARD 2
#define FE_TOWARDZERO 3
#define FE_ALL_EXCEPT 63
int fesetround(int);
int feclearexcept(int);
#endif
