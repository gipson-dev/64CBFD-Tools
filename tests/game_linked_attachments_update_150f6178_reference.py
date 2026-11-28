"""Independent public-state diagnostic; raw frame identity is not claimed."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
from dataclasses import dataclass,replace
import hashlib,itertools,json,math,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
ENTRY,HELPER=0x150f6178,0x15145ea4;RECORD,OWNER,OWNER2,FIRST,OTHER,SECOND,RENDER,SECOND2,RENDER2=0x30000,0x50000,0x52000,0x70000,0x72000,0x80000,0x90000,0x82000,0x92000
G=(0x800a1b18,0x800a1b24);U=lambda n:n&0xffffffff;bits=lambda f:struct.unpack('>I',struct.pack('>f',f))[0];floating=lambda n:struct.unpack('>f',struct.pack('>I',n))[0]
@dataclass(frozen=True)
class Case:
 active:int=1;match:int=1;matrix:int=0xa0000;flags:int=0;children:int=3;mode:int=0;alias:int=0;phase:int=0;seed:int=0;fcsr:int=0
 values:tuple=(0x3fc00000,0xc0100000,0x477fff80)
def pointers(c):return (0 if not c.children&1 else RECORD-4 if c.alias==2 else FIRST,0 if not c.children&2 else FIRST if c.alias==1 else FIRST+0x20 if c.alias==3 else SECOND)
def fixture(c):
 m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-1024,2048)}
 for p,n in((RECORD-64,1152),(OWNER,1024),(OWNER2,1024),(FIRST,1024),(OTHER,1024),(SECOND,1024),(SECOND2,1024),(RENDER,128),(RENDER2,128),(0xa0000,128)):
  m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 put(m,RECORD+40,OWNER);m[RECORD+44]=0x87;put(m,RECORD+14,0x1234,2);a,b=pointers(c);put(m,RECORD+48,a);put(m,RECORD+52,b)
 for p in(OWNER,OWNER2):put(m,p,c.active);m[p+59]=0x87 if c.match else 0x86;put(m,p+468,c.matrix);put(m,p+148,c.flags)
 for p,v in((FIRST,RENDER),(SECOND,RENDER),(OTHER,RENDER2),(SECOND2,RENDER2)):put(m,p+20,v)
 if c.alias==3:put(m,FIRST+0x34,RENDER)
 for p in G:
  for j in range(3):put(m,p+j*4,bits((p-G[0])*.25+j))
 return m
def public(m):return {p:v for p,v in m.items()if not STACK-1024<=p<STACK+2048}
def output(c):return c.values,tuple(bits((c.seed%7-3)*.25+j)for j in range(3))
def effect(m,c,outputs,home):
 for p,vs in zip(outputs,output(c)):
  for j,v in enumerate(vs):put(m,p+j*4,v)
 if c.mode&1:put(m,RECORD+48,OTHER)
 if c.mode&2:put(m,RECORD+52,SECOND2)
 if c.mode&4:put(m,OWNER,0);m[OWNER+59]^=0x55;put(m,OWNER+148,2);put(m,OWNER+468,0)
 if c.mode&8:put(m,RECORD+48,0);put(m,RECORD+52,0)
 if c.mode&16:put(m,RECORD+40,OWNER2);put(m,G[0],0x7fc12345)
 if c.mode&32:
  for i in range(4):put(m,home+4*i,0xbad00000+i)
def conversion(word):
 f=floating(word);valid=math.isfinite(f)and -2147483648<=math.trunc(f)<2147483648;v=U(math.trunc(f))if valid else 0x80000000;flags=0x10040 if not valid else 0x1004 if math.trunc(f)!=f else 0
 return v,flags
def reference(initial,c):
 m=dict(initial);actor=read(m,RECORD+40);fcsr=c.fcsr;calls=[];active=False
 if read(m,actor)==0 or m[RECORD+44]!=m[actor+59]:put(m,RECORD+14,0xffff,2);return public(m),calls,fcsr
 if read(m,actor+468)!=0 and not read(m,actor+148)&2:
  active=True;calls.append((HELPER,G,('position','direction'),read(m,actor+468),2));effect(m,c,(0xb0000,0xb0020),STACK+c.phase)
  first=read(m,RECORD+48)
  if first:
   m[first+360]|=1
   for p,vs in zip((first+52,first+64),output(c)):
    for j,v in enumerate(vs):put(m,p+j*4,v)
  second=read(m,RECORD+52)
  if second:
   render=read(m,second+20);m[render+9]=0
   for i,v in enumerate(c.values):cv,fl=conversion(v);put(m,render+14+i*2,cv,2);fcsr=(fcsr&~0x3f000)|fl
 else:
  first=read(m,RECORD+48)
  if first:m[first+360]&=0xfe
  second=read(m,RECORD+52)
  if second:m[read(m,second+20)+9]=1
 first=read(m,RECORD+48)
 if first:put(m,first+344,bits(4.));put(m,first+348,bits(8.))
 # Scratch output objects belong only to the reference provider model.
 for p in(0xb0000,0xb0020):
  for j in range(12):m.pop(p+j,None)
 return public(m),calls,fcsr
class Oracle(FactoryOracle):
 def __init__(self,ws,c,entry=ENTRY,connected=None,memory=None,args=None):
  self.c=c;self.frame=(-ws[0])&65535;super().__init__(ws,fixture(c)if memory is None else memory,c,entry=entry,s={},connected=connected,arguments=(RECORD,)if args is None else args);self.initial=dict(self.memory);self.fcsr=c.fcsr;self.canonical=[];self.before_f=self.f[:]
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63==13:
   value,flags=conversion(self.f[w>>11&31]);self.f[w>>6&31]=value;self.fcsr=(self.fcsr&~0x3f000)|flags;self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t==HELPER,hex(t);args=tuple(self.arguments(4));inputs=tuple(read(self.memory,args[0]+4*i)for i in range(2));outs=tuple(read(self.memory,args[1]+4*i)for i in range(2));h=STACK+self.c.phase-self.frame
  assert inputs==G and outs==(self.r[29]+84,self.r[29]+72)and args[3]==2,(args,outs,h)
  self.calls.append((t,args));self.canonical.append((t,inputs,('position','direction'),args[2],args[3]));self.outputs=outs
 def hook(self,t):
  effect(self.memory,self.c,self.outputs,self.r[29]+getattr(self,'target_frame',self.frame))
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def original():
 text=(O/'baseline/conker/asm/1228D0.s').read_text().split('glabel func_150F6178\n',1)[1].split('endlabel func_150F6178',1)[0];src=O/'original-function.s';src.write_text('.set noreorder\n.set noat\n.text\n.align 2\n.globl func_150F6178\n.type func_150F6178,@function\nfunc_150F6178:\n'+text+'\n.size func_150F6178,.-func_150F6178\n');obj=O/'original-function.o'
 subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-o',str(obj),str(src)],capture_output=True,check=True)
 raw,refs=payload(obj,'func_150F6178');syms={n:int(n.rsplit('_',1)[1],16)for r in refs.values()for _,n in r};ws=bound_blob(raw,refs,syms);assert struct.pack('>105I',*ws)==(O/'original-function.bin').read_bytes();return ws
