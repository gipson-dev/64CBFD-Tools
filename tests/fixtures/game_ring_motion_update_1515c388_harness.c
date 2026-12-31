/* Actual SDK32 typed ring backing and independently generated bit vectors. */
#include "ring_types.h"
#include "native_runtime.h"
extern s32 call_target(u8 *);
extern s32 func_1515D030(u8 *,s8 *);
f32 D_800BE9A4;
s32 (*D_8008B080[4])(u8 *,s8 *);
static RingMotionOwner actor;
static RingMotionPoint points[2][128];
static RingMotionParameters parameters[2];
static u32 marker,row[10],calls;
static u32 guest[]={0x30000,0x50000,0x52000,0x60000,0x61000,0x800be9a4,0x70000};
static u32 lengths[]={156,2048,2048,60,60,4,4};
static u8 *regions[]={(u8 *)&actor,(u8 *)points[0],(u8 *)points[1],(u8 *)&parameters[0],(u8 *)&parameters[1],(u8 *)&D_800BE9A4,(u8 *)&marker};
enum { NBYTES=4380 };
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
_Static_assert(sizeof(void *)==4 && sizeof(long)==4 && sizeof(RingMotionOwner)==0x9c && sizeof(RingMotionPoint)==16 && sizeof(RingMotionParameters)==0x3c,"SDK32 sizes");
_Static_assert(__builtin_offsetof(RingMotionOwner,capacity)==0x25 && __builtin_offsetof(RingMotionOwner,count)==0x2c && __builtin_offsetof(RingMotionOwner,tail)==0x2d && __builtin_offsetof(RingMotionOwner,head)==0x2e && __builtin_offsetof(RingMotionOwner,currentPosition)==0x54 && __builtin_offsetof(RingMotionOwner,points)==0x94 && __builtin_offsetof(RingMotionOwner,parameters)==0x98 && __builtin_offsetof(RingMotionParameters,callback)==0x38,"field offsets");
static u32 be(const u8 *p){return(u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static void big(u8 *p,u32 v){unsigned i;for(i=0;i<4;++i)p[3-i]=v>>(8*i);}
static u32 get(const void *p){u32 v;memcpy(&v,p,4);return v;}
static void set(void *p,u32 v){memcpy(p,&v,4);}
static u32 locate(u32 p,int native){unsigned i;if(!p)return 0;for(i=0;i<7;++i){u32 b=native?(u32)regions[i]:guest[i];if(p>=b && p-b<lengths[i])return(native?guest[i]:(u32)regions[i])+p-b;}exit(44);}
static const unsigned ownerWords[]={0x10,0x14,0x18,0x54,0x58,0x5c};
static void decode(void){
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<7;++i){memcpy(regions[i],initial+at,lengths[i]);at+=lengths[i];}
    p=(u8 *)&actor;for(i=0;i<6;++i)set(p+ownerWords[i],be(p+ownerWords[i]));
    actor.points=(RingMotionPoint *)locate(be(p+0x94),0);actor.parameters=(RingMotionParameters *)locate(be(p+0x98),0);
    for(i=1;i<=2;++i)for(j=0;j<lengths[i];j+=4)set(regions[i]+j,be(regions[i]+j));
    for(i=3;i<=4;++i)for(j=4;j<=16;j+=4)set(regions[i]+j,be(regions[i]+j));
    for(i=5;i<7;++i)set(regions[i],be(regions[i]));
}
static void encode(void){
    unsigned i,j,at=0;u8 *p;
    for(i=0;i<7;++i){
        p=actual+at;memcpy(p,regions[i],lengths[i]);
        if(i==0){for(j=0;j<6;++j)big(p+ownerWords[j],get(regions[i]+ownerWords[j]));big(p+0x94,locate((u32)actor.points,1));big(p+0x98,locate((u32)actor.parameters,1));}
        else if(i<=2)for(j=0;j<lengths[i];j+=4)big(p+j,get(regions[i]+j));
        else if(i<=4)for(j=4;j<=16;j+=4)big(p+j,get(regions[i]+j));
        else big(p,get(regions[i]));at+=lengths[i];
    }
}
static void observe(u8 *a,s8 *p){if(a!=(u8 *)&actor || p!=(s8 *)&parameters[0] || ++calls!=1)exit(43);}
static s32 opaque(u8 *a,s8 *p){
    observe(a,p);
    if(row[6]&1){actor.count=1;actor.tail=(row[1]+1)%row[0];}
    if(row[6]&2){actor.points=points[1];actor.parameters=&parameters[1];}
    if(row[6]&4){points[0][actor.tail].position.x=23.f;parameters[0].velocityX=-9.f;D_800BE9A4=.5f;}
    marker=row[5];return(s32)row[5];
}
static s32 append(u8 *a,s8 *p){
    observe(a,p);
    if(actor.count<actor.capacity-1){
        RingMotionPoint *v=&actor.points[actor.head];++actor.count;
        memcpy(&v->position,(u8 *)&actor+0x10,12);v->velocityY=parameters[0].initialVelocityY;
        ++actor.head;if(actor.head==actor.capacity)actor.head=0;
    }else{
        /* The full-ring callback writes decayCallback, formerly retained39[0]. */
        ((u8 *)&parameters[0])[0x39]=255;
    }
    return 1;
}
static s32 remove_point(u8 *a,s8 *p){observe(a,p);return func_1515D030(a,p);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){
    FILE *f;u32 n,index,wanted,callsWanted,actualResult,i;static const u32 rms[]={0,3,2,1};
    if(argc!=2 || !(f=fopen(argv[1],"rb")) || fread(&n,4,1,f)!=1)return 41;
    for(index=0;index<n;++index){
        if(fread(row,4,10,f)!=10 || fread(initial,1,NBYTES,f)!=NBYTES || fread(expected,1,NBYTES,f)!=NBYTES || fread(&wanted,4,1,f)!=1 || fread(&callsWanted,4,1,f)!=1)return 41;
        decode();calls=0;D_8008B080[1]=row[9]?append:opaque;D_8008B080[2]=row[9]?remove_point:opaque;
        {u32 csr=0x1f80|(rms[row[8]&3]<<13);__asm__ volatile("ldmxcsr %0"::"m"(csr):"memory");}
        actualResult=call_target((u8 *)&actor);encode();
        if(actualResult!=wanted || calls!=callsWanted || memcmp(expected,actual,NBYTES)){
            for(i=0;i<NBYTES;++i)if(expected[i]!=actual[i])break;
            fprintf(stderr,"case %u byte %u result %x/%x calls %u/%u\n",index,i,actualResult,wanted,calls,callsWanted);return 42;
        }
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);printf("passed %u SDK32 ring cases\n",n);return 0;
}
