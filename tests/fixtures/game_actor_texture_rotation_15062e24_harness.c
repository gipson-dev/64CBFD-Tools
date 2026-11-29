/* SDK32 C qualification. Canonical public bytes encode typed cells big endian.
 * Native aliases cover identical-width section/coordinate cells; cross-width
 * actor-state aliases and argument-home mutations remain guest-only evidence.
 */
#include <ultra64.h>
#include "structs.h"
#include "native_runtime.h"
typedef struct { u8 reserved[8]; u16 firstSpan,secondSpan; } TextureSection15062E24;
extern void call_target(s32,s32,s32,s32,s32,s32,s32);
struct127 D_800CC2D0[26];
s32 D_800C6360[187];
TextureSection15062E24 *D_800C5338[187];
u8 D_800BE9C0;
static TextureSection15062E24 rows[2][64] __attribute__((aligned(16)));
static s16 coords[2][512] __attribute__((aligned(16)));
static u8 vertices[16384] __attribute__((aligned(16)));
_Static_assert(sizeof(struct127)==812 && sizeof(void *)==4 && sizeof(long)==4 && sizeof(f32)==4,"SDK32 layout");
static const u32 guest[]={0x800cc2d0,0x800c5338,0x800c6360,0x800be9c0,0x60000,0x61000,0x62000,0x63000,0x70000};
static const u32 lengths[]={21112,748,748,1,768,768,1024,1024,16384};
static u8 *const regions[]={(u8 *)D_800CC2D0,(u8 *)D_800C5338,(u8 *)D_800C6360,&D_800BE9C0,
    (u8 *)rows[0],(u8 *)rows[1],(u8 *)coords[0],(u8 *)coords[1],vertices};
