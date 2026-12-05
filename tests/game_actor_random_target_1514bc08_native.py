"""SDK32 sequenced live reads, actual C wrappers, strict aliasing and controls."""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.experiments import game_actor_random_target_1514bc08_match as p
from tools.tests import game_actor_random_target_1514bc08_execution as e
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.DECLS+'extern f32 D_800BE9A4;\nf32 func_150ADA68(void);\ns32 func_150ADA20(void);\ns32 func_1514BC08(u8*,u8*);\n'
REGIONS=((e.ACTOR-32,448),(e.STATE-32,192),(e.MARK,8),(e.DELTA,4),*[(a,4)for a in e.COEFS],(e.SEED,8),(e.SCALE,4));SIZE=sum(n for _,n in REGIONS);assert SIZE==676
def flatten(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))
def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern s32 call_target(u8*,u8*);
u32 N234_route;f32 D_800BE9A4,D_800A5888,D_800A588C,D_800A5890;
typedef struct{u8 retained00[0x24];s32 result24;u8 retained28[4];f32 first2C,second30;u8 retained34[0xdc];f32 state[14];u8 retained148[88];} NativeActor;
static struct{u8 before[32];NativeActor value;} actor;
static struct{u8 before[32];f32 words[14];u8 after[104];} separate;
static u8 initial[676],expected[676],actual[676],expectedCalls[8];static u32 row[7],draws[8],ordinal,floatCount;static u32 marker[2],seedWords[2],scaleWord;static u8*active;
static f32*const coefficients[]={&D_800A5888,&D_800A588C,&D_800A5890};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(NativeActor)==416&&sizeof(actor)==448&&sizeof(separate)==192,"SDK32 complete fixture extents");
_Static_assert(__builtin_offsetof(NativeActor,result24)==0x24&&__builtin_offsetof(NativeActor,first2C)==0x2c&&__builtin_offsetof(NativeActor,state)==0x110,"actual caller state offset");
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 get(const void*p){u32 v;memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static void decode(void){unsigned j;memcpy(&actor,initial,448);memcpy(&separate,initial+448,192);set(&actor.value.result24,be(initial+32+0x24));set(&actor.value.first2C,be(initial+32+0x2c));set(&actor.value.second30,be(initial+32+0x30));for(j=0;j<14;j++){set(&actor.value.state[j],be(initial+32+0x110+4*j));set(&separate.words[j],be(initial+448+32+4*j));}for(j=0;j<2;j++)marker[j]=be(initial+640+4*j);set(&D_800BE9A4,be(initial+648));for(j=0;j<3;j++)set(coefficients[j],be(initial+652+4*j));for(j=0;j<2;j++)seedWords[j]=be(initial+664+4*j);scaleWord=be(initial+672);active=row[4]?(u8*)actor.value.state:(u8*)separate.words;}
static void encode(void){unsigned j;memcpy(actual,&actor,448);memcpy(actual+448,&separate,192);big(actual+32+0x24,get(&actor.value.result24));big(actual+32+0x2c,get(&actor.value.first2C));big(actual+32+0x30,get(&actor.value.second30));for(j=0;j<14;j++){big(actual+32+0x110+4*j,get(&actor.value.state[j]));big(actual+448+32+4*j,get(&separate.words[j]));}for(j=0;j<2;j++)big(actual+640+4*j,marker[j]);big(actual+648,get(&D_800BE9A4));for(j=0;j<3;j++)big(actual+652+4*j,get(coefficients[j]));for(j=0;j<2;j++)big(actual+664+4*j,seedWords[j]);big(actual+672,scaleWord);}
static void effect(unsigned kind){static const unsigned offsets[]={0,4,8,12,24,36,40,16,20,44,52};static const f32 deltas[]={0.f,.25f,-.5f,1.25f};unsigned j;ordinal++;if(ordinal>row[5]||expectedCalls[ordinal-1]!=kind){fprintf(stderr,"call order %u kind %u\n",ordinal,kind);exit(42);}marker[0]=ordinal;marker[1]=kind?0x150ada20:0x150ada68;if(row[0]&1){for(j=0;j<11;j++){f32 v=((s32)j-4)*.75f+ordinal*.125f;memcpy(active+offsets[j],&v,4);}actor.value.first2C=1.5f+ordinal;actor.value.second30=-2.25f-ordinal;}if(row[0]&2){D_800BE9A4=deltas[ordinal%4];for(j=0;j<3;j++)*coefficients[j]=(j+ordinal%3+1)*.125f;}}
f32 func_150ADA68(void){f32 v;effect(0);set(&v,draws[floatCount++%8]);return v;}
s32 func_150ADA20(void){effect(1);return(s32)row[1];}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,k,j;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(k=0;k<count;k++){if(fread(row,4,7,f)!=7||fread(draws,4,8,f)!=8||fread(expectedCalls,1,8,f)!=8||fread(initial,1,676,f)!=676||fread(expected,1,676,f)!=676)return 41;decode();ordinal=floatCount=0;N234_route=row[3];if(call_target((u8*)&actor.value,active)!=1||ordinal!=row[5]){fprintf(stderr,"return/calls case %u %u/%u\n",k,ordinal,row[5]);return 42;}encode();if(memcmp(actual,expected,676)){for(j=0;j<676;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"case %u public %u got %x want %x route %u\n",k,j,actual[j],expected[j],row[3]);return 42;}}
 if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''
def main():
    e.prepare();native=p.O/'native-sdk32-v2';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());corpus=[c for c in e.cases()if c.rm==0 and c.actor==e.ACTOR and c.state in(e.STATE,e.ACTOR+0x110)and not c.effects&12];routes=[(route,c)for route in range(4)for c in corpus if route<2 or c.state==e.ACTOR+0x110];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(routes)))
        for route,c in routes:
            initial=e.fixture(c);want=e.reference(initial,c);calls=bytes(0 if t==e.FRNG else 1 for t,a in want['calls']);f.write(struct.pack('<7I',c.effects,e.U(c.choice),c.seed,route,int(c.state==e.ACTOR+0x110),len(calls),0));f.write(struct.pack('<8I',*c.floats));f.write(calls+bytes(8-len(calls)));f.write(flatten(initial));f.write(flatten({**initial,**want['public']}))
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b];wrappers=[]
    for fn in('func_1514BE00','func_1514BF7C'):a,b=p.function_span(source,fn);wrappers.append(source[a:b])
    caller=native/'caller.c';caller.write_text(PREFIX+'extern u32 N234_route;\n'+'\n'.join(wrappers)+'''\ns32 call_target(u8*a,u8*s){s32(*volatile target)(u8*,u8*)=func_1514BC08;void(*volatile second)(u8*)=func_1514BF7C;if(N234_route==1)return target(a,s);if(N234_route==2){func_1514BE00(a);return 1;}if(N234_route==3){second(a);return 1;}return func_1514BC08(a,s);}\n''')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n234-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stderr)
        row=dict(label=label,exit=q.returncode,executions=0 if expected else len(routes));print(json.dumps(row),flush=True);return row
    profiles=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('zero-threshold','< 0.0f','<= 0.0f'),('wrong-timer-period','* 9.0f','* 8.0f'),('wrong-parity','func_150ADA20() & 1','func_150ADA20() & 2'),('wrong-first-range','*(f32 *)(state + 8) * sample','*(f32 *)(state + 0x18) * sample'),('wrong-smoothing','* D_800A5888','* D_800A588C'),('wrong-third-target','*(f32 *)(state + 0x28) * sample','*(f32 *)(state + 0xC) * sample'),('wrong-truncation','(s32)*(f32 *)(state + 0x34)','(s32)(*(f32 *)(state + 0x34) + 0.5f)'),('wrong-result','return 1;','return 0;')]
    for label,old,new in controls:assert old in body;run(label,body.replace(old,new),expected=42)
    # This real IDO-direct screen is deliberately tested as a negative control:
    # C operand evaluation does not sequence its range reads after the call.
    other=(p.O/'candidate04-range-before-random-source.c').read_text();a,b=p.function_span(other,p.FN);run('unsequenced-direct-screen',other[a:b],opt='-O0',expected=42)
    bad=native/'wrong-result-declaration.c';bad.write_text(PREFIX+'void func_1514BC08(u8*a,u8*b){}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'wrong-result-declaration.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    row=dict(cases_per_profile=len(routes),executions=4*len(routes),profiles=profiles,public_bytes_compared=676,SDK32_complete_actor_bytes=416,SDK32_state_float_words=14,actual_both_C_wrappers_in_separate_TU=True,direct_and_volatile_two_pointer_callback=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,live_random_base_range_actor_delta_and_coefficient_mutations=True,valid_finite_final_float_to_s32_domain=True,negative_fractional_and_signed_zero_cases=True,effective_semantic_controls=8,unsequenced_IDO_direct_screen_rejected_in_native_O0=True,wrong_result_declaration_rejected=True,random_services_are_typed_opaque_contracts_here=True,hardware_FP_traps_or_timing_not_claimed=True,owned_temp_root=str(root),vectors_sha256=p.sha(vectors),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
