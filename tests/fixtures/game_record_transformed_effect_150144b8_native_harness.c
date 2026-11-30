#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_80082FA0,D_800D3094,D_800DCDC4;
f32 D_80096688,D_8009668C,D_800DCD90;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[28];
extern void *map_region32(u32,u32);
extern s32 call_target(DispatchRecord40490 *);
extern void func_15013000(void);
static const TestCase *current;
static u8 *record,*output;
static u32 calls;
static f32 (*savedMatrix)[4];
static struct17 *savedPoint;
_Static_assert(sizeof(void *)==4&&sizeof(long)==4,"SDK32 ABI");
_Static_assert(sizeof(DispatchRecord40490)==52,"record stride");
_Static_assert(sizeof(TransformedEffectPayload150144B8)==56,"payload size");
_Static_assert(__builtin_offsetof(TransformedEffectPayload150144B8,code0)==16,"codes");
_Static_assert(__builtin_offsetof(TransformedEffectPayload150144B8,yaw)==28,"direction");
_Static_assert(__builtin_offsetof(TransformedEffectPayload150144B8,rate)==52,"tail");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutate(u32 bit){
    if(!(current->mutation&bit))return;
    if(bit==1){*(u32 *)(record+12)=0xc2f00000;*(u32 *)(record+16)=0x43000000;*(u32 *)(record+24)=0x11223344;}
    else if(bit==2){D_80096688=0.25f;D_8009668C=-0.25f;*(u32 *)(record+24)=0x87654321;*(u32 *)(record+28)=0x12131415;}
    else if(bit==4){*(u32 *)(record+24)=0x80ff00ff;*(u32 *)(record+28)=0xffaa7f80;*(u16 *)(record+6)=0x8000;*(u16 *)(record+8)=0x7fff;}
    else if(bit==8){*(u32 *)(record+28)=0x5577aa33;D_8009668C=2.0f;*(u16 *)(record+8)=1;}
    else{D_80096688=-1.0f;D_8009668C=3.0f;record[22]^=0x5a;}
}
void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z){
    u32 i;if(calls++!=0||!m||to_bits(x)!=current->matrixArgs[0]||to_bits(y)!=current->matrixArgs[1]||to_bits(z))exit(42);
    savedMatrix=m;for(i=0;i<16;i++)memcpy((u8 *)m+4*i,&current->matrix[i],4);mutate(1);
}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c){
    u32 i;f32 out[3],left,right;
    if(calls++!=1||m!=savedMatrix||to_bits(x)||to_bits(y)!=0x42c80000||to_bits(z)||!a||(u32)b!=(u32)a+4||(u32)c!=(u32)a+8)exit(42);
    if(memcmp(m,current->matrix,64))exit(42);
    for(i=0;i<3;i++){left=m[0][i]*x+m[1][i]*y;right=m[2][i]*z+m[3][i];out[i]=left+right;if(to_bits(out[i])!=current->point[i])exit(42);}
    *a=out[0];*b=out[1];*c=out[2];savedPoint=(struct17 *)a;
}
void func_15145974(struct17 *p,f32 *yaw,f32 *pitch){
    if(calls++!=2||p!=savedPoint||!yaw||(u32)pitch!=(u32)yaw+4||to_bits(p->unk0)!=current->point[0]||to_bits(p->unk4)!=current->point[1]||to_bits(p->unk8)!=current->point[2])exit(42);
    *yaw=from_bits(current->yaw);*pitch=from_bits(current->pitch);mutate(2);
}
s32 func_150ADA20(void){if(calls++!=3)exit(42);mutate(4);return current->random;}
f32 func_150484A0(f32 a,f32 b){
    if(calls++!=4||to_bits(a)!=current->atanArgs[0]||to_bits(b)!=current->atanArgs[1])exit(42);
    mutate(8);return from_bits(current->atan);
}
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *size,u8 h,s32 i){
    if(calls++!=5||a!=300||b!=-1||c!=42||d!=-1||e||f||(u32)size!=56||h!=255||i)exit(42);
    mutate(16);if(!current->outcome)return 0;
    *(u16 *)(output+14)=300;output[16]=255;output[17]=42;output[18]=255;output[13]=0;output[19]=0;
    for(i=0;i<16;i++)output[20+i]=0;return(struct260 *)output;
}
void *traced_memcpy(void *dst,const void *src,size_t n){
    static const u32 words[]={0,4,8,12,20,24,28,32,36,40,44,48,52};
    u8 canonical[56];const u8 *raw=src;u32 i,j,off;
    if(calls++!=6||dst!=output+40||n!=56)exit(42);
    for(i=0;i<13;i++){off=words[i];for(j=0;j<4;j++)canonical[off+j]=raw[off+3-j];}
    for(i=16;i<20;i+=2){canonical[i]=raw[i+1];canonical[i+1]=raw[i];}
    if(memcmp(canonical,current->packet,56))exit(42);return memcpy(dst,src,n);
}
__attribute__((used,externally_visible)) int main(void){
    u32 row,wrapper,i,actual[3];record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);
    if((u32)record!=0x30000||(u32)output!=0x50000)return 43;
    fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[20]=func_150144B8;
    for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){
        current=&cases[row];calls=0;savedMatrix=0;savedPoint=0;
        memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,128);
        D_80082FA0=current->globalsIn[0];D_80096688=from_bits(current->globalsIn[1]);D_8009668C=from_bits(current->globalsIn[2]);
        D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;
        if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))return 42;}
        else if(call_target((DispatchRecord40490 *)record)!=1)return 42;
        if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(output,current->outputOut,128))return 42;
        actual[0]=D_80082FA0;actual[1]=to_bits(D_80096688);actual[2]=to_bits(D_8009668C);
        for(i=0;i<3;i++)if(actual[i]!=current->globalsOut[i])return 42;
    }
    printf("cases=%u wrappers=2 payload_bytes=56 record_bytes=128 output_bytes=128 globals=3\n",row);return 0;
}
