"""Exact SDK32 source, cross-TU caller and independent streamed observations."""
from tools.experiments.game_randomized_vector_emitter_1514ff44_match import *
import tools.tests.game_randomized_vector_emitter_1514ff44_match_guest as g
from unittest.mock import patch
from dataclasses import fields
import itertools
from tools.tests.test_game_projected_packet_draw import native_command

def function_span(source,name):
    import re
    rows=list(re.finditer(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+re.escape(name)+r'\s*\([^;{}]*\)\s*\{',source,re.M));assert len(rows)==1
    start=rows[0].start();opening=source.index('{',start);depth=0
    for m in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',source[opening:]):
        if m[0]=='{':depth+=1
        elif m[0]=='}':
            depth-=1
            if not depth:return start,opening+m.end()
    raise AssertionError(name)
def put_le(m,p,v,n=4):
    for i in range(n):m[p+i]=(v>>(8*i))&255
def read_le(m,p,n=4):return sum(m[p+i]<<(8*i)for i in range(n))
def expected(c):
    with patch.object(g,'put',put_le),patch.object(g,'read',read_le):
        memory=g.fixture(c);put_le(memory,g.STACK+c.phase+16,g.U(c.extra));m,calls,obs,payloads,reason=g.reference(memory,c,g.STACK+c.phase-16);assert reason=='returned'
        h=2166136261
        def word(v):
            nonlocal h
            h=((h^g.U(v))*16777619)&0xffffffff
        def blob(v):
            for b in v:word(b)
        packet=iter(payloads)
        for (t,args),(basis,settings,hi,lo,cached)in zip(calls,obs):
            a=list(args)
            if t==g.VECTOR:a[2]=0x51564354
            elif t==g.EVENT:a[1]=0x51564354;a[4]=g.U(g.half(a[4]));a[5]&=255
            word(t);word(len(a))
            for v in a:word(v)
            blob(basis);blob(settings)
            for v in(hi,lo,cached):word(v)
            if t==g.EVENT:_,velocity=next(packet);blob(velocity)
        assert next(packet,None)is None
        basis,settings=g.pointers(c);blob(g.data(m,basis,44));blob(g.data(m,settings,64))
        for a in(g.SEED,g.SEED+4,g.CACHED):word(read_le(m,a))
        blob(g.data(m,g.MARK,24));blob(g.data(m,g.OUT,64))
        return h,len(calls),sum(t==g.EVENT for t,_ in calls)

