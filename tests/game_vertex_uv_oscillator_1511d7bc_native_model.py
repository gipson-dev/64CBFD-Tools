"""Actual SDK32 state/Vtx layouts and complete canonical native transcripts."""
from pathlib import Path
import json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests import game_vertex_uv_oscillator_1511d7bc_models as g
OFF={};cursor=0
for base,n in g.REGIONS:OFF[base]=cursor;cursor+=n
assert cursor==1349
def native_order(data):
    b=bytearray(data)
    for region,n in g.REGIONS:
        start=OFF[region]
        if region==g.EFFECT:
            b[start+22:start+24]=b[start+22:start+24][::-1]
            for i in(0x20,0x24,0x28,0x38,0x3c,0x7c,0x80):b[start+i:start+i+4]=b[start+i:start+i+4][::-1]
        elif region==g.STATE or region==g.MARK or region==g.WAVE:
            for i in range(0,n,4):b[start+i:start+i+4]=b[start+i:start+i+4][::-1]
        elif region in(g.SOURCE,g.BANK0,g.BANK1):
            for v in range(16):
                for i in(0,2,4,6,8,10):at=start+16*v+i;b[at:at+2]=b[at:at+2][::-1]
        elif region in(g.UVNEW,g.UVOLD):
            for i in range(0,n,2):b[start+i:start+i+2]=b[start+i:start+i+2][::-1]
        elif region==g.TICKS:b[start:start+4]=b[start:start+4][::-1]
        else:assert region==g.PAGE
    return bytes(b)
def wire(c):return struct.pack('<5I',c.seed,c.mutation,c.alias,c.null_uv,g.csr(c))+native_order(g.public(g.fixture(c)))+bytes(3)
def corpus():
    rows=[];seen=set()
    for c in g.corpus():
        w=wire(c)
        if w not in seen:seen.add(w);rows.append(c)
    return rows
def result(c,identifier,route):
    m,_,obs,status=g.reference(g.fixture(c),c);out=bytearray(struct.pack('<2I',identifier,route))
    for target,args,memory,csr in obs:out.extend(struct.pack('<8I',target,*args,*([0]*(6-len(args))),csr&127));out.extend(native_order(memory))
    out.extend(struct.pack('<2I',len(obs),status&127));out.extend(native_order(g.public(m)));return bytes(out)
