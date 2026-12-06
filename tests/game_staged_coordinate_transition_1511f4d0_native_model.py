"""Actual SDK32 scalar ABI and four typed 0xA0-byte records, finite C domain."""
from pathlib import Path
import json,math,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_staged_coordinate_transition_1511f4d0_match as p
from tools.tests import game_staged_coordinate_transition_1511f4d0_models as g

def native_order(data):
    b=bytearray(data)
    for rec in range(4):
        for off,n in((0x10,2),(0x12,2),(0x30,4),(0x38,4),(0x3c,4),(0x7c,4),(0x80,4),(0x84,4)):
            start=160*rec+off;b[start:start+n]=b[start:start+n][::-1]
    b[640:644]=b[640:644][::-1];return bytes(b)
def wire(c):return struct.pack('<I',g.csr(c)&127)+native_order(g.public(g.fixture(c)))
def corpus():
    rows=[];seen=set()
    for c in g.corpus():
        a,_=g.fp.operation(32,g.U(c.size),0,c.rm);b,_=g.fp.operation(2,a,c.scale,c.rm);v=g.fp.floating(b)
        if not math.isfinite(v)or not -2147483648<=v<2147483648:continue
        w=wire(c)
        if w not in seen:seen.add(w);rows.append(c)
    return rows
def result(c,index,route):
    m,status=g.reference(g.fixture(c),c);return struct.pack('<3I',index,route,status&127)+native_order(g.public(m))
def target_body():
    text=(p.O/'selected-source-v17.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]

COMMON=r'''
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {
    u8 unknown00[16];s16 x,y;u8 unknown14[28];f32 scale;u8 unknown34[4];u32 callback;
    s32 size;u8 unknown40[51];u8 flags;u8 unknown74[8];s32 origin;u32 phase;s32 progress;u8 unknown88[24];
} NativeRecord;
typedef struct {u32 initialCSR;u8 state[644];} NativeWire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(s32)==4,"SDK32 ABI");
_Static_assert(sizeof(NativeRecord)==160&&__builtin_offsetof(NativeRecord,x)==16&&__builtin_offsetof(NativeRecord,y)==18&&__builtin_offsetof(NativeRecord,scale)==48&&__builtin_offsetof(NativeRecord,size)==60&&__builtin_offsetof(NativeRecord,flags)==115&&__builtin_offsetof(NativeRecord,origin)==124&&__builtin_offsetof(NativeRecord,progress)==132,"four-record layout");
_Static_assert(sizeof(NativeWire)==648&&(-1>>1)==-1&&(s16)0xffff==-1&&__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"native wire/bit assumptions");
extern NativeWire N_wire;extern NativeRecord N_record[4];extern s32 D_800BE9E4;
void func_1511F4D0(u8*);void N_caller(u8*,u32);void N_fail(void);void N_emit(const void*,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_word(u32);
'''
PROVIDERS=r'''
NativeWire N_wire;NativeRecord N_record[4];s32 D_800BE9E4;
u32 N_csr(void){u32 mx=__builtin_ia32_stmxcsr(),r=mx>>13&3,rm=(r==0?0:r==3?1:r==2?2:3);return rm|((mx&1)?64:0)|((mx&4)?32:0)|((mx&8)?16:0)|((mx&16)?8:0)|((mx&32)?4:0);}
void N_public(void){N_emit(N_record,640);N_emit(&D_800BE9E4,4);}
void N_prepare(void){const u32 modes[4]={0,3,2,1};u32 csr=N_wire.initialCSR,mx=0x1f80|(modes[csr&3]<<13)|((csr&64)?1:0)|((csr&32)?4:0)|((csr&16)?8:0)|((csr&8)?16:0)|((csr&4)?32:0);memcpy(N_record,N_wire.state,640);memcpy(&D_800BE9E4,N_wire.state+640,4);__builtin_ia32_ldmxcsr(mx);}
'''
CALLER=r'''
void N_caller(u8 *record,u32 route){if(route){void(*volatile entry)(u8*)=func_1511F4D0;entry(record);}else func_1511F4D0(record);}
'''
HARNESS=r'''
__attribute__((noreturn)) void N_fail(void){exit(90);}
void N_emit(const void *data,u32 size){const u8 *p=(const u8*)data;while(size){int n=4;__asm__ volatile("int $0x80":"+a"(n):"b"(1),"c"(p),"d"(size):"memory");if(n<=0)N_fail();p+=n;size-=(u32)n;}}
void N_word(u32 value){N_emit(&value,4);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){FILE *input;u32 count,i,route;NativeWire saved;if(argc!=2)N_fail();input=fopen(argv[1],"rb");if(!input||fread(&count,4,1,input)!=1)N_fail();for(i=0;i<count;i++){if(fread(&saved,sizeof(saved),1,input)!=1)N_fail();for(route=0;route<2;route++){memcpy(&N_wire,&saved,sizeof(saved));N_prepare();N_word(i);N_word(route);N_caller((u8*)N_record,route);N_word(N_csr());N_public();}}if(fgetc(input)!=EOF)N_fail();fclose(input);return 0;}
'''
