/* Typed SDK32 objects, flat 12-float quad, separate caller TU. */
#include <ultra64.h>
#include "structs.h"
#include "native_runtime.h"
extern void call_target(void);
extern void call_bridge(s32);
struct127 *D_800D154C;
u8 D_800C3E78;
u8 D_800D1890;
void (*D_80086150[256])(s32);
static struct127 actors[2];
static f32 matrices[2][16] __attribute__((aligned(16)));
static u32 marker[4];
static u32 row[6],ordinal,observed[5][27];
static const u32 guest[]={0x30000,0x31000,0x60000,0x61000,0x50000,0x800d154c,0x800c3e78};
static const u32 lengths[]={812,812,64,64,16,4,1};
static u8 *const regions[]={(u8 *)&actors[0],(u8 *)&actors[1],(u8 *)matrices[0],(u8 *)matrices[1],(u8 *)marker,(u8 *)&D_800D154C,&D_800C3E78};
enum { NBYTES=1773 };
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
_Static_assert(sizeof(struct127)==812 && sizeof(void *)==4 && sizeof(long)==4,"SDK32");
static u32 be(const u8 *p) { return (u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3]; }
static void big(u8 *p,u32 v) { unsigned i;for(i=0;i<4;++i)p[3-i]=v>>(8*i); }
static u32 get(const void *p) { u32 v;memcpy(&v,p,4);return v; }
static void set(void *p,u32 v) { memcpy(p,&v,4); }
static u32 bits(f32 f) { u32 v;memcpy(&v,&f,4);return v; }
static f32 floating(u32 u) { f32 f;memcpy(&f,&u,4);return f; }
static u32 locate(u32 p,int native) {
    unsigned i;if(!p)return 0;
    for(i=0;i<7;++i) { u32 base=native?(u32)regions[i]:guest[i];if(p>=base && p-base<lengths[i])return(native?guest[i]:(u32)regions[i])+p-base; }
    exit(44);
}
static void decode(void) {
    unsigned i,j,k,at=0;static const u32 fields[]={0x14,0x1c,0x14c,0x180};u8 *p;
    for(i=0;i<7;++i) { memcpy(regions[i],initial+at,lengths[i]);at+=lengths[i]; }
    for(i=0;i<2;++i) { p=(u8 *)&actors[i];for(k=0;k<4;++k)set(p+fields[k],be(p+fields[k]));set(p+0x1d4,locate(be(p+0x1d4),0)); }
    for(i=2;i<=4;++i)for(j=0;j<lengths[i];j+=4)set(regions[i]+j,be(regions[i]+j));
    set(&D_800D154C,locate(be((u8 *)&D_800D154C),0));
}
static void encode(void) {
    unsigned i,j,k,at=0;static const u32 fields[]={0x14,0x1c,0x14c,0x180};u8 *p;
    for(i=0;i<7;++i) {
        p=actual+at;memcpy(p,regions[i],lengths[i]);
        if(i<2) { for(k=0;k<4;++k)big(p+fields[k],get(regions[i]+fields[k]));big(p+0x1d4,locate(get(regions[i]+0x1d4),1)); }
        else if(i<=4)for(j=0;j<lengths[i];j+=4)big(p+j,get(regions[i]+j));
        else if(i==5)big(p,locate((u32)D_800D154C,1));at+=lengths[i];
    }
}
static u32 csr(void) { u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v; }
static void setcsr(u32 v) { __asm__ volatile("ldmxcsr %0"::"m"(v):"memory"); }
static u32 rm(u32 n) { static const u32 map[]={0,3,2,1};return map[n&3]; }
static void environment(unsigned n) {
    if(row[1]&8) { static const u32 inv[]={0,3,2,1};u32 v=csr(),r=(inv[(v>>13)&3]+n)&3;setcsr((v&~0x6000u)|(rm(r)<<13)); }
}
static void effects(unsigned n) {
    unsigned j;
    if(row[1]&1)D_800D154C=&actors[n&1];
    if(row[1]&2) {
        for(j=0;j<2;++j) { actors[j].unk1D4=(struct255 *)matrices[(n+j)&1];actors[j].unk180=70.f+n;actors[j].x_position=n*3.f+j;actors[j].z_position=-((f32)n)*5.f-j;actors[j].xz_scale=n*.25f+j; }
        D_800C3E78=n;
    }
    if(row[1]&4)matrices[n&1][12]=n*.125f;
}
void func_150A7960(f32 *p,f32 x,f32 y,f32 z,f32 *ox,f32 *oy,f32 *oz) {
    u32 *o=observed[ordinal++];unsigned n=ordinal,i;f32 out[3];
    if(n>4 || !ox || !oy || !oz || ox==oy || ox==oz || oy==oz)exit(43);
    memset(o,0,27*4);o[0]=0x150a7960;o[1]=locate((u32)p,1);o[2]=bits(x);o[3]=bits(y);o[4]=bits(z);
    o[5]=D_800C3E78;o[6]=locate((u32)D_800D154C,1);o[7]=(csr()>>13)&3;
    effects(n);
    for(i=0;i<3;++i) { volatile f32 a=p[i]*x,b=p[i+4]*y,c=p[i+8]*z;volatile f32 ab=a+b,ct=c+p[i+12];out[i]=ab+ct; }
    *ox=out[0];*oy=out[1];*oz=out[2];environment(n);
}
void func_151700D8(f32 *quad,f32 x,f32 z,s32 mode,f32 scale,s32 a,s32 b,s32 c,s32 d,s32 e) {
    u32 *o=observed[ordinal++],sum=0;unsigned i;
    if(ordinal!=5)exit(43);memset(o,0,27*4);o[0]=0x151700d8;o[1]=bits(x);o[2]=bits(z);o[3]=mode;o[4]=bits(scale);o[5]=a;o[6]=b;o[7]=c;o[8]=d;o[9]=e;
    for(i=0;i<12;++i) { o[10+i]=bits(quad[i]);sum+=o[10+i]; }
    o[22]=D_800C3E78;o[23]=locate((u32)D_800D154C,1);o[24]=(csr()>>13)&3;
    marker[0]^=sum;quad[0]=floating(bits(quad[0])^1);environment(5);
}
static unsigned bridge_calls;
static void bridge_callback(s32 command) {
    if(command!=D_800D1890)exit(45);++bridge_calls;D_800D154C=&actors[1];D_800C3E78^=255;
}
__attribute__((used,externally_visible)) int main(int argc,char **argv) {
    FILE *f;u32 count,n,i,j,index,wanted[27],last;
    if(argc!=2 || !(f=fopen(argv[1],"rb")) || fread(&count,4,1,f)!=1)return 41;
    for(index=0;index<count;++index) {
        if(fread(row,4,6,f)!=6 || fread(initial,1,NBYTES,f)!=NBYTES || fread(expected,1,NBYTES,f)!=NBYTES || fread(&n,4,1,f)!=1)return 41;
        decode();ordinal=0;setcsr(0x1f80|(rm(row[3])<<13));call_target();encode();
        if(ordinal!=n || memcmp(expected,actual,NBYTES)) { for(i=0;i<NBYTES;++i)if(expected[i]!=actual[i])break;fprintf(stderr,"case %u public %u calls %u expected %u\n",index,i,ordinal,n);return 42; }
        for(i=0;i<n;++i) { if(fread(wanted,4,27,f)!=27)return 41;if(memcmp(wanted,observed[i],sizeof(wanted))) { for(j=0;j<27;++j)if(wanted[j]!=observed[i][j])break;fprintf(stderr,"case %u callback %u field %u got %x expected %x\n",index,i,j,observed[i][j],wanted[j]);return 42; } }
        if(fread(&last,4,1,f)!=1)return 41;if(((csr()>>13)&3)!=last)return 42;
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);
    for(i=0;i<256;++i) {
        D_800D1890=i;D_80086150[i]=(i&1)?bridge_callback:0;D_800D154C=&actors[0];D_800C3E78=i^129;bridge_calls=0;
        call_bridge(0xa5f10273);
        if(bridge_calls!=(i&1) || D_800D154C!=&actors[0] || D_800C3E78!=(i^129))return 45;
    }
    printf("passed %u SDK32 cases and 256 typed bridge calls\n",count);return 0;
}
