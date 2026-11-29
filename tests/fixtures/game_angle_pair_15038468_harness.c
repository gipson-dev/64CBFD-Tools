#include <ultra64.h>
#include "native_runtime.h"
_Static_assert(sizeof(void *) == 4 && sizeof(long) == 4 && sizeof(f32) == 4, "SDK32 ABI");
extern void call_target(f32 *, f32 *, f32, f32, f32, s32);
f32 D_80098648;
static f32 storage[16], *first, *second;
static u32 row[13], expected[17], observed[2][20], ordinal;
static u32 asbits(f32 x) { union { f32 f; u32 u; } v; v.f=x; return v.u; }
static f32 asfloat(u32 x) { union { f32 f; u32 u; } v; v.u=x; return v.f; }
static u32 csr(void) { u32 v; __asm__ volatile("stmxcsr %0" : "=m"(v)); return v; }
static void setcsr(u32 v) { __asm__ volatile("ldmxcsr %0" :: "m"(v) : "memory"); }
static u32 sse_rm(u32 rm) { static const u32 map[4]={0,3,2,1}; return map[rm&3]; }
static void snapshot(u32 *out) { unsigned i; for(i=0;i<16;++i)out[i]=asbits(storage[i]); out[16]=asbits(D_80098648); }
f32 sqrtf(f32 x) { f32 v; __asm__ volatile("sqrtss %1,%0" : "=x"(v) : "x"(x)); return v; }
f32 func_150484A0(f32 a, f32 b) {
    u32 *out; unsigned n=ordinal++;
    if(n>=2)exit(43); out=observed[n];out[0]=asbits(a);out[1]=asbits(b);snapshot(out+2);out[19]=(csr()>>13)&3;
    if(row[10]&1)D_80098648=asfloat(n ? 0x40400000u : 0x40000000u);
    if(row[10]&2) { *first=asfloat(n ? 0x40400000u : 0x40000000u); *second=asfloat(n ? 0xc0800000u : 0xc0400000u); }
    if(row[10]&8) {
        u32 old=csr(), rm=0; static const u32 inv[4]={0,3,2,1};
        rm=(inv[(old>>13)&3]+n+1)&3; setcsr((old&~0x6000u)|(sse_rm(rm)<<13)|32u);
    }
    return asfloat(row[7+n]);
}
__attribute__((used,externally_visible)) int main(int argc,char **argv) {
    FILE *file;u32 count,index,i,n,wanted[20],actual[17],last_rm;
    if(argc!=2 || !(file=fopen(argv[1],"rb")) || fread(&count,4,1,file)!=1)return 41;
    for(index=0;index<count;++index) {
        if(fread(row,4,13,file)!=13 || fread(expected,4,17,file)!=17 || fread(&n,4,1,file)!=1)return 41;
        for(i=0;i<16;++i)storage[i]=asfloat(0x3f000000u+row[11]*31+i);
        storage[0]=asfloat(row[4]);storage[8]=asfloat(row[5]);D_80098648=asfloat(row[6]);ordinal=0;
        switch(row[9]) {
        case 0:first=storage;second=storage+8;break;
        case 1:first=storage;second=storage;break;
        case 2:first=&D_80098648;second=storage+8;break;
        case 3:first=storage;second=&D_80098648;break;
        case 4:first=&D_80098648;second=&D_80098648;break;
        case 5:first=storage+8;second=storage;break;
        default:return 41;
        }
        setcsr(0x1f80u|(sse_rm(row[12])<<13));
        call_target(first,second,asfloat(row[1]),asfloat(row[2]),asfloat(row[3]),(s32)row[0]);
        snapshot(actual);
        if(ordinal!=n || memcmp(expected,actual,sizeof(actual))) { fprintf(stderr,"case %u public mismatch\n",index);return 42; }
        for(i=0;i<n;++i) {
            if(fread(wanted,4,20,file)!=20)return 41;
            if(memcmp(wanted,observed[i],sizeof(wanted))) { fprintf(stderr,"case %u callback %u mismatch\n",index,i);return 42; }
        }
        if(fread(&last_rm,4,1,file)!=1)return 41;
        if(((csr()>>13)&3)!=last_rm)return 42;
    }
    if(fgetc(file)!=EOF)return 41;fclose(file);printf("passed %u SDK32 cases\n",count);return 0;
}
