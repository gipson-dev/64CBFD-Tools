"""Exact candidate C, real height-builder C and a separate SDK32 caller."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
import tools.tests.game_dual_height_effect_151d69b4_match_guest as g
from unittest.mock import patch
from tools.tests.test_game_projected_packet_draw import native_command


def span(text,name):
    import re
    m=list(re.finditer(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\s*\([^;{}]*\)\s*\{',text,re.M));assert len(m)==1
    start=m[0].start();opening=text.index('{',start);depth=0
    for q in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[opening:]):
        if q[0]=='{':depth+=1
        elif q[0]=='}':
            depth-=1
            if not depth:return start,opening+q.end()
    raise AssertionError(name)


def put_le(m,p,v,n=4):
    for i in range(n):m[p+i]=(v>>(8*i))&255


def read_le(m,p,n=4):return sum(m[p+i]<<(8*i)for i in range(n))


def fields(kind):
    return [(8+4*i,4)for i in range(3)]+[(p,n)for p,n,v in (g.LOCAL_FIELDS if kind==g.LOCAL else g.BAND_FIELDS)]


def expected(c):
    with patch.object(g,'put',put_le),patch.object(g,'read',read_le):
        initial=g.fixture(c);memory,calls,observations=g.reference(initial,c);h=2166136261
        def word(v):
            nonlocal h
            h=((h^g.U(v))*16777619)&0xffffffff
        for kind,descriptor,query in observations:
            word(kind)
            for p,n in fields(kind):word(int.from_bytes(descriptor[p:p+n],'little'))
            for p,n in [(0,4),*[(4+2*i,2)for i in range(9)],(24,4),(28,1),(29,1),(32,4)]:
                word(int.from_bytes(query[p:p+n],'little'))
        for i in range(3):word(g.read(memory,g.source_address(c)+16+2*i,2))
        for name in g.GLOBALS:word(g.read(memory,SYMBOLS[name]))
        return h


DRIVER=r'''
#include "types.h"
typedef char CheckHeight[sizeof(HeightResult71820)==36?1:-1];
typedef char CheckAngles[sizeof(EffectAngles151D69B4)==8?1:-1];
typedef char CheckLocal[sizeof(LocalizedEffect151D69B4)==68?1:-1];
typedef char CheckBand[sizeof(BandEffect151D69B4)==64?1:-1];
typedef char CheckLocalComposite[sizeof(LocalizedEmitter151D69B4)==76?1:-1];
typedef char CheckBandComposite[sizeof(BandEmitter151D69B4)==72?1:-1];
typedef char CheckPosition[__builtin_offsetof(EffectPosition151D69B4,position)==16?1:-1];
typedef struct {u8 bytes[160];} NativeEntity;
static NativeEntity entities[8];
NativeEntity *D_800DBEF4=entities;
static EffectPosition151D69B4 source;
static HeightActor71820 actor;
static u32 state,seed,mutation,accepted,ordinal;
static HeightResult71820 *query;
f32 D_800AB25C,D_800AB260,D_800AB264,D_800AB268,D_800AB26C,D_800AB270,D_800AB274;
static f32 *globals[7]={&D_800AB25C,&D_800AB260,&D_800AB264,&D_800AB268,&D_800AB26C,&D_800AB270,&D_800AB274};
static const s16 coords[5][3]={{-32768,0,32767},{32767,-32768,-1},{-12345,23456,-30000},{0,1,-1},{100,-50,25}};
static u32 load(const void *p,u32 n){const u8 *b=p;u32 v=0,i;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void store(void *p,u32 v,u32 n){u8 *b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static u32 fp(f32 v){union{f32 f;u32 u;}q;q.f=v;return q.u;}
static void word(u32 v){state=(state^v)*16777619u;}
static void die(u32 code){__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
static void effect(u32 stage){u32 i;if(!(mutation&(stage==0?1u:2u)))return;
 for(i=0;i<3;i++)source.position[i]=coords[(seed+1+(stage!=0))%5][i];
 if(stage==0){for(i=0;i<5;i++)store(globals[i],fp((seed%5+i+1)*-0.25f),4);}
 else{for(i=5;i<7;i++)store(globals[i],fp((seed%5+i+1)*-0.25f),4);}}
__attribute__((noipa)) s32 func_15145C90(s32 index){if(index<0||index>6)die(10);effect(0);return accepted;}
static void height_fields(HeightResult71820 *p){u32 i,v;word(load(&p->height,4));for(i=0;i<9;i++)word(load(&p->vertices[i],2));
 word(p->metadata);word(p->flags);word(p->state);v=(u32)p->value;if(v)v=0xa0000u+(v-(u32)entities);word(v);}
static void descriptor(u32 kind,void *angles,void *settings,s32 context,s32 channel,s32 extra){
 const u16 (*f)[2]=kind==0x15153f18u?local_fields:band_fields;u32 n=kind==0x15153f18u?LOCAL_COUNT:BAND_COUNT,i;
 if((u8*)settings!=(u8*)angles+8||channel!=255||extra!=1)die(11);
 if(ordinal==0){query=(HeightResult71820*)context;}else if(query!=(HeightResult71820*)context)die(12);
 if(ordinal!=(kind==0x15153f18u?0u:1u))die(13);ordinal++;
 word(kind);for(i=0;i<n;i++)word(load((u8*)angles+f[i][0],f[i][1]));height_fields((HeightResult71820*)context);
}
__attribute__((noipa)) void func_15153F18(void *a,void *b,s32 c,s32 d,s32 e){descriptor(0x15153f18u,a,b,c,d,e);effect(1);}
__attribute__((noipa)) void func_15150178(void *a,void *b,s32 c,u8 d,s32 e){descriptor(0x15150178u,a,b,c,d,e);}
ROWS
static u32 outputs[ROW_COUNT];
__attribute__((force_align_arg_pointer)) void _start(void){u32 k,i;for(k=0;k<ROW_COUNT;k++){
 const struct Row *r=&rows[k];seed=r->seed;mutation=r->mutation;accepted=r->accepted;ordinal=0;query=0;
 for(i=0;i<sizeof(source);i++)((u8*)&source)[i]=(i*29+seed*11+0x5a)&255;
 for(i=0;i<sizeof(actor);i++)((u8*)&actor)[i]=(i*29+seed*11+0x5a)&255;
 actor.x=123.75f+seed%7;actor.z=-345.25f+seed%7;actor.height=67.75f+seed%7;
 actor.flags=r->synthetic?0x200000u:0;actor.metadata=0x81234567u+seed;actor.entityIndex=r->entity;
 for(i=0;i<9;i++)actor.vertices.values[i]=(s16)(-30000+seed*7+i*111);
 for(i=0;i<3;i++)source.position[i]=coords[seed%5][i];
 for(i=0;i<7;i++)store(globals[i],r->globals[i],4);
 state=2166136261u;func_151D69B4(&source,&actor);if(ordinal!=2)die(14);
 for(i=0;i<3;i++)word((u16)source.position[i]);for(i=0;i<7;i++)word(load(globals[i],4));outputs[k]=state;
 if(state!=r->expected)die(32+(k%200));}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(outputs),"d"(sizeof(outputs)):"memory");die(0);}
'''


def main():
    dest=O/'native-v13.json';folder=O/'native-v13';assert not dest.exists() and not folder.exists();folder.mkdir()
    text=(O/'candidate-v4.c').read_text();start=text.index('typedef struct HeightResult71820');a,b=span(text,FN)
    declarations=text[start:a]
    actor_text=(B/'conker/src/game/generated_71820.c').read_text()
    coordinates=actor_text[actor_text.index('typedef struct HeightCoordinates71820'):actor_text.index('typedef struct HeightDescriptor71820')]
    (folder/'types.h').write_text('#include <ultra64.h>\n'+declarations+'\n'+coordinates+'\nvoid '+FN+'(EffectPosition151D69B4 *, HeightActor71820 *);\n')
    (folder/'root.c').write_text('#include "types.h"\n'+text[a:b]+'\n')
    a,b=span(actor_text,'func_1504715C')
    provider='#include "types.h"\ntypedef struct {u8 bytes[160];} NativeEntity;\nextern NativeEntity *D_800DBEF4;\ns32 func_15145C90(s32);\n'+actor_text[a:b]+'\n'
    (folder/'height.c').write_text(provider)
    cases=[c for c in g.corpus() if not c.alias and not c.actual_emitters and c.entity<8]
    rows=[]
    for c in cases:
        m=g.fixture(c);values=[g.read(m,SYMBOLS[name])for name in g.GLOBALS]
        rows.append('{'+','.join(map(str,(c.seed,c.mutation,c.synthetic,c.entity,g.U(c.accepted))))+', {'+','.join(hex(v)+'u'for v in values)+'},'+hex(expected(c))+'u}')
    rowtext='struct Row{u32 seed,mutation,synthetic,entity,accepted,globals[7],expected;};\nstatic const struct Row rows[]={'+',\n'.join(rows)+'};\n#define ROW_COUNT '+str(len(cases))+'\n'
    tables=[]
    for kind,name in ((g.LOCAL,'local'),(g.BAND,'band')):
        ff=fields(kind);tables.append('static const u16 '+name+'_fields[][2]={'+','.join('{'+str(p)+','+str(n)+'}'for p,n in ff)+'};\n#define '+name.upper()+'_COUNT '+str(len(ff))+'\n')
    driver=DRIVER.replace('ROWS',rowtext).replace('static void descriptor(',''.join(tables)+'static void descriptor(')
    (folder/'driver.c').write_text(driver)
    runs=[]
    for opt in ('-O0','-O2','-O3'):
        exe=folder/('native'+opt[1:]);command=native_command(opt)+['-flto','-fstrict-aliasing',str(folder/'root.c'),str(folder/'height.c'),str(folder/'driver.c'),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True);(folder/(opt[1:]+'-compile.log')).write_bytes(q.stdout+q.stderr)
        assert q.returncode==0,q.stderr.decode()
        run=subprocess.run([str(exe)],cwd=R,capture_output=True);(folder/(opt[1:]+'-output.bin')).write_bytes(run.stdout)
        assert run.returncode==0 and run.stderr==b'',(opt,run.returncode,run.stderr)
        assert list(struct.unpack('<'+str(len(cases))+'I',run.stdout))==[expected(c)for c in cases]
        runs.append(dict(profile=opt,cases=len(cases),exit=0,executable_SHA256=sha(exe)))
    result=dict(passed=True,cases_per_profile=len(cases),executions=3*len(cases),profiles=runs,
                exact_candidate_C_and_actual_height_builder_C=True,separate_caller_and_providers_translation_units=True,
                SDK32_LTO_strict_aliasing_trapping_UBSan=True,record_sizes=[36,8,68,64,76,72],
                signed_halfwords_and_live_position_global_rereads=True,both_context_pointer_identities_checked=True,
                undefined_padding_not_read=True,guest_only_overlaps_and_stack_padding_not_portable_claim=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
