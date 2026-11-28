"""Independent ring/proximity model, native SDK32 C and complete guest body."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
from dataclasses import dataclass,replace
from collections import Counter
import itertools,json,math,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
FN='func_151987CC';ENTRY=0x151987cc;ACTORS=0x800cc2d0;END=0x800d121c;COEF=0x800a8adc
u32=lambda n:n&0xffffffff
s8=lambda n:((n&255)^128)-128
s16=lambda n:((n&65535)^32768)-32768
def mul(a,b):return bits(floating(a)*floating(b))
def add(a,b):return bits(floating(a)+floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
def div(a,b):
 x,y=floating(a),floating(b)
 if y:return bits(x/y)
 return bits(math.nan if x==0 or math.isnan(x) else math.copysign(math.inf,x*math.copysign(1.,y)))
@dataclass(frozen=True)
class Case:
 cap:int=4;head:int=0;tail:int=3;count:int=3;width:int=0;height:int=1;offset:int=0
 separation:int=0x42480000;active:int=1;blocked:int=0;identity:int=255;seed:int=0;phase:int=0;realm:int=0
def owner(c):return (0x30000,0x80040000,0xfffc8000)[c.realm]
def active(c,i):return bool(c.active==3 or(c.active==1 and i==0)or(c.active==2 and i==24)or(c.active==4 and i%2==0))
def fixture(c):
 a=owner(c);p=0x50000;records=0x60000;m={}
 for base,n in((STACK+c.phase-1024,1536),(a,160),(p,144),(records,c.cap*36),(ACTORS,26*812),(COEF,4)):
  m.update({u32(base+i):(i*17+c.seed*13+0x5a)&255 for i in range(n)})
 put(m,a+0x94,records);put(m,a+0x98,p);put(m,p,END);m[a+0x25]=c.cap;m[a+0x2c]=c.count;m[a+0x2d]=c.head;m[a+0x2e]=c.tail
 put(m,COEF,0x451c4000);m[END+0x3b]=c.identity
 for i in range(25):
  at=ACTORS+i*812;put(m,at,int(active(c,i)));m[at+0x65]=255 if c.blocked==2 or(c.blocked==1 and i%3==0)else 0;m[at+0x3b]=(c.seed+i*7)&255
  for off,v in((0x14,0.),(0x18,(i%3)*.25),(0x1c,(i%2)*.5)):put(m,at+off,bits(v))
  for off,v in((0xe4,c.width),(0xe6,c.height),(0xe8,c.offset)):put(m,at+off,v,2)
 for i in range(c.cap):
  for axis,v in enumerate((mul(c.separation,bits(float(i%3-1))),0,0)):put(m,records+i*36+axis*4,v)
 return m
def reference(initial,c):
 m=dict(initial);a=owner(c);p=read(m,a+0x98);records=read(m,a+0x94)
 for i in range(25):
  actor=ACTORS+i*812
  if not read(m,actor)or m[actor+0x65]or m[actor+0x3b]==m[read(m,p)+0x3b]:continue
  cursor=s8(m[a+0x2e]);steps=0
  while cursor!=s8(m[a+0x2d]):
   cursor-=1
   if cursor<0:cursor=m[a+0x25]-1
   steps+=1;assert steps<=c.cap+1,('ring bound',c)
   at=records+cursor*36;width=bits(float(s16(read(m,actor+0xe4,2))));height=bits(float(s16(read(m,actor+0xe6,2))))
   x=sub(read(m,at),read(m,actor+0x14));z=sub(read(m,at+8),read(m,actor+0x1c))
   y=sub(read(m,at+4),add(read(m,actor+0x18),bits(float(s16(read(m,actor+0xe8,2))))))
   y=mul(y,mul(add(bits(1.),div(width,height)),bits(.5)))
   distance=add(add(mul(x,x),mul(y,y)),mul(z,z));radius=add(mul(width,width),0x451c4000)
   if floating(distance)<floating(radius):
    retired=0
    while cursor!=s8(m[a+0x2d]):
     m[a+0x2d]=(s8(m[a+0x2d])+1)&255
     if m[a+0x25]==s8(m[a+0x2d]):m[a+0x2d]=0
     m[a+0x2c]=(s8(m[a+0x2c])-1)&255;retired+=1;assert retired<=c.cap
 return m
def corpus():
 rows=[]
 for cap in(1,2,4,7):
  for width,height,offset,sep,flags in itertools.product((-32768,-1,0,1,32767),(-1,0,1),(-32768,-1,0,32767),(0,0x4247ffff,0x42480000,0x42480001),(0,1,2,3)):
   head=(width+offset)%cap;rows.append(Case(cap=cap,head=head,tail=(head+cap-1)%cap,count=(width*7+flags)&255,width=width,height=height,offset=offset,separation=sep,active=flags,blocked=(flags+width)%3,identity=255,seed=(width+offset)&255))
 for cap in(31,127):
  for head,count,sep in itertools.product((0,cap-1),(0,127,128,255),(0,0x42480000)):
   rows.append(Case(cap=cap,head=head,tail=(head+cap-1)%cap,count=count,separation=sep,active=1))
 for byte in range(256):rows.append(Case(count=byte,width=10,height=10,offset=0,separation=0,seed=byte,identity=(byte if byte&1 else 255)))
 return rows
def public(m,c):return {a:v for a,v in m.items()if not STACK+c.phase-1024<=a<STACK+c.phase+512}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,entry=ENTRY,connected=None):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(owner(c),),connected=connected)
  self.f[:]=[u32(0x87654321+i*0x10203+c.seed)for i in range(32)];self.saved_f=self.f[20:].copy();self.fcsr=0x1000000;self.condition=False;self.hi=0x12345678;self.lo=0x87654321;self.before=self.r[:]
 def execute(self,w):
  prior=self.own_instruction;self.own_instruction=True
  try:return super().execute(w)
  finally:self.own_instruction=prior
 def record_call(self,t):raise AssertionError(('Unexpected helper',hex(t)))
 def hook(self,t):raise AssertionError(('Unexpected helper',hex(t)))
def streams():
 rows=[]
 for name,path in(('retail','original-target.o'),('raw','selected-bound.o'),('generic','qualified-owner/selected-generic.o'),('generated','qualified-owner/selected-generated.o')):
  b,refs=payload(O/path,FN);syms={n:int(n.split('_',1)[1],16)for r in refs.values()for _,n in r};rows.append((name,bound_blob(b,refs,syms)))
 return rows
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.fcsr,m.condition,m.events,m.trace,m.current_pc,m.delay_of
def epochs(m,c):
 result=[];quiet=Counter()
 for action,p,n,v in m.trace:
  if STACK+c.phase-1024<=p<STACK+c.phase+512:continue
  if action=='R':quiet[(p,n,v)]+=1
  else:result.append((quiet,('W',p,n,v)));quiet=Counter()
 result.append((quiet,None));return result
def guest():
 target_packet.prepare()
 routes=streams();rows=corpus();chosen=rows[::23]+rows[-288:];coverage=set();count=0
 for i,c in enumerate(chosen):
  c=replace(c,phase=(i&1)*8,realm=i%3);initial=fixture(c);wanted=reference(initial,c);models=[Oracle(w,c,initial).run()for _,w in routes]
  for m in models:assert public(m.memory,c)==public(wanted,c)and m.r[2]==1;coverage.update(m.visits)
  assert epochs(models[0],c)==epochs(models[1],c)
  assert all(state(m)==state(models[0])for m in models[2:]);count+=1
 cuts=0
 for c in(Case(active=0),Case(separation=0),Case(head=3,tail=1,separation=0)):
  done=Oracle(routes[0][1],c).run()
  for cut in range(done.all_accesses):
   models=[]
   for _,words in [routes[0],*routes[2:]]:
    m=Oracle(words,c);m.cut=cut
    try:m.run();raise AssertionError('Ineffective cut')
    except AccessBoundary:models.append(m)
   assert all(state(m)==state(models[0])for m in models[1:]);cuts+=1
 executed={int((p-ENTRY)//4)for p in coverage if ENTRY<=p<ENTRY+432};assert executed==set(range(108)),sorted(set(range(108))-executed)
 q=dict(cases=count,streams=4,all108_words_executed=True,raw_public_memory_and_quiet_epoch_reads_equal=True,normalized_complete_terminal_states_equal=True,normalized_access_fault_triples=cuts,three_pointer_domains=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q

def native():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,FN);body=source[a:z]
 names=['EffectPoint15196438','EffectPayload15196438','EffectRecord15196748'];types=[]
 for name in names:
  pattern=r'typedef struct\s*\{(?:(?!typedef struct).)*?\}\s*'+name+r';';match=re.search(pattern,source,re.S);assert match,name;types.append(match[0])
 header='#include <ultra64.h>\n#include "structs.h"\n'+'\n'.join(types)+r'''
extern struct127 D_800CC2D0[26];extern s32 D_800D121C;
__attribute__((noipa))s32 func_151987CC(u8*);
typedef struct{u8 bytes[0x94];u8*records;u8*payload;}Owner;
typedef struct{u32 cap,head,tail,count,width,height,offset,separation,active,blocked,identity,seed,wantedHead,wantedCount;}Case;
void setup(const Case*);u8*argument(void);u32 finish(void);
typedef char ABI[(sizeof(void*)==4&&sizeof(struct127)==812&&sizeof(EffectRecord15196748)==36&&sizeof(EffectPayload15196438)==144&&__builtin_offsetof(Owner,records)==0x94&&__builtin_offsetof(Owner,payload)==0x98)?1:-1];
'''
 provider=r'''
#include "native-proximity.h"
__attribute__((used,externally_visible))struct127 D_800CC2D0[26];
__asm__(".globl D_800D121C\n.set D_800D121C,D_800CC2D0+20300");
static Owner owner;static EffectPayload15196438 payload;static EffectRecord15196748 records[127];
static const Case*c;static u32 actorHash,recordHash,payloadHash;static u8 initial[sizeof(Owner)];
static f32 real(u32 x){union{u32 w;f32 f;}u;u.w=x;return u.f;}
static u32 digest(const void*p,u32 n){u32 i,h=2166136261u;const u8*b=p;for(i=0;i<n;i++)h=(h^b[i])*16777619u;return h;}
static void fill(void*p,u32 n){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*17+c->seed*13+0x5a);}
__attribute__((noipa))void setup(const Case*k){u32 i;c=k;fill(&owner,sizeof(owner));fill(&payload,sizeof(payload));fill(records,sizeof(records));fill(D_800CC2D0,sizeof(D_800CC2D0));
 owner.records=(u8*)records;owner.payload=(u8*)&payload;owner.bytes[0x25]=(u8)c->cap;owner.bytes[0x2c]=(u8)c->count;owner.bytes[0x2d]=(u8)c->head;owner.bytes[0x2e]=(u8)c->tail;
 payload.owner=D_800CC2D0+25;payload.owner->unique_id=(u8)c->identity;
 for(i=0;i<25;i++){struct127*a=D_800CC2D0+i;a->interaction_state=(s32)(c->active==3||(c->active==1&&i==0)||(c->active==2&&i==24)||(c->active==4&&i%2==0));a->unk65=(u8)(c->blocked==2||(c->blocked==1&&i%3==0)?255:0);a->unique_id=(u8)(c->seed+i*7);a->x_position=0.f;a->y_position=(f32)(i%3)*.25f;a->z_position=(f32)(i%2)*.5f;a->unkE4=(s16)c->width;a->unkE6=(s16)c->height;a->unkE8=(u16)c->offset;}
 for(i=0;i<c->cap;i++){records[i].point.axis[0]=real(c->separation)*(f32)((s32)(i%3)-1);records[i].point.axis[1]=records[i].point.axis[2]=0.f;}
 for(i=0;i<sizeof(owner);i++)initial[i]=((u8*)&owner)[i];actorHash=digest(D_800CC2D0,sizeof(D_800CC2D0));recordHash=digest(records,sizeof(records));payloadHash=digest(&payload,sizeof(payload));}
__attribute__((noipa))u8*argument(void){return(u8*)&owner;}
__attribute__((noipa))u32 finish(void){u32 i;initial[0x2d]=(u8)c->wantedHead;initial[0x2c]=(u8)c->wantedCount;
 for(i=0;i<sizeof(owner);i++)if(initial[i]!=((u8*)&owner)[i])return 1;
 return actorHash!=digest(D_800CC2D0,sizeof(D_800CC2D0))||recordHash!=digest(records,sizeof(records))||payloadHash!=digest(&payload,sizeof(payload));}
'''
 rows=[]
 for c in corpus():
  wanted=reference(fixture(c),c);values=(c.cap,c.head,c.tail,c.count,c.width&65535,c.height&65535,c.offset&65535,c.separation,c.active,c.blocked,c.identity,c.seed,wanted[owner(c)+0x2d],wanted[owner(c)+0x2c]);rows.append('{'+','.join(str(v)+'u'for v in values)+'}')
 harness='#include "native-proximity.h"\nstatic const Case cases[]={'+','.join(rows)+'};\n'+r'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);if(func_151987CC(argument())!=1||finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r):"memory");__builtin_unreachable();}
'''
 (O/'native-proximity.h').write_text(header);(O/'native-provider.c').write_text(provider);(O/'native-harness.c').write_text(harness)
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-proximity.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode,q.stderr);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 variants={'unsigned-offset':body.replace('(s16)actor->unkE8','actor->unkE8'),'inclusive-distance':body.replace('< width * width','<= width * width'),'wrong-bias':body.replace('2500.0f','2400.0f'),'wrong-count':body.replace('(*(s8 *)(owner + 0x2C))--;','(*(s8 *)(owner + 0x2C))++;'),'skip-last-actor':body.replace('(struct127 *)&D_800D121C','D_800CC2D0 + 24'),'wrong-result':body.replace('return 1;','return 0;')}
 controls=[]
 for name,text in variants.items():assert text!=body;controls.append(run('control-'+name,text,'-O2',42))
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=controls,SDK32_layout=True,valid_capacity_1_through_127=True,strict_aliasing_trapping_UBSan_LTO_types=True,all_public_objects_and_unwritten_owner_bytes_checked=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def main():
 for fn in(native,guest):print(fn.__name__,flush=True);fn()
if __name__=='__main__':main()
