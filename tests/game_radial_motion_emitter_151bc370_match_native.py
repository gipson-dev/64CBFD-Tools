"""SDK32 typed separate-caller, strict-aliasing native replay with binary transcripts."""
from tools.tests.game_radial_motion_emitter_151bc370_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HARNESS=r'''
#include <ultra64.h>
#include "structs.h"
f32 D_800AA834,D_800AA838,D_800AA83C,D_800AA840,D_800AA844,D_800BE9A8;
static f32 *globals[]={&D_800AA834,&D_800AA838,&D_800AA83C,&D_800AA840,&D_800AA844,&D_800BE9A8};
static u32 seed,mutation,ordinal,ic,fc;
static u8 stateBytes[32];
static u32 B(f32 f){u32 v;__builtin_memcpy(&v,&f,4);return v;}
static f32 F(u32 v){f32 f;__builtin_memcpy(&f,&v,4);return f;}
static void write_all(const void *ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void read_all(void *ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static u32 outputWords[1024],outputCount;
static void word(u32 v){if(outputCount>=1024)__builtin_trap();outputWords[outputCount++]=v;}
static void snapshot(void){u32 i;for(i=0;i<6;i++)word(B(*globals[i]));for(i=0;i<32;i++)word(stateBytes[i]);}
static void observe(u32 target,const u32 *p,u32 n){u32 i;word(target);word(n);for(i=0;i<n;i++)word(p[i]);snapshot();ordinal++;}
static void effect(void){static const f32 v[]={0.015625f,0.001953125f,512.f,-256.f,0.00390625f,0.5f};u32 j;if(mutation){for(j=0;j<6;j++)*globals[j]=v[j]*(1+(seed+ordinal+j)%4);stateBytes[12]=(seed+ordinal*19)&255;stateBytes[1]=(seed*13+ordinal*7)&255;}}
__attribute__((noinline))s32 func_150ADA20(void){static const u32 edges[]={0,1,64,65,66,200,201,202,255,256,0x7fffffffUL,0x80000000UL,0xffffffffUL,0xfffffffeUL};u32 v;observe(0x150ada20,0,0);effect();ic++;v=edges[(seed+ic*3)%14]^(seed<128?0:seed*0x1020304UL);return(s32)v;}
__attribute__((noinline))f32 func_150ADA68(void){observe(0x150ada68,0,0);effect();fc++;return(f32)((s32)((seed*17+fc*11)%129)-32)/128.f;}
__attribute__((noinline))void func_15143794(s16 a,s16 b,f32 magnitude,vertex *out){u32 p[4]={(u32)(s32)a,(u32)(s32)b,B(magnitude),1};observe(0x15143794,p,4);effect();out->x=((f32)((u32)a&255)/256.f)*magnitude;out->y=((f32)b/64.f)*magnitude;out->z=(f32)((s32)(seed%33)-16)*0.125f;}
__attribute__((noinline))s32 func_151A26EC(vertex *a,vertex *b,vertex *c,f32 d,f32 e,f32 f,s32 g,s32 h,s32 i,s32 j,s32 k,s32 l,s32 m,s32 n,s32 o,s32 p,s32 q){
 u32 words[26]={1,2,3,B(d),B(e),B(f),(u32)g,(u32)h,(u32)i,(u32)j,(u32)k,(u32)l,(u32)m,(u32)n,(u32)o,(u32)p,(u32)q,B(a->x),B(a->y),B(a->z),B(b->x),B(b->y),B(b->z),B(c->x),B(c->y),B(c->z)};
 observe(0x151a26ec,words,26);effect();switch(seed%5){case 0:return 0;case 1:return-1;case 2:return(s32)0x80000000UL;case 3:return 0x7fffffff;default:return(s32)(seed*0x1020304UL);}}
extern u32 invokeRadial(const u32*,u8*);
typedef char pointer32[sizeof(void*)==4?1:-1];
typedef char vector12[sizeof(vertex)==12?1:-1];
typedef char vectorOffsets[__builtin_offsetof(vertex,x)==0&&__builtin_offsetof(vertex,y)==4&&__builtin_offsetof(vertex,z)==8?1:-1];
__attribute__((force_align_arg_pointer))void _start(void){u32 row[47],i,j,answer;for(i=0;i<512;i++){
 read_all(row,sizeof(row));seed=row[0];mutation=row[1];ordinal=ic=fc=0;
 for(j=0;j<6;j++)*globals[j]=F(row[9+j]);for(j=0;j<32;j++)stateBytes[j]=(u8)row[15+j];
 answer=invokeRadial(row+2,stateBytes);word(answer);snapshot();write_all(outputWords,4*outputCount);outputCount=0;}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
CALLER=r'''
#include <ultra64.h>
s32 func_151BC370(f32,f32,f32,f32,f32,f32,u8*);
static f32 F(u32 v){f32 f;__builtin_memcpy(&f,&v,4);return f;}
__attribute__((noinline))u32 invokeRadial(const u32*a,u8*s){return(u32)func_151BC370(F(a[0]),F(a[1]),F(a[2]),F(a[3]),F(a[4]),F(a[5]),s);}
'''

def encoded(c):
    a=args(c);m=fixture(c);final,calls,observations,result=reference(m,c)
    row=(c.seed,c.mutation,*a,*observation(m,c));assert len(row)==47
    out=[]
    for (t,params),obs in zip(calls,observations):out.extend((t,len(params),*map(U,params),*obs))
    out.extend((result,*observation(final,c)))
    return struct.pack('<47I',*row),struct.pack('<'+str(len(out))+'I',*out)

def prepare():
    assert json.loads((O/'guest-v25.json').read_bytes())['passed']
    source=(O/'candidate-v19.c').read_text();a=source.index('s32 func_150ADA20');b=source.index('s32 func_151BC580',a)
    root=O/'native-root-v26.c';assert not root.exists();root.write_text('#include <ultra64.h>\n#include "structs.h"\n'+source[a:b])
    for n,t in(('native-harness-v26.c',HARNESS),('native-caller-v26.c',CALLER)):
        p=O/n;assert not p.exists();p.write_text(t)
    inputs=[];expected=[]
    for c in (Case(i,i&1,0,(i&1)*8) for i in range(512)):
        x,y=encoded(c);inputs.append(x);expected.append(y)
    for n,b in(('native-input-v26.bin',b''.join(inputs)),('native-expected-v26.bin',b''.join(expected))):
        p=O/n;assert not p.exists();p.write_bytes(b)
    return root

def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();cmd=native_command(opt)+['-msseregparm','-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v26.c'),str(O/'native-caller-v26.c'),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v26.bin').open('rb') as f,out.open('wb') as g:q=subprocess.run([str(exe)],stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=40,cwd=R)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    return q.returncode,out.read_bytes(),cmd

def main():
    dest=O/'native-v26.json';assert not dest.exists();root=prepare();expected=(O/'native-expected-v26.bin').read_bytes();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,output,cmd=compile_run(opt,'native-v26-'+opt[1:],root);assert rc==0 and output==expected,(opt,rc,len(output),len(expected));commands.append(cmd)
    text=root.read_text();controls=[]
    for label,a,b in(('wrong-angle','first & 255U','first & 127U'),('wrong-modulo','second % 201U','second % 200U'),('wrong-float','secondNoise * 124.0f','secondNoise * 125.0f'),('wrong-state','state[0xC]','state[0xB]')):
        assert text.count(a)==1;negfile=O/('native-negative-v26-'+label+'.c');assert not negfile.exists();negfile.write_text(text.replace(a,b))
        rc,output,_=compile_run('-O2','native-negative-v26-'+label,negfile);assert rc==0 and output!=expected,label;controls.append(label)
    result=dict(passed=True,cases_per_profile=512,native_executions=1536,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_typed_separate_caller_LTO_strict_aliasing_trapping_UBSan=True,SSE_float_argument_and_return_ABI_qualified=True,
        all_17_emitter_words_three_vectors_and_every_provider_public_snapshot_equal=True,full_integer_results_and_final_public_bytes_equal=True,
        arbitrary_position_payload_bits_preserved=True,public_aliases_covered_by_guest_and_symbolic_gates_not_native_replay=True,
        source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
