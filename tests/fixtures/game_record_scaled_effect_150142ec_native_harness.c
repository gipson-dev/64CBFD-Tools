#include "types.h"
#include "native_runtime.h"
#include "cases.h"

s32 D_80082FA0, D_800BE9F0, D_800D3094, D_800DCDC4;
f32 D_80096680, D_80096684, D_800DCD90;
struct102 *D_800D2E4C;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[28];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record, *context, *output;
static u32 calls;

_Static_assert(sizeof(void *)==4 && sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(__builtin_offsetof(DispatchRecord40490,kindFlags)==0x15,"kind");
_Static_assert(sizeof(ScaledEffectPayload150142EC)==24,"payload size");
_Static_assert(__builtin_offsetof(ScaledEffectPayload150142EC,zero)==20,"payload tail");
static f32 from_bits(u32 bits){f32 v;memcpy(&v,&bits,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutation(u32 bit){
    if (!(current->mutation & bit))return;
    if(bit==1){
        D_80096680=from_bits(0xbf800000);D_80096684=from_bits(0xbe800000);
        *(u32 *)(record+0x1c)=0x12345678;*(u32 *)(record+0x20)=0x87654321;
        record[0x16]^=0x80;
    }else if(bit==2){D_80082FA0=2;D_800D2E4C=0;D_800BE9F0=19;
    }else {D_80096680=2.0f;D_80096684=3.0f;record[0x16]^=0x5a;}
}
f32 func_1514462C(struct134 *p){
    if(calls++!=0 || (void *)p!=record)exit(42);
    mutation(1);mutation(2);return from_bits(current->factor);
}
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *size,u8 h,s32 i){
    if(calls++!=1||a!=300||b!=-1||c!=0x29||d!=-1||e||f||(u32)size!=24||h!=255||i)exit(42);
    mutation(4);if(!current->outcome)return 0;
    *(u16 *)(output+14)=300;output[16]=255;output[17]=0x29;output[18]=255;output[13]=0;output[19]=0;
    for(i=0;i<16;i++)output[20+i]=0;
    return (struct260 *)output;
}
void *traced_memcpy(void *dst,const void *src,size_t n){
    u32 i,j;u8 canonical[24];const u8 *raw=src;
    if(calls++!=2 || dst!=output+40 || n!=24)exit(42);
    for(i=0;i<24;i+=4)for(j=0;j<4;j++)canonical[i+j]=raw[i+3-j];
    if(memcmp(canonical,current->packet,24))exit(42);
    return memcpy(dst,src,n);
}
__attribute__((used, externally_visible)) int main(void){
    u32 row,wrapper,i;u32 actual[5];
    record=map_region32(0x30000,0x1000);context=map_region32(0x32000,0x1000);output=map_region32(0x50000,0x1000);
    if((u32)record!=0x30000||(u32)context!=0x32000||(u32)output!=0x50000)return 43;
    fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[19]=func_150142EC;
    for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){
        current=&cases[row];calls=0;
        memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,128);
        D_80082FA0=current->globalsIn[0];D_800D2E4C=(struct102 *)current->globalsIn[1];D_800BE9F0=current->globalsIn[2];
        D_80096680=from_bits(current->globalsIn[3]);D_80096684=from_bits(current->globalsIn[4]);
        /* The remaining context bytes are unused by this routine. */
        context[17]=context_masks[row];
        D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;
        if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))return 42;}
        else if(call_target((DispatchRecord40490 *)record)!=1)return 42;
        if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(output,current->outputOut,128))return 42;
        actual[0]=D_80082FA0;actual[1]=(u32)D_800D2E4C;actual[2]=D_800BE9F0;actual[3]=to_bits(D_80096680);actual[4]=to_bits(D_80096684);
        for(i=0;i<5;i++)if(actual[i]!=current->globalsOut[i])return 42;
    }
    printf("cases=%u wrappers=2 packet_bytes=24 record_bytes=128 output_bytes=128 globals=5\n",row);
    return 0;
}