def target_body():
    text=(p.O/'selected-source-v38.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
COMMON=r'''
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {s16 *coordinates;s32 material;s32 animation;} VertexUVOffsetState1511D7BC;
typedef struct {
    u8 unknown00[22];u16 count;u8 unknown18[8];Vtx *banks[2];Vtx *original;
    u8 unknown2C[12];void (*callback)(u8 *);s32 packed;u8 unknown40[46];u8 inhibit,flags;
    u8 unknown70[12];VertexUVOffsetState1511D7BC *cache;u32 phase;u8 unknown84[28];
} NativeRecord;
typedef struct {u32 seed,mutation,alias,null_uv,initialCSR;u8 state[1349];} NativeWire;
_Static_assert(sizeof(void *)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(s32)==4,"SDK32 ABI");
_Static_assert(sizeof(Vtx)==16&&__builtin_offsetof(Vtx,v.tc)==8,"actual SDK Vtx");
_Static_assert(sizeof(VertexUVOffsetState1511D7BC)==12&&__builtin_offsetof(VertexUVOffsetState1511D7BC,material)==4&&__builtin_offsetof(VertexUVOffsetState1511D7BC,animation)==8,"retained state layout");
_Static_assert(sizeof(NativeRecord)==160&&__builtin_offsetof(NativeRecord,count)==22&&__builtin_offsetof(NativeRecord,banks)==32&&__builtin_offsetof(NativeRecord,original)==40&&__builtin_offsetof(NativeRecord,callback)==56&&__builtin_offsetof(NativeRecord,packed)==60&&__builtin_offsetof(NativeRecord,cache)==124&&__builtin_offsetof(NativeRecord,phase)==128,"record offsets");
_Static_assert(sizeof(NativeWire)==1372&&__builtin_offsetof(NativeWire,state)==20,"input wire");
_Static_assert((-1>>1)==-1&&(s16)0xffff==-1&&__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"native bit assumptions");
extern NativeWire N_wire;extern NativeRecord N_record;extern VertexUVOffsetState1511D7BC N_state;
extern Vtx N_source[16],N_bank0[16],N_bank1[16];extern s16 N_uvNew[32],N_uvOld[32];extern u32 N_mark[4],N_calls;extern f32 N_wave[65];
extern s32 D_800BE9E4;extern u8 D_800BE9C0;
s32 allocate_memory(s32,s32,s32,s32);f32 func_15048A40(u8);f32 func_150489B0(u8);s32 func_1511A494(u8 *,s32 *,s32 *);
void func_1511D7BC(u8 *);void N_caller(u8 *,u32);void N_fail(void);void N_emit(const void *,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);void N_word(u32);
'''
PROVIDERS=r'''
NativeWire N_wire;NativeRecord N_record;VertexUVOffsetState1511D7BC N_state;
Vtx N_source[16],N_bank0[16],N_bank1[16];s16 N_uvNew[32],N_uvOld[32];u32 N_mark[4],N_calls,N_allocations;f32 N_wave[65];s32 D_800BE9E4;u8 D_800BE9C0;
static u32 guest(const void *p){u32 v=(u32)p;if(!p)return 0;
    if(v>=(u32)&N_record&&v<(u32)&N_record+160)return G_EFFECT+v-(u32)&N_record;
    if(v>=(u32)&N_state&&v<(u32)&N_state+12)return G_STATE+v-(u32)&N_state;
    if(v>=(u32)N_source&&v<(u32)N_source+256)return G_SOURCE+v-(u32)N_source;
    if(v>=(u32)N_bank0&&v<(u32)N_bank0+256)return G_BANK0+v-(u32)N_bank0;
    if(v>=(u32)N_bank1&&v<(u32)N_bank1+256)return G_BANK1+v-(u32)N_bank1;
    if(v>=(u32)N_uvNew&&v<(u32)N_uvNew+64)return G_UVNEW+v-(u32)N_uvNew;
    if(v>=(u32)N_uvOld&&v<(u32)N_uvOld+64)return G_UVOLD+v-(u32)N_uvOld;
    N_fail();return 0;}
static void *native(u32 v){if(!v)return 0;
    if(v>=G_EFFECT&&v<G_EFFECT+160)return(u8*)&N_record+v-G_EFFECT;
    if(v>=G_STATE&&v<G_STATE+12)return(u8*)&N_state+v-G_STATE;
    if(v>=G_SOURCE&&v<G_SOURCE+256)return(u8*)N_source+v-G_SOURCE;
    if(v>=G_BANK0&&v<G_BANK0+256)return(u8*)N_bank0+v-G_BANK0;
    if(v>=G_BANK1&&v<G_BANK1+256)return(u8*)N_bank1+v-G_BANK1;
    if(v>=G_UVNEW&&v<G_UVNEW+64)return(u8*)N_uvNew+v-G_UVNEW;
    if(v>=G_UVOLD&&v<G_UVOLD+64)return(u8*)N_uvOld+v-G_UVOLD;
    N_fail();return 0;}
u32 N_csr(void){u32 mx=__builtin_ia32_stmxcsr(),r=mx>>13&3,rm=(r==0?0:r==3?1:r==2?2:3);return rm|((mx&1)?64:0)|((mx&4)?32:0)|((mx&8)?16:0)|((mx&16)?8:0)|((mx&32)?4:0);}
void N_setcsr(u32 csr){const u32 modes[4]={0,3,2,1};u32 mx=0x1f80|(modes[csr&3]<<13)|((csr&64)?1:0)|((csr&32)?4:0)|((csr&16)?8:0)|((csr&8)?16:0)|((csr&4)?32:0);__builtin_ia32_ldmxcsr(mx);}
void N_public(void){u8 b[1349];u32 v;
    memcpy(b,&N_record,160);v=guest(N_record.banks[0]);memcpy(b+32,&v,4);v=guest(N_record.banks[1]);memcpy(b+36,&v,4);v=guest(N_record.original);memcpy(b+40,&v,4);if(N_record.callback!=func_1511D7BC)N_fail();v=G_ENTRY;memcpy(b+56,&v,4);v=guest(N_record.cache);memcpy(b+124,&v,4);
    memcpy(b+160,&N_state,12);v=guest(N_state.coordinates);memcpy(b+160,&v,4);
    memcpy(b+172,N_source,256);memcpy(b+428,N_bank0,256);memcpy(b+684,N_bank1,256);memcpy(b+940,N_uvNew,64);memcpy(b+1004,N_uvOld,64);memcpy(b+1068,N_mark,16);memcpy(b+1084,&D_800BE9E4,4);b[1088]=D_800BE9C0;memcpy(b+1089,N_wave,260);N_emit(b,1349);}
static void observe(u32 target,const u32 *args,u32 count,u32 effect){u32 row[8]={0},i,sum=0;row[0]=target;for(i=0;i<count;i++){row[i+1]=args[i];sum+=args[i];}row[7]=N_csr();N_emit(row,32);N_public();N_calls++;if(effect){N_mark[0]++;N_mark[1]=target^sum;}}
/* These providers are opaque to target/caller IPA; lookup arithmetic is real. */
__attribute__((noipa)) s32 allocate_memory(s32 bytes,s32 mode,s32 a2,s32 a3){u32 args[4],v;void *answer;args[0]=(u32)bytes;args[1]=(u32)mode;args[2]=(u32)a2;args[3]=(u32)a3;observe(G_ALLOCATE,args,4,1);N_allocations++;
    if(N_allocations==1){
        if(N_wire.mutation&1)N_record.count=N_wire.alias==4?1:(N_record.count+2)%9;
        if(N_wire.mutation&4){memcpy(&v,N_wire.state+60,4);N_record.packed=(s32)(v^0x82ff1234U);}
        if(N_wire.mutation&64)N_setcsr((N_csr()&~3U)|((N_csr()+1)&3));return(s32)(u32)&N_state;}
    if(N_allocations!=2)N_fail();
    if(N_wire.mutation&2)N_record.original=N_bank1;
    if(N_wire.mutation&8){memcpy(&v,N_wire.state+128,4);N_record.phase=v^0x80000000U;}
    if(N_wire.mutation&16){memcpy(&v,N_wire.state+1084,4);D_800BE9E4=(s32)(v^0x80000001U);}
    if(N_wire.mutation&32)D_800BE9C0^=1;
    answer=N_wire.null_uv?0:(N_wire.alias==4&&N_record.count==1?(u8*)N_source+8:(u8*)N_uvNew);return(s32)(u32)answer;}
__attribute__((noipa)) f32 func_150489B0(u8 angle){u32 a=(u32)angle,index;f32 v;observe(G_COSINE,&a,1,0);
    index=angle<=64?angle:angle<=128?128-angle:angle<=192?angle-128:256-angle;
    v=N_wave[index];return angle>=65&&angle<=192?-v:v;}
__attribute__((noipa)) f32 func_15048A40(u8 angle){u32 a=(u32)angle;observe(G_SINE,&a,1,0);return func_150489B0((u8)((angle-64)&255));}
__attribute__((noipa)) s32 func_1511A494(u8 *record,s32 *material,s32 *animation){u32 a[3];a[0]=guest(record);a[1]=guest(material);a[2]=guest(animation);if(a[0]!=G_EFFECT||a[1]!=G_STATE+4||a[2]!=G_STATE+8)N_fail();observe(G_MATERIAL,a,3,1);
    *material=(s32)((u32)*material+0x10200000U+N_wire.seed);*animation=(s32)((u32)*animation^N_record.phase);
    if(N_wire.mutation&128){N_record.phase^=0x80000000U;D_800BE9C0^=1;}N_mark[2]=(u32)*material;N_mark[3]=(u32)*animation;return(s32)0xa5000002U;}
void N_prepare(void){const u8 *b=N_wire.state;
    memcpy(&N_record,b,160);memcpy(&N_state,b+160,12);memcpy(N_source,b+172,256);memcpy(N_bank0,b+428,256);memcpy(N_bank1,b+684,256);memcpy(N_uvNew,b+940,64);memcpy(N_uvOld,b+1004,64);memcpy(N_mark,b+1068,16);memcpy(&D_800BE9E4,b+1084,4);D_800BE9C0=b[1088];memcpy(N_wave,b+1089,260);
    N_record.banks[0]=(Vtx*)native((u32)N_record.banks[0]);N_record.banks[1]=(Vtx*)native((u32)N_record.banks[1]);N_record.original=(Vtx*)native((u32)N_record.original);N_record.cache=(VertexUVOffsetState1511D7BC*)native((u32)N_record.cache);N_state.coordinates=(s16*)native((u32)N_state.coordinates);
    if((u32)N_record.callback!=G_ENTRY)N_fail();N_record.callback=func_1511D7BC;N_calls=0;N_allocations=0;N_setcsr(N_wire.initialCSR&127);}
'''
CALLER=r'''
void N_caller(u8 *record,u32 route){if(route){void (*volatile entry)(u8*)=func_1511D7BC;entry(record);}else func_1511D7BC(record);}
'''
HARNESS=r'''
__attribute__((noreturn)) void N_fail(void){exit(90);}
void N_emit(const void *data,u32 size){const u8 *p=(const u8*)data;while(size){int n=4;__asm__ volatile("int $0x80":"+a"(n):"b"(1),"c"(p),"d"(size):"memory");if(n<=0)N_fail();p+=n;size-=(u32)n;}}
void N_word(u32 value){N_emit(&value,4);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){FILE *input;u32 count,i,route;NativeWire saved;
    if(argc!=2)N_fail();input=fopen(argv[1],"rb");if(!input||fread(&count,4,1,input)!=1)N_fail();
    for(i=0;i<count;i++){if(fread(&saved,sizeof(saved),1,input)!=1)N_fail();for(route=0;route<2;route++){memcpy(&N_wire,&saved,sizeof(saved));N_prepare();N_word(i);N_word(route);N_caller((u8*)&N_record,route);N_word(N_calls);N_word(N_csr());N_public();}}
    if(fgetc(input)!=EOF)N_fail();fclose(input);return 0;}
'''
