#include "types.h"
#include "native_runtime.h"
#include "cases.h"
s32 D_800D3094,D_800DCDC4;
f32 D_800DCD90,D_80096640,D_80096644;
DispatchRecord40490 *D_800D3098;
RecordCallback40490 D_80082E30[64];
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
_Static_assert(sizeof(ColumnEffectPayload15013778)==52,"payload size");
_Static_assert(__builtin_offsetof(ColumnEffectPayload15013778,direction)==12,"direction");
_Static_assert(__builtin_offsetof(ColumnEffectPayload15013778,diameter)==24,"diameter");
_Static_assert(__builtin_offsetof(ColumnEffectPayload15013778,parameter1)==48,"last float");
static f32 from_bits(u32 b){f32 v;memcpy(&v,&b,4);return v;}
static u32 to_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static void mutate(u32 stage){u32 i;s16 a[3]={-32768,32767,-1},b[3]={32767,-32768,1234};if(!(current->mutation&stage))return;for(i=0;i<3;i++)*(s16 *)(record+2*i)=(stage==1?a:b)[i];*(s16 *)(record+8)=stage==1?-123:-32767;*(s16 *)(record+6)=stage*13;D_80096640=stage;D_80096644=-(f32)stage;}
void func_150A8050(f32 matrix[4][4],f32 a,f32 b,f32 zero){u32 i;if(calls++||to_bits(a)!=current->angles[0]||to_bits(b)!=current->angles[1]||to_bits(zero))FAIL();for(i=0;i<16;i++)((f32 *)matrix)[i]=i+1;mutate(1);}
void func_150A7960(f32 matrix[4][4],f32 zero,f32 height,f32 zero2,f32 *x,f32 *y,f32 *z){u32 i;if(calls++!=1||to_bits(zero)||to_bits(zero2)||height!=(f32)(s32)current->height*2.0f)FAIL();for(i=0;i<16;i++)if(to_bits(((f32 *)matrix)[i])!=current->matrix[i])FAIL();*x=from_bits(current->endpoint[0]);*y=from_bits(current->endpoint[1]);*z=from_bits(current->endpoint[2]);mutate(2);}
struct260 *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,struct37 *size,u8 h,s32 i){if(calls++!=2||a!=300||b!=-1||c!=25||d!=-1||e||f!=23||(u32)size!=52||h!=255||i)FAIL();mutate(4);if(!current->outcome)return 0;*(u16 *)(output+14)=300;output[13]=0;output[16]=255;output[17]=25;output[18]=255;output[19]=23;for(i=0;i<16;i++)output[20+i]=0;return(struct260 *)output;}
void *traced_memcpy(void *dst,const void *src,size_t n){u8 canonical[52];const u8 *raw=src;u32 i,j;if(calls++!=3||!current->outcome||dst!=output+40||n!=52)FAIL();for(i=0;i<52;i+=4)for(j=0;j<4;j++)canonical[i+j]=raw[i+3-j];if(memcmp(canonical,current->packet,52))FAIL();return memcpy(dst,src,n);}
s32 func_1000EF40(struct57 *a,struct57 *b,s32 *c,s32 d,s32 e,s32 f,u16 *h){FAIL();return 0;}
u16 func_1000FA64(u16 a,s16 b,s16 c,s16 d,s32 e,u16 f,s16 h,s32 callback,void *p,s32 i,s32 j,s32 k){u32 args[12]={a,b,c,d,e,f,h,0x1000ef40,(u32)p,i,j,k};u32 n;if(calls++!=(current->outcome?4:3)||callback!=(s32)func_1000EF40)FAIL();for(n=0;n<12;n++){u32 expected=current->sound[n];if(n==5)expected&=65535;if(args[n]!=expected)FAIL();}return current->result;}
__attribute__((used,externally_visible)) int main(void){u32 row,wrapper;record=map_region32(0x30000,0x1000);output=map_region32(0x50000,0x1000);if((u32)record!=0x30000||(u32)output!=0x50000)return 43;fesetround(FE_TONEAREST);D_800D3098=(DispatchRecord40490 *)record;D_80082E30[34]=func_15013778;for(row=0;row<sizeof(cases)/sizeof(cases[0]);row++)for(wrapper=0;wrapper<2;wrapper++){current=&cases[row];calls=0;memcpy(record,current->recordIn,128);memcpy(output,current->outputIn,128);D_80096640=from_bits(current->coefs[0]);D_80096644=from_bits(current->coefs[1]);D_800D3094=1;D_800DCDC4=0x13579bdf;D_800DCD90=17.0f;if(wrapper){func_15013000();if(D_800DCDC4||to_bits(D_800DCD90))FAIL();}else if(call_target((DispatchRecord40490 *)record)!=1)FAIL();if(calls!=current->calls||memcmp(record,current->recordOut,128)||memcmp(output,current->outputOut,128)||to_bits(D_80096640)!=current->globalsOut[0]||to_bits(D_80096644)!=current->globalsOut[1])FAIL();}printf("cases=%u wrappers=2 initialized_bytes=52 sound_arguments=12\n",row);return 0;}
