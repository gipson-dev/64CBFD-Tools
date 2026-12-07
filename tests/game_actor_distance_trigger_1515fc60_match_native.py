"""Actual SDK32 source and callback API against the guest-checked reference."""
from tools.tests.game_actor_distance_trigger_1515fc60_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def signature(m,c,calls):
    values=[]
    skip=set(range(0x14,0x18))|set(range(0x1c,0x20))|set(range(0xe4,0xe6))|set(range(0x31c,0x320))
    values.extend(m[ACTOR+i]for i in range(0x320)if i not in skip)
    values +=[read(m,ACTOR+0x14),read(m,ACTOR+0x1c),U(H(read(m,ACTOR+0xe4,2))),int(read(m,ACTOR+0x31c)!=0)]
    values +=[m[DESC+i]for i in (2,3,*range(8,24))]
    values +=[U(H(read(m,DESC,2))),U(H(read(m,DESC+4,2))),U(H(read(m,DESC+6,2))),read(m,DESC+24),read(m,DESC+28)]
    values +=[m[GATE+i]for i in range(0x121)];values +=[read(m,SCALE)]
    actual=[(t,a)for t,a in calls if t!=ENTRY];values.append(len(actual))
    for t,a in actual:
        values +=[(QUERY,EVENT,CONFIG,RESET,ANIMATE).index(t)+1,len(a)]
        values +=[1 if i==0 and t!=QUERY and v==ACTOR else v for i,v in enumerate(a)]
    h=2166136261
    for v in values:h=U((h^v)*16777619)
    return h

def harness():
    text=(O/'selected-fc60-v35.c').read_text();start=text.index('typedef struct {\n    u8 retained00[0x120];')
    body=text[start:]
    caller=(B/('conker/'+SOURCE)).read_text();start=caller.index('void func_1515F270(');end=caller.index('\n}',start)+2;caller=caller[start:end]
    rows=[]
    for c in corpus():
        wanted,calls=reference(fixture(c),c);rows.append([U(x)for x in c.__dict__.values()]+[signature(wanted,c,calls)])
    h=r'''#include <ultra64.h>
#include "structs.h"
s32 func_1505D024(struct127 *, s32, u16, s32);
BODY
void (*D_8008B090[12])();
CALLER
f32 D_800A6534;
static TriggerActor1515FC60 actor __attribute__((aligned(16)));
static TriggerDescription1515FC60 descriptor __attribute__((aligned(16)));
static TriggerGate1515FC60 condition __attribute__((aligned(16)));
static const u32 *input;
static u32 trace[80],traceLength,error;
typedef union {f32 f;u32 u;} FloatBits;
typedef char Pointer32[sizeof(void*)==4?1:-1];
typedef char ActorSize[sizeof(actor)==0x320?1:-1];
typedef char ActorCondition[__builtin_offsetof(TriggerActor1515FC60,condition)==0x31c?1:-1];
typedef char ActorOffset[__builtin_offsetof(TriggerActor1515FC60,comparisonOffset)==0xe4?1:-1];
typedef char DescriptorSize[sizeof(descriptor)==32?1:-1];
typedef char DescriptorIndex[__builtin_offsetof(TriggerDescription1515FC60,handlerIndex)==24?1:-1];
static f32 asFloat(u32 x){FloatBits b;b.u=x;return b.f;}
static u32 asBits(f32 x){FloatBits b;b.f=x;return b.u;}
static void append(u32 value){if(traceLength>=80){error=1;return;}trace[traceLength++]=value;}
static u32 identity(void *p){if(p!=&actor)error=2;return 1;}
static void effect(u32 t){
    if(t==1){
        if(input[9]==1){actor.positionX=99.f;actor.positionZ=-99.f;actor.comparisonOffset=1;descriptor.thresholdUnits=3;actor.condition=0;condition.disabled=1;}
        if(input[9]==1||input[9]==2){descriptor.scaleUnits=0;D_800A6534=0.5f;}
    }
    if(t==2&&input[9]==3){actor.condition=0;condition.disabled=1;}
}
s32 __attribute__((noinline)) func_150AD960(s32 a,s32 b,s32 c,s32 d){append(1);append(4);append(a);append(b);append(c);append(d);effect(1);return(s32)input[4];}
s32 __attribute__((noinline)) func_1505D024(struct127 *p,s32 a,u16 b,s32 c){append(2);append(4);append(identity(p));append(a);append(b);append(c);effect(2);return 0x12345678;}
void __attribute__((noinline)) func_15136C3C(void *p,u8 a,u8 b,u8 c,u8 d,u8 e,u8 f,s32 g){append(3);append(8);append(identity(p));append(a);append(b);append(c);append(d);append(e);append(f);append(g);}
void __attribute__((noinline)) func_15145A50(struct127 *p){append(4);append(1);append(identity(p));}
s32 __attribute__((noinline)) func_1507CD64(struct127 *p,s32 a){append(5);append(2);append(identity(p));append(a);return 0x12345678;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 signature(void){
    u32 h=2166136261u,i,n=0;u8 *a=(u8*)&actor,*d=(u8*)&descriptor,*g=(u8*)&condition;
    for(i=0;i<sizeof(actor);i++)if(!((i>=0x14&&i<0x18)||(i>=0x1c&&i<0x20)||(i>=0xe4&&i<0xe6)||(i>=0x31c&&i<0x320)))h=mix(h,a[i]);
    h=mix(h,asBits(actor.positionX));h=mix(h,asBits(actor.positionZ));h=mix(h,(s32)actor.comparisonOffset);h=mix(h,actor.condition!=0);
    for(i=0;i<sizeof(descriptor);i++)if(i==2||i==3||(i>=8&&i<24))h=mix(h,d[i]);
    h=mix(h,(s32)descriptor.originX);h=mix(h,(s32)descriptor.originZ);h=mix(h,(s32)descriptor.thresholdUnits);h=mix(h,descriptor.handlerIndex);h=mix(h,descriptor.scaleUnits);
    for(i=0;i<sizeof(condition);i++)h=mix(h,g[i]);h=mix(h,asBits(D_800A6534));
    for(i=0;i<traceLength;i+=2+trace[i+1])n++;
    h=mix(h,n);for(i=0;i<traceLength;i++)h=mix(h,trace[i]);return h;
}
static const u32 vectors[][16]={ROWS};
static int run(void){
    u32 i,j;u8 *a=(u8*)&actor,*d=(u8*)&descriptor,*g=(u8*)&condition;
    for(i=0;i<12;i++)D_8008B090[i]=0;D_8008B090[6]=func_1515FC60;
    for(i=0;i<sizeof(vectors)/sizeof(vectors[0]);i++){
        input=vectors[i];traceLength=error=0;
        for(j=0;j<sizeof(actor);j++)a[j]=0xa5;
        for(j=0;j<sizeof(descriptor);j++)d[j]=0xa5;
        for(j=0;j<sizeof(condition);j++)g[j]=0xa5;
        actor.condition=input[0]==0?0:&condition;condition.disabled=input[0]==1?0:input[0]==2?1:128;
        actor.positionX=asFloat(input[5]);actor.positionZ=asFloat(input[6]);actor.comparisonOffset=input[3];
        descriptor.originX=input[7];descriptor.originZ=input[8];descriptor.thresholdUnits=input[2];descriptor.handlerIndex=input[12];descriptor.scaleUnits=input[1];D_800A6534=asFloat(0x3c23d70a);
        if(input[11])func_1515F270((u8*)&actor,(u8*)&descriptor);
        else func_1515FC60((u8*)&actor,input[10]?0:(u8*)&descriptor);
        if(error)return 10+error;
        if(signature()!=input[15])return 30;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r));__builtin_unreachable();}
'''
    return h.replace('BODY',body).replace('CALLER',caller).replace('ROWS',',\n'.join('{'+','.join('0x%08Xu'%v for v in r)+'}'for r in rows)),len(rows)

