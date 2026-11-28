"""Actual SDK32 C, finite binary32 reference and explicit modulo counter checks."""
from pathlib import Path
from tools.experiments import game_secondary_angle_motion_150ea944_packet as target_packet
import hashlib,itertools,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
bits=lambda v:struct.unpack('>I',struct.pack('>f',v))[0]
real=lambda v:struct.unpack('>f',struct.pack('>I',v))[0]
F=lambda v:real(bits(v))
def rows():
 out=[]
 for flags,ticks,life,angle in itertools.product((0,1,2,3,255),(0,1,2,0xffffffff,0x80000000,0x7fffffff,0x40000000),(0,1,4,5,255),(-720.,-1.,-0.,0.,359.5,360.,360.5,720.)):
  i=len(out);vel=(-32768,-1,0,1,32767);vx,vy,vz=(vel[(i+j)%5]for j in range(3));acc=(0,1,0xffffffff,0x80000000,0x7fffffff)[i%5];total=U(i*0x1020305+0x87654321)
  old=(F(angle),F(-angle),F(angle+.5));rates=(.5,-1.,1.);xyz=(-32768,1,32767);dead=(0,1,255)[i%3]
  angles=old;px,py,pz=xyz;newvy=vy;newtotal=total;newlife=life;newdead=dead
  if flags&3==3:
   dt=F(float(S(ticks)));ans=[]
   for a,v in zip(old,rates):
    a=F(a+F(v*dt))
    if a<0.:a=F(a+360.)
    elif a>=360.:a=F(a-360.)
    ans.append(a)
   angles=tuple(ans);newvy=H(U(vy)-U(acc*ticks));px=H(U(xyz[0])+U(vx*ticks));newtotal=U(total+U(newvy*ticks));py=H(S(newtotal)>>3);pz=H(U(xyz[2])+U(vz*ticks))
   remaining=S(life-U(ticks<<2))
   if remaining>0:newlife=remaining&255
   else:newdead=1
  out.append(tuple(map(U,(flags,ticks,life,dead,acc,total,vx,vy,vz,*xyz,*map(bits,old),*map(bits,rates),newvy,newtotal,px,py,pz,newlife,newdead,*map(bits,angles),i&255))))
 return out
def main():
 target_packet.prepare()
 src=target_packet.MANIFEST['selected_source'];a,z=function_span(src,'func_150EA944');body='extern s32 D_800BE9E4;\n'+src[a:z]
 header='''#include <ultra64.h>
typedef struct{u32 flags,ticks,life,dead,acc,total,vx,vy,vz,x,y,z,ax,ay,az,rx,ry,rz,wvy,wtotal,wx,wy,wz,wlife,wdead,wax,way,waz,seed;}Case;
void func_150EA944(u8*);void setup(const Case*);u8*argument(void);u32 finish(void);
'''
 provider='''#include "native-angle-motion.h"
typedef struct{f32 angles[3];u8 opaqueC[4];s16 xyz[3];u8 opaque16[0x26];s32 acc;u8 opaque40[0x1a];s16 velocity[3];f32 rates[3];u8 opaque6c[2];u8 dead;u8 opaque6f[4];u8 flags;u8 opaque74[8];u32 total;u8 opaque80[10];u8 life;u8 opaque8b[0x15];}Effect;
typedef char Layout[(sizeof(Effect)==0xa0&&__builtin_offsetof(Effect,velocity)==0x5a&&__builtin_offsetof(Effect,life)==0x8a)?1:-1];
s32 D_800BE9E4;static Effect effect,expected;static u32 oldTick;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
__attribute__((noipa))void setup(const Case*c){u32 i;for(i=0;i<sizeof(effect);i++)((u8*)&effect)[i]=(u8)(i*29+c->seed*13+0x5a);
 effect.flags=(u8)c->flags;effect.life=(u8)c->life;effect.dead=(u8)c->dead;effect.acc=(s32)c->acc;effect.total=c->total;
 effect.velocity[0]=(s16)c->vx;effect.velocity[1]=(s16)c->vy;effect.velocity[2]=(s16)c->vz;effect.xyz[0]=(s16)c->x;effect.xyz[1]=(s16)c->y;effect.xyz[2]=(s16)c->z;
 effect.angles[0]=real(c->ax);effect.angles[1]=real(c->ay);effect.angles[2]=real(c->az);effect.rates[0]=real(c->rx);effect.rates[1]=real(c->ry);effect.rates[2]=real(c->rz);
 D_800BE9E4=(s32)c->ticks;oldTick=c->ticks;for(i=0;i<sizeof(effect);i++)((u8*)&expected)[i]=((u8*)&effect)[i];
 expected.velocity[1]=(s16)c->wvy;expected.total=c->wtotal;expected.xyz[0]=(s16)c->wx;expected.xyz[1]=(s16)c->wy;expected.xyz[2]=(s16)c->wz;expected.life=(u8)c->wlife;expected.dead=(u8)c->wdead;
 expected.angles[0]=real(c->wax);expected.angles[1]=real(c->way);expected.angles[2]=real(c->waz);}
__attribute__((noipa))u8*argument(void){return(u8*)&effect;}
__attribute__((noipa))u32 finish(void){u32 i;for(i=0;i<sizeof(effect);i++)if(((u8*)&effect)[i]!=((u8*)&expected)[i])return i+1;return (u32)D_800BE9E4!=oldTick;}
'''
 cases=rows();harness='#include "native-angle-motion.h"\nstatic const Case cases[]={'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in cases)+'};\n'+'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);func_150EA944(argument());if(finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 (O/'native-angle-motion.h').write_text(header);(O/'native-provider.c').write_text(provider);(O/'native-harness.c').write_text(harness)
 def run(label,text,opt,wanted):
  p=O/(label+'.c');p.write_text('#include "native-angle-motion.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(p),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+v[1:],body,v,0)for v in('-O0','-O2','-O3')]
 controls={'wrong-gate':body.replace('== 3','== 1'),'wrong-upper':body.replace('>= 360.0f','> 360.0f'),'wrong-lower':body.replace('< 0.0f','<= 0.0f'),
  'unsigned-float-ticks':body.replace('(f32)D_800BE9E4','(f32)(u32)D_800BE9E4'),'wrong-Y-shift':body.replace('>> 3','>> 2'),'wrong-life-rate':body.replace('<< 2','<< 1'),
  'unsigned-Y-velocity':body.replace('(u32)*(s16 *)(effect + 0x5C) *','(u32)*(u16 *)(effect + 0x5C) *')}
 results=[]
 for label,text in controls.items():assert text!=body;results.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=len(cases),profiles=profiles,effective_controls=results,SDK32_layout=True,strict_aliasing_trapping_UBSan_LTO_types=True,all160_bytes_checked=True,global_tick_unchanged=True,finite_binary32_domain=True,signed_zero_and_single_wrap_boundaries=True,source_sha256=hashlib.sha256(src.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
