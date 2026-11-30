#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4,D_800BE9F0;
f32 D_800DCD90,D_80096698,D_8009669C,D_800966A0,D_800966A4,D_800966A8,D_800966AC,D_800966B0;
u8 D_800A0938[18];
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[28];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record,*output;
static u32 calls,clockIndex,randomIndex,childIndex,deleteIndex;
static Header *savedHeader;
static Header2 *savedPosition;
static f32 *coefficients[]={&D_80096698,&D_8009669C,&D_800966A0,&D_800966A4,&D_800966A8,&D_800966AC,&D_800966B0};
static void failed(u32 line){printf("failure line=%u row=%u calls=%u\n",line,(u32)(current-cases),calls);exit(42);}
#define FAIL() failed(__LINE__)
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(sizeof(SixPartEffectPayload15014B60)==72,"payload size");
_Static_assert(__builtin_offsetof(SixPartEffectPayload15014B60,children)==36,"children");
_Static_assert(__builtin_offsetof(SixPartEffectPayload15014B60,enabled)==68,"last initialized byte");
_Static_assert(sizeof(Header)==6&&sizeof(Header2)==12,"provider ABI");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutate(u32 phase,u32 index,Header *header,Header2 *position){
    u32 i;
    if(phase==1&&(current->mutation&1)){
        *(u16 *)record=32768;*(u16 *)(record+2)=32767;*(u16 *)(record+4)=1;
        *(u32 *)(record+24)=0xffff8000;*(u32 *)(record+28)=0x7fff0001;
        *coefficients[(index*2)%7]=(index+1)/32.0f;
    }
    if(phase==2&&(current->mutation&2)){
        D_800BE9F0=index%2==0?64:-1;
        for(i=0;i<18;i++)D_800A0938[i]=(i*31+index*17)&255;
        *(u16 *)record=(index+1)*100;D_80096698=-1.0f;
    }
    if(phase==2&&(current->mutation&4)){
        for(i=0;i<6;i++)((u8 *)header)[i]=(index*19+i+7)&255;
        position->unk0=index*1000;position->unk4=index*1000+1;position->unk8=index*1000+2;
    }
    if(phase==3&&(current->mutation&8)){*(u32 *)(record+24)=0xabcdef01;D_800BE9F0=64;D_80096698=2.0f;}
    if(phase==4&&(current->mutation&16))D_800BE9F0=index+99;
}
u32 osGetCount(void){u32 i=clockIndex++;if(i>=3||calls++!=i*2)FAIL();return current->counts[i];}
s32 func_150ADA20(void){u32 i=randomIndex++;if(i>=3||calls++!=i*2+1)FAIL();mutate(1,i,0,0);return current->randoms[i];}
struct225 *func_151602C0(Header *header,Header2 *position,s32 kind,s32 red,s32 green,s32 blue,u8 alpha,u8 zero,s32 size,u8 priority,s32 userdata){
    u32 i=childIndex++,j;u8 canonical[5];
    if(i>=6||calls++!=6+i||kind!=5||alpha!=255||zero||size||priority!=255||userdata)FAIL();
    if(i&&(header!=savedHeader||position!=savedPosition))FAIL();savedHeader=header;savedPosition=position;
    canonical[0]=header->unk0;canonical[1]=header->unk1;canonical[2]=(u16)header->unk2>>8;canonical[3]=header->unk2;canonical[4]=header->unk4;
    if(memcmp(canonical,current->headers[i],5)||red!=current->colors[i][0]||green!=current->colors[i][1]||blue!=current->colors[i][2])FAIL();
    if((u32)position->unk0!=current->positions[i][0]||(u32)position->unk4!=current->positions[i][1]||(u32)position->unk8!=current->positions[i][2])FAIL();
    if(i&&(current->mutation&4)&&header->pad5!=(((i-1)*19+12)&255))FAIL();
    mutate(2,i,header,position);return(struct225 *)((current->mask>>i&1)?0x60000+256*i:0);
}
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *size,u8 h,s32 i){
    if(calls++!=12||a!=300||b!=-1||c!=46||d!=-1||e||f!=41||(u32)size!=72||h!=255||i)FAIL();
    mutate(3,0,0,0);if(!current->outcome)return 0;
    *(u16 *)(output+14)=300;output[16]=255;output[17]=46;output[18]=255;output[13]=0;output[19]=41;
    for(i=0;i<16;i++)output[20+i]=0;return(struct260 *)output;
}
void func_1516972C(struct102 *child){
    u32 i=deleteIndex++;if(current->outcome||i>=current->deletes||calls++!=13+i||(u32)child!=current->deleteArgs[i])FAIL();mutate(4,i,0,0);
}
void *traced_memcpy(void *dst,const void *src,size_t n){
    u8 canonical[69];const u8 *raw=src;u32 i,j;
    if(calls++!=13||!current->outcome||dst!=output+40||n!=72)FAIL();
    for(i=0;i<68;i+=4)for(j=0;j<4;j++)canonical[i+j]=raw[i+3-j];canonical[68]=raw[68];
    if(memcmp(canonical,current->packet,69)){
        for(i=0;i<69;i++)if(canonical[i]!=current->packet[i]){printf("payload byte=%u got=%u expected=%u\n",i,canonical[i],current->packet[i]);break;}
        FAIL();
    }
    return memcpy(dst,src,n);
}
__attribute__((used,externally_visible)) int main(void){
    u32 row,wrapper,i;record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);
    if((u32)record!=0x30000||(u32)output!=0x50000)return 43;
    fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[22]=func_15014B60;
    for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){
        current=&cases[row];calls=clockIndex=randomIndex=childIndex=deleteIndex=0;savedHeader=0;savedPosition=0;
        memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,128);memcpy(D_800A0938,current->paletteIn,18);
        D_800BE9F0=current->globalsIn[0];for(i=0;i<7;i++)*coefficients[i]=from_bits(current->globalsIn[i+1]);
        D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;
        if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}
        else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();
        if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(D_800A0938,current->paletteOut,18))FAIL();
        for(i=0;i<128;i++)if(!(current->outcome&&i>=109&&i<112)&&output[i]!=current->outputOut[i])FAIL();
        if((u32)D_800BE9F0!=current->globalsOut[0])FAIL();for(i=0;i<7;i++)if(to_bits(*coefficients[i])!=current->globalsOut[i+1])FAIL();
    }
    printf("cases=%u wrappers=2 initialized_payload_bytes=69 copied_bytes=72 globals=8 palette_bytes=18\n",row);return 0;
}
