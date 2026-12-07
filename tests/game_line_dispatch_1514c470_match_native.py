"""SDK32 body and separate caller TU, replayed against independent signatures."""
from tools.tests.game_line_dispatch_1514c470_match_guest import *
import re,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
def definition(text,name):
    m=re.search(r'(?m)^void '+name+r'\([^;{}]*\)\s*\{',text);assert m;a=text.index('{',m.start());depth=0
    for t in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|[{}]',text[a:]):
        if t[0]=='{':depth+=1
        elif t[0]=='}':
            depth-=1
            if not depth:return text[m.start():a+t.end()]
    raise AssertionError(name)
def mix(h,v):return U((h^v)*16777619)
def snap_hash(h,s):
    table,ctx,a,b=s
    for v in(*table,*ctx,a,b):h=mix(h,v)
    return h
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),s in zip(calls,obs):
        h=mix(h,t)
        for v in args:h=mix(h,v)
        h=snap_hash(h,s)
    return snap_hash(mix(h,len(calls)),snapshot(m,c))
def cases():
    for c in corpus():
        if c.index_seed or c.selector&255>=28:continue
        if any(not math.isfinite(floating(v))or abs(floating(v))>1e20 for v in(c.x,c.y,c.z,c.ex,c.ey,c.ez,c.count)):continue
        if not(-2147483648<=floating(c.count)<2147483648):continue
        yield c
    yield Case(count=bits(32770.),fail=32768,context=3,mutation=8,seed=6000)
def harness():
    target=definition((O/'selected-source-v10.c').read_text(),FN);rows=[]
    for c in cases():
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    names=','.join(Case.__dataclass_fields__)+',wanted'
    code=r'''#include <ultra64.h>
typedef char ABI32[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(s16)==2&&sizeof(f32)==4?1:-1];
typedef s32 (*RadialCallback176A00)(s32,s16,f32,f32,f32,f32,f32,f32,u8,u8,f32,s32,f32,s32,u8);
typedef struct{u32 FIELD_NAMES;}Case;
static const Case rows[]=ROWS;
RadialCallback176A00 D_8008AA00[256];
static f32 vectors[3][3];static const Case*input;static u32 hashValue,calls,error,marks[2];
static f32 real(u32 v){union{u32 u;f32 f;}x;x.u=v;return x.f;}
static u32 word(f32 v){union{u32 u;f32 f;}x;x.f=v;return x.u;}
static void*ctx(void){return input->context?(void*)vectors[input->context-1]:(void*)0;}
static u32 pointer(void*p){if(p!=ctx())error=91;return input->context==0?0:input->context==1?0x50000:0x200000+input->phase+(input->context==2?0x8c:0x98);}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 target(RadialCallback176A00 p);
static u32 snapshot(u32 h){u32 i;for(i=0;i<28;i++)h=mix(h,target(D_8008AA00[i]));if(ctx())for(i=0;i<3;i++)h=mix(h,word(((f32*)ctx())[i]));h=mix(h,marks[0]);return mix(h,marks[1]);}
static void effect(u32 ordinal);
static s32 event(u32 t,s32 mode,s16 index,f32 x,f32 y,f32 z,f32 sx,f32 sy,f32 sz,u8 a,u8 b,f32 radius,s32 style,f32 extra,s32 context,u8 channel){
 u32 i,ordinal=calls,args[15]={(u32)mode,(u32)(s32)index,word(x),word(y),word(z),word(sx),word(sy),word(sz),a,b,word(radius),(u32)style,word(extra),pointer((void*)(u32)context),channel};
 hashValue=mix(hashValue,t);for(i=0;i<15;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);effect(ordinal);calls++;
 return ordinal==input->fail?0:input->seed%4==0?1:input->seed%4==1?2:input->seed%4==2?(s32)0x80000000u:-1;
}
#define ARGS s32 mode,s16 index,f32 x,f32 y,f32 z,f32 sx,f32 sy,f32 sz,u8 a,u8 b,f32 radius,s32 style,f32 extra,s32 context,u8 channel
#define PASS mode,index,x,y,z,sx,sy,sz,a,b,radius,style,extra,context,channel
static s32 callback(ARGS){return event(0x19010000,PASS);}
static s32 alternate(ARGS){return event(0x19010004,PASS);}
static u32 target(RadialCallback176A00 p){if(!p)return 0;if(p==callback)return 0x19010000;if(p==alternate)return 0x19010004;error=92;return 0;}
static void effect(u32 ordinal){u32 i;marks[0]=ordinal+1;marks[1]=0x12340000+ordinal;
 if(!ordinal){if(input->mutation&1)D_8008AA00[input->selector&255]=alternate;if(input->mutation&2)D_8008AA00[input->selector&255]=0;if(input->mutation&4)D_8008AA00[(input->selector+1)&255]=alternate;}
 if((input->mutation&8)&&ctx())for(i=0;i<3;i++)((f32*)ctx())[i]+=(f32)(i+1)*.5f;
}
TARGET_BODY
void qualified_caller(f32,f32,f32,f32,f32,f32,f32,s32,s32,f32,void*,u8);
static u32 run(void){u32 row,i,j;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=error=marks[0]=marks[1]=0;
  for(i=0;i<256;i++)D_8008AA00[i]=0;D_8008AA00[input->selector&255]=input->mode?callback:0;
  for(i=0;i<3;i++)for(j=0;j<3;j++)vectors[i][j]=j==0?1.25f:j==1?-2.5f:3.75f;
  qualified_caller(real(input->x),real(input->y),real(input->z),real(input->ex),real(input->ey),real(input->ez),real(input->count),(s32)input->selector,(s32)input->arg8,real(input->arg9),ctx(),(u8)input->arg11);
  hashValue=snapshot(mix(hashValue,calls));
  if(error||hashValue!=input->wanted){u32 debug[4]={row,input->wanted,hashValue,error};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(debug),"d"(16):"memory");return 1+row%240;}
 }return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    # STACK is taken from the existing o32 oracle, not assumed by the native ABI.
    code=code.replace('0x200000+input->phase',hex(STACK)+'+input->phase')
    code=code.replace('FIELD_NAMES',names).replace('ROWS','{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}').replace('TARGET_BODY',target)
    caller='''#include <ultra64.h>
