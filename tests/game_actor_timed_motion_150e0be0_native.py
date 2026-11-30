from tools.experiments import game_actor_timed_motion_150e0be0_packet as target_packet
"""Actual SDK32 source with independently predicted calls and typed fields."""
import json,subprocess
from dataclasses import replace
from tools.tests import game_actor_timed_motion_150e0be0_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True);live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else (O/'qualified-source.c').read_text();start=live.index('void func_150E0BE0(');body=live[start:live.index('\n}',start)+2];source=(O/'types.c').read_text()+'\n'+body.replace('func_150E0BE0(','subject(')
 rows=[]
 def norm(s):
  s=list(s);s[8]=int(bool(s[8]));s[-2]={g.OTHER:1,g.POOL:2,g.ACTOR:3}[s[-2]];return s
 for old in g.cases():
  if old.pattern>1:continue
  c=replace(old,alias=0,rm=0);mem,calls,obs,ops,csr=g.reference(g.fixture(c),c);initial=g.fixture(c)
  inp=[c.triggered,c.timer,c.tick,c.variant,c.mode,c.stunned,c.heading,c.desired,c.facing,c.pool_heading,c.collision,c.mutation,*g.positions(c)]
  out=norm(g.snapshot(mem,c))+[g.read(mem,g.ACTOR+off)for off in (0x14,0x2C,0x1C,0x34)]
  inputs=norm(g.snapshot(initial,c));record=lambda xs:'{'+','.join('0x%xu'%v for v in xs)+'}'
  events=[]
  for (t,args),s in zip(calls,obs):events.append('{'+str(list(g.COUNTS).index(t))+','+record([0 if x==g.ACTOR else x for x in args]+[0]*(3-len(args)))+','+record(norm(s))+'}')
  rows.append('{'+record(inp)+','+record(inputs)+','+record(out)+','+str(len(calls))+',{'+','.join(events)+'}}')
 text=r'''#include <ultra64.h>
SOURCE
#define OFF(T,F) __builtin_offsetof(T,F)
typedef union {u32 u;f32 f;} Bits;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(TimedMotionActor)==0x32C,"SDK32 actor");
_Static_assert(OFF(TimedMotionActor,x)==0x14&&OFF(TimedMotionActor,previousX)==0x2C&&OFF(TimedMotionActor,rotationY)==0x40,"positions");
_Static_assert(OFF(TimedMotionActor,heading)==0x76&&OFF(TimedMotionActor,desiredHeading)==0x78&&OFF(TimedMotionActor,facing)==0x7A,"angles");
_Static_assert(OFF(TimedMotionActor,counter80)==0x80&&OFF(TimedMotionActor,timer)==0x83&&OFF(TimedMotionActor,triggered)==0x87&&OFF(TimedMotionActor,statusB0)==0xB0,"bytes");
_Static_assert(OFF(TimedMotionActor,deltaX)==0xBC&&OFF(TimedMotionActor,stunned)==0x104&&OFF(TimedMotionActor,deltaZ)==0x148,"movement");
_Static_assert(OFF(TimedMotionActor,state)==0x218&&OFF(TimedMotionActor,mode)==0x232&&OFF(TimedMotionActor,variant)==0x251,"state");
static struct Row {u32 in[16],initial[16],out[20],count;struct Event{u32 target,args[3],snapshot[16];}event[7];}const rows[]={ROWS};
static struct Row const*current;static u32 calls,error;
static TimedMotionActor a,other;
u8 D_800BE9A0,D_800CC2D0[0x32C];u16 D_800CC346;u32 D_800D1580;TimedMotionActor*D_800D154C;
static f32 fl(u32 x){Bits b;b.u=x;return b.f;}static u32 ub(f32 x){Bits b;b.f=x;return b.u;}
static void snapshot(u32*s){u32 v[16]={a.counter80,a.timer,a.triggered,(u8)a.statusB0,a.heading,a.desiredHeading,a.facing,a.stunned,a.state!=0,a.mode,a.variant,ub(a.rotationY),ub(a.deltaX),ub(a.deltaZ),D_800D154C==&other?1u:D_800D154C==(TimedMotionActor*)D_800CC2D0?2u:3u,D_800D1580};u32 i;for(i=0;i<16;i++)s[i]=v[i];}
static void event(u32 t,TimedMotionActor*p,u32 b,u32 c){u32 i,s[16];struct Event const*e;if(calls>=current->count){error=1;return;}e=&current->event[calls++];if(e->target!=t||(p&&p!=&a)||e->args[0]!=0||e->args[1]!=b||e->args[2]!=c)error=1;snapshot(s);for(i=0;i<16;i++)if(s[i]!=e->snapshot[i])error=1;
 if(!current->in[11])return;
 if(t==0){D_800D154C=&other;a.timer=255;a.mode=4;a.heading=0xABCD;}
 else if(t==1){a.stunned=current->in[5]?0:1;a.facing=0xC000;a.desiredHeading=0x1357;}
 else if(t==2||t==3){a.facing=0x4000;a.x=-12.5f;}
 else if(t==4){a.x=1.125f;a.previousX=-4.25f;a.z=9.5f;a.previousZ=3.25f;}
 else if(t==5){a.x=999.0f;a.deltaX=-2.0f;}}
void func_1506E8D8(void){event(0,0,0,0);}u8 func_150599C8(TimedMotionActor*p,u8 b,u16 c){event(1,p,b,c);return 200;}
s32 func_15056B08(TimedMotionActor*p){event(2,p,0,0);return 0x1234;}void func_150585F0(TimedMotionActor*p,f32 b){event(3,p,ub(b),0);}
void func_15059140(TimedMotionActor*p){event(4,p,0,0);}s32 func_150535F4(TimedMotionActor*p){event(5,p,0,0);return current->in[10];}s32 func_1502178C(TimedMotionActor*p,s32 b,s32 c){event(6,p,b,c);return 17;}
static int run(void){u32 i,j,s[16];for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){u32 const*v;current=rows+i;v=current->in;calls=error=0;
 a.triggered=v[0];a.timer=v[1];D_800BE9A0=v[2];a.variant=v[3];a.mode=v[4];a.stunned=v[5];a.heading=v[6];a.desiredHeading=v[7];a.facing=v[8];D_800CC346=v[9];a.x=fl(v[12]);a.previousX=fl(v[13]);a.z=fl(v[14]);a.previousZ=fl(v[15]);
 a.counter80=current->initial[0];a.statusB0=current->initial[3];a.state=&other;a.rotationY=fl(current->initial[11]);a.deltaX=fl(current->initial[12]);a.deltaZ=fl(current->initial[13]);D_800D154C=&other;D_800D1580=0x12345678;
 subject(&a);if(error||calls!=current->count)return 1;snapshot(s);for(j=0;j<16;j++)if(s[j]!=current->out[j])return 1;{u32 pos[4]={ub(a.x),ub(a.previousX),ub(a.z),ub(a.previousZ)};for(j=0;j<4;j++)if(pos[j]!=current->out[16+j])return 1;}
 }return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows))
 def run(src,label,opt):
  p=root/(label+'.c');p.write_text(src);exe=root/label;args=native_command(opt)+['-fno-inline','-fstrict-aliasing','-fsanitize=float-cast-overflow',str(p),'-o',str(exe)];q=subprocess.run(args,cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return subprocess.run([str(exe)],capture_output=True,timeout=20)
 profiles={}
 for opt in ('-O0','-O2','-O3'):
  p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stderr);profiles[opt]=len(rows)
 controls={'timer-limit':('timer < 100','timer < 99'),'emitter-threshold':('timer >= 61','timer >= 62'),'variant-exclusion':('variant != 3','variant != 2'),'angle-bias':('0x4000','0x4001'),'delta-output':('actor->deltaX = actor->x','actor->deltaZ = actor->x'),'fallback-sentinel':('actor, 0, -1','actor, 0, 0')}
 for label,(a,b)in controls.items():
  assert source.count(a)==1;bad=source.replace(a,b);p=run(text.replace(source,bad),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
 receipt=dict(cases=len(rows),executions=len(rows)*3,profiles=profiles,SDK32_actual_C_typed_fields=True,all_actor_offsets_and_size_asserted=True,UBSan_float_cast_strict_alias_no_inline=True,effective_controls=list(controls),opaque_seven_provider_contracts=True,physical_guest_alias_and_FCSR_excluded=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