def main():
    assert not(O/'fc60-native-v20.json').exists();text,n=harness();profiles=[]
    def build_run(text,label,opt):
        src=O/(label+'.c');exe=O/label;assert not src.exists()and not exe.exists();src.write_text(text)
        command=native_command(opt)+['-fstrict-aliasing',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=30)
        row=dict(command=command,returncode=q.returncode,stdout=q.stdout.decode(),stderr=q.stderr.decode());(O/(label+'-result.json')).write_text(json.dumps(row,indent=2)+'\n');return row
    for opt in('-O0','-O2','-O3'):
        row=build_run(text,'native-fc60-v20-'+opt[1:],opt);assert(row['returncode'],row['stdout'],row['stderr'])==(0,'',''),row;profiles.append(dict(profile=opt,cases=n))
    explicit='''    volatile f32 converted = (f32)(s32)value;

    if ((s32)value < 0) {
        converted += 4294967296.0f;
    }
    return converted;'''
    threshold='''        threshold = (f32)((TriggerDescription1515FC60 *)trigger)->thresholdUnits * scale -
                    (f32)actor->comparisonOffset;
'''
    assert text.count(explicit)==text.count(threshold)==1
    stale=text.replace(threshold,'').replace('        measured = func_150AD960(',threshold+'        measured = func_150AD960(')
    controls=[('plain-native-uint-cast',text.replace(explicit,'    return (f32)value;')),('strict-boundary',text.replace('measured < threshold','measured <= threshold')),('event-command',text.replace('actorArg, 0x2F, 0, -1','actorArg, 0x2E, 0, -1')),('configuration-byte',text.replace('actorArg, 1, 1, 1, 1, 0, 255, 1','actorArg, 1, 1, 1, 1, 0, 254, 1')),('stale-threshold',stale)]
    for name,mutant in controls:
        assert mutant!=text;row=build_run(mutant,'native-fc60-v20-control-'+name,'-O2');assert(row['returncode'],row['stdout'],row['stderr'])==(30,'',''),(name,row)
    result=dict(passed=True,SDK32_profiles=profiles,executions=3*n,UBSan_and_strict_aliasing=True,original_native_dispatcher_source_cases=36,actual_native_compatibility_helper_used=True,unsigned_double_rounding_control_effective=True,post_query_resampling_and_cached_scale_checked=True,effective_controls=[n for n,_ in controls],source_SHA256=sha(O/'selected-fc60-v35.c'),source_installed=False,matching_credit=0,hardware_or_opaque_provider_implementation_claimed=False)
    (O/'fc60-native-v20.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
