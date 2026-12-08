"""SDK32, separate typed caller and complete binary provider transcripts."""
from tools.tests.game_ground_rebound_effect_151389a8_match_guest import *
from dataclasses import replace
from tools.tests.test_game_projected_packet_draw import native_command
import resource,re
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HARNESS=r'''
#include "native-types-v25.h"
f32 D_800A486C,D_800A4870;
static u32 seed,mutation,ordinal,ic;
typedef struct {u8 before[16];ReboundEffect161520 state;u8 tail[0x160-sizeof(ReboundEffect161520)];} Storage;
static Storage storage;
static const u32 fields[]={0x10,0x14,0x18,0x1c,0x2c,0x30,0x38,0x3c,0x40,0x44,0x48,0x4c,0x50,0x54,0x58,0x5c,0x60};
static u32 outputWords[4096],outputCount;
static u32 B(f32 f){u32 v;__builtin_memcpy(&v,&f,4);return v;}
static f32 F(u32 v){f32 f;__builtin_memcpy(&f,&v,4);return f;}
static u32 load(const void*p){u32 v;__builtin_memcpy(&v,p,4);return v;}
static void store(void*p,u32 v){__builtin_memcpy(p,&v,4);}
static void write_all(const void *ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void read_all(void *ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void word(u32 v){if(outputCount>=4096)__builtin_trap();outputWords[outputCount++]=v;}
static void snapshot(void){u32 i=0,j=0,v;u8*p=(u8*)&storage;word(B(D_800A486C));word(B(D_800A4870));
 while(i<sizeof(storage)){if(j<17&&i==16+fields[j]){v=load(p+i);word(v>>24);word((v>>16)&255);word((v>>8)&255);word(v&255);i+=4;j++;}else word(p[i++]);}}
static void observe(u32 target,const u32*p,u32 n){u32 i;word(target);word(n);for(i=0;i<n;i++)word(p[i]);snapshot();ordinal++;}
static void effect(void){ReboundEffect161520*s=&storage.state;if(mutation){s->firstExtent=(f32)((seed+ordinal)%9)+0.5f;s->secondExtent=(f32)((seed*3+ordinal)%7)+0.25f;
 s->mode=(ordinal&1)?2.f:0.f;s->timer=17.f+ordinal;s->position[0]=99.f;s->position[2]=-99.f;
 D_800A486C=16.f+ordinal;D_800A4870=32.f+ordinal*2;s->priority=(seed+ordinal*19)&255;s->identity=(seed*13+ordinal*7)&255;}}
f32 fabsf(f32 f){return F(B(f)&0x7fffffffUL);}
__attribute__((noinline))f32 func_150ADA68(void){observe(0x150ada68,0,0);effect();return(f32)((s32)((seed*17)%129)-32)/128.f;}
__attribute__((noinline))s32 func_150ADA20(void){static const u32 edges[]={0,1,100,101,102,200,201,0x7fffffffUL,0x80000000UL,0xffffffffUL,0xfffffffeUL};u32 v;
 observe(0x150ada20,0,0);effect();ic++;v=edges[(seed+ic*3)%11]^(seed<128?0:seed*0x1020304UL);return(s32)v;}
__attribute__((noinline))void func_151D9B8C(u8 a,f32 b,u8 c,s32 d,struct17*point,s16 f,u8 g,u8 h,u8 i,u8 j,s32 k){
 u32 p[14]={a,B(b),c,(u32)d,1,(u32)(s32)f,g,h,i,j,(u32)k,B(point->unk0),B(point->unk4),B(point->unk8)};
 observe(0x151d9b8c,p,14);effect();point->unk0=F(0x7fa54321UL);point->unk4=F(0x80000000UL);point->unk8=F(0xffffffffUL);}
extern u32 invokeRebound(const u32*,ReboundEffect161520*);
typedef char pointer32[sizeof(void*)==4?1:-1];
typedef char vector12[sizeof(struct17)==12?1:-1];
typedef char record100[sizeof(ReboundEffect161520)==0x64?1:-1];
typedef char memberOffsets[__builtin_offsetof(ReboundEffect161520,position)==0x38&&__builtin_offsetof(ReboundEffect161520,velocity)==0x44&&__builtin_offsetof(ReboundEffect161520,rotationVelocity)==0x50&&__builtin_offsetof(ReboundEffect161520,flags)==0x60&&__builtin_offsetof(ReboundEffect161520,priority)==12?1:-1];
__attribute__((force_align_arg_pointer))void _start(void){u32 row[378],i,j,answer,v;u8*p=(u8*)&storage;for(i=0;i<582;i++){
 read_all(row,sizeof(row));seed=row[0];mutation=row[1];ordinal=ic=outputCount=0;D_800A486C=F(row[8]);D_800A4870=F(row[9]);
 for(j=0;j<sizeof(storage);j++)p[j]=(u8)row[10+j];for(j=0;j<17;j++){u8*q=(u8*)&storage.state+fields[j];v=((u32)q[0]<<24)|((u32)q[1]<<16)|((u32)q[2]<<8)|q[3];store(q,v);}
 answer=invokeRebound(row+2,&storage.state);word(answer);snapshot();write_all(outputWords,outputCount*4);}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
CALLER=r'''
#include "native-types-v25.h"
s32 func_151389A8(ReboundEffect161520*,f32,f32,f32,f32,s32);
static f32 F(u32 v){f32 f;__builtin_memcpy(&f,&v,4);return f;}
__attribute__((noinline))u32 invokeRebound(const u32*a,ReboundEffect161520*s){return(u32)func_151389A8(s,F(a[1]),F(a[2]),F(a[3]),F(a[4]),(s32)a[5]);}
'''
def encoded(c):
    a=arguments(c);m=fixture(c);final,calls,obs,result=reference(m,c);row=(c.seed,c.mutation,*a,*observation(m,c));assert len(row)==378
    out=[]
    for (t,params),snapshot in zip(calls,obs):out.extend((t,len(params),*map(U,params),*snapshot))
    out.extend((result,*observation(final,c)));return struct.pack('<378I',*row),struct.pack('<'+str(len(out))+'I',*out)
def prepare():
    assert json.loads((O/'guest-v24.json').read_bytes())['passed']
    source=(O/'candidate-v12.c').read_text();a=source.index('typedef struct {\n    u8 kind, identity');b=source.index('extern f32 D_800A486C',a)
    header='#include <ultra64.h>\n#include "functions.h"\n'+source[a:b]+'extern f32 D_800A486C,D_800A4870;\n'
    a=source.index('/* Damp a ground rebound,');b=source.index('\n}',a)+2;root='#include "native-types-v25.h"\n'+source[a:b]+'\n'
    files={'native-types-v25.h':header,'native-root-v25.c':root,'native-harness-v25.c':HARNESS,'native-caller-v25.c':CALLER}
    for n,s in files.items():p=O/n;assert not p.exists();p.write_text(s)
    inputs=[];expected=[]
    for c in corpus():
        x,y=encoded(replace(c,alias=0));inputs.append(x);expected.append(y)
    for n,b in(('native-input-v25.bin',b''.join(inputs)),('native-expected-v25.bin',b''.join(expected))):
        p=O/n;assert not p.exists();p.write_bytes(b)
    return O/'native-root-v25.c'
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();cmd=native_command(opt)+['-msseregparm','-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v25.c'),str(O/'native-caller-v25.c'),'-o',str(exe)]
    p=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v25.bin').open('rb') as f,out.open('wb') as g:p=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=40)
    (O/(label+'-stderr.log')).write_bytes(p.stderr);return p.returncode,out.read_bytes(),cmd
def main():
    dest=O/'native-v25.json';assert not dest.exists();root=prepare();expected=(O/'native-expected-v25.bin').read_bytes();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,actual,cmd=compile_run(opt,'native-v25-'+opt[1:],root);assert rc==0 and actual==expected,(opt,rc,len(actual),len(expected));commands.append(cmd)
    text=root.read_text();controls=[]
    changes={'threshold':('< 4.0f','<= 4.0f'),'signed-modulo':('first % 101U','(s32)first % 101'),
        'wrong-mode':('state->mode != 2.0f','state->mode != 3.0f'),'wrong-point-height':('point.unk4 = groundHeight','point.unk4 = state->position[1]'),
        'wrong-timer':('state->timer = 0.0f','state->timer = 1.0f'),'wrong-result':('return 1;','return 0;')}
    for label,(a,b) in changes.items():
        assert text.count(a)==1,(label,text.count(a));p=O/('native-negative-v25-'+label+'.c');assert not p.exists();p.write_text(text.replace(a,b))
        rc,actual,_=compile_run('-O2','native-negative-v25-'+label,p);assert rc==0 and actual!=expected,label;controls.append(label)
    result=dict(passed=True,cases_per_profile=582,native_executions=1746,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_separate_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,actual_record_and_struct17_sizes_offsets_qualified=True,
        SSE_argument_return_ABI_and_copied_payload_bits_preserved=True,all_eleven_emitter_words_point_bits_and_every_public_snapshot_equal=True,
        constant_one_result_and_final_public_bytes_equal=True,bounded_finite_arithmetic_with_NaN_mode_and_payload_values=True,
        public_aliases_covered_by_guest_and_symbolic_gates_not_native_replay=True,source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
