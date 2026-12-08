"""SDK32 root and actual legacy provider with independent streamed expectations."""
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
import tools.tests.game_tagged_dynamics_constructor_1518a3c0_match_guest as g
from dataclasses import fields
from unittest.mock import patch
from tools.tests.test_game_projected_packet_draw import native_command
import re,itertools
def span(source,name):
    m=re.search(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\s*\([^;{}]*\)\s*\{',source,re.M);assert m;opening=source.index('{',m.start());depth=0
    for x in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|[{}]',source[opening:]):
        if x[0]=='{':depth+=1
        elif x[0]=='}':
            depth-=1
            if not depth:return source[m.start():opening+x.end()]
def putle(m,p,v,n=4):
    for i in range(n):m[p+i]=(v>>(8*i))&255
def readle(m,p,n=4):return sum(m[p+i]<<(8*i)for i in range(n))
DESC,TAG,DYN=0xde5c0000,0x7a600000,0xd7000000
def expected(c):
    with patch.object(g,'put',putle),patch.object(g,'read',readle):
        m,calls,value,packet,copies=g.reference(g.fixture(c),c);h=2166136261;cp=iter(copies)
        def word(v):
            nonlocal h
            h=((h^g.U(v))*16777619)&0xffffffff
        def blob(v):
            for b in v:word(b)
        for t,a in calls:
            a=list(a)
            if t==g.FACTORY:a[0]=DESC
            elif t==g.COPY:a[1]={68:DESC,8:TAG,48:DYN}[a[2]]
            word(t);word(len(a))
            for v in a:word(v)
            if t==g.FACTORY:blob(packet[2])
            elif t==g.COPY:blob(next(cp)[3])
        assert next(cp,None)is None
        for p in g.POINTS:blob(g.data(m,p,32))
        blob(g.data(m,g.OUTPUT,384));blob(g.data(m,g.MARK,24))
        for p in(g.COUNT,g.SEED,g.SEED+4):word(readle(m,p))
        word(value);return h,len(calls),int(value!=0),packet[0],packet[2]
def cases():
    for i,(v,alloc,real)in enumerate(itertools.product(range(256),(0,1),(0,1))):
        yield g.Case(alloc=alloc,real=real,kind=0xa5c30000|v,mode=0x12340000|(255-v),alternate=(0,1,0x100,255)[v%4],duration=(-32768,-1,0,32767)[v%4],extra=(0,32,0xfffffff0,0x7fffffff)[v%4],parameter=g.U(0x81234567+i),count=(-1,0,1,3)[v%4],mutation=(0,1,2,4,15)[v%5],count_mutation=v%3,seed=v,alias=v%3,phase=8*(v%2),draw=g.U(i*0x9e3779b9),scale=(0,0x80000000,0x3f800000,0xbf000000)[v%4],first=0xc0000000,second=0x3f400000)
HEADER=r'''#include <ultra64.h>
#include <string.h>
TYPES
void *func_1518A3C0(EffectPoint1518A3C0 *,EffectPoint1518A3C0 *,f32,EffectPoint1518A3C0 *,EffectPoint1518A3C0 *,f32,f32,u8,s16,u8,s32,u8,s32) __attribute__((noipa));
void *typedCaller1518A3C0(EffectPoint1518A3C0 *,EffectPoint1518A3C0 *,f32,EffectPoint1518A3C0 *,EffectPoint1518A3C0 *,f32,f32,u8,s16,u8,s32,u8,s32) __attribute__((noipa));
void *func_15167A68(s32,s32,s32,s32,s32,s32);
s32 func_1515D480(s32);
s32 func_1515D440(void);
extern s32 D_80082FA0;
typedef char SDKLayouts[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(EffectPoint1518A3C0)==12&&sizeof(EffectDescriptor1518A3C0)==68&&sizeof(EffectDynamics1518A3C0)==48&&sizeof(EffectTag1518A3C0)==8&&__builtin_offsetof(EffectDescriptor1518A3C0,position)==56&&__builtin_offsetof(EffectDynamics1518A3C0,value28)==40&&__builtin_offsetof(EffectTag1518A3C0,kind)==4)?1:-1];
typedef struct {u32 values[FIELDS];u32 expectedHash,expectedCalls,expectedReturn;u8 tag[8],descriptor[68];} Fixture;
extern const Fixture fixtures[];extern const u32 fixtureCount;
'''
HARNESS=r'''
typedef struct {EffectPoint1518A3C0 point;u8 tail[20];} InputPoint;
static InputPoint points[4];static u32 output[96],marks[6],seedHi,seedLo,hash,calls,bad,completed,entries;static const Fixture *cur;static EffectDescriptor1518A3C0 *descriptor;
s32 D_8008D5B0[2],D_8008D5B8[2],D_80082FA0;
static void put(void*p,u32 v){u8*b=p;u32 i;for(i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static f32 real(u32 v){union{u32 u;f32 f;}x;x.u=v;return x.f;}
static void word(u32 v){hash=(hash^v)*16777619u;}
static void blob(const void*p,u32 n){const u8*b=p;u32 i;for(i=0;i<n;i++)word(b[i]);}
static void event(u32 t,u32 n,const u32*a){u32 i;calls++;if(calls>cur->expectedCalls+1)bad|=1;word(t);word(n);for(i=0;i<n;i++)word(a[i]);}
static void effect(u32 stage,u32 ordinal){u32 j,i;marks[stage]++;if(cur->values[MUTATION]&(1u<<stage)){
 for(j=0;j<4;j++)for(i=0;i<3;i++)put((u8*)&points[j]+4*i,0x7f123456u+j*4096+i*32+ordinal);
 if(!stage)for(i=0;i<4;i++){u32 v=0xfedc0000u+i*79+ordinal;if(i<2)D_8008D5B0[i]=(s32)v;else D_8008D5B8[i-2]=(s32)v;}}
 if(stage==2&&!ordinal&&cur->values[COUNT_MUTATION])D_80082FA0=cur->values[COUNT_MUTATION]==1?-1:3;
}
static u32 step(void){u64 v=((u64)seedHi<<32)|seedLo,mix=((v<<63)>>31)|((v<<31)>>32);mix^=(v<<44)>>32;v=((mix>>20)&4095)^mix;seedHi=(u32)(v>>32);seedLo=(u32)v;return seedLo;}
s32 func_150ADA20(void){event(0x150ada20,0,0);effect(0,0);return(s32)(cur->values[REAL]?step():cur->values[DRAW]);}
static s32 factoryImplementation(data, entryCount, extra, alternate, bytes, mode, parameter) s32 data, entryCount, extra, bytes, parameter; u8 alternate, mode;
PROVIDER_BODY
s32 func_151580B0(s32 data,s32 count,s32 extra,int alternate,s32 bytes,int mode,s32 parameter){u32 i,a[7]={0xde5c0000,(u32)count,(u32)extra,(u32)alternate,(u32)bytes,(u32)mode,(u32)parameter};u8*p=(u8*)data;
 descriptor=(EffectDescriptor1518A3C0*)data;event(0x151580b0,7,a);
 for(i=0;i<68;i++)if(i!=7&&i!=38&&i!=39&&i!=54&&i!=55&&p[i]!=cur->descriptor[i])bad|=2;
 p[7]=cur->descriptor[7];p[38]=cur->descriptor[38];p[39]=cur->descriptor[39];p[54]=cur->descriptor[54];p[55]=cur->descriptor[55];blob(p,68);
 return factoryImplementation(data,count,extra,alternate,bytes,mode,parameter);
}
void *func_15167A68(s32 kind,s32 parameter,s32 bytes,s32 a3,s32 mode,s32 one){u32 a[6]={(u32)kind,(u32)parameter,(u32)bytes,(u32)a3,(u32)mode,(u32)one};event(0x15167a68,6,a);effect(1,0);return cur->values[ALLOC]?(void*)output:0;}
s32 func_1515D480(s32 count){u32 a[1]={(u32)count},n=entries++;event(0x1515d480,1,a);effect(2,n);return(s32)(0xabc00000u+n);}
s32 func_1515D440(void){event(0x1515d440,0,0);effect(3,0);return 0x1234abcd;}
void *memcpy(void*dst,const void*src,size_t n){u32 i,a[3],off=(u8*)dst-(u8*)output;u8*d=dst;const u8*s=src;a[0]=0x70000+off;a[1]=n==68?0xde5c0000:n==8?0x7a600000:0xd7000000;a[2]=n;
 event(0x10022ec0,3,a);
 if(n==68){if(src!=descriptor||off!=16)bad|=4;}
 else if(n==8){if(off!=248)bad|=4;for(i=0;i<8;i++)if(i!=2&&i!=3&&s[i]!=cur->tag[i])bad|=8;((u8*)src)[2]=cur->tag[2];((u8*)src)[3]=cur->tag[3];}
 else if(n!=48||off!=256)bad|=4;
 blob(src,n);for(i=0;i<n;i++)d[i]=s[i];return dst;
}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v)::"memory");return v;}
static void report(void){u32 v[4]={completed,bad,calls,entries};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}
__attribute__((noreturn))static void stop(u32 code){report();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
static s32 run(void){u32 n,i,j,v,before;void*answer;EffectPoint1518A3C0*p,*r,*vel,*acc;
 for(n=0;n<fixtureCount;n++){cur=fixtures+n;hash=2166136261u;calls=entries=bad=0;
  for(j=0;j<4;j++){for(i=0;i<32;i++)((u8*)&points[j])[i]=(u8)(i*29+cur->values[SEED]*11+90);for(i=0;i<3;i++)put((u8*)&points[j]+4*i,0x80000000u+(j*3+i)*0x123456u+cur->values[SEED]);}
  for(i=0;i<384;i++)((u8*)output)[i]=(u8)(i*29+cur->values[SEED]*11+90);for(i=0;i<6;i++)marks[i]=0;
  for(i=0;i<4;i++){v=0x12340000u+i*0x345+cur->values[SEED];if(i<2)D_8008D5B0[i]=(s32)v;else D_8008D5B8[i-2]=(s32)v;}
  D_80082FA0=(s32)cur->values[COUNT];seedHi=0x12345678u^(cur->values[SEED]*0x10203);seedLo=0xaabbccddu^(cur->values[SEED]*0x76543);
  p=&points[0].point;r=cur->values[ALIAS]==1?p:&points[1].point;vel=cur->values[ALIAS]?p:&points[2].point;acc=cur->values[ALIAS]==1?p:cur->values[ALIAS]==2?&points[1].point:&points[3].point;
  before=csr();answer=typedCaller1518A3C0(p,r,real(cur->values[SCALE]),vel,acc,real(cur->values[FIRST]),real(cur->values[SECOND]),(u8)cur->values[KIND],(s16)cur->values[DURATION],(u8)cur->values[ALTERNATE],(s32)cur->values[EXTRA],(u8)cur->values[MODE],(s32)cur->values[PARAMETER]);
  for(j=0;j<4;j++)blob(&points[j],32);blob(output,384);blob(marks,24);word((u32)D_80082FA0);word(seedHi);word(seedLo);word(answer?0x70000:0);
  if(hash!=cur->expectedHash||calls!=cur->expectedCalls||(answer!=0)!=cur->expectedReturn||((csr()^before)&0xffc0u))bad|=16;if(bad)stop(42);completed++;
 }report();return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 v=run();__asm__ volatile("int $0x80"::"a"(1),"b"(v):"memory");__builtin_unreachable();}
'''
def main():
    p=O/'native-v32.json';assert not p.exists()and json.loads((O/'guest-v24.json').read_bytes())['passed'];source=(O/'selected-source-v31.c').read_text();body=span(source,FN);types=source[source.index('typedef struct { f32 x, y, z; }'):source.index('/* Build the randomized effect descriptor')]
    provider=(B/'conker/src/game/generated_185560.c').read_text();provider=provider[provider.index('s32 func_151580B0(data,'):provider.index('\n\nvoid func_151581D8')];provider=provider[provider.index('{'):]
    names=[f.name for f in fields(g.Case)];header=HEADER.replace('TYPES',types).replace('FIELDS',str(len(names)))+''.join('#define '+n.upper()+' '+str(i)+'\n'for i,n in enumerate(names));(O/'native-shared-v32.h').write_text(header)
    rows=[]
    for c in cases():rows.append((c,expected(c)))
    vectors=O/'native-v32-vectors.c';assert not vectors.exists();vectors.write_text('#include "native-shared-v32.h"\nconst u32 fixtureCount='+str(len(rows))+';\nconst Fixture fixtures[]={\n'+''.join('{{'+','.join(str(g.U(getattr(c,n)))+'u'for n in names)+'},'+','.join(str(v)+'u'for v in e[:3])+',{'+','.join(map(str,e[3]))+'},{'+','.join(map(str,e[4]))+'}},\n'for c,e in rows)+'};\n')
    fixture=O/'native-v32-fixture.c';fixture.write_text('#include "native-shared-v32.h"\n'+HARNESS.replace('PROVIDER_BODY',provider));caller=O/'native-v32-caller.c';caller.write_text('#include "native-shared-v32.h"\nvoid *typedCaller1518A3C0(EffectPoint1518A3C0*p,EffectPoint1518A3C0*r,f32 s,EffectPoint1518A3C0*v,EffectPoint1518A3C0*a,f32 f,f32 g,u8 k,s16 d,u8 alt,s32 x,u8 m,s32 q){return func_1518A3C0(p,r,s,v,a,f,g,k,d,alt,x,m,q);}\n')
    flags=native_command('-O0')+['-fno-builtin','-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-mfpmath=sse','-msse2','-ffp-contract=off','-frounding-math','-ftrapping-math','-fno-fast-math']
    def run(label,text,opt,want):
        c=O/(label+'.c');assert not c.exists();c.write_text('#include "native-shared-v32.h"\n'+text);exe=c.with_suffix('');q=subprocess.run([*flags,opt,str(c),str(fixture),str(caller),str(vectors),'-o',str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3500:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);(O/(label+'-run.bin')).write_bytes(q.stdout);diagnostic=list(struct.unpack('<4I',q.stdout))if len(q.stdout)==16 else q.stdout.hex();print(json.dumps(dict(label=label,exit=q.returncode,diagnostic=diagnostic)),flush=True);assert q.returncode==want,(label,diagnostic)
        if not want:assert diagnostic[:2]==[len(rows),0]
        else:assert diagnostic[1]
    for opt in('-O0','-O2','-O3'):run('native-v32-'+opt[1:],body,opt,0)
    controls={'wrong-variant':body.replace('alternateVariant != 0','alternateVariant == 0',1),'wrong-kind':body.replace('descriptor.kind = kind;','descriptor.kind = (u8)(kind + 1);',1),'wrong-color':body.replace('descriptor.colors[4] = 255;','descriptor.colors[4] = 254;',1),'wrong-tag':body.replace('tag.bytes = 12;','tag.bytes = 13;',1),'wrong-dynamics':body.replace('&dynamics, 48','&dynamics, 44',1),'wrong-allocation':body.replace('+ 0x38U','+ 0x34U',1),'wrong-position-time':body.replace('    dynamics.rotation = *rotation;','    descriptor.position = *position;\n    dynamics.rotation = *rotation;',1).replace('    descriptor.position = *position;\n    tag.bytes','    tag.bytes',1),'wrong-return':body.replace('    return record;','    return NULL;',1)}
    for n,text in controls.items():assert text!=body,n;run('native-v32-negative-'+n,text,'-O2',42)
    q=dict(passed=True,cases_per_profile=len(rows),native_executions=3*len(rows),SDK32_layouts_static_checked=True,exact_root_body_and_existing_legacy_factory_body_executed=True,promoted_integer_provider_prototype_and_separate13_argument_typed_caller_checked_by_LTO=True,
           all_defined_descriptor_tag_and_dynamics_bytes_observed_before_fixture_padding_initialization=True,only_seven_unknown_bytes_filled_in_test_observation_wrappers_not_production=True,
           every_call_argument_copy_byte_output_byte_and_live_input_seed_count_checked_against_independent_reference=True,aliases_live_RNG_inputs_palette_and_engine_count_mutations_checked=True,
           original_u64_integer_RNG_algorithm_used_in_real_subset=True,strict_aliasing_trapping_UBSan_and_FP_control_preservation=True,hardware_FP_status_and_padding_representation_not_claimed=True,effective_compiled_controls=len(controls),source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
