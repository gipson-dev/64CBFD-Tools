"""Both actual JAL windows; child V0 is unused before the next opaque call."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_type_parameter_defaults_151216f8_guest as child
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=child.ENTRY;STACK=child.STACK;BUFFER=0x50000;FOLLOW=0x70000
FIRST=0x15048758;SECOND=0x1506160c;SENTINEL=0x87654321
class Window(WindowCode):
 def __getitem__(self,pc):
  if pc==self.owner.poison_pc:self.owner.r[2]=self.owner.poison
  return super().__getitem__(pc)
class Oracle(child.Oracle):
 def record_call(self,t):
  assert t in(ENTRY,FIRST,SECOND),hex(t);args=tuple(self.arguments(5 if t==SECOND else 1));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def hook(self,t):
  assert t in(FIRST,SECOND);self.r[2]=SENTINEL
def run(words,c,lane,poison,rom,mutate=False):
 initial=child.fixture(c);a=child.owner(c);put(initial,a+0x3d0,FOLLOW)
 start,stop,after=(0x1511fee8,0x1511ff08,0x1511fefc)if lane==0 else(0x15120350,0x151203ac,0x15120374)
 window=list(struct.unpack_from('>'+str((stop-start)//4)+'I',rom,start-0x15000000+0x2d4b0))
 if mutate:assert lane==0 and window[7]==0x24640034;window[7]=0x24440034
 prepared=dict(initial)
 if lane:put(prepared,a+0x190,0x41a00000);put(prepared,a+0x198,0)
 wanted=child.reference(prepared,c)
 if lane:
  value=read(wanted,a+0x2c0);put(wanted,a+0x354,value);put(wanted,a+0x35c,value)
 code=dict(zip(range(ENTRY,ENTRY+460,4),words))
 m=Oracle(window,c,initial,entry=start,connected=code);m.poison_pc=after;m.poison=poison
 m.code=Window(m.code,m);m.code.ends=(stop,);m.r[6]=a;m.r[3]=BUFFER;m.r[5]=0x55;m.r[16]=a;m.r[8]=0x11223344;m.r[9]=0x55667788
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('caller boundary not reached')
 assert child.public(m.memory)==child.public(wanted),('public',lane,c,m.calls,[(hex(p),wanted.get(p),m.memory.get(p))for p in set(wanted)|set(m.memory)if wanted.get(p)!=m.memory.get(p)and not STACK-1024<=p<STACK+512][:12])
 expected=(FIRST,(BUFFER+0x34,))if lane==0 else(SECOND,(FOLLOW,2,255,32,initial[a+0x23d]))
 if not mutate:assert m.calls==[(ENTRY,(a,)),expected],m.calls
 assert m.r[2]==SENTINEL and m.r[29]==STACK+c.phase
 return m
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();assembly=(B/'conker/asm/14D110.s').read_text();parents={}
 for fn in('func_1511FC60','func_15120158'):
  body=assembly.split('glabel '+fn+'\n',1)[1].split('endlabel '+fn,1)[0];rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body);offset=int(rows[0][0],16)
  blob=struct.pack('>'+str(len(rows))+'I',*[int(w,16)for _,_,w in rows]);assert blob==rom[offset:offset+len(blob)];(O/(fn+'-original.bin')).write_bytes(blob);parents[fn]=len(rows)
 token=struct.pack('>I',0x0d4485be);positions=[p for p in range(0,len(rom)-3,4)if rom[p:p+4]==token];assert positions==[0x14d3a4,0x14d81c]
 routes=child.streams();cases=0;runs=0;seen=set()
 for lane,kind,g,phase in itertools.product((0,1),(0,2,0xa,0x13,0x34,0x3b,0x12,0xf,0x38,0x15,1,255),(0,0x3c,0x41),(0,8)):
  c=child.Case(kind,g,0x12345678,seed=cases&255,phase=phase,realm=cases%3);models=[]
  for label,words in routes:
   lane_models=[run(words,c,lane,p,rom)for p in(0,0xffffffff,0x7fffffff,0x12345678)];assert all(child.state(m)==child.state(lane_models[0])for m in lane_models[1:]),('poison',lane,kind,g,label)
   models.append(lane_models[0]);seen.update(lane_models[0].visits);runs+=4
  assert all(child.state(m)==child.state(models[0])for m in models[1:]);cases+=1
 words=routes[0][1];c=child.Case(2);bad=[run(words,c,0,p,rom,mutate=True)for p in(0,0x12345678)];assert bad[0].calls[-1]!=bad[1].calls[-1]
 window_ranges=((0x1511fee8,0x1511ff08),(0x15120350,0x151203ac));visited=sum(a<=p<b for a,b in window_ranges for p in seen);assert visited==31,visited
 q=dict(direct_JAL_ROMs=[hex(p)for p in positions],original_parents_words_pinned=parents,actual_window_words=31,actual_window_words_executed=visited,window_cases=cases,connected_executions=runs,streams=4,return_poisons=4,
  ABI='void(u8 *actor)',child_V0_unused_before_next_call=True,effective_V0_read_control=True,next_calls_are_opaque_boundaries=True,complete_parents_qualified=False,child_words_executed=sum(ENTRY+4*i in seen for i in range(115)),source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
