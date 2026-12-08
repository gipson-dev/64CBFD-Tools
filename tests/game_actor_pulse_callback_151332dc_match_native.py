"""SDK32 pulse body, actual trig C and a separately compiled callback caller."""
from tools.experiments.game_actor_pulse_callback_151332dc_match import *
import tools.tests.game_actor_pulse_callback_151332dc_match_guest as g
from dataclasses import fields
from unittest.mock import patch
from tools.tests.test_game_projected_packet_draw import native_command
import re
def span(text,name):
    m=re.search(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\s*\([^;{}]*\)\s*\{',text,re.M);assert m
    opening=text.index('{',m.start());depth=0
    for x in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|[{}]',text[opening:]):
        if x[0]=='{':depth+=1
        elif x[0]=='}':
            depth-=1
            if not depth:return text[m.start():opening+x.end()]
def putle(m,p,v,n=4):
    for i in range(n):m[p+i]=(v>>(8*i))&255
def readle(m,p,n=4):return sum(m[p+i]<<(8*i) for i in range(n))
def expected(c):
    with patch.object(g,'put',putle),patch.object(g,'read',readle):
        m,calls,observations,copies,answer=g.reference(g.fixture(c),c);h=2166136261
        def word(v):
            nonlocal h
            h=((h^g.U(v))*16777619)&0xffffffff
        def blob(bs):
            for b in bs:word(b)
        def snap(s):
            blob(s[0]);word(s[1]);word(s[2])
            for w in s[3]:word(w)
        cp=iter(copies)
        for t,args,snapshot in observations:
            word(t);word(len(args))
            for v in args:word(v)
            snap(snapshot)
            if t==g.COPY:blob(next(cp)[3])
        assert next(cp,None) is None;snap(g.snapshot(m));word(answer)
        return h,len(calls)
def corpus():
    for h in range(256):
        for mode in range(4):
            yield g.Case(rotation=64 if h&1 else 0,pulse=(0,8,16,24)[mode],initial_phase=h if mode<2 else h&127,heading=h,rate=0 if mode!=1 else g.bits(.125),tick=(0,1,0x7fffffff,0xffffffff)[h%4],step=(0,0x80000000,g.bits(-.25),g.bits(.5))[h%4],field14=(0,g.bits(.125),g.bits(1),g.bits(-1))[h%4],real=0 if mode==0 else 1,mutation=(0,1,2,4,7)[(h+mode)%5],after_flags=(0,8,16,24)[(h//3)%4],seed=h+256*mode)
HEADER=r'''#include <ultra64.h>
#include <string.h>
TYPES
extern s32 D_800BE9E4;
extern f32 D_8009A220[65];
typedef s32 (*ActorLifetimeCallback15F680)(u8 *);
s32 func_151332DC(u8 *) __attribute__((noipa));
s32 typedCaller151332DC(u8 *) __attribute__((noipa));
typedef char SDKLayouts[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(ActorPulse151332DC)==0x14c&&__builtin_offsetof(ActorPulse151332DC,xRotation)==0x20&&__builtin_offsetof(ActorPulse151332DC,xScale)==0x2c&&__builtin_offsetof(ActorPulse151332DC,xPosition)==0x38&&__builtin_offsetof(ActorPulse151332DC,flags)==0x60&&__builtin_offsetof(ActorPulse151332DC,baseX)==0x134&&__builtin_offsetof(ActorPulse151332DC,field144)==0x144&&__builtin_offsetof(ActorPulse151332DC,pulseFlags)==0x148&&__builtin_offsetof(ActorPulse151332DC,heading)==0x14a)?1:-1];
typedef struct {u32 values[FIELDS],expectedHash,expectedCalls;} Fixture;
extern const Fixture fixtures[];extern const u32 fixtureCount;
'''
HARNESS=r'''
typedef struct {u8 before[32];ActorPulse151332DC state;u8 after[84];} ActorBox;
typedef char BoxExtent[(sizeof(ActorBox)==448&&__builtin_offsetof(ActorBox,state)==32)?1:-1];
static ActorBox box;static const Fixture *cur;static u32 hash,calls,ordinal,bad,completed;
s32 D_800BE9E4;f32 D_800BE9A4,D_8009A220[65];
static void put(void*p,u32 v){u8*b=p;u32 i;for(i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static u32 bits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static void word(u32 v){hash=(hash^v)*16777619u;}
static void blob(const void*p,u32 n){const u8*b=p;u32 i;for(i=0;i<n;i++)word(b[i]);}
static void snapshot(void){u32 i;blob(&box,448);word(bits(D_800BE9A4));word((u32)D_800BE9E4);for(i=0;i<65;i++)word(bits(D_8009A220[i]));}
static void event(u32 t,u32 n,const u32*a){u32 i;calls++;word(t);word(n);for(i=0;i<n;i++)word(a[i]);snapshot();}
static void effect(u32 n){static const u32 offsets[18]={0x10,0x14,0x20,0x24,0x28,0x2c,0x30,0x34,0x38,0x3c,0x40,0x50,0x54,0x58,0x134,0x138,0x13c,0x144};u32 i,v;u8*p=(u8*)&box.state;
 if(!(cur->values[MUTATION]>>n&1))return;
 for(i=0;i<18;i++){v=(i+n*3+cur->values[SEED])%19;put(p+offsets[i],bits(((s32)v-9)*0.125f));}
 p[0x148]=(u8)cur->values[AFTER_FLAGS];p[0x149]^=0x3a;p[0x14a]=(u8)(cur->values[HEADING]+73+n*11);
 D_800BE9A4=-0.25f;D_800BE9E4=(s32)0x87654321u;for(i=0;i<65;i++)D_8009A220[i]=((s32)((i+n)%17)-8)*0.125f;
}
ACTUAL_TRIG
f32 func_151423D8(u8 angle){u32 a[1]={angle},n=ordinal++;f32 answer;event(0x151423d8,1,a);
 if(cur->values[REAL])answer=actualTrig(angle);else{static const u32 values[4]={0x3f400000,0xbf000000,0x80000000,0x3fa00000};answer=real(values[(cur->values[SEED]+n)%4]);}
 effect(n);return answer;
}
static void report(void){u32 v[4]={completed,bad,calls,ordinal};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}
__attribute__((noreturn))static void stop(u32 v){report();__asm__ volatile("int $0x80"::"a"(1),"b"(v):"memory");__builtin_unreachable();}
void *memcpy(void*dst,const void*src,size_t n){u32 a[3]={0x50038,0x50134,n},i;u8*d=dst;const u8*s=src;
 if(dst!=&box.state.xPosition||src!=&box.state.baseX||n!=12){bad|=2;stop(42);}event(0x10022ec0,3,a);blob(src,n);for(i=0;i<n;i++)d[i]=s[i];return dst;
}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v)::"memory");return v;}
static s32 run(void){u32 k,i,before;u8*p; s32 answer;
 for(k=0;k<fixtureCount;k++){cur=fixtures+k;hash=2166136261u;calls=ordinal=bad=0;
  for(i=0;i<448;i++)((u8*)&box)[i]=(u8)(i*29+cur->values[SEED]*11+90);p=(u8*)&box.state;
  put(p+0x10,cur->values[RADIUS]);put(p+0x14,cur->values[FIELD14]);
  put(p+0x20,0x40500000);put(p+0x24,0xc0000000);put(p+0x28,0x3e000000);
  put(p+0x2c,0x40000000);put(p+0x30,0x40400000);put(p+0x34,0x40800000);
  put(p+0x38,0xc1100000);put(p+0x3c,0x40200000);put(p+0x40,0x80000000);
  put(p+0x50,0x3e000000);put(p+0x54,0xbe800000);put(p+0x58,0x3f000000);
  put(p+0x60,0x08001234u|(cur->values[ROTATION]&64));
  put(p+0x134,0x3fa00000);put(p+0x138,0x40600000);put(p+0x13c,0xc0980000);put(p+0x144,cur->values[RATE]);
  p[0x148]=(u8)cur->values[PULSE];p[0x149]=(u8)cur->values[INITIAL_PHASE];p[0x14a]=(u8)cur->values[HEADING];
  D_800BE9A4=real(cur->values[STEP]);D_800BE9E4=(s32)cur->values[TICK];for(i=0;i<65;i++)D_8009A220[i]=real(tableWords[i]);
  before=csr();answer=typedCaller151332DC(p);snapshot();word((u32)answer);
  if(hash!=cur->expectedHash||calls!=cur->expectedCalls||answer!=1||((csr()^before)&0xffc0u))bad|=1;
  if(bad)stop(42);completed++;
 }report();return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 v=run();__asm__ volatile("int $0x80"::"a"(1),"b"(v):"memory");__builtin_unreachable();}
'''
def main():
    dest=O/'native-v16.json';assert not dest.exists() and json.loads((O/'guest-v15.json').read_bytes())['passed']
    source=(O/'selected-source-v13.c').read_text();body=span(source,FN);types=source[source.index('typedef struct {\n    u8 retained00[0x10];'):source.index('/* Advance the actor')]
    names=[f.name for f in fields(g.Case)];header=HEADER.replace('TYPES',types).replace('FIELDS',str(len(names)))+''.join('#define '+n.upper()+' '+str(i)+'\n' for i,n in enumerate(names))
    (O/'native-shared-v16.h').write_text(header);include='#include "native-shared-v16.h"\n';root=O/'native-root-v16.c';root.write_text(include+body+'\n')
    caller=O/'native-caller-v16.c';caller.write_text(include+'s32 typedCaller151332DC(u8 *actor){ActorLifetimeCallback15F680 table[1]={func_151332DC};return table[0](actor);}\n')
    cases=list(corpus());fixtures=O/'native-fixtures-v16.c';rows=[]
    for c in cases:
        h,n=expected(c);rows.append('{{'+','.join('0x%08xu'%g.U(getattr(c,name)) for name in names)+'},0x%08xu,%du}'%(h,n))
    fixtures.write_text(include+'const Fixture fixtures[]={\n'+',\n'.join(rows)+'\n};\nconst u32 fixtureCount='+str(len(cases))+';\n')
    actual=span((B/'conker/src/game_16EE20.c').read_text(),'func_151423D8').replace('f32 func_151423D8','static f32 actualTrig',1)
    harness=O/'native-harness-v16.c';harness.write_text(include+'static const u32 tableWords[65]={'+','.join('0x%08xu'%w for w in g.TABLE_WORDS)+'};\n'+HARNESS.replace('ACTUAL_TRIG',actual))
    records=[]
    def run(opt,label,src,negative=False):
        binary=O/(label+'.elf');cmd=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(src),str(caller),str(fixtures),str(harness),'-o',str(binary)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
        q=subprocess.run([str(binary)],cwd=R,capture_output=True);assert len(q.stdout)==16,(label,q.returncode,q.stderr);state=struct.unpack('<4I',q.stdout)
        assert q.returncode==(42 if negative else 0) and (state[0]<len(cases) and state[1] if negative else state[0]==len(cases) and state[1]==0),(label,q.returncode,state)
        row=dict(label=label,optimization=opt,negative=negative,exit=q.returncode,diagnostic=list(state),command=cmd);records.append(row);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True)
    for opt in ('-O0','-O2','-O3'):run(opt,'native-v16-'+opt[1:],root)
    early=body.replace('    u8 phase;','    u8 phase;\n    f32 old14;\n    f32 old144;').replace('        sample = func_151423D8((u8)(phase - 0x40));','        old14=state->field14;old144=state->field144;\n        sample = func_151423D8((u8)(phase - 0x40));').replace('(1.0f - state->field14) * (1.0f - state->field144)','(1.0f - old14) * (1.0f - old144)')
    negatives={'unit':body.replace('state->xScale = 1.0f','state->xScale = 2.0f'), 'phase-rate':body.replace('576.0f','512.0f'),'phase-gate':body.replace('phase < 0x80','phase < 0x7f'),'vertical-scale':body.replace('state->yScale *= minus;','state->yScale *= plus;'),'heading-quarter':body.replace('state->heading - 0x40','state->heading - 0x20'),'copy-size':body.replace('&state->baseX, 12','&state->baseX, 8'),'reset-mask':body.replace('~0x18','~0x10'),'early-wave-parameters':early,'return':body.replace('return 1;','return 0;')}
    for label,text in negatives.items():
        assert text!=body;src=O/('native-v16-negative-'+label+'.c');src.write_text(include+text+'\n');run('-O2','native-v16-negative-'+label,src,True)
    q=dict(passed=True,cases_per_profile=len(cases),profiles=['-O0','-O2','-O3'],executions=3*len(cases),effective_negative_controls=len(negatives),actual_existing_trig_C=True,separate_callback_table_caller_actually_invoked=True,
        SDK_type_and_layout_assertions=True,strict_aliasing_trapping_UBSan_SSE_single_LTO=True,all_actor_guard_bytes_globals_table_call_snapshots_and_return_checked=True,helper_mutations_and_early_read_control=True,
        MXCSR_control_bits_preserved=True,status_flags_and_hardware_acceptance_not_claimed=True,records=records,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='records'}),flush=True)
if __name__=='__main__':main()
