"""SDK32 command encoding, typed caller window and mutable helper contracts."""
from tools.tests.game_depth_clear_151106a8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def cases():return[c for c in corpus()if not c.alias]
def normalized(p):
    if not p:return 0xffffffff
    if OUTPUT<=p<OUTPUT+512:return p-OUTPUT
    assert ALTERNATE<=p<ALTERNATE+512,hex(p)
    return p-ALTERNATE+0x10000
def signature(m,c,calls,result):
    vals=[read(m,p)for p in(WIDTH,HEIGHT,DEPTH,VIEW,MAXVIEW)]+[m[FORCE],normalized(result)]
    for p in(OUTPUT,ALTERNATE):vals +=[read(m,p+4*i)for i in range(128)]
    calls=[(t,a)for t,a in calls if t!=ENTRY];vals.append(len(calls))
    for t,a in calls:vals +=[t,normalized(a[0]),*a[1:]]
    h=2166136261
    for v in vals:h=U((h^v)*16777619)
    return h
def harness():
    text=(O/'flow-v3-nested.c').read_text();body=text[text.index('extern s32 D_800BE9C4;'):text.index('\ns32 func_151108C4')]
    rows=[]
    for c in cases():
        m,events,result=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(m,c,events,result)])
    h=r'''#include <ultra64.h>
s32 D_800BE620,D_800BE624,D_800BE9C4,D_80082FA4,D_80082FA0;
u8 D_800BEAC2;
s32 func_1501A490(Gfx *,s16,s32,s32,s32,s32);
Gfx *func_1501A680(Gfx *);
Gfx *func_1501A6CC(Gfx *,s32,s32,s32,s32);
BODY
typedef char Pointer32[sizeof(void*)==4?1:-1];
typedef char GfxSize[sizeof(Gfx)==8?1:-1];
static Gfx primary[64],alternate[64];
static const u32 *input;
static u32 logwords[64],logsize,ordinal,error;
static u32 norm(Gfx *p){
    u32 x=(u32)p,a=(u32)primary,b=(u32)alternate;
    if(!p)return 0xffffffffu;
    if(x>=a && x<a+sizeof(primary))return x-a;
    if(x>=b && x<b+sizeof(alternate))return x-b+0x10000u;
    error=1;return 0xdeadbeefu;
}
static void record(u32 target,Gfx *p,const u32 *args,u32 n){
    u32 i;ordinal++;if(logsize+2+n>64){error=1;return;}
    logwords[logsize++]=target;logwords[logsize++]=norm(p);
    for(i=0;i<n;i++)logwords[logsize++]=args[i];
}
static Gfx *effect(Gfx *p){
    if(input[6]==1 && ordinal==1){D_800BE620=319;D_800BE624=241;D_80082FA4=99;D_80082FA0=2;D_800BEAC2=1;}
    if(input[6]==2 && ordinal==2){D_80082FA0=0;D_800BEAC2=1;}
    if(input[6]==3 && ordinal==3){D_800BE620=400;D_800BE624=300;}
    if(input[6]==4 && ordinal==4){D_80082FA0=1;D_800BEAC2=1;}
    if(input[6]==5 && ordinal==5)D_800BEAC2=0;
    return input[7]==ordinal ? alternate+2*ordinal : p;
}
__attribute__((noinline)) s32 func_1501A490(Gfx *p,s16 a,s32 b,s32 c,s32 d,s32 e){
    u32 args[5]={(s32)a,b,c,d,e};record(0x1501a490,p,args,5);
    p->words.w0=0xa4900000u|ordinal;p->words.w1=(s32)a;p++;
    p->words.w0=0xa4910000u|ordinal;p->words.w1=b^c^d^e;p++;
    return (s32)(u32)effect(p);
}
__attribute__((noinline)) Gfx *func_1501A680(Gfx *p){
    record(0x1501a680,p,0,0);p->words.w0=0xa6800000u|ordinal;p->words.w1=0x56780000u|ordinal;p++;
    return effect(p);
}
__attribute__((noinline)) Gfx *func_1501A6CC(Gfx *p,s32 a,s32 b,s32 c,s32 d){
    u32 args[4]={a,b,c,d};record(0x1501a6cc,p,args,4);p->words.w0=0xa6cc0000u|ordinal;p->words.w1=a^b^c^d;p++;
    return effect(p);
}
/* Typed equivalent of the authentic twelve-word parent window only. */
static Gfx *caller_window(Gfx *p){
    gSPClearGeometryMode(p++,G_CULL_BOTH);
    p=func_151106A8(p);
    gDPPipeSync(p++);
    return p;
}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 checksum(Gfx *result){
    u32 h=2166136261u,i;Gfx *p;
    h=mix(h,D_800BE620);h=mix(h,D_800BE624);h=mix(h,D_800BE9C4);h=mix(h,D_80082FA4);h=mix(h,D_80082FA0);h=mix(h,D_800BEAC2);h=mix(h,norm(result));
    for(i=0;i<128;i++){p=primary+i/2;h=mix(h,i%2?p->words.w1:p->words.w0);}
    for(i=0;i<128;i++){p=alternate+i/2;h=mix(h,i%2?p->words.w1:p->words.w0);}
    h=mix(h,ordinal);for(i=0;i<logsize;i++)h=mix(h,logwords[i]);return h;
}
static const u32 rows[][15]=ROWS;
static u32 run(void){
    u32 n,i,v;Gfx *p,*answer;
    for(n=0;n<sizeof(rows)/sizeof(rows[0]);n++){
        input=rows[n];ordinal=logsize=error=0;
        for(i=0;i<128;i++){v=input[12]*0x1000003u+i*0x10203u;p=primary+i/2;if(i%2)p->words.w1=v;else p->words.w0=v;p=alternate+i/2;if(i%2)p->words.w1=v;else p->words.w0=v;}
        D_800BE620=input[0];D_800BE624=input[1];D_800BE9C4=input[2];D_80082FA4=input[3];D_80082FA0=input[4];D_800BEAC2=input[5];
        p=input[9]?0:primary;answer=input[10]?caller_window(p):func_151106A8(p);
        if(error || checksum(answer)!=input[14])return 1+n%250;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return h.replace('BODY',body).replace('ROWS','{'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in rows)+'}')
def main():
    assert not(O/'native-v7.json').exists();code=harness();source=O/'native-harness-v7.c';assert not source.exists();source.write_text(code);runs=[]
    for opt in('-O0','-O2','-O3'):
        exe=O/('native-v7-'+opt[1:]);command=native_command(opt)+['-fstrict-aliasing',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode==0,(opt,q.returncode,q.stderr)
        runs.append(dict(optimization=opt,cases=len(cases()),exit0=True,command=command));print(json.dumps(runs[-1]),flush=True)
    mutations={'view-gate':('D_80082FA4 == 0','D_80082FA4 != 0'),'depth-fill':('GPACK_ZDZ(G_MAXFBZ, 0)','GPACK_ZDZ(G_MAXFBZ - 1, 0)'),'first-rectangle':('gDPFillRectangle(commands++, 2, 0','gDPFillRectangle(commands++, 3, 0'),'vertical-gate':('D_80082FA0 != 1','D_80082FA0 == 1'),'cover-gate':('D_800BEAC2 != 0','D_800BEAC2 == 0')}
    controls=[]
    for label,(old,new)in mutations.items():
        assert old in code;src=O/('native-negative-v7-'+label+'.c');assert not src.exists();src.write_text(code.replace(old,new));exe=src.with_suffix('');command=native_command('-O2')+['-fstrict-aliasing',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr[-3000:];q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode!=0,('Ineffective control',label);controls.append(dict(label=label,returncode=q.returncode))
    result=dict(passed=True,cases_per_optimization=len(cases()),native_executions=3*len(cases()),runs=runs,SDK_32bit=True,strict_aliasing_and_UBSan=True,typed_equivalent_of_authentic_caller_window=True,full_parent_implementation_claimed=False,guest_only_alias_cases_excluded=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'native-v7.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