enum { NBYTES=42577 };
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
static u32 row[16],observed[25][18],ordinal;
static u32 be(const u8 *p,unsigned n) { u32 v=0,i;for(i=0;i<n;++i)v=(v<<8)|p[i];return v; }
static void big(u8 *p,u32 v,unsigned n) { unsigned i;for(i=0;i<n;++i)p[n-1-i]=v>>(i*8); }
static u32 get32(const void *p) { u32 v;memcpy(&v,p,4);return v; }
static u16 get16(const void *p) { u16 v;memcpy(&v,p,2);return v; }
static void set32(void *p,u32 v) { memcpy(p,&v,4); }
static void set16(void *p,u16 v) { memcpy(p,&v,2); }
static u32 locate(u32 p,int native) {
    unsigned i;if(!p)return 0;
    for(i=0;i<9;++i) {
        u32 base=native?(u32)regions[i]:guest[i];
        if(p>=base && p-base<lengths[i])return (native?guest[i]:(u32)regions[i])+p-base;
    }
    exit(44);
}
static void decode(void) {
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<9;++i) { memcpy(regions[i],initial+at,lengths[i]);at+=lengths[i]; }
    for(j=0;j<26;++j) {
        p=(u8 *)&D_800CC2D0[j];set32(p,be(p,4));
        for(i=0;i<2;++i)set32(p+0x28c+i*4,locate(be(p+0x28c+i*4,4),0));
    }
    for(j=0;j<187;++j) {
        p=(u8 *)&D_800C5338[j];set32(p,locate(be(p,4),0));
        p=(u8 *)&D_800C6360[j];set32(p,locate(be(p,4),0));
    }
    for(i=0;i<2;++i) {
        for(j=0;j<64;++j) { p=(u8 *)&rows[i][j];set16(p+8,be(p+8,2));set16(p+10,be(p+10,2)); }
        for(j=0;j<512;++j) { p=(u8 *)&coords[i][j];set16(p,be(p,2)); }
    }
    for(j=0;j<1024;++j) { p=vertices+j*16;set16(p+8,be(p+8,2));set16(p+10,be(p+10,2)); }
}
static void encode(void) {
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<9;++i) {
        memcpy(actual+at,regions[i],lengths[i]);p=actual+at;
        if(i==0)for(j=0;j<26;++j) {
            big(p+j*812,get32(regions[i]+j*812),4);
            big(p+j*812+0x28c,locate(get32(regions[i]+j*812+0x28c),1),4);
            big(p+j*812+0x290,locate(get32(regions[i]+j*812+0x290),1),4);
        }
        else if(i==1 || i==2)for(j=0;j<187;++j)big(p+j*4,locate(get32(regions[i]+j*4),1),4);
        else if(i==4 || i==5)for(j=0;j<64;++j) {
            big(p+j*12+8,get16(regions[i]+j*12+8),2);big(p+j*12+10,get16(regions[i]+j*12+10),2);
        }
        else if(i==6 || i==7)for(j=0;j<512;++j)big(p+j*2,get16(regions[i]+j*2),2);
        else if(i==8)for(j=0;j<1024;++j) {
            big(p+j*16+8,get16(regions[i]+j*16+8),2);big(p+j*16+10,get16(regions[i]+j*16+10),2);
        }
        at+=lengths[i];
    }
}
static u32 csr(void) { u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v; }
static void setcsr(u32 v) { __asm__ volatile("ldmxcsr %0"::"m"(v):"memory"); }
static u32 sse_rm(u32 rm) { static const u32 map[4]={0,3,2,1};return map[rm&3]; }
static u32 asbits(f32 f) { union { f32 f;u32 u; } v;v.f=f;return v.u; }
void func_15094AB8(Vtx *out,s16 *in,s32 count,f32 angle,s32 second,s32 first) {
    u32 *o,n=ordinal++,i;u16 s,t;TextureSection15062E24 *section;
    if(n>=25)exit(43);o=observed[n];
    o[0]=locate((u32)out,1);o[1]=locate((u32)in,1);o[2]=count;o[3]=asbits(angle);o[4]=second;o[5]=first;
    o[6]=locate((u32)D_800C6360[row[0]],1);o[7]=locate((u32)D_800C5338[row[0]],1);o[8]=D_800BE9C0;
    section=D_800C5338[row[0]]+row[5];
    o[9]=section->firstSpan>>8;o[10]=section->firstSpan&255;
    o[11]=section->secondSpan>>8;o[12]=section->secondSpan&255;
    for(i=0;i<4;++i) { static const u32 indices[4]={0,1,23,24};o[13+i]=D_800CC2D0[indices[i]].interaction_state; }
    o[17]=(csr()>>13)&3;
    if(row[8]&1) {
        unsigned k=(n+1)&1;D_800C6360[row[0]]=(s32)coords[k];D_800C5338[row[0]]=rows[k];
        rows[k][row[5]].firstSpan=65535-(n+1);rows[k][row[5]].secondSpan=n+1;
    }
    if(row[8]&2) {
        unsigned j=n+2;if(j>24)j=24;D_800BE9C0=(n+1)&1;
        D_800CC2D0[j].interaction_state=1;D_800CC2D0[j].id=row[0];D_800CC2D0[j].unk2FA=255;
    }
    s=(u16)in[0];t=(u16)in[1];
    set16((u8 *)out+8,(s+(u32)count+asbits(angle)+(u32)second+(u32)first+n+1)&65535);
    set16((u8 *)out+10,(t^asbits(angle)^(u32)second^(u32)first^(n+1))&65535);
    if(row[8]&8) {
        static const u32 inv[4]={0,3,2,1};u32 old=csr(),rm=(inv[(old>>13)&3]+n+1)&3;
        setcsr((old&~0x6000u)|(sse_rm(rm)<<13)|32u);
    }
}
__attribute__((used,externally_visible)) int main(int argc,char **argv) {
    FILE *file;u32 count,index,i,n,wanted[18],last_rm;
    if(argc!=2 || !(file=fopen(argv[1],"rb")) || fread(&count,4,1,file)!=1)return 41;
    for(index=0;index<count;++index) {
        if(fread(row,4,16,file)!=16 || fread(initial,1,NBYTES,file)!=NBYTES || fread(expected,1,NBYTES,file)!=NBYTES || fread(&n,4,1,file)!=1)return 41;
        decode();ordinal=0;setcsr(0x1f80u|(sse_rm(row[12])<<13));
        call_target(row[0],row[1],row[2],row[3],row[4],row[5],row[6]);encode();
        if(ordinal!=n || memcmp(expected,actual,NBYTES)) {
            for(i=0;i<NBYTES;++i)if(expected[i]!=actual[i])break;
            fprintf(stderr,"case %u public mismatch offset %u calls %u expected %u\n",index,i,ordinal,n);return 42;
        }
        for(i=0;i<n;++i) {
            if(fread(wanted,4,18,file)!=18)return 41;
            if(memcmp(wanted,observed[i],sizeof(wanted))) { unsigned j;for(j=0;j<18;++j)if(wanted[j]!=observed[i][j])break;fprintf(stderr,"case %u callback %u mismatch field %u got %x expected %x\n",index,i,j,observed[i][j],wanted[j]);return 42; }
        }
        if(fread(&last_rm,4,1,file)!=1)return 41;
        if(((csr()>>13)&3)!=last_rm)return 42;
    }
    if(fgetc(file)!=EOF)return 41;fclose(file);printf("passed %u SDK32 cases\n",count);return 0;
}
