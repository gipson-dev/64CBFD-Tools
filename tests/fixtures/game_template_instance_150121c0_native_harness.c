/* SDK32 native qualification. Unwritten descriptor bytes remain unobserved. */
#include "types.h"
#include "native_runtime.h"
extern void call_target(s32);
f32 D_80096550[3];
u8 D_80089470[64];
static u8 output[512],expected[512],expectedDescriptor[124],expectedMatrix[64];
static u8 leafStorage[4];
static u32 row[9],calls,copyCalls;
_Static_assert(sizeof(void *)==4 && sizeof(long)==4 && sizeof(TemplateDescriptor150121C0)==124,"SDK32 extent");
#define OFF(f,n) _Static_assert(__builtin_offsetof(TemplateDescriptor150121C0,f)==n,#f)
OFF(field00,0);OFF(field04,4);OFF(field08,8);OFF(field0C,12);OFF(rotation,16);OFF(scale,28);OFF(position,40);OFF(velocity,52);OFF(field40,64);OFF(field44,68);OFF(field48,72);OFF(field4C,76);OFF(flags,80);OFF(duration,84);OFF(resource,86);OFF(field58,88);OFF(spatialLeaf,92);OFF(field60,96);OFF(field61,97);OFF(field62,98);OFF(field63,99);OFF(field64,100);OFF(field65,101);OFF(field66,102);OFF(field67,103);OFF(field68,104);OFF(field6A,106);OFF(field6C,108);OFF(field70,112);OFF(field72,114);OFF(field74,116);OFF(retained76,118);
static int hole(unsigned i){return(i>=0x59 && i<0x5c)||i==0x69||i==0x6b||i==0x71||i>=0x76;}
static void big(u8 *p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 get(const void *p){u32 v;memcpy(&v,p,4);return v;}
static void set(void *p,u32 v){memcpy(p,&v,4);}
static void canonical(u8 *out,const void *p){
    unsigned i;u16 h;
    memcpy(out,p,124);
    for(i=0;i<=0x50;i+=4)big(out+i,get((const u8 *)p+i));
    for(i=0x54;i<=0x56;i+=2){memcpy(&h,(const u8 *)p+i,2);out[i]=h>>8;out[i+1]=h;}
    big(out+0x5c,get((const u8 *)p+0x5c)?0x60000:0);
    big(out+0x6c,get((const u8 *)p+0x6c));
    for(i=0x72;i<=0x74;i+=2){memcpy(&h,(const u8 *)p+i,2);out[i]=h>>8;out[i+1]=h;}
}
void func_1510F800(s32 context){if(calls++!=0 || context)exit(42);set(&D_80096550[0],row[1]);set(&D_80096550[2],row[2]);}
u8 *func_1510FD20(s32 x,s32 z){
    if(calls++!=1 || x!=(s32)D_80096550[0] || z!=(s32)D_80096550[2])exit(42);
    return row[7]?leafStorage:0;
}
void *func_15132A4C(void *p,s32 a,s32 b,s32 c,u8 d,s32 e){
    unsigned i;u8 actual[124];
    if(calls++!=2 || a || b || c!=4 || d!=255 || e!=1)exit(42);
    canonical(actual,p);
    for(i=0;i<124;++i)if(!hole(i) && actual[i]!=expectedDescriptor[i])exit(42);
    if(!row[3])return 0;
    memcpy(output+0x10,p,124);return output;
}
void *template_copy(void *dst,const void *src,unsigned n){
    ++copyCalls;
    if(copyCalls==1){if(dst!=output+0x170 || n!=4 || get(src)!=row[0])exit(42);}
    else{
        if(copyCalls>3 || dst!=output+0x90+64*(copyCalls-2) || src!=D_80089470 || n!=64)exit(42);
        if(row[4] && copyCalls==3){unsigned i;for(i=0;i<64;++i)D_80089470[i]^=0x55;}
    }
    return memcpy(dst,src,n);
}
__attribute__((used,externally_visible)) int main(int argc,char **argv){
    FILE *f;u32 n,j,i;u8 actual[512],d[124];static const unsigned rms[]={0,3,2,1};
    if(argc!=2 || !(f=fopen(argv[1],"rb")) || fread(&n,4,1,f)!=1)return 41;
    for(j=0;j<n;++j){
        if(fread(row,4,9,f)!=9 || fread(expectedDescriptor,1,124,f)!=124 || fread(expected,1,512,f)!=512 || fread(expectedMatrix,1,64,f)!=64)return 41;
        for(i=0;i<512;++i)output[i]=(i*29+row[5]*7+90)&255;
        for(i=0;i<64;++i)D_80089470[i]=(i*29+row[5]*7+90)&255;
        calls=copyCalls=0;set(&D_80096550[0],0x3f800000);set(&D_80096550[2],0xbf800000);
        {u32 csr=0x1f80|(rms[row[6]&3]<<13);__asm__ volatile("ldmxcsr %0"::"m"(csr):"memory");}
        call_target((s32)row[0]);
        if(calls!=3 || copyCalls!=(row[3]?3:0) || memcmp(D_80089470,expectedMatrix,64))return 42;
        memcpy(actual,output,512);
        if(row[3]){
            canonical(d,output+0x10);memcpy(actual+0x10,d,124);big(actual+0x170,get(output+0x170));
        }
        for(i=0;i<512;++i)if(!(row[3] && i>=0x10 && i<0x8c && hole(i-0x10)) && actual[i]!=expected[i]){fprintf(stderr,"case %u byte %u %x/%x\n",j,i,actual[i],expected[i]);return 42;}
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);printf("passed %u SDK32 constructor cases\n",n);return 0;
}
