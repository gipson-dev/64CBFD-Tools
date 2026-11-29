/* SDK32 typed backing for the retail address-only state symbol. All 204 bytes
 * are compared; native nodes are properly typed and do not overlap globals.
 */
#include <ultra64.h>
#include "structs.h"
#include "native_runtime.h"
typedef struct ScriptNodeC8950 { u16 kind,stamp;u8 padding[0x14];struct ScriptNodeC8950 *next,*prev; } ScriptNodeC8950;
struct250 D_800D2F48;
struct102 *D_800D2E4C;
u8 D_800D2E69,D_800D2E68;
u8 D_800D2E70[204] __attribute__((aligned(4)));
s32 D_800BE9F0,D_8003C8E0;
static ScriptNodeC8950 nodes[10];
static u8 maps[2][128] __attribute__((aligned(4)));
extern void call_target(s32);
_Static_assert(sizeof(void *)==4 && sizeof(long)==4 && sizeof(ScriptNodeC8950)==32,"SDK32 widths");
_Static_assert(__builtin_offsetof(ScriptNodeC8950,stamp)==2 && __builtin_offsetof(ScriptNodeC8950,next)==24 && __builtin_offsetof(ScriptNodeC8950,prev)==28,"node ABI");
_Static_assert(sizeof(struct250)==12 && __builtin_offsetof(struct250,unk4)==4 && __builtin_offsetof(struct250,unk8)==8,"shared list ABI");
static const u32 guest[]={0x60000,0x70000,0x70100,0x800d2e70,0x800d2f48,0x800d2e69,0x800d2e68,0x800be9f0,0x8003c8e0,0x800d2e4c};
static const u32 lengths[]={320,128,128,204,12,1,1,4,4,4};
static u8 *const regions[]={(u8 *)nodes,maps[0],maps[1],D_800D2E70,(u8 *)&D_800D2F48,&D_800D2E69,&D_800D2E68,(u8 *)&D_800BE9F0,(u8 *)&D_8003C8E0,(u8 *)&D_800D2E4C};
enum { NBYTES=806 };
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
static u32 row[12],observed[32][17],ordinal;
static u32 be(const u8 *p,unsigned n){u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static void big(u8 *p,u32 v,unsigned n){unsigned i;for(i=0;i<n;i++)p[n-1-i]=v>>(8*i);}
static u32 get32(const void *p){u32 v;memcpy(&v,p,4);return v;}
static void set32(void *p,u32 v){memcpy(p,&v,4);}
static u16 get16(const void *p){u16 v;memcpy(&v,p,2);return v;}
static void set16(void *p,u16 v){memcpy(p,&v,2);}
static u32 locate(u32 p,int native){
    unsigned i;if(!p)return 0;
    for(i=0;i<10;i++){u32 b=native?(u32)regions[i]:guest[i];if(p>=b && p-b<lengths[i])return(native?guest[i]:(u32)regions[i])+p-b;}
    exit(44);
}
static void decode(void){
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<10;i++){memcpy(regions[i],initial+at,lengths[i]);at+=lengths[i];}
    for(j=0;j<10;j++){p=(u8 *)&nodes[j];set16(p,be(p,2));set16(p+2,be(p+2,2));set32(p+24,locate(be(p+24,4),0));set32(p+28,locate(be(p+28,4),0));}
    p=(u8 *)&D_800D2F48;set16(p,be(p,2));set16(p+2,be(p+2,2));set32(p+4,locate(be(p+4,4),0));set32(p+8,locate(be(p+8,4),0));
    p=(u8 *)&D_800BE9F0;set32(p,be(p,4));p=(u8 *)&D_8003C8E0;set32(p,be(p,4));p=(u8 *)&D_800D2E4C;set32(p,locate(be(p,4),0));
}
static void encode(void){
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<10;i++){
        memcpy(actual+at,regions[i],lengths[i]);p=actual+at;
        if(i==0)for(j=0;j<10;j++){big(p+j*32,nodes[j].kind,2);big(p+j*32+2,nodes[j].stamp,2);big(p+j*32+24,locate((u32)nodes[j].next,1),4);big(p+j*32+28,locate((u32)nodes[j].prev,1),4);}
        else if(i==4){big(p,D_800D2F48.length,2);big(p+2,get16(regions[i]+2),2);big(p+4,locate((u32)D_800D2F48.unk4,1),4);big(p+8,locate((u32)D_800D2F48.unk8,1),4);}
        else if(i==7 || i==8)big(p,get32(regions[i]),4);
        else if(i==9)big(p,locate((u32)D_800D2E4C,1),4);
        at+=lengths[i];
    }
}
static void event(u32 target,ScriptNodeC8950 *n,u32 arg){
    u32 *o,key,i,ef=row[6];if(ordinal>=32)exit(43);o=observed[ordinal++];
    o[0]=target;o[1]=target==0x1509c228?0:1+(target==0x150adaf0);o[2]=target==0x1509c228?0:locate((u32)n,1);o[3]=arg;
    if(target==0x1509c228)n=(ScriptNodeC8950 *)D_800D2F48.unk4;
    key=n?n->kind&1023:0;
    o[4]=D_800D2F48.length;o[5]=locate((u32)D_800D2F48.unk4,1);o[6]=locate((u32)D_800D2F48.unk8,1);
    o[7]=D_800D2E69;o[8]=locate((u32)D_800D2E4C,1);o[9]=D_800BE9F0;o[10]=D_8003C8E0;
    o[11]=n?n->kind:0;o[12]=n?n->stamp:0;o[13]=n?locate((u32)n->next,1):0;o[14]=n?locate((u32)n->prev,1):0;
    o[15]=((u8 *)D_800D2E4C)[key>>3];o[16]=D_800D2E70[key];
    if(ef&1){D_800D2E4C=(struct102 *)maps[ordinal&1];for(i=0;i<128;i++){static const u8 v[]={0,255,0x55,0xaa};maps[ordinal&1][i]=v[ordinal%4];}}
    if((ef&2) && target==0x1509b764){n->kind=65535;n->stamp=0xdead;n->next=&nodes[9];}
    if(ef&4){D_800D2F48.length=ordinal*3;D_800D2F48.unk4=(struct249 *)&nodes[9];D_800D2F48.unk8=(s32)&nodes[9];}
    if((ef&16) && target==0x1509c228){D_800D2E69=255;D_800D2F48.unk4=(struct249 *)&nodes[9];D_800D2F48.length=0;}
    if(ef&32)D_800BE9F0=(u32)row[7]+ordinal;
    if(ef&64){i=ordinal>7?7:ordinal;nodes[i].kind^=0x9000;}
}
void func_1509C228(void){event(0x1509c228,0,0);}
void func_1509B764(ScriptNodeC8950 *n){event(0x1509b764,n,0);}
s32 func_150ADAF0(ScriptNodeC8950 *n,s32 mode){event(0x150adaf0,n,mode);return 0x7fffffff;}
__attribute__((used,externally_visible)) int main(int argc,char **argv){
    FILE *f;u32 count,k,n,i,want[17];
    if(argc!=2 || !(f=fopen(argv[1],"rb")) || fread(&count,4,1,f)!=1)return 41;
    for(k=0;k<count;k++){
        if(fread(row,4,12,f)!=12 || fread(initial,1,NBYTES,f)!=NBYTES || fread(expected,1,NBYTES,f)!=NBYTES || fread(&n,4,1,f)!=1)return 41;
        decode();ordinal=0;call_target(row[1]);encode();
        if(n!=ordinal || memcmp(expected,actual,NBYTES)){for(i=0;i<NBYTES && expected[i]==actual[i];i++);fprintf(stderr,"case %u byte %u calls %u wanted %u\n",k,i,ordinal,n);return 42;}
        for(i=0;i<n;i++){if(fread(want,4,17,f)!=17)return 41;if(memcmp(want,observed[i],sizeof(want))){u32 j;for(j=0;j<17 && want[j]==observed[i][j];j++);fprintf(stderr,"case %u callback %u field %u got %x wanted %x\n",k,i,j,observed[i][j],want[j]);return 42;}}
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);printf("passed %u SDK32 cases\n",count);return 0;
}