HEADER=r'''#include <ultra64.h>
#include "structs.h"
#include <string.h>
TYPES
extern f32 D_800A5FF0;
s32 func_1514F6E8(void *) __attribute__((noipa));
s32 func_150ADA20(void) __attribute__((noipa));
f32 func_150ADA68(void) __attribute__((noipa));
void func_1514F808(f32 *,f32,f32 *) __attribute__((noipa));
void *func_151D9014(void *,f32 *,u8,f32,s16,u8,f32,u8,f32,f32,u8,s32,u8,u8,u8,s32) __attribute__((noipa));
void func_1514FF44(CachedVectorBasis17CAF0 *,EffectEmitterSettings1514FF44 *,s32,u8,s32) __attribute__((noipa));
void typedCaller1514FF44(CachedVectorBasis17CAF0 *,EffectEmitterSettings1514FF44 *,s32,u8,s32) __attribute__((noipa));
typedef char SDKLayout[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(CachedVectorBasis17CAF0)==44&&sizeof(EffectEmitterSettings1514FF44)==64&&__builtin_offsetof(EffectEmitterSettings1514FF44,selector)==49&&__builtin_offsetof(EffectEmitterSettings1514FF44,chance3C)==60)?1:-1];
extern const u32 nativeRows[][FIELDS];
extern const u32 nativeCaseCount;
'''
HARNESS=r'''
void *memcpy(void *destination,const void *source,size_t count){u8*d=destination;const u8*s=source;size_t i;for(i=0;i<count;i++)d[i]=s[i];return destination;}
static CachedVectorBasis17CAF0 basisObject;
static EffectEmitterSettings1514FF44 settingsObject;
static CachedVectorBasis17CAF0 *activeBasis;
static EffectEmitterSettings1514FF44 *activeSettings;
static const u32 *row;static u32 seedHi,seedLo,marks[6],output[16],hash,calls,submits,completed,bad;
static f32 *velocityObject;
f32 D_800A5FF0;
static const u32 patterns[8]={0,0x80000000,0x3e800000,0x3f000000,0x3f400000,0x3f800000,0x3fa00000,0xbf000000};
static u32 get(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static f32 real(u32 v){f32 f;memcpy(&f,&v,4);return f;}
static u32 bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static void word(u32 v){hash=(hash^v)*16777619u;}
static void blob(const void*p,u32 n){const u8*b=p;u32 i;for(i=0;i<n;i++)word(b[i]);}
static u32 basisAddress(void){return row[ALIAS]==1?0x90000:0x30000;}
static u32 settingsAddress(void){return row[ALIAS]==2?0x40000+row[PHASE]+64:0x90000;}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v)::"memory");return v;}
static void report(void){u32 v[4]={completed,bad,calls,submits};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}
__attribute__((noreturn))static void stop(u32 code){report();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
static void event(u32 t,u32 n,const u32*a){u32 i;if(calls++>row[EXPECTED_CALLS]+1){bad|=1;stop(42);}word(t);word(n);for(i=0;i<n;i++)word(a[i]);blob(activeBasis,44);blob(activeSettings,64);word(seedHi);word(seedLo);word(bits(D_800A5FF0));}
static void effect(u32 stage,u32 ordinal){u32 j;static const u32 offs[11]={0,4,8,16,20,28,32,40,44,52,60};u8*s=(u8*)activeSettings;
 marks[stage]++;
 if(row[MUTATION]&(1u<<stage)){
  for(j=0;j<11;j++)put(s+offs[j],bits((f32)((s32)((offs[j]/4+ordinal+stage)%13)-6)*.25f),4);
  put(s+24,(u32)(-32768+(s32)(ordinal*17)),2);put(s+26,3+ordinal%4,2);s[36]=(u8)(255-ordinal*7);s[37]=(u8)(ordinal*53);s[49]^=0x55;s[56]^=0xa5;
  D_800A5FF0=1.f+(f32)stage*.25f+(f32)ordinal*.125f;
  if(row[ALIAS]==1){put(s+12,2,2);put(s+14,0,2);}else if(stage==1&&!ordinal){put(s+12,2,2);put(s+14,1,2);}
 }
 if((row[MUTATION]&32)&&(stage==1||stage==4)){seedHi^=0x12345678;seedLo^=0x9e3779b9u+ordinal;}
}
static u32 step(void){u64 seed=((u64)seedHi<<32)|seedLo;u64 mix=((seed<<63)>>31)|((seed<<31)>>32);mix^=(seed<<44)>>32;seed=((mix>>20)&4095)^mix;seedHi=(u32)(seed>>32);seedLo=(u32)seed;return seedLo;}
s32 func_1514F6E8(void*b){u32 a[1]={basisAddress()},n=marks[0];if(b!=activeBasis)bad|=2;event(0x1514f6e8,1,a);effect(0,n);return(s32)row[GATE];}
s32 func_150ADA20(void){static const u32 draws[6]={0,1,2,5,0xffffffff,0x80000000};u32 n=marks[1];event(0x150ada20,0,0);effect(1,n);return(s32)(row[REAL]?step():draws[(row[SEED]+n)%6]);}
f32 func_150ADA68(void){u32 n=marks[2],v;event(0x150ada68,0,0);effect(2,n);if(row[REAL]){volatile f32 x=(f32)(step()&65535);v=bits(x*real(FACTOR_BITS));}else v=patterns[(row[SEED]+n)%8];return real(v);}
void func_1514F808(f32*b,f32 scale,f32*out){u32 n=marks[3],a[3]={basisAddress(),bits(scale),0x51564354},i;u8*p=(u8*)activeBasis;if((void*)b!=(void*)activeBasis)bad|=4;event(0x1514f808,3,a);effect(3,n);velocityObject=out;for(i=0;i<3;i++){volatile f32 v=scale+real(get(p+4+4*i,4));out[i]=v;}}
void *func_151D9014(void*s,f32*v,u8 selector,f32 first,s16 duration,u8 alpha,f32 second,u8 chanceA,f32 cachedA,f32 cachedB,u8 one,s32 context,u8 mode,u8 chanceB,u8 channel,s32 extra){
 u32 n=marks[4],a[16]={settingsAddress(),0x51564354,selector,bits(first),(u32)(s32)duration,alpha,bits(second),chanceA,bits(cachedA),bits(cachedB),one,(u32)context,mode,chanceB,channel,(u32)extra};
 if(s!=activeSettings||v!=velocityObject)bad|=8;event(0x151d9014,16,a);blob(v,12);effect(4,n);output[n%16]=row[CONTEXT]+n;submits++;return(void*)(row[EXTRA]+n);
}
static void initialize(void){u32 i;static const u32 offsets[11]={0,4,8,16,20,28,32,40,44,52,60};static const f32 values[11]={1.25f,-2.5f,3.75f,.75f,1.5f,-1.25f,2.f,.25f,-.5f,.5f,.75f};u8*b=(u8*)&basisObject,*s=(u8*)&settingsObject;
 activeSettings=&settingsObject;activeBasis=row[ALIAS]==1?(CachedVectorBasis17CAF0*)&settingsObject:&basisObject;velocityObject=0;
 for(i=0;i<44;i++)b[i]=(u8)(i*29+row[SEED]*11+90);
 for(i=0;i<11;i++)put((u8*)activeBasis+4*i,bits((f32)((s32)i-4)*.25f),4);
 for(i=0;i<64;i++)s[i]=(u8)(i*31+row[SEED]*7+83);
 for(i=0;i<11;i++)put(s+offsets[i],bits(values[i]),4);
 put(s+12,row[COUNT_BASE],2);put(s+14,row[COUNT_RANGE],2);put(s+24,row[DURATION_BASE],2);put(s+26,row[DURATION_RANGE],2);s[36]=(u8)row[ALPHA_BASE];s[37]=(u8)row[ALPHA_RANGE];s[49]=(u8)row[SEED];s[56]=(u8)(row[SEED]*17);
 seedHi=0x12345678u^(row[SEED]*0x10203u);seedLo=0xaabbccddu^(row[SEED]*0x76543u);D_800A5FF0=real(0x3fb33333);
 for(i=0;i<6;i++)marks[i]=0;for(i=0;i<64;i++)((u8*)output)[i]=(u8)(i*29+row[SEED]*11+90);
 hash=2166136261u;calls=submits=0;
}
static s32 run(void){u32 i,before;
 for(i=0;i<nativeCaseCount;i++){row=nativeRows[i];initialize();before=csr();typedCaller1514FF44(activeBasis,activeSettings,(s32)row[CONTEXT],(u8)row[CHANNEL],(s32)row[EXTRA]);
  blob(activeBasis,44);blob(activeSettings,64);word(seedHi);word(seedLo);word(bits(D_800A5FF0));blob(marks,sizeof(marks));blob(output,sizeof(output));
  if(hash!=row[EXPECTED_HASH]||calls!=row[EXPECTED_CALLS]||submits!=row[EXPECTED_SUBMITS]||((csr()^before)&0xffc0u))bad|=16;
  if(bad)stop(42);completed++;
 }report();return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def cases():
    for i,(channel,mutation,real)in enumerate(itertools.product(range(256),(0,1,2,4,8,16,31,63),(0,1))):
        yield g.Case(channel=channel,mutation=mutation,real=real,seed=i%32,gate=0 if i%7==0 else 1,count_base=i%4,alias=1 if i%11==0 else 0,duration_base=(-32768,-1,0,32767)[i%4],duration_range=(-32768,0,3,32767)[(i//4)%4],alpha_base=255 if i%2 else 0,alpha_range=255 if i%3 else 0)
    yield g.Case(count_base=2047,count_range=0,seed=0)

def main():
    path=O/'native-v32.json';assert not path.exists()and json.loads((O/'guest-v24.json').read_bytes())['passed'];source=(O/'selected-source-v30.c').read_text();a,b=function_span(source,FN);body=source[a:b]
    basis=source[source.index('typedef struct {'):source.index('} CachedVectorBasis17CAF0;')+len('} CachedVectorBasis17CAF0;')];settings=source[source.index('typedef struct {\n    f32 position[3];'):source.index('} EffectEmitterSettings1514FF44;')+len('} EffectEmitterSettings1514FF44;')]
    names=[f.name for f in fields(g.Case)];n=len(names)+3;macros={name.upper():i for i,name in enumerate(names)};macros.update(EXPECTED_HASH=len(names),EXPECTED_CALLS=len(names)+1,EXPECTED_SUBMITS=len(names)+2)
    header=HEADER.replace('TYPES',basis+'\n'+settings).replace('FIELDS',str(n));header+=''.join('#define '+k+' '+str(v)+'\n'for k,v in macros.items());header+='#define FACTOR_BITS '+hex(g.FACTOR_BITS)+'u\n';(O/'native-shared-v32.h').write_text(header)
    rows=[]
    for i,c in enumerate(cases()):
        want=expected(c);rows.append([g.U(getattr(c,k))for k in names]+list(want))
        if i%1000==0:print(json.dumps(dict(native_vectors=i+1)),flush=True)
    def vectors(label,values):
        p=O/(label+'.c');assert not p.exists();p.write_text('#include "native-shared-v32.h"\nconst u32 nativeCaseCount='+str(len(values))+';\nconst u32 nativeRows[]['+str(n)+']={\n'+''.join('{'+','.join(str(v)+'u'for v in r)+'},\n'for r in values)+'};\n');return p
    full=vectors('native-v32-vectors',rows);control=vectors('native-v32-controls',rows[:64]);fixture=O/'native-v32-fixture.c';fixture.write_text('#include "native-shared-v32.h"\n'+HARNESS);caller=O/'native-v32-caller.c';caller.write_text('#include "native-shared-v32.h"\nvoid typedCaller1514FF44(CachedVectorBasis17CAF0*b,EffectEmitterSettings1514FF44*s,s32 c,u8 ch,s32 e){func_1514FF44(b,s,c,ch,e);}\n')
    flags=native_command('-O0')+['-fno-builtin','-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-mfpmath=sse','-msse2','-ffp-contract=off','-frounding-math','-ftrapping-math','-fno-fast-math']
    def run(label,text,opt,data,wanted):
        p=O/(label+'.c');assert not p.exists();p.write_text('#include "native-shared-v32.h"\n'+text+'\n');exe=p.with_suffix('');q=subprocess.run([*flags,opt,str(p),str(fixture),str(caller),str(data),'-o',str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3500:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);(O/(label+'-run.bin')).write_bytes(q.stdout);values=list(struct.unpack('<4I',q.stdout))if len(q.stdout)==16 else q.stdout.hex();print(json.dumps(dict(label=label,optimization=opt,exit=q.returncode,diagnostic=values)),flush=True);assert q.returncode==wanted,(label,values)
        if not wanted:assert values[:2]==[len(rows),0]
        else:assert len(q.stdout)==16 and values[1]!=0
    for opt in('-O0','-O2','-O3'):run('native-v32-'+opt[1:],body,opt,full,0)
    controls={'wrong-count-gate':body.replace('if (remaining != 0)','if (remaining == 0)',1),'wrong-inclusive-span':body.replace('settings->countRange + 1U','settings->countRange + 2U',1),'wrong-alpha':body.replace('+ settings->alphaBase','+ settings->alphaBase + 1',1),'wrong-parameter':body.replace('valueSample1C * settings->valueRange20','valueSample1C * settings->valueRange20 + 1.0f',1),'wrong-chance':body.replace('chanceSample34 < settings->chance34','chanceSample34 >= settings->chance34',1),'wrong-channel':body.replace('channel, extra);','(u8)(channel + 1), extra);',1),'reload-cached':body.replace('cachedParameter, cachedParameter,','D_800A5FF0 + 0.0f * cachedParameter, D_800A5FF0,',1),'wrong-decrement':body.replace('remaining--;','remaining -= 2;',1)}
    for name,text in controls.items():assert text!=body,name;run('native-v32-negative-'+name,text,'-O2',control,42)
    q=dict(passed=True,cases_per_profile=len(rows),native_executions=3*len(rows),source_body_exact=True,separate_typed_caller_TU_actually_invoked=True,SDK32_layouts_static_checked=True,all_call_arguments_and_full_live_basis_settings_vector_and_final_public_bytes_hashed=True,
           independent_expected_stream_from_little_endian_semantic_reference=True,aliases_and_live_settings_cache_seed_changes_checked=True,actual_u64_RNG_algorithm_in_real_subset=True,narrow_duration_alpha_defined_C_values_checked=True,
           all16_full_o32_upper_bits_checked_separately_in_guest=True,FP_control_bits_preserved_status_flags_not_claimed=True,strict_aliasing_trapping_UBSan_and_LTO_types=True,longest_native_loop=2047,effective_compiled_controls=len(controls),source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':
    import itertools
    main()
