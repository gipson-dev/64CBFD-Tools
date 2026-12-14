"""Four-TU SDK32 execution with guest-checked actor snapshots and effective controls."""
from tools.tests.game_timed_billboard_15149838_match_model import *
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    text=(O/'selected-v14.c').read_text();end=text.index('} TimedBillboardTargets15149838;');start=text.rfind('typedef struct {',0,end)
    return '#include <ultra64.h>\n#include "structs.h"\n'+text[start:end+len('} TimedBillboardTargets15149838;')]+r'''
typedef struct {u8 p00[0x1C];s16 life;u8 p1E[6];s32 value;u8 p28[4];f32 width,height;u8 p34[0x24];u32 flags;u8 p5C[0x14];u8 kind,update,channel,identity;u8 p74[0x9C];TimedBillboardTargets15149838 params;} NativeActor;
typedef struct {u8 before[16];NativeActor actor;u8 after[16];} GuardedActor;
typedef char layout[(sizeof(NativeActor)==0x160&&sizeof(TimedBillboardTargets15149838)==0x50&&__builtin_offsetof(NativeActor,params)==0x110&&__builtin_offsetof(NativeActor,width)==0x2C&&__builtin_offsetof(NativeActor,flags)==0x58&&__builtin_offsetof(GuardedActor,actor)==16)?1:-1];
extern GuardedActor box;extern s32 D_800BE9E4;extern u32 marker,observed,intCount,floatCount;
extern const u8 *row;extern const u8 native_vectors[],native_vectors_end[];
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static inline void bits_store(void*p,u32 v){__builtin_memcpy(p,&v,4);}
__attribute__((noreturn))void fail(void);
s32 func_15149838(u8*);s32 func_150ADA20(void);f32 func_150ADA68(void);
void func_1513F680(struct171*,u8,u8,u8,u8);
'''
P=r'''#include "native-v18.h"
SETTER
static u32 observe(u32 target,u32 a,u32 b,u32 c,u32 d,u32 e){
 const u8*p=row+800+388*observed;u32 i,n,values[5];u32 mode=word(row+8);NativeActor*x=&box.actor;
 values[0]=a;values[1]=b;values[2]=c;values[3]=d;values[4]=e;
 if(observed++>=word(row+28)||word(p)!=target)fail();
 for(i=0;i<word(p+4);i++)if(values[i]!=word(p+8+4*i))fail();
 if((u32)D_800BE9E4!=word(p+28)||marker!=word(p+32))fail();
 for(i=0;i<352;i++)if(((const u8*)x)[i]!=p[36+i])fail();
 n=target==0x150ADA20?++intCount:target==0x150ADA68?++floatCount:1;
 marker^=target^n^word(row+4);
 if(target==0x150ADA20&&(mode&1)){
  D_800BE9E4=(s32)(n+1);x->params.widthPeriod=(s16)(7+n);x->params.heightPeriod=(s16)(11+n);x->params.valuePeriod=(s16)(13+n);
  x->params.valueUpper=(s32)(240+n);x->params.valueLower=(s32)(20+n);x->value=(s32)(80+n);
 }
 if(target==0x150ADA68&&(mode&2)){
  x->params.widthUpper=10.f+(f32)n;x->params.widthLower=2.f+(f32)n;x->params.heightMiddle=6.f+(f32)n;x->params.heightLower=2.f+(f32)n;x->params.heightUpper=10.f+(f32)n;
  x->params.widthBlend=.125f;x->params.heightBlend=.25f;x->width=4.f+(f32)n;x->height=3.f+(f32)n;x->params.nextKind^=0x55;
 }
 if(target==0x1513F680){apply_state((struct171*)x,(u8)b,(u8)c,(u8)d,(u8)e);if(mode&4){x->flags=0xABCDEF03^n;x->life=1;}}
 return target==0x150ADA20?word(row+40+4*((n-1)%5)):target==0x150ADA68?word(row+60+4*((n-1)%2)):0xAABBCCDD;
}
s32 func_150ADA20(void){return(s32)observe(0x150ADA20,0,0,0,0,0);}
f32 func_150ADA68(void){u32 bits=observe(0x150ADA68,0,0,0,0,0);f32 value;__builtin_memcpy(&value,&bits,4);return value;}
void func_1513F680(struct171*p,u8 a,u8 b,u8 c,u8 d){if(p!=(struct171*)&box.actor)fail();observe(0x1513F680,1,a,b,c,d);}
'''
D=r'''#include "native-v18.h"
GuardedActor box;s32 D_800BE9E4;u32 marker,observed,intCount,floatCount;const u8*row;
void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
typedef s32(*Root)(u8*);static Root volatile indirect=func_15149838;
__attribute__((used,noinline))static int run(void){u32 n,index,route,i,total,result;const u8*next;
 if(word(native_vectors)!=0x3238334E)return 90;total=word(native_vectors+4);row=native_vectors+8;
 for(index=0;index<total;index++){
 n=word(row);if(n!=800+388*word(row+28))return 91;next=row+n;
 for(route=0;route<2;route++){
 for(i=0;i<16;i++)box.before[i]=box.after[i]=(u8)(0xA5+i);
 for(i=0;i<352;i++)((u8*)&box.actor)[i]=row[96+i];
 bits_store(&D_800BE9E4,word(row+12));marker=word(row+20);observed=intCount=floatCount=0;
 result=route?(u32)indirect((u8*)&box.actor):(u32)func_15149838((u8*)&box.actor);
 if(result!=word(row+36)||observed!=word(row+28))return 92;
 if((u32)D_800BE9E4!=word(row+16)||marker!=word(row+24))return 93;
 for(i=0;i<352;i++)if(((const u8*)&box.actor)[i]!=row[448+i])return 94;
 for(i=0;i<16;i++)if(box.before[i]!=(u8)(0xA5+i)||box.after[i]!=(u8)(0xA5+i))return 95;
 }row=next;
 }return row!=native_vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
def representation(data):
    out=bytearray(data);cells=[(0x1C,2),(0x24,4),(0x2C,4),(0x30,4),(0x58,4)]
    cells +=[(0x110+off,4)for off in(0,4,8,16,20,24,28,32,40,44,48,52,60,64,68)]
    cells +=[(0x110+off,2)for off in(12,14,36,38,56,58)]
    for at,n in cells:out[at:at+n]=data[at:at+n][::-1]
    return bytes(out)
def main():
    dest=O/'native-v18.json';assert not dest.exists();assert json.loads((O/'model-v15.json').read_bytes())['passed'];text=(O/'selected-v14.c').read_text();a,b=function_span(text,FN);root='#include "native-v18.h"\n'+text[a:b]+'\n'
    setter_source=(B/'conker/src/game_169510.c').read_text();a,b=function_span(setter_source,'func_1513F680');setter=setter_source[a:b].replace('void func_1513F680(','static void apply_state(',1);providers=P.replace('SETTER',setter)
    for n,s in(('native-v18.h',header()),('native-v18-root.c',root),('native-v18-providers.c',providers),('native-v18-driver.c',D)):(O/n).write_text(s)
    portable=list(dict.fromkeys(replace(c,fcsr=c.fcsr&~3)for c in cases()if not c.alias));rows=[]
    for c in portable:
        m=check(programs()[1],c);expected,calls,snaps,fcsr,valid=reference(m.initial,c);assert valid
        a=actor(c);initial=representation(bytes(m.initial[a+i]for i in range(352)));final=representation(bytes(expected[a+i]for i in range(352)))
        fields=[800+388*len(calls),c.seed,c.mode,read(m.initial,STEP),read(expected,STEP),read(m.initial,MARK),read(expected,MARK),len(calls),0,1,*c.integers,*c.floats,5,2,0,352,0,fcsr,0];assert len(fields)==24
        row=bytearray(struct.pack('<24I',*map(U,fields))+initial+final)
        for (target,args),(snapshot,_)in zip(calls,snaps):
            image,step,mark=snapshot;args=list(args)
            if target==TRANSITION:assert args[0]==a;args[0]=1
            prefix=[target,len(args),*args,*([0]*(5-len(args))),step,mark];assert len(prefix)==9
            row+=struct.pack('<9I',*map(U,prefix))+representation(image)
        assert len(row)==fields[0];rows.append(bytes(row))
    vectors=O/'native-vectors-v18.bin';assert not vectors.exists();vectors.write_bytes(struct.pack('<2I',0x3238334E,len(rows))+b''.join(rows))
    asm=O/'native-v18-vectors.s';asm.write_text('.section .rodata\n.balign 4\n.globl native_vectors\n.globl native_vectors_end\nnative_vectors:\n.incbin "'+vectors.as_posix()+'"\nnative_vectors_end:\n.section .note.GNU-stack,"",@progbits\n')
    wrong_period='''{ u32 previous = (u32)(s32)params->heightPeriod;
        delay = (u32)func_150ADA20();
        params->heightTimer = delay % previous; }'''
    cached_width='''{ f32 previousUpper = params->widthUpper;
        f32 previousLower = params->widthLower;
        f32 draw = func_150ADA68();
        params->widthTarget = draw * (previousUpper - previousLower) + previousLower; }'''
    controls={
      'wrong_tick':('(u32)D_800BE9E4','((u32)D_800BE9E4 + 1u)'),
      'wrong_height_choice':('& 3u','& 1u'),
      'wrong_extent_update':('*(f32 *)(actor + 0x2C) +=','*(f32 *)(actor + 0x2C) -='),
      'wrong_inclusive_span':('(u32)params->valueLower + 1u','(u32)params->valueLower + 2u'),
      'omit_transition':('        func_1513F680((struct171 *)actor, actor[0x70], params->nextKind, actor[0x72], actor[0x73]);','        ;'),
      'wrong_lifetime':('= 300;','= 100;'),
      'early_period_read':('''delay = (u32)func_150ADA20();
        params->heightTimer = delay % (u32)(s32)params->heightPeriod;''',wrong_period),
      'early_float_bounds':('params->widthTarget = func_150ADA68() * (params->widthUpper - params->widthLower) + params->widthLower;',cached_width),
      'wrong_result':('    return 1;','    return 0;'),
      'wrong_next_kind':('params->nextKind, actor[0x72]','actor[0x70], actor[0x72]')}
    results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fstrict-aliasing','-fsanitize=float-cast-overflow','-Werror=lto-type-mismatch']+(['-flto']if opt!='-O0'else[])
        for label,change in [('positive',None)]+list(controls.items()):
            selected=O/'native-v18-root.c'
            if change:
                before,after=change;assert before in root,label;selected=O/('native-v18-'+label+'.c');selected.write_text(root.replace(before,after))
            exe=O/('native-v18-'+opt[1:]+'-'+label+'.exe');cmd=flags+[str(selected),str(O/'native-v18-providers.c'),str(O/'native-v18-driver.c'),str(asm),'-o',str(exe)]
            q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(exe.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
            p=subprocess.run([str(exe)],capture_output=True,timeout=20);assert(p.returncode==0)==(label=='positive'),(opt,label,p.returncode);results.append(dict(profile=opt,label=label,exit=p.returncode))
    report=dict(passed=True,vectors=len(rows),native_positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],SDK32=True,translation_units=4,strict_aliasing_UBSan_float_cast_overflow_and_fatal_LTO_types=True,complete_actor_initial_final_and_helper_snapshots=True,actual_original_C_state_setter_executed=True,independent_guest_checked_vectors=True,global_alias_and_zero_divisors_excluded_from_native=True,native_rounding_mode_RNE=True,source_controls=len(controls),effective_control_runs=len(controls)*3,vector_bytes=vectors.stat().st_size,vector_SHA256=sha(vectors),results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
