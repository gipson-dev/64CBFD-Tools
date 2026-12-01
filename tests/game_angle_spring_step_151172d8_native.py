from tools.experiments import game_angle_spring_step_151172d8_packet as target_packet
"""SDK32 declared actor subobjects; expectations checked against the retail ISA."""
import hashlib,json,re,subprocess
from tools.experiments import game_angle_spring_step_151172d8_compile as r
from tools.tests import game_angle_spring_step_151172d8_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

def function(text,name,kind='f32'):
    hit=re.search(r'^'+kind+r'\s+'+name+r'\([^;]*?\)\s*\{',text,re.M);assert hit,name
    return text[hit.start():text.index('\n}',hit.end())+2]
HEADER=r'''#include <ultra64.h>
#include "structs.h"
typedef struct {s16 soundId;u8 retained02[10];} AngleSpringSound151172D8;
AngleSpringSound151172D8 D_80089260[8];
s32 D_800BE9E4;
f32 D_800A2FD8;
typedef struct {
 f32 angles[3];u8 pad0C[4];s16 position[3];u8 pad16[38];u32 control;
 u8 pad40[52];u16 handle;u8 pad76[6];f32 damping,acceleration,velocity;
} Actor;
typedef char ABI[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(Actor)==0x88&&sizeof(AngleSpringSound151172D8)==12&&__builtin_offsetof(Actor,control)==0x3C&&__builtin_offsetof(Actor,handle)==0x74&&__builtin_offsetof(Actor,velocity)==0x84&&((s32)0x80000000u>>22)==-512)?1:-1];
typedef struct {u32 address,n,a[12];} Call;
typedef struct {s32 target,group,sound;u32 angle,velocity,damping,acceleration; s32 time;u32 epsilon,handle,mutation,seed;u32 result,out[8],outEpsilon,outTime,outSound;u32 calls;Call call[4];} Row;
static Actor actor,wanted;
static const Row *item;
static u32 error,callIndex,stage;
static u32 word(f32 f){u32 n;__builtin_memcpy(&n,&f,4);return n;}
static f32 floating(u32 n){f32 f;__builtin_memcpy(&f,&n,4);return f;}
static void observe(u32 t,const u32 *a,u32 n){
 const Call *p;u32 i,w;if(callIndex>=item->calls){error=1;return;}p=&item->call[callIndex++];
 if(p->address!=t||p->n!=n){error=2;return;}
 for(i=0;i<n;i++){w=p->a[i];if((t==0x15114D24u&&i==0)||(t==0x1000FA64u&&i==8))w=(u32)&actor;if(a[i]!=w)error=3;}
}
static void effects(void){u32 i;
 if(item->mutation&1){actor.control=0x7FFFFFFFu;actor.damping=-.5f;actor.acceleration=.25f;actor.velocity=99.0f;
  for(i=0;i<3;i++)actor.angles[i]=(f32)(80+i+stage);
  D_800BE9E4=(stage&1)?2:-1;D_800A2FD8=.5f;D_80089260[item->group].soundId=0;}
 if(item->mutation&2){actor.position[0]=(s16)(0xFFFFu+stage);actor.position[1]=(s16)(0x8000u+stage);actor.position[2]=(s16)(0x1234u+stage);}
 stage++;
}
static u32 audio(u32 t,const u32 *a,u32 n){observe(t,a,n);effects();return 0xABCD0000u|((0x3579+item->seed)&65535);}
s32 func_15114D24(u8 *p,s32 id,s32 volume,s16 pitch,s16 range,s32 flags){
 Actor *v=(Actor*)p;u32 a[12]={(u32)p,(u32)id,(u32)volume,(u32)(s32)pitch,(u32)(s32)range,(u32)flags};u16 old=v->handle;
 observe(0x15114D24u,a,6);if(p!=(u8*)&actor||flags)error=4;
 if(id==-1){if(old){a[0]=old;audio(0x100111C8u,a,1);v->handle=0;}}
 else{
  if(old){a[0]=old;audio(0x1001123Cu,a,1);}
  a[0]=(u16)id;a[1]=(u32)(s32)v->position[0];a[2]=(u32)(s32)v->position[1];a[3]=(u32)(s32)v->position[2];
  a[4]=(u32)volume;a[5]=(u32)(s32)range;a[6]=(u32)(s32)pitch;a[7]=0x15114CC4u;a[8]=(u32)p;a[9]=a[10]=a[11]=0;
  v->handle=(u16)audio(0x1000FA64u,a,12);
 }
 return 0; /* The target ignores the helper's unqualified integer result. */
}
f32 fabsf(f32 value){return __builtin_fabsf(value);}
'''
HARNESS=r'''
static int equal(const void *a,const void *b,u32 n){const u8 *x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
int run(void){u32 k,i;f32 answer;
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  item=&rows[k];for(i=0;i<sizeof(actor);i++)((u8*)&actor)[i]=(u8)(i*29+item->seed*37+91);
  for(i=0;i<3;i++)actor.angles[i]=floating(item->angle);
  actor.position[0]=(s16)0x8001u;actor.position[1]=32767;actor.position[2]=-1;
  actor.control=((u32)item->group<<10)|((u32)item->target&1023);actor.handle=(u16)item->handle;
  actor.damping=floating(item->damping);actor.acceleration=floating(item->acceleration);actor.velocity=floating(item->velocity);
  for(i=0;i<sizeof(D_80089260);i++)((u8*)D_80089260)[i]=(u8)(i*29+item->seed*37+91);
  D_80089260[item->group].soundId=(s16)item->sound;
  D_800BE9E4=item->time;D_800A2FD8=floating(item->epsilon);wanted=actor;
  wanted.angles[0]=floating(item->out[0]);wanted.angles[1]=floating(item->out[1]);wanted.angles[2]=floating(item->out[2]);
  wanted.control=item->out[3];wanted.handle=(u16)item->out[4];wanted.damping=floating(item->out[5]);wanted.acceleration=floating(item->out[6]);wanted.velocity=floating(item->out[7]);
  /* Position effects occur once for each nested audio API call. */
  if((item->mutation&2)&&item->calls>1){u32 n=0;for(i=0;i<item->calls;i++)if(item->call[i].address!=0x15114D24u&&item->call[i].address!=0x15048A70u)n++;
   if(n){wanted.position[0]=(s16)(0xFFFFu+n-1);wanted.position[1]=(s16)(0x8000u+n-1);wanted.position[2]=(s16)(0x1234u+n-1);}}
  error=callIndex=stage=0;answer=func_151172D8((u8*)&actor,floating(item->angle));
  if(error||callIndex!=item->calls)return 1;
  if(word(answer)!=item->result||!equal(&actor,&wanted,sizeof(actor)))return 2;
  if(word(D_800A2FD8)!=item->outEpsilon||(u32)D_800BE9E4!=item->outTime||(u16)D_80089260[item->group].soundId!=item->outSound)return 3;
 }
 return 0;
}
'''
def main():
    target_packet.prepare()
    guest=json.loads((r.O/'replay-guest-screen.json').read_bytes());assert guest['all_CFG_reachable_words_reached']and len(guest['controls'])==5
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();body=function(text,r.FN);helper=(r.O/'actual-angle-helper.c').read_text().strip();selected=[]
    images,code=g.load()
    for c in g.cases():
        if not 0<=c.group<8:continue
        expected,calls,result=g.reference(g.fixture(c),c)
        model=g.Oracle(images[0],g.fixture(c),c,connected=code).run()
        assert model.f[0]==result and g.public(model.memory)==g.public(expected)and model.calls==calls
        values=[c.target,c.group,c.sound,c.angle,c.velocity,c.damping,c.acceleration,c.timestep,c.epsilon,c.handle,c.mutation,c.seed,result]
        row='{'+','.join(str(v)if i in(0,1,2,7)else '0x%Xu'%g.u32(v)for i,v in enumerate(values))+',{'
        out=[g.get(expected,g.ACTOR+off,2 if off==0x74 else 4)for off in(0,4,8,0x3C,0x74,0x7C,0x80,0x84)]
        row+=','.join('0x%Xu'%v for v in out)+'},'+','.join('0x%Xu'%g.get(expected,p,n)for p,n in((g.EPS,4),(g.TIME,4),(g.TABLE+c.group*12,2)))+','+str(len(calls))+',{'
        assert len(calls)<=4
        row+=','.join('{0x%Xu,%d,{%s}}'%(t,len(a),','.join('0x%Xu'%v for v in a))for t,a in calls)+'}}';selected.append(row)
    rows='static const Row rows[]={\n'+',\n'.join(selected)+'\n};\n'
    angle=helper.replace('func_15048A70','actual_angle_helper')+r'''
f32 func_15048A70(f32 current,f32 target){u32 a[]={word(current),word(target)};observe(0x15048A70u,a,2);return actual_angle_helper(current,target);}
'''
    variants=[('selected-'+opt[1:],body,HEADER,opt,True)for opt in('-O0','-O2','-O3')]
    for name,old,new in[
        ('wrong-target-width','<< 22) >> 22','<< 21) >> 21'),
        ('wrong-group-shift','selector >>= 10','selector >>= 9'),
        ('wrong-sound-volume','selector, 24000, 200','selector, 23999, 200'),
        ('wrong-signed-error','if (difference > 0.0f)','if (difference < 0.0f)'),
        ('wrong-damping','velocity *= damping','velocity *= damping + 1.0f'),
        ('wrong-wrap-boundary','angle >= 360.0f','angle > 360.0f'),
        ('wrong-settle-strictness','fabsf(difference) < acceleration','fabsf(difference) <= acceleration'),
        ('stale-timestep','(f32)D_800BE9E4','1.0f'),
    ]:
        assert body.count(old)==1,(name,old);variants.append((name,body.replace(old,new),HEADER,'-O2',False))
    stale=body.replace('magnitude * acceleration','magnitude * *(f32 *)(actor + 0x80)');assert stale!=body
    variants.append(('reload-acceleration-after-audio',stale,HEADER,'-O2',False))
    # A typed native array has its declared stride, so qualify the retail stride
    # by addressing through bytes and retaining the actual 12-byte object type.
    variants.append(('wrong-table-stride',body.replace('D_80089260[selector].soundId','*(s16 *)((u8 *)D_80089260 + selector * 10)'),HEADER,'-O2',False))
    results=[]
    for name,b,h,opt,valid in variants:
        path=r.O/('replay-native-'+name+'.c');exe=path.with_suffix('');path.write_text(h+'\n'+angle+'\n'+b+'\n'+rows+'\n'+HARNESS+'\n'+START)
        # The minimal freestanding _start predates the SysV SSE stack contract.
        # Realign native test frames; do not weaken aliasing/UB/arithmetic checks.
        command=native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(path)]
        p=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+name+'.compile.log')).write_text(p.stdout+p.stderr)
        assert p.returncode==0 and not(p.stdout or p.stderr),(name,p.stderr)
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert(q.returncode==0)==valid and q.returncode in(0,1,2,3,-4),(name,q.returncode,q.stderr)
        results.append(dict(name=name,profile=opt,expected_pass=valid,exit=q.returncode))
    result=dict(function=r.FN,cases_per_profile=len(selected),executions=len(selected)*3,profiles=3,effective_source_controls=10,actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),actual_C_angle_helper_SHA256=hashlib.sha256(helper.encode()).hexdigest(),actual_C_angle_helper_connected=True,sound_helper='Typed bounded provider; original 120-word helper is executed separately by the guest gate',all136_actor_bytes_compared=True,declared_f32_u32_s16_subobjects=True,SDK32_o32_width_and_layout_assertions=True,UBSan_strict_aliasing_no_inline=True,all_native_expectations_rechecked_against_original_ISA=True,all_expected_call_arguments_and_order_checked=True,results=results,source_installed=target_packet.installed(),matching_credit=0,scope='Finite normal-or-zero arithmetic and defined native objects; guest-only negative table indices and private frames are excluded from the native domain')
    (r.O/'replay-native-screen.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
    return result
