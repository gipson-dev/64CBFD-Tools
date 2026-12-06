"""Actual SDK32 record/table layout and canonical complete native state transcripts."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_record_mode_registry_1511f990_match as p
from tools.tests import game_record_mode_registry_1511f990_models as g
def native_order(data):
    b=bytearray(data);assert len(b)==1160
    for start in(0,160,320,480,640):
        for off in(4,0x3c):b[start+off:start+off+4]=b[start+off:start+off+4][::-1]
    for at in(1120,*range(1124,1156,4),1156):b[at:at+4]=b[at:at+4][::-1]
    return bytes(b)
def wire(c):return struct.pack('<2I',g.csr(c)&127,g.U(c.action))+native_order(g.public(g.fixture(c),c))
def corpus():
    out=[];seen=set()
    for c in g.corpus():
        if c.alias:continue
        data=wire(c)
        if data not in seen:seen.add(data);out.append(c)
    return out
def result(c,index,route):
    m,status=g.reference(g.fixture(c),c);return struct.pack('<3I',index,route,status&127)+native_order(g.public(m,c))
def target_body():
    text=(p.O/'selected-source-v70.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
COMMON=r'''
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {u8 unknown00[4];f32 y;u8 unknown08[52];s32 packed;u8 unknown40[51];u8 flags;u8 unknown74[44];} NativeRecord;
typedef struct {u8 *record;s32 category;} RecordModeRegistration1511F990;
typedef struct {u32 initialCSR;s32 action;u8 state[1160];} NativeWire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(s32)==4&&sizeof(f32)==4,"SDK32 ABI");
_Static_assert(sizeof(NativeRecord)==160&&__builtin_offsetof(NativeRecord,y)==4&&__builtin_offsetof(NativeRecord,packed)==60&&__builtin_offsetof(NativeRecord,flags)==115,"record layout");
_Static_assert(sizeof(RecordModeRegistration1511F990)==8&&__builtin_offsetof(RecordModeRegistration1511F990,category)==4,"registration layout");
_Static_assert(sizeof(NativeWire)==1168&&(-1>>1)==-1&&(s8)255==-1&&__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"wire/bit assumptions");
extern NativeWire N_wire;extern NativeRecord N_target,N_peers[4];extern u8 N_world[320];
extern s32 D_800DBFC0;extern RecordModeRegistration1511F990 D_800DBFC8[4];extern u8 *D_800CC5EC;
void func_1511F990(u8*,s32);void N_caller(u8*,s32,u32);void N_fail(void);void N_emit(const void*,u32);void N_word(u32);void N_public(void);void N_prepare(void);u32 N_csr(void);
'''
PROVIDERS=r'''
NativeWire N_wire;NativeRecord N_target,N_peers[4];u8 N_world[320];s32 D_800DBFC0;RecordModeRegistration1511F990 D_800DBFC8[4];u8 *D_800CC5EC;
static void *native(u32 v){if(v>=G_TARGET&&v<G_TARGET+160)return(u8*)&N_target+v-G_TARGET;if(v>=G_PEERS&&v<G_PEERS+640)return(u8*)N_peers+v-G_PEERS;if(v>=G_WORLD&&v<G_WORLD+320)return N_world+v-G_WORLD;if(!v)return 0;N_fail();return 0;}
static u32 guest(const void *p){u32 v=(u32)p;if(v>=(u32)&N_target&&v<(u32)&N_target+160)return G_TARGET+v-(u32)&N_target;if(v>=(u32)N_peers&&v<(u32)N_peers+640)return G_PEERS+v-(u32)N_peers;if(v>=(u32)N_world&&v<(u32)N_world+320)return G_WORLD+v-(u32)N_world;if(!v)return 0;N_fail();return 0;}
u32 N_csr(void){u32 mx=__builtin_ia32_stmxcsr(),r=mx>>13&3,rm=(r==0?0:r==3?1:r==2?2:3);return rm|((mx&1)?64:0)|((mx&4)?32:0)|((mx&8)?16:0)|((mx&16)?8:0)|((mx&32)?4:0);}
void N_prepare(void){const u32 modes[4]={0,3,2,1};u32 i,csr=N_wire.initialCSR,mx=0x1f80|(modes[csr&3]<<13)|((csr&64)?1:0)|((csr&32)?4:0)|((csr&16)?8:0)|((csr&8)?16:0)|((csr&4)?32:0);const u8 *b=N_wire.state;memcpy(&N_target,b,160);memcpy(N_peers,b+160,640);memcpy(N_world,b+800,320);memcpy(&D_800DBFC0,b+1120,4);memcpy(D_800DBFC8,b+1124,32);for(i=0;i<4;i++)D_800DBFC8[i].record=native((u32)D_800DBFC8[i].record);memcpy(&D_800CC5EC,b+1156,4);D_800CC5EC=native((u32)D_800CC5EC);__builtin_ia32_ldmxcsr(mx);}
void N_public(void){u32 i,v;N_emit(&N_target,160);N_emit(N_peers,640);N_emit(N_world,320);N_emit(&D_800DBFC0,4);for(i=0;i<4;i++){v=guest(D_800DBFC8[i].record);N_emit(&v,4);N_emit(&D_800DBFC8[i].category,4);}v=guest(D_800CC5EC);N_emit(&v,4);}
'''
CALLER=r'''
void N_caller(u8 *record,s32 action,u32 route){if(route){void(*volatile entry)(u8*,s32)=func_1511F990;entry(record,action);}else func_1511F990(record,action);}
'''
HARNESS=r'''
__attribute__((noreturn)) void N_fail(void){exit(90);}
void N_emit(const void *data,u32 size){const u8 *p=(const u8*)data;while(size){int n=4;__asm__ volatile("int $0x80":"+a"(n):"b"(1),"c"(p),"d"(size):"memory");if(n<=0)N_fail();p+=n;size-=(u32)n;}}
void N_word(u32 value){N_emit(&value,4);}
__attribute__((used,externally_visible)) int main(int argc,char **argv){FILE *input;u32 count,i,route;NativeWire saved;if(argc!=2)N_fail();input=fopen(argv[1],"rb");if(!input||fread(&count,4,1,input)!=1)N_fail();for(i=0;i<count;i++){if(fread(&saved,sizeof(saved),1,input)!=1)N_fail();for(route=0;route<2;route++){memcpy(&N_wire,&saved,sizeof(saved));N_prepare();N_word(i);N_word(route);N_caller((u8*)&N_target,N_wire.action,route);N_word(N_csr());N_public();}}if(fgetc(input)!=EOF)N_fail();fclose(input);return 0;}
'''
