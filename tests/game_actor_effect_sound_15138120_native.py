"""Typed SDK32 native source qualification; packet padding is not read."""
import hashlib,json,subprocess
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools.tests import game_actor_effect_sound_15138120_guest as g
def selected_body():
 text=(r.R/r.MANIFEST['source']).read_text()if r.LIVE else(r.O/'selected-source.c').read_text();a=text.index('typedef struct {\n    u8 ownerTag;');b=text.index('\ntypedef struct {',a+10)
 return text[a:b].rstrip()+'\n'
def main():
 source=selected_body().replace('extern u8 D_800A4058[], D_800A4068[];','')
 cases=[c for c in g.corpus()if not c.phase and not c.lazy and c.actor==g.ACTOR]
 rows=['{%d,%d,0x%Xu,0x%Xu,%d,{%s},0x%Xu,%d,%d}'%(c.type,c.category,c.attached,c.flags,c.tag,','.join('0x%Xu'%x for x in c.coordinates),c.outcome,c.mutation,c.seed)for c in cases]
 prefix=r'''typedef unsigned char u8;typedef signed char s8;typedef short s16;typedef unsigned short u16;typedef int s32;typedef unsigned int u32;typedef float f32;
typedef struct {u8 a[20];f32 xyz[3];u8 b[116];u32 flags;u8 c[360];} struct102;
typedef struct {u32 type,category,attached,flags,tag,xyz[3],outcome,mutation,seed;} Case;
static const Case cases[]={ROWS};
static u8 D_800A3FD8[384];
#define D_800A4058 (D_800A3FD8+128)
#define D_800A4068 (D_800A3FD8+144)
static struct102 actor,expected;
static const Case *current;
static u32 calls,bad,mark,hash;
static f32 fl(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 ub(f32 x){union{u32 u;f32 f;}v;v.f=x;return v.u;}
s32 func_1000EBC4(void *p,s32 a,s32 b,s32 c){return p!=0||a||b||c;}
u16 func_1000FA64(u16,s16,s16,s16,s32,u16,s16,s32,void*,s32,s32,s32);
void *func_15134DAC(s32,s32);
static void effect(void){u32 i;u8 *p=(u8*)&actor;mark=++calls;hash=hash*33+calls;
 if(current->mutation&1){p[59]^=85;actor.flags^=14;for(i=0;i<3;i++)actor.xyz[i]=(f32)(i+10+calls);D_800A3FD8[current->type*16+14]=2;}}
__attribute__((noipa)) u16 func_1000FA64(u16 id,s16 x,s16 y,s16 z,s32 gain,u16 outer,s16 inner,s32 callback,void *cookie,s32 a,s32 b,s32 c){
 if(calls||id!=0x4fe||x!=(s16)(s32)fl(current->xyz[0])||y!=(s16)(s32)fl(current->xyz[1])||z!=(s16)(s32)fl(current->xyz[2])||gain!=24000||outer!=600||inner!=300||(u32)callback!=(u32)func_1000EBC4||(u32)cookie!=120||a||b||c)bad=1;
 effect();return(u16)current->outcome;}
'''.replace('ROWS',','.join(rows))
 suffix=r'''
__attribute__((noipa)) void *func_15134DAC(s32 value,s32 extra){ActorSoundEffect161520 *p=(ActorSoundEffect161520*)value;u32 i;
 s16 lifetime=(current->type==8||current->type==9)?((current->flags&14)?120:240):600;
 if(calls!=1||extra||p->ownerTag!=current->tag||p->owner!=(u8*)&actor||p->attachment!=((current->attached&255)?12:1)||p->mode!=2||p->activeFrames!=40||p->restartDelay!=16||p->lifetime!=lifetime||p->soundHandle!=(s16)current->outcome||p->startCallback!=5||p->transformCallback!=(current->category?6:5)||p->updateCallback!=-1||ub(p->rate)!=0x3f800000||p->flags||p->finishCallback!=-1)bad=1;
 for(i=0;i<6;i++)if(ub(p->parameters[i])!=(i==4?0x41a00000u:0))bad=1;
 effect();p->ownerTag^=1;p->soundHandle=-123;return &actor;}
static void(*volatile invoke)(struct102*,s32,u8)=func_15138120;
int run(void){u32 i,j,k,active;u8 *a=(u8*)&actor,*e=(u8*)&expected;
 if(sizeof(void*)!=4||sizeof(struct102)!=512||__builtin_offsetof(struct102,flags)!=148||sizeof(ActorSoundEffect161520)!=60||__builtin_offsetof(ActorSoundEffect161520,soundHandle)!=44||__builtin_offsetof(ActorSoundEffect161520,rate)!=52)return 9;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  current=&cases[i];for(j=0;j<512;j++)a[j]=(u8)(j*29+current->seed*11+90);
  for(j=0;j<384;j++)D_800A3FD8[j]=(u8)(j*19+current->seed*13+77);
  for(j=0;j<3;j++)actor.xyz[j]=fl(current->xyz[j]);actor.flags=current->flags;a[59]=(u8)current->tag;
  D_800A3FD8[current->type*16+14]=(u8)current->category;for(j=0;j<512;j++)e[j]=a[j];
  active=current->category!=2;
  if(active&&(current->mutation&1)){for(k=1;k<=2;k++){e[59]^=85;expected.flags^=14;for(j=0;j<3;j++)expected.xyz[j]=(f32)(j+10+k);}}
  calls=bad=mark=hash=0;invoke(&actor,(s32)current->type,(u8)current->attached);
  if(bad||calls!=(active?2u:0u)||mark!=(active?2u:0u)||hash!=(active?35u:0u))return 19;
  for(j=0;j<512;j++)if(a[j]!=e[j])return 20;
  if(D_800A3FD8[current->type*16+14]!=(active&&(current->mutation&1)?2:current->category))return 21;
 }
 return 0;}
void _start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
 controls={'wrong-category-gate':source.replace('category == 2','category == 3'),'wrong-attachment':source.replace('packet.attachment = 12','packet.attachment = 11'),'wrong-lifetime-mask':source.replace('& 0xE','& 0xC'),'wrong-constant-lifetime':source.replace('packet.lifetime = 600','packet.lifetime = 601'),'wrong-coordinate':source.replace('actor + 0x1C','actor + 0x18'),'wrong-sound-handle':source.replace('packet.soundHandle = func_1000FA64','packet.soundHandle = 1 + func_1000FA64'),'wrong-transform':source.replace('packet.transformCallback = 6','packet.transformCallback = 7')}
 assert all(v!=source for v in controls.values());results=[]
 for opt,label,body in[(o,'selected',source)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(prefix+body+suffix);binary=p.with_suffix('')
  command=['cc','-m32','-'+opt,'-std=c11','-msse2','-mfpmath=sse','-mstackrealign','-fexcess-precision=standard','-fno-builtin','-fstrict-aliasing','-ffp-contract=off','-ffreestanding','-static','-fno-stack-protector','-fno-pie','-no-pie','-nostdlib','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-Wno-unused-parameter','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,-e,_start','-o',str(binary),str(p)]
  q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=30)
  assert q.returncode==(0 if label=='selected'else 19),(label,opt,q.returncode,q.stderr)
  results.append(dict(label=label,profile=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,profiles=['O0','O2','O3'],typed_actor_and_60byte_packet=True,all48_initialized_bytes_qualified=True,uninitialized_padding_not_read=True,strict_aliasing=True,trapping_UBSan=True,negative_controls=7,results=results,fixture_SHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_installed=False,matching_credit=0)
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
from pathlib import Path
if __name__=='__main__':main()
