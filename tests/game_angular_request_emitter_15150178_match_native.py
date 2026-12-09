"""Exact SDK32 source, cross-TU caller and independent streamed observations."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
import tools.tests.game_angular_request_emitter_15150178_match_guest as g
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
            if t==g.VECTOR:a[3]=0x51564354
            elif t==g.EVENT:a[1]=0x51564354;a[4]=g.U(g.half(a[4]));a[5]&=255
            word(t);word(len(a))
            for v in a:word(v)
            blob(basis);blob(settings)
            for v in(hi,lo,cached):word(v)
            if t==g.EVENT:_,velocity=next(packet);blob(velocity)
        assert next(packet,None)is None
        basis,settings=g.pointers(c);blob(g.data(m,basis,8));blob(g.data(m,settings,64))
        for a in(g.SEED,g.SEED+4,g.CACHED):word(read_le(m,a))
        blob(g.data(m,g.MARK,24));blob(g.data(m,g.OUT,64))
        return h,len(calls),sum(t==g.EVENT for t,_ in calls)

HEADER='#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\nTYPES\nextern f32 D_800A5FF4;\ns32 func_150ADA20(void) __attribute__((noipa));\nf32 func_150ADA68(void) __attribute__((noipa));\nvoid func_15143794(s16,s16,f32,f32 *) __attribute__((noipa));\nvoid *func_151D9014(void *,f32 *,u8,f32,s16,u8,f32,u8,f32,f32,u8,s32,u8,u8,u8,s32) __attribute__((noipa));\nvoid func_15150178(void *,void *,s32,u8,s32) __attribute__((noipa));\nvoid typedCaller15150178(AngularEmitterDirection15150178 *,EffectEmitterSettings1514FF44 *,s32,u8,s32) __attribute__((noipa));\ntypedef struct {AngularEmitterDirection15150178 direction;EffectEmitterSettings1514FF44 settings;} NativeBandRecord;\ntypedef char SDKLayout[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(AngularEmitterDirection15150178)==8&&sizeof(EffectEmitterSettings1514FF44)==64&&sizeof(NativeBandRecord)==72&&__builtin_offsetof(NativeBandRecord,settings)==8&&__builtin_offsetof(EffectEmitterSettings1514FF44,selector)==49&&__builtin_offsetof(EffectEmitterSettings1514FF44,chance3C)==60)?1:-1];\nextern const u32 nativeRows[][FIELDS];\nextern const u32 nativeCaseCount;\n'
HARNESS='\nvoid *memcpy(void *destination,const void *source,size_t count){u8*d=destination;const u8*s=source;size_t i;for(i=0;i<count;i++)d[i]=s[i];return destination;}\nstatic NativeBandRecord recordObject;\n#define basisObject recordObject.direction\n#define settingsObject recordObject.settings\nstatic AngularEmitterDirection15150178 *activeBasis;\nstatic EffectEmitterSettings1514FF44 *activeSettings;\nstatic const u32 *row;static u32 seedHi,seedLo,marks[6],output[16],hash,calls,submits,completed,bad;\nstatic f32 *velocityObject;\nf32 D_800A5FF4;\nstatic const u32 patterns[8]={0,0x80000000,0x3e800000,0x3f000000,0x3f400000,0x3f800000,0x3fa00000,0xbf000000};\nstatic void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}\nstatic f32 real(u32 v){f32 f;memcpy(&f,&v,4);return f;}\nstatic u32 bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}\nstatic void word(u32 v){hash=(hash^v)*16777619u;}\nstatic void blob(const void*p,u32 n){const u8*b=p;u32 i;for(i=0;i<n;i++)word(b[i]);}\nstatic u32 basisAddress(void){return row[ALIAS]==1?0x90000:0x30000;}\nstatic u32 settingsAddress(void){return row[ALIAS]==2?0x40000+row[PHASE]+64:0x90000;}\nstatic u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v)::"memory");return v;}\nstatic void report(void){u32 v[4]={completed,bad,calls,submits};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}\n__attribute__((noreturn))static void stop(u32 code){report();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}\nstatic void event(u32 t,u32 n,const u32*a){u32 i;if(calls++>row[EXPECTED_CALLS]+1){bad|=1;stop(42);}word(t);word(n);for(i=0;i<n;i++)word(a[i]);blob(activeBasis,8);blob(activeSettings,64);word(seedHi);word(seedLo);word(bits(D_800A5FF4));}\nstatic void effect(u32 stage,u32 ordinal){u32 j;static const u32 offs[11]={0,4,8,16,20,28,32,40,44,52,60};u8*s=(u8*)activeSettings;\n marks[stage]++;\n if(row[MUTATION]&(1u<<stage)){\n  for(j=0;j<11;j++)put(s+offs[j],bits((f32)((s32)((offs[j]/4+ordinal+stage)%13)-6)*.25f),4);\n  put(s+24,(u32)(-32768+(s32)(ordinal*17)),2);put(s+26,3+ordinal%4,2);s[36]=(u8)(255-ordinal*7);s[37]=(u8)(ordinal*53);s[49]^=0x55;s[56]^=0xa5;\n  D_800A5FF4=1.f+(f32)stage*.25f+(f32)ordinal*.125f;\n  if(row[ALIAS]!=1){u8*b=(u8*)activeBasis;put(b,(u32)(-32768+(s32)(ordinal*31)),2);put(b+2,ordinal%16,2);put(b+4,32767-ordinal*17,2);put(b+6,ordinal%9,2);}\n  if(row[ALIAS]==1){put(s+12,2,2);put(s+14,0,2);}else if(stage==1&&!ordinal){put(s+12,2,2);put(s+14,1,2);}\n }\n if((row[MUTATION]&32)&&(stage==1||stage==4)){seedHi^=0x12345678;seedLo^=0x9e3779b9u+ordinal;}\n}\nstatic u32 step(void){u64 seed=((u64)seedHi<<32)|seedLo;u64 mix=((seed<<63)>>31)|((seed<<31)>>32);mix^=(seed<<44)>>32;seed=((mix>>20)&4095)^mix;seedHi=(u32)(seed>>32);seedLo=(u32)seed;return seedLo;}\ns32 func_1514F6E8(void*b){u32 a[1]={basisAddress()},n=marks[0];if(b!=activeBasis)bad|=2;event(0x1514f6e8,1,a);effect(0,n);return(s32)row[GATE];}\ns32 func_150ADA20(void){static const u32 draws[6]={0,1,2,5,0xffffffff,0x80000000};u32 n=marks[1];event(0x150ada20,0,0);effect(1,n);return(s32)(row[REAL]?step():draws[(row[SEED]+n)%6]);}\nf32 func_150ADA68(void){u32 n=marks[2],v;event(0x150ada68,0,0);effect(2,n);if(row[REAL]){volatile f32 x=(f32)(step()&65535);v=bits(x*real(FACTOR_BITS));}else v=patterns[(row[SEED]+n)%8];return real(v);}\nvoid func_15143794(s16 first,s16 second,f32 scale,f32*out){u32 n=marks[3],a[4]={(u32)(s32)first,(u32)(s32)second,bits(scale),0x51564354};volatile f32 x,y,z;event(0x15143794,4,a);effect(3,n);velocityObject=out;x=(f32)first*.015625f;y=(f32)second*.03125f;z=(f32)((s32)first+(s32)second)*.0078125f;out[0]=scale+x;out[1]=scale+y;out[2]=scale+z;}\nvoid *func_151D9014(void*s,f32*v,u8 selector,f32 first,s16 duration,u8 alpha,f32 second,u8 chanceA,f32 cachedA,f32 cachedB,u8 one,s32 context,u8 mode,u8 chanceB,u8 channel,s32 extra){\n u32 n=marks[4],a[16]={settingsAddress(),0x51564354,selector,bits(first),(u32)(s32)duration,alpha,bits(second),chanceA,bits(cachedA),bits(cachedB),one,(u32)context,mode,chanceB,channel,(u32)extra};\n if(s!=activeSettings||v!=velocityObject)bad|=8;event(0x151d9014,16,a);blob(v,12);effect(4,n);output[n%16]=row[CONTEXT]+n;submits++;return(void*)(row[EXTRA]+n);\n}\nstatic void initialize(void){u32 i;static const u32 offsets[11]={0,4,8,16,20,28,32,40,44,52,60};static const f32 values[11]={1.25f,-2.5f,3.75f,.75f,1.5f,-1.25f,2.f,.25f,-.5f,.5f,.75f};u8*b=(u8*)&basisObject,*s=(u8*)&settingsObject;\n activeSettings=&settingsObject;activeBasis=row[ALIAS]==1?(AngularEmitterDirection15150178*)&settingsObject:&basisObject;velocityObject=0;\n for(i=0;i<8;i++)b[i]=(u8)(i*29+row[SEED]*11+90);\n put(activeBasis,row[FIRST_BASE],2);put((u8*)activeBasis+2,row[FIRST_RANGE],2);put((u8*)activeBasis+4,row[SECOND_BASE],2);put((u8*)activeBasis+6,row[SECOND_RANGE],2);\n for(i=0;i<64;i++)s[i]=(u8)(i*31+row[SEED]*7+83);\n for(i=0;i<11;i++)put(s+offsets[i],bits(values[i]),4);\n put(s+12,row[COUNT_BASE],2);put(s+14,row[COUNT_RANGE],2);put(s+24,row[DURATION_BASE],2);put(s+26,row[DURATION_RANGE],2);s[36]=(u8)row[ALPHA_BASE];s[37]=(u8)row[ALPHA_RANGE];s[49]=(u8)row[SEED];s[56]=(u8)(row[SEED]*17);\n seedHi=0x12345678u^(row[SEED]*0x10203u);seedLo=0xaabbccddu^(row[SEED]*0x76543u);D_800A5FF4=real(0x3fb33333);\n for(i=0;i<6;i++)marks[i]=0;for(i=0;i<64;i++)((u8*)output)[i]=(u8)(i*29+row[SEED]*11+90);\n hash=2166136261u;calls=submits=0;\n}\nstatic s32 run(void){u32 i,before;\n for(i=0;i<nativeCaseCount;i++){row=nativeRows[i];initialize();before=csr();typedCaller15150178(activeBasis,activeSettings,(s32)row[CONTEXT],(u8)row[CHANNEL],(s32)row[EXTRA]);\n  blob(activeBasis,8);blob(activeSettings,64);word(seedHi);word(seedLo);word(bits(D_800A5FF4));blob(marks,sizeof(marks));blob(output,sizeof(output));\n  if(hash!=row[EXPECTED_HASH]||calls!=row[EXPECTED_CALLS]||submits!=row[EXPECTED_SUBMITS]||((csr()^before)&0xffc0u))bad|=16;\n  if(bad)stop(42);completed++;\n }report();return 0;\n}\n__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}\n'
def cases():
    for channel in range(256):
        yield g.Case(channel=channel,mutation=2*(channel%16),real=channel%2,seed=channel%32,count_base=channel%4,
            duration_base=(-32768,-1,0,32767)[channel%4],duration_range=(-32768,0,3,32767)[(channel//4)%4],
            alpha_base=255 if channel%2 else 0,alpha_range=255 if channel%3 else 0)
    for i,(base,span,other)in enumerate(itertools.product((-32768,-1,0,32767),(-32768,0,1,32767),(-32768,-1,0,32767))):
        yield g.Case(first_base=base,first_range=span,second_base=other,second_range=span,real=i%2,seed=i)
    for i,(mutation,real,base)in enumerate(itertools.product((0,2,4,8,16,30,62),(0,1),(0,1,3))):
        yield g.Case(mutation=mutation,real=real,count_base=base,seed=i)
    yield g.Case(count_base=2047,count_range=0,seed=0)

def main():
    path=O/'native-v11.json';assert not path.exists()and json.loads((O/'guest-v9.json').read_bytes())['passed'];source=(O/'candidate-v22.c').read_text();a,b=function_span(source,FN);body=source[a:b]
    basis=source[source.index('typedef struct {\n    s16 firstBase, firstRange, secondBase, secondRange;'):source.index('} AngularEmitterDirection15150178;')+len('} AngularEmitterDirection15150178;')];settings=source[source.index('typedef struct {\n    f32 position[3];'):source.index('} EffectEmitterSettings1514FF44;')+len('} EffectEmitterSettings1514FF44;')]
    names=[f.name for f in fields(g.Case)];n=len(names)+3;macros={name.upper():i for i,name in enumerate(names)};macros.update(EXPECTED_HASH=len(names),EXPECTED_CALLS=len(names)+1,EXPECTED_SUBMITS=len(names)+2)
    header=HEADER.replace('TYPES',basis+'\n'+settings).replace('FIELDS',str(n));header+=''.join('#define '+k+' '+str(v)+'\n'for k,v in macros.items());header+='#define FACTOR_BITS '+hex(g.FACTOR_BITS)+'u\n';(O/'native-shared-v11.h').write_text(header)
    rows=[]
    for i,c in enumerate(cases()):
        want=expected(c);rows.append([g.U(getattr(c,k))for k in names]+list(want))
        if i%1000==0:print(json.dumps(dict(native_vectors=i+1)),flush=True)
    def vectors(label,values):
        p=O/(label+'.c');assert not p.exists();p.write_text('#include "native-shared-v11.h"\nconst u32 nativeCaseCount='+str(len(values))+';\nconst u32 nativeRows[]['+str(n)+']={\n'+''.join('{'+','.join(str(v)+'u'for v in r)+'},\n'for r in values)+'};\n');return p
    full=vectors('native-v11-vectors',rows);control=vectors('native-v11-controls',rows[:64]);fixture=O/'native-v11-fixture.c';fixture.write_text('#include "native-shared-v11.h"\n'+HARNESS);caller=O/'native-v11-caller.c';caller.write_text('#include "native-shared-v11.h"\nvoid typedCaller15150178(AngularEmitterDirection15150178*b,EffectEmitterSettings1514FF44*s,s32 c,u8 ch,s32 e){func_15150178(b,s,c,ch,e);}\n')
    flags=native_command('-O0')+['-fno-builtin','-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-mfpmath=sse','-msse2','-ffp-contract=off','-frounding-math','-ftrapping-math','-fno-fast-math']
    def run(label,text,opt,data,wanted):
        p=O/(label+'.c');assert not p.exists();p.write_text('#include "native-shared-v11.h"\n'+text+'\n');exe=p.with_suffix('');q=subprocess.run([*flags,opt,str(p),str(fixture),str(caller),str(data),'-o',str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3500:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);(O/(label+'-run.bin')).write_bytes(q.stdout);values=list(struct.unpack('<4I',q.stdout))if len(q.stdout)==16 else q.stdout.hex();print(json.dumps(dict(label=label,optimization=opt,exit=q.returncode,diagnostic=values)),flush=True);assert q.returncode==wanted,(label,values)
        if not wanted:assert values[:2]==[len(rows),0]
        else:assert len(q.stdout)==16 and values[1]!=0
    for opt in('-O0','-O2','-O3'):run('native-v11-'+opt[1:],body,opt,full,0)
    controls={'wrong-count-gate':body.replace('if (remaining != 0)','if (remaining == 0)',1),'wrong-inclusive-span':body.replace('settings->countRange + 1U','settings->countRange + 2U',1),'wrong-alpha':body.replace('+ settings->alphaBase','+ settings->alphaBase + 1',1),'wrong-parameter':body.replace('valueSample1C * settings->valueRange20','valueSample1C * settings->valueRange20 + 1.0f',1),'wrong-chance':body.replace('chanceSample34 < settings->chance34','chanceSample34 >= settings->chance34',1),'wrong-channel':body.replace('channel, extra);','(u8)(channel + 1), extra);',1),'reload-cached':body.replace('cachedParameter, cachedParameter,','D_800A5FF4 + 0.0f * cachedParameter, D_800A5FF4,',1),'wrong-decrement':body.replace('remaining--;','remaining -= 2;',1)}
    controls.update({'wrong-first-angle':body.replace('+ direction->firstBase','+ direction->firstBase + 1',1),'wrong-second-span':body.replace('direction->secondRange + 1U','direction->secondRange + 2U',1)})
    for name,text in controls.items():assert text!=body,name;run('native-v11-negative-'+name,text,'-O2',control,42)
    q=dict(passed=True,cases_per_profile=len(rows),native_executions=3*len(rows),source_body_exact=True,separate_typed_caller_TU_actually_invoked=True,SDK32_layouts_static_checked=True,all_call_arguments_and_full_live_8byte_direction_64byte_settings_vector_and_final_public_bytes_hashed=True,
           independent_expected_stream_from_little_endian_semantic_reference=True,actual72byte_composite_and_live_direction_settings_cache_seed_changes_checked=True,overlapping_incompatible_views_and_homes_guest_only=True,actual_u64_RNG_algorithm_in_real_subset=True,narrow_duration_alpha_defined_C_values_checked=True,
           all16_full_o32_upper_bits_checked_separately_in_guest=True,FP_control_bits_preserved_status_flags_not_claimed=True,strict_aliasing_trapping_UBSan_and_LTO_types=True,longest_native_loop=2047,effective_compiled_controls=len(controls),source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':
    import itertools
    main()