void func_1514C470(f32,f32,f32,f32,f32,f32,f32,s32,s32,f32,void*,u8);
void qualified_caller(f32 x,f32 y,f32 z,f32 ex,f32 ey,f32 ez,f32 n,s32 selector,s32 arg8,f32 arg9,void*context,u8 channel){func_1514C470(x,y,z,ex,ey,ez,n,selector,arg8,arg9,context,channel);}
'''
    return code,caller,len(rows)
def main():
    assert json.loads((O/'guest-v12.json').read_bytes())['passed']and not(O/'native-v13.json').exists()
    code,caller,count=harness();source=O/'native-harness-v13.c';cpath=O/'native-caller-v13.c';assert not source.exists()and not cpath.exists();source.write_text(code);cpath.write_text(caller);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch',str(src),str(cpath),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3500:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);(O/(exe.name+'-run.bin')).write_bytes(q.stdout+q.stderr)
        return q.returncode,command,struct.unpack('<4I',q.stdout)if len(q.stdout)==16 else q.stdout[:64].hex()
    for opt in('-O0','-O2','-O3'):
        status,command,debug=build_run(source,O/('native-v13-'+opt[1:]),opt);assert status==0,(opt,status,debug)
        runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'denominator':('count - 1.0f','count - 2.0f'),'minimum-count':('count < 2.0f','count <= 2.0f'),'count-step':('count -= 1.0f','count -= 2.0f'),
             'ordinal':('index++;','index += 2;'),'early-stop':('if (!callback(','if (callback('),'context':('(s32)context, arg11','0, arg11'),
             'live-table':('    do {\n        callback = *entry;','    callback = *entry;\n    do {')};controls=[]
    for label,(old,new)in changes.items():
        assert old in code,label;f=O/('native-negative-v13-'+label+'.c');assert not f.exists();f.write_text(code.replace(old,new))
        status,_,debug=build_run(f,f.with_suffix(''),'-O2');assert status>0 and isinstance(debug,tuple),(label,status,debug);controls.append(dict(label=label,exit=status,debug=debug))
    q=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,exact_target_body=True,SDK32_strict_aliasing_trapping_UBSan_LTO=True,
           separate_C_caller_TU_preserves_full_prototype=True,explicit_pointer_to_s32_context_bridge=True,all15_callback_formals_checked=True,
           independent_guest_model_call_and_context_signatures=True,real_signed16_wrap_replayed_through_32769_callbacks=True,
           nonfinite_invalid_cast_and_internal_invariant_extensions_excluded=True,effective_negatives=controls,source_installed=False,matching_credit=0)
    (O/'native-v13.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
