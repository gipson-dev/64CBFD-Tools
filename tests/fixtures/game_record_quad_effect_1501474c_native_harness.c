#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4;
f32 D_80096690,D_80096694,D_800DCD90;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[28];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record,*output;
static u32 calls;
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(sizeof(QuadEffectPayload1501474C)==64,"payload size");
_Static_assert(__builtin_offsetof(QuadEffectPayload1501474C,upper)==32,"height");
_Static_assert(__builtin_offsetof(QuadEffectPayload1501474C,codes)==60,"codes");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutate(u32 bit){
    if(!(current->mutation&bit))return;
    if(bit==1){*(u16 *)record=0x8000;*(u16 *)(record+4)=0x7fff;*(f32 *)(record+16)=from_bits(0xc2340000);D_80096694=.25f;}
    else if(bit==2){
        static const u16 values[]={32767,1,32768,32768,32767,32767};u32 i;
        for(i=0;i<6;i++)*(u16 *)(record+2*i)=values[i];
        *(u32 *)(record+24)=0x12345678;*(u32 *)(record+28)=0x80ff017f;
    }else{D_80096690=-1.0f;D_80096694=3.0f;record[22]^=0x5a;}
}
f32 sinf(f32 x){if(calls++!=0||to_bits(x)!=current->trigArgs[0])FAIL();mutate(1);return from_bits(current->sine);}
f32 cosf(f32 x){if(calls++!=1||to_bits(x)!=current->trigArgs[1]){printf("cos arg=%u expected=%u\n",to_bits(x),current->trigArgs[1]);FAIL();}mutate(2);return from_bits(current->cosine);}
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *size,u8 h,s32 i){
    if(calls++!=2||a!=300||b!=-1||c!=44||d!=-1||e||f||(u32)size!=64||h!=255||i)FAIL();
    mutate(4);if(!current->outcome)return 0;
    *(u16 *)(output+14)=300;output[16]=255;output[17]=44;output[18]=255;output[13]=0;output[19]=0;
    for(i=0;i<16;i++)output[20+i]=0;return(struct260 *)output;
}
void *traced_memcpy(void *dst,const void *src,size_t n){
    u8 canonical[64];const u8 *raw=src;u32 i,j;
    if(calls++!=3||dst!=output+40||n!=64)FAIL();
    for(i=0;i<60;i+=4)for(j=0;j<4;j++)canonical[i+j]=raw[i+3-j];
    for(i=60;i<64;i++)canonical[i]=raw[i];
    if(memcmp(canonical,current->packet,64)){
        for(i=0;i<64;i++)if(canonical[i]!=current->packet[i]){printf("payload byte=%u got=%u expected=%u\n",i,canonical[i],current->packet[i]);break;}
        FAIL();
    }return memcpy(dst,src,n);
}
__attribute__((used,externally_visible)) int main(void){
    u32 row,wrapper;record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);
    if((u32)record!=0x30000||(u32)output!=0x50000)return 43;
    fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[21]=func_1501474C;
    for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){
        current=&cases[row];calls=0;
        memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,128);
        D_80096690=from_bits(current->globalsIn[0]);D_80096694=from_bits(current->globalsIn[1]);
        D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;
        if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}
        else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();
        if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(output,current->outputOut,128))FAIL();
        if(to_bits(D_80096690)!=current->globalsOut[0]||to_bits(D_80096694)!=current->globalsOut[1])FAIL();
    }
    printf("cases=%u wrappers=2 payload_bytes=64 record_bytes=128 output_bytes=128 globals=2\n",row);return 0;
}
