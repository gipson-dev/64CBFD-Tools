"""Actual SDK32 vertex/record layout and canonical complete public transcripts."""
from pathlib import Path
import ast,json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as p
from tools.tests import game_vertex_uv_initializer_1511d9e4_models as g
def native_order(data):
    b=bytearray(data);start=0
    for region,n in g.REGIONS:
        if region==g.EFFECT:
            for i in(0x10,0x12,0x14,0x16,0x5a,0x5c,0x5e):b[start+i:start+i+2]=b[start+i:start+i+2][::-1]
            for i in(0x20,0x24,0x28,0x38,0x3c,0x7c,0x80):b[start+i:start+i+4]=b[start+i:start+i+4][::-1]
        elif region in(g.SOURCE,g.BANK0,g.BANK1):
            for v in range(16):
                for i in(0,2,4,6,8,10):at=start+v*16+i;b[at:at+2]=b[at:at+2][::-1]
        elif region in(g.UVNEW,g.UVOLD):
            for i in range(0,n,2):b[start+i:start+i+2]=b[start+i:start+i+2][::-1]
        elif region==g.MARK:
            for i in range(0,n,4):b[start+i:start+i+4]=b[start+i:start+i+4][::-1]
        elif region in(g.TICKS,g.COEFFICIENT):b[start:start+n]=b[start:start+n][::-1]
        else:assert region==g.PAGE
        start+=n
    assert start==1085;return bytes(b)
def wire(c):return struct.pack('<5I',c.seed,c.mutation,c.alias,c.null_alloc,g.initial_csr(c))+native_order(g.public(g.fixture(c)))+bytes(3)
def corpus():
    rows=[];seen=set()
    for c in g.corpus():
        value=wire(c)
        if value in seen:continue
        seen.add(value);rows.append(c)
    return rows
def result(c,identifier,route):
    m,_,obs,csr=g.reference(g.fixture(c),c);out=bytearray(struct.pack('<2I',identifier,route))
    for target,args,memory,status in obs:
        out.extend(struct.pack('<8I',target,*args,*([0]*(6-len(args))),status&127));out.extend(native_order(memory))
    out.extend(struct.pack('<2I',len(obs),csr&127));out.extend(native_order(g.public(m)));return bytes(out)
def target_body():
    text=(p.O/'selected-source-v29.c').read_text();a,b=p.function_span(text,p.FN);a=text.rfind('extern f64 D_800A3208;',0,a);assert a>=0;return text[a:b]
