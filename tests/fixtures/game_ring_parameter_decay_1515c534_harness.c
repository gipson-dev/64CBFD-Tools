/* SDK32 typed shared layouts and independent big-endian model vectors. */
#include "ring_types.h"
#include "native_runtime.h"
extern s32 call_target(u8 *);
extern s32 func_1515D030(u8 *,s8 *);
s32 D_800BE9E4;
s32 (*D_8008B084[3])(u8 *,s8 *);
static RingMotionOwner actor;
static RingMotionPoint points[8];
static RingMotionParameters parameters[2];
static u32 marker,row[16],calls;
static u32 guest[]={0x30000,0x50000,0x60000,0x61000,0x800be9e4,0x70000};
static u32 lengths[]={156,128,60,60,4,4};
static u8 *regions[]={(u8 *)&actor,(u8 *)points,(u8 *)&parameters[0],(u8 *)&parameters[1],(u8 *)&D_800BE9E4,(u8 *)&marker};
enum { NBYTES=412 };
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
_Static_assert(sizeof(void *)==4 && sizeof(long)==4 && sizeof(RingMotionOwner)==0x9c && sizeof(RingMotionPoint)==16 && sizeof(RingMotionParameters)==0x3c,"SDK32 sizes");
#define OFF(t,f,n) _Static_assert(__builtin_offsetof(t,f)==n,#f)
OFF(RingMotionOwner,lifetime,0x1c);OFF(RingMotionOwner,capacity,0x25);OFF(RingMotionOwner,count,0x2c);OFF(RingMotionOwner,tail,0x2d);OFF(RingMotionOwner,head,0x2e);OFF(RingMotionOwner,currentPosition,0x54);OFF(RingMotionOwner,points,0x94);OFF(RingMotionOwner,parameters,0x98);
OFF(RingMotionParameters,decayValue,0);OFF(RingMotionParameters,velocityX,4);OFF(RingMotionParameters,initialVelocityY,8);OFF(RingMotionParameters,velocityZ,12);OFF(RingMotionParameters,accelerationY,16);OFF(RingMotionParameters,flags,0x14);OFF(RingMotionParameters,lifetimeLimit,0x1a);OFF(RingMotionParameters,limitBefore,0x2c);OFF(RingMotionParameters,lifetimeScale,0x2e);OFF(RingMotionParameters,decayBefore,0x30);OFF(RingMotionParameters,decayStopped,0x32);OFF(RingMotionParameters,decayFactor,0x34);OFF(RingMotionParameters,callback,0x38);OFF(RingMotionParameters,decayCallback,0x39);OFF(RingMotionPoint,velocityY,12);
static u32 be(const u8 *p){return(u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static void big(u8 *p,u32 v){unsigned i;for(i=0;i<4;++i)p[3-i]=v>>(8*i);}
static u32 get(const void *p){u32 v;memcpy(&v,p,4);return v;}
static void set(void *p,u32 v){memcpy(p,&v,4);}
static u32 locate(u32 p,int native){unsigned i;if(!p)return 0;for(i=0;i<6;++i){u32 b=native?(u32)regions[i]:guest[i];if(p>=b && p-b<lengths[i])return(native?guest[i]:(u32)regions[i])+p-b;}exit(44);}
static const unsigned ownerWords[]={0x10,0x14,0x18,0x54,0x58,0x5c};
static void decode(void){
    unsigned i,j,at=0;u8 *p;u16 half;
    for(i=0;i<6;++i){memcpy(regions[i],initial+at,lengths[i]);at+=lengths[i];}
    p=(u8 *)&actor;for(i=0;i<6;++i)set(p+ownerWords[i],be(p+ownerWords[i]));half=(u16)p[0x1c]<<8|p[0x1d];memcpy(p+0x1c,&half,2);
    actor.points=(RingMotionPoint *)locate(be(p+0x94),0);actor.parameters=(RingMotionParameters *)locate(be(p+0x98),0);
    for(j=0;j<128;j+=4)set(regions[1]+j,be(regions[1]+j));
    for(i=2;i<=3;++i){p=regions[i];for(j=0;j<=16;j+=4)set(p+j,be(p+j));set(p+0x34,be(p+0x34));for(j=0x2c;j<=0x30;j+=2){half=(u16)p[j]<<8|p[j+1];memcpy(p+j,&half,2);}}
    for(i=4;i<6;++i)set(regions[i],be(regions[i]));
}
static void encode(void){
    unsigned i,j,at=0;u8 *p;u16 half;
    for(i=0;i<6;++i){
        p=actual+at;memcpy(p,regions[i],lengths[i]);
        if(i==0){for(j=0;j<6;++j)big(p+ownerWords[j],get(regions[i]+ownerWords[j]));big(p+0x94,locate((u32)actor.points,1));big(p+0x98,locate((u32)actor.parameters,1));half=(u16)actor.lifetime;p[0x1c]=half>>8;p[0x1d]=half;}
        else if(i==1)for(j=0;j<128;j+=4)big(p+j,get(regions[i]+j));
        else if(i<=3){for(j=0;j<=16;j+=4)big(p+j,get(regions[i]+j));big(p+0x34,get(regions[i]+0x34));for(j=0x2c;j<=0x30;j+=2){memcpy(&half,regions[i]+j,2);p[j]=half>>8;p[j+1]=half;}}
        else big(p,get(regions[i]));at+=lengths[i];
    }
}
static void observe(u8 *a,s8 *p){if(a!=(u8 *)&actor || p!=(s8 *)&parameters[0] || ++calls!=1)exit(43);}
static s32 opaque(u8 *a,s8 *p){
    observe(a,p);
    if(row[10]&1){actor.parameters=&parameters[1];actor.lifetime=2;}
    if(row[10]&2){parameters[0].flags=12;parameters[0].lifetimeLimit=99;parameters[0].decayStopped=0;parameters[0].limitBefore=8;parameters[0].decayBefore=8;}
    if(row[10]&4){parameters[0].decayValue=8.f;parameters[0].decayFactor=.5f;D_800BE9E4=5;}
    marker=row[9];return(s32)row[9];
}
static s32 append(u8 *a,s8 *p){
    observe(a,p);
    if(actor.count<actor.capacity-1){RingMotionPoint *v=&actor.points[actor.head];++actor.count;memcpy(&v->position,(u8 *)&actor+0x10,12);v->velocityY=parameters[0].initialVelocityY;++actor.head;if(actor.head==actor.capacity)actor.head=0;}
    else parameters[0].decayCallback=-1;
    return 1;
}
static s32 remove_point(u8 *a,s8 *p){observe(a,p);return func_1515D030(a,p);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){
    FILE *f;u32 n,index,wanted,callsWanted,actualResult,i;static const u32 rms[]={0,3,2,1};
    if(argc!=2 || !(f=fopen(argv[1],"rb")) || fread(&n,4,1,f)!=1)return 41;
    for(index=0;index<n;++index){
        if(fread(row,4,16,f)!=16 || fread(initial,1,NBYTES,f)!=NBYTES || fread(expected,1,NBYTES,f)!=NBYTES || fread(&wanted,4,1,f)!=1 || fread(&callsWanted,4,1,f)!=1)return 41;
        decode();calls=0;D_8008B084[0]=row[15]?append:opaque;D_8008B084[1]=row[15]?remove_point:opaque;
        {u32 csr=0x1f80|(rms[row[12]&3]<<13);__asm__ volatile("ldmxcsr %0"::"m"(csr):"memory");}
        actualResult=call_target((u8 *)&actor);encode();
        if(actualResult!=wanted || calls!=callsWanted || memcmp(expected,actual,NBYTES)){for(i=0;i<NBYTES;++i)if(expected[i]!=actual[i])break;fprintf(stderr,"case %u byte %u result %x/%x calls %u/%u\n",index,i,actualResult,wanted,calls,callsWanted);return 42;}
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);printf("passed %u SDK32 decay cases\n",n);return 0;
}
