"""Both original pointer/count consumers, including their actual selector gates."""
from pathlib import Path
from tools.experiments import game_preset_pointer_selector_1519003c_packet as target_packet
from dataclasses import dataclass
import itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_preset_pointer_selector_1519003c_guest as child
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=child.ENTRY;STACK=child.STACK;PROVIDER=0x1518f51c;SCRIPT=0x60000;SENTINEL=0x87654321;U=lambda n:n&0xffffffff
H=lambda n:((n&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
 lane:int=0;type:int=0;index:int=0;byte:int=128;phase:int=0;delta:int=0;seed:int=0
class Window(WindowCode):
 def __getitem__(self,pc):
  if pc==self.owner.after_selector:
   if self.owner.control=='pointer':self.owner.r[2]=0
   elif self.owner.control=='count':put(self.owner.memory,self.owner.count_address,0)
  return super().__getitem__(pc)
class Oracle(child.Oracle):
 def record_call(self,t):
  assert t in(ENTRY,PROVIDER),hex(t);args=tuple(self.arguments(2 if t==ENTRY else 10));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):assert t==PROVIDER;self.r[2]=SENTINEL
def run(words,c,rom,control=None):
 gc=child.Case(c.type,seed=c.seed,phase=c.phase,realm=c.seed%3);a=child.owner(gc);m=child.fixture(gc);home=STACK+c.phase;count=home+(0xd4 if c.lane==0 else 0x5a8)
 m.update({SCRIPT+i:(i*13+c.seed)&255 for i in range(32)});put(m,SCRIPT+6,c.index,2)
 for base in child.PRESETS:m[U(base+c.index)]=c.byte
 put(m,home+0x16c,a);put(m,home+0x764,a);put(m,home+0x75c,0x76540000);put(m,home+0x770,0xabcdef80|c.seed);put(m,count,0xdeadbeef)
 start,end,after,empty=(0x15025508,0x1502556c,0x15025518,0x150265b0)if c.lane==0 else(0x15027f60,0x15027ff0,0x15027f90,0x15029ba0)
 window=list(struct.unpack_from('>'+str((end-start)//4)+'I',rom,start-0x15000000+0x2d4b0));connected=dict(zip(range(ENTRY,ENTRY+480,4),words))
 model=Oracle(window,gc,m,entry=start,connected=connected);model.after_selector=after;model.control=control;model.count_address=count;model.code=Window(model.code,model);model.code.ends=(end,empty,0x15027ff8)
 model.r[18]=SCRIPT;model.r[16]=SCRIPT;model.r[2]=U(0x76540000+c.delta)
 try:model.run()
 except WindowBoundary:pass
 else:raise AssertionError('caller boundary not reached')
 assert child.public(model.memory)==child.public(m),('public memory',c)
 invoked=c.lane==0 or c.type in(0x49,0x58);answer=child.MAPPING[c.type]if invoked else None
 wanted=[]
 if invoked:
  wanted.append((ENTRY,(a,count)));assert read(model.memory,count)==int(bool(answer)),('count',c)
  if answer and c.index<1:
   value=m[U(answer+c.index)];channel=255 if c.lane==0 else read(m,home+0x770);arg2=0xffffffff if c.lane==0 else U(H(c.delta))
   wanted.append((PROVIDER,(a,value,arg2,0xffffffff,0xffffffff,0xffffffff,0,0,channel,1)));assert model.r[2]==SENTINEL
  else:assert model.r[2]==answer
 else:assert read(model.memory,count)==0xdeadbeef
 assert model.calls==wanted,('calls',c,model.calls,wanted)
 assert model.r[29]==home
 return model
def corpus():
 rows=[];indices=(-32768,-1,0,1,32767)
 for kind,phase in itertools.product(range(256),(0,8)):rows.append(Case(0,kind,indices[kind%5],(0,127,128,255)[kind%4],phase,seed=kind))
 representatives=[child.MAPPING.index(p)for p in child.PRESETS]
 for kind,index,phase,byte in itertools.product(representatives,indices,(0,8),(0,127,128,255)):
  rows.append(Case(0,kind,index,byte,phase,seed=len(rows)&255))
 for kind,index,phase,delta,byte in itertools.product((0x49,0x58,1,255),indices,(0,8),(0x7fff,0x8000,0xffff),(0,127,128,255)):
  rows.append(Case(1,kind,index,byte,phase,delta,len(rows)&255))
 for kind,index,phase,delta in itertools.product((0x49,0x58),indices,(0,8),(0,0x10000,0xffffffff)):
  rows.append(Case(1,kind,index,128,phase,delta,len(rows)&255))
 return rows
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();master=(B/'conker/asm/50D80.s').read_text();parents={}
 for name in('func_1502460C','func_150265CC'):
  body=master.split('glabel '+name+'\n',1)[1].split('endlabel '+name,1)[0];rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body);offset=int(rows[0][0],16)
  blob=struct.pack('>'+str(len(rows))+'I',*[int(w,16)for _,_,w in rows]);assert blob==rom[offset:offset+len(blob)];(O/(name+'-original.bin')).write_bytes(blob);parents[name]=len(rows)
 token=struct.pack('>I',0x0d46400f);positions=[];start=0
 while True:
  p=rom.find(token,start)
  if p<0:break
  start=p+1
  if p%4==0:positions.append(p)
 assert positions==[0x529c0,0x55438]
 routes=child.streams();cases=corpus();seen=set();runs=0;provider_runs=0
 for c in cases:
  models=[run(words,c,rom)for _,words in routes];assert all(child.state(m)==child.state(models[0])for m in models[1:]),c
  seen.update(models[0].visits);provider_runs+=sum(t==PROVIDER for t,_ in models[0].calls);runs+=4
 controls=[]
 for lane,kind,mode in itertools.product((0,1),(0x49,),('pointer','count')):
  try:run(routes[0][1],Case(lane,kind,0),rom,control=mode)
  except AssertionError:controls.append(str(lane)+'-'+mode)
  else:raise AssertionError(('ineffective caller control',lane,mode))
 ranges=((0x15025508,0x1502556c),(0x15027f60,0x15027ff0));visited=sum(a<=p<b for a,b in ranges for p in seen);assert visited==61,visited
 q=dict(direct_JAL_ROMs=[hex(p)for p in positions],original_parent_words_pinned=parents,actual_window_words=61,actual_window_words_executed=visited,window_cases=len(cases),connected_executions=runs,provider_paths=provider_runs,
  ABI='u8 *(u8 *record, s32 *count)',pointer_and_count_consumed=True,preset_byte_unsigned=True,negative_signed_indices_are_guest_only=True,second_selector_gate_types=[0x49,0x58],second_delta_truncates_to_s16=True,
  effective_pointer_and_count_controls=controls,next_provider_is_opaque_boundary=True,complete_parents_qualified=False,child_words_executed=sum(ENTRY+4*i in seen for i in range(120)),source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