COMMON=r'''
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {
    u8 unknown00[16];s16 translation[3];u16 count;u8 unknown18[8];
    Vtx *banks[2];Vtx *original;u8 unknown2C[12];void (*callback)(u8 *);s32 packed;
    u8 unknown40[26];s16 groupTranslation[3];u8 unknown60[14];u8 inhibit,flags;
    u8 unknown70[12];u8 *cachedUV;f32 phase;u8 unknown84[28];
} NativeRecord;
typedef struct {u32 seed,mutation,alias,null_alloc,initialCSR;u8 state[1085];} NativeWire;
_Static_assert(sizeof(void *)==4&&sizeof(long)==4&&sizeof(f64)==8&&sizeof(f32)==4,"actual SDK32 widths");
_Static_assert(sizeof(Vtx)==16&&__builtin_offsetof(Vtx,v.tc)==8,"actual SDK Vtx layout");
_Static_assert(sizeof(NativeRecord)==160&&__builtin_offsetof(NativeRecord,count)==22&&__builtin_offsetof(NativeRecord,banks)==32&&__builtin_offsetof(NativeRecord,original)==40&&__builtin_offsetof(NativeRecord,callback)==56&&__builtin_offsetof(NativeRecord,packed)==60&&__builtin_offsetof(NativeRecord,cachedUV)==124&&__builtin_offsetof(NativeRecord,phase)==128,"record offsets");
_Static_assert(sizeof(NativeWire)==1108&&__builtin_offsetof(NativeWire,state)==20,"input wire");
_Static_assert((-1>>1)==-1&&__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"native canonicalization assumptions");
extern NativeWire N_wire;extern NativeRecord N_record;
extern Vtx N_source[16],N_bank0[16],N_bank1[16];extern s16 N_uvNew[32],N_uvOld[32];extern u32 N_mark[4],N_calls;
extern s32 D_800BE9E4;extern u8 D_800BE9C0;extern f64 D_800A3208;
void func_1511D9E4(u8 *);void N_caller(u8 *,u32);void N_fail(void);void N_emit(const void *,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);void N_word(u32);
'''
PROVIDERS=r'''
NativeWire N_wire;NativeRecord N_record;Vtx N_source[16],N_bank0[16],N_bank1[16];s16 N_uvNew[32],N_uvOld[32];u32 N_mark[4],N_calls;
s32 D_800BE9E4;u8 D_800BE9C0;f64 D_800A3208;
static u32 bits(f32 x){u32 v;memcpy(&v,&x,4);return v;}
static void putbits(f32 *p,u32 v){memcpy(p,&v,4);}
static u32 guest(const void *p){u32 v=(u32)p;
    if(!p)return 0;
    if(v>=(u32)&N_record&&v<(u32)&N_record+160)return G_EFFECT+v-(u32)&N_record;
    if(v>=(u32)N_source&&v<(u32)N_source+256)return G_SOURCE+v-(u32)N_source;
    if(v>=(u32)N_bank0&&v<(u32)N_bank0+256)return G_BANK0+v-(u32)N_bank0;
    if(v>=(u32)N_bank1&&v<(u32)N_bank1+256)return G_BANK1+v-(u32)N_bank1;
    if(v>=(u32)N_uvNew&&v<(u32)N_uvNew+64)return G_UVNEW+v-(u32)N_uvNew;
    if(v>=(u32)N_uvOld&&v<(u32)N_uvOld+64)return G_UVOLD+v-(u32)N_uvOld;
    N_fail();return 0;
}
static void *native(u32 v){
    if(!v)return 0;
    if(v>=G_EFFECT&&v<G_EFFECT+160)return(u8*)&N_record+v-G_EFFECT;
    if(v>=G_SOURCE&&v<G_SOURCE+256)return(u8*)N_source+v-G_SOURCE;
    if(v>=G_BANK0&&v<G_BANK0+256)return(u8*)N_bank0+v-G_BANK0;
    if(v>=G_BANK1&&v<G_BANK1+256)return(u8*)N_bank1+v-G_BANK1;
    if(v>=G_UVNEW&&v<G_UVNEW+64)return(u8*)N_uvNew+v-G_UVNEW;
    if(v>=G_UVOLD&&v<G_UVOLD+64)return(u8*)N_uvOld+v-G_UVOLD;
    N_fail();return 0;
}
u32 N_csr(void){u32 mx=__builtin_ia32_stmxcsr(),r=mx>>13&3,rm=(r==0?0:r==3?1:r==2?2:3);return rm|((mx&1)?64:0)|((mx&4)?32:0)|((mx&8)?16:0)|((mx&16)?8:0)|((mx&32)?4:0);}
void N_setcsr(u32 csr){const u32 modes[4]={0,3,2,1};u32 mx=0x1f80|(modes[csr&3]<<13)|((csr&64)?1:0)|((csr&32)?4:0)|((csr&16)?8:0)|((csr&8)?16:0)|((csr&4)?32:0);__builtin_ia32_ldmxcsr(mx);}
void N_public(void){u8 b[1085];u32 v;
    memcpy(b,&N_record,160);v=guest(N_record.banks[0]);memcpy(b+32,&v,4);v=guest(N_record.banks[1]);memcpy(b+36,&v,4);v=guest(N_record.original);memcpy(b+40,&v,4);if(N_record.callback!=func_1511D9E4)N_fail();v=G_ENTRY;memcpy(b+56,&v,4);v=guest(N_record.cachedUV);memcpy(b+124,&v,4);
    memcpy(b+160,N_source,256);memcpy(b+416,N_bank0,256);memcpy(b+672,N_bank1,256);memcpy(b+928,N_uvNew,64);memcpy(b+992,N_uvOld,64);memcpy(b+1056,N_mark,16);memcpy(b+1072,&D_800BE9E4,4);b[1076]=D_800BE9C0;memcpy(b+1077,&D_800A3208,8);N_emit(b,1085);
}
static void observe(u32 target,const u32 *args,u32 count){u32 row[8]={0},i;row[0]=target;for(i=0;i<count;i++)row[i+1]=args[i];row[7]=N_csr();N_emit(row,32);N_public();N_calls++;N_mark[0]++;N_mark[1]=0;for(i=0;i<count;i++)N_mark[1]+=args[i];N_mark[1]^=target;}
/* Integer effects and environment changes stay opaque to target/caller LTO. */
__attribute__((noipa)) s32 allocate_memory(s32 bytes,s32 mode,s32 a2,s32 a3){u32 args[4],k;u64 coefficient;u8 *answer;
    args[0]=(u32)bytes;args[1]=(u32)mode;args[2]=(u32)a2;args[3]=(u32)a3;observe(G_ALLOCATE,args,4);
    if(N_wire.mutation&1)N_record.count=(N_record.count+2)%9;
    if(N_wire.mutation&2)N_record.original=N_bank1;
    if(N_wire.mutation&4)for(k=0;k<3;k++)N_record.translation[k]=(s16)((u16)N_record.translation[k]^(u16)(0x8001+k*173));
    if(N_wire.mutation&8){u32 packed;memcpy(&packed,N_wire.state+60,4);N_record.packed=(s32)(packed^0x82ff1234U);}
    if(N_wire.mutation&16)putbits(&N_record.phase,0xc1820000U);
    if(N_wire.mutation&32){u32 ticks;memcpy(&ticks,N_wire.state+1072,4);D_800BE9E4=(s32)(ticks^0x80000001U);}
    if(N_wire.mutation&64)D_800BE9C0^=1;
    if(N_wire.mutation&128)N_setcsr((N_csr()&~3U)|((N_csr()+1)&3));
    if(N_wire.mutation&256){coefficient=0xbfe0000000000000ULL;memcpy(&D_800A3208,&coefficient,8);}
    answer=N_wire.null_alloc?0:(N_wire.alias==3&&N_record.count==1?(u8*)N_source+8:(u8*)N_uvNew);return(s32)(u32)answer;
}
__attribute__((noipa)) void func_15094AB8(Vtx *bank,s16 *coordinates,s32 count,f32 phase,s32 spanS,s32 spanT){u32 args[6];s16 value;
    args[0]=guest(bank);args[1]=guest(coordinates);args[2]=(u32)count;args[3]=bits(phase);args[4]=(u32)spanS;args[5]=(u32)spanT;observe(G_UPDATE,args,6);
    if(count){memcpy(&value,bank,2);value=(s16)((u16)value+(args[4]&255)-(args[5]&255));memcpy(bank,&value,2);if(coordinates){memcpy(&value,coordinates,2);value=(s16)((u16)value^0x55aaU);memcpy(coordinates,&value,2);}}
    if(N_wire.mutation&512){putbits(&N_record.phase,bits(N_record.phase)^0x80000000U);N_record.cachedUV=(u8*)N_uvOld;N_record.packed=(s32)((u32)N_record.packed^0x02010001U);D_800BE9C0^=1;}
    if(N_wire.mutation&1024)N_setcsr((N_csr()&~3U)|((N_csr()+2)&3));N_mark[2]=(u32)count;N_mark[3]=bits(phase);
}
void N_prepare(void){const u8 *b=N_wire.state;
    memcpy(&N_record,b,160);memcpy(N_source,b+160,256);memcpy(N_bank0,b+416,256);memcpy(N_bank1,b+672,256);memcpy(N_uvNew,b+928,64);memcpy(N_uvOld,b+992,64);memcpy(N_mark,b+1056,16);memcpy(&D_800BE9E4,b+1072,4);D_800BE9C0=b[1076];memcpy(&D_800A3208,b+1077,8);
    N_record.banks[0]=(Vtx*)native((u32)N_record.banks[0]);N_record.banks[1]=(Vtx*)native((u32)N_record.banks[1]);N_record.original=(Vtx*)native((u32)N_record.original);N_record.cachedUV=(u8*)native((u32)N_record.cachedUV);if((u32)N_record.callback!=G_ENTRY)N_fail();N_record.callback=func_1511D9E4;N_calls=0;N_setcsr(N_wire.initialCSR&127);
}
'''
CALLER=r'''
void N_caller(u8 *record,u32 route){if(route){void (*volatile entry)(u8*)=func_1511D9E4;entry(record);}else func_1511D9E4(record);}
'''
HARNESS=r'''
__attribute__((noreturn)) void N_fail(void){exit(90);}
void N_emit(const void *data,u32 size){const u8 *p=(const u8*)data;while(size){int n=4;__asm__ volatile("int $0x80":"+a"(n):"b"(1),"c"(p),"d"(size):"memory");if(n<=0)N_fail();p+=n;size-=(u32)n;}}
void N_word(u32 value){N_emit(&value,4);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){FILE *input;u32 count,i,route;NativeWire saved;
    if(argc!=2)N_fail();input=fopen(argv[1],"rb");if(!input||fread(&count,4,1,input)!=1)N_fail();
    for(i=0;i<count;i++){if(fread(&saved,sizeof(saved),1,input)!=1)N_fail();for(route=0;route<2;route++){memcpy(&N_wire,&saved,sizeof(saved));N_prepare();N_word(i);N_word(route);N_caller((u8*)&N_record,route);N_word(N_calls);N_word(N_csr());N_public();}}
    if(fgetc(input)!=EOF)N_fail();fclose(input);return 0;
}
'''
