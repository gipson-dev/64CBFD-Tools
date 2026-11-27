"""Sole original five-word call window, full child, and arbitrary discarded returns."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import hashlib,itertools,json,re,struct,sys
from tools.tests import game_eeprom_request_1501c57c_guest as child
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';CALLER,END=0x1501bc10,0x1501bc24
class Connected(child.Oracle):
 def __init__(self,parent,words,c,memory,poison):
  super().__init__(parent,c,memory,entry=CALLER,connected=dict(zip(range(child.ENTRY,child.ENTRY+424,4),words)));self.poison=poison;self.poisoned=False;self.child_entries=0
  self.code[END]=0;self.code=WindowCode(self.code,self);self.code.ends=(END,)
 def record_call(self,t):
  if t==child.ENTRY:self.calls.append((t,()));self.events.append(('CALL',t,()));self.child_entries+=1
  else:super().record_call(t)
 def execute(self,w):
  if self.current_pc==CALLER+8 and not self.poisoned:self.r[2]=self.poison;self.poisoned=True
  super().execute(w)
def run(m):
 try:m.run()
 except WindowBoundary:return m
 raise AssertionError('Caller window did not reach its boundary')
def main():
 target_packet.prepare()
 asm=(B/'conker/asm/48FD0.s').read_text();body=asm.split('glabel func_1501BBB8\n',1)[1].split('endlabel func_1501BBB8',1)[0];rows=[(int(a,16),int(b,16),int(c,16))for a,b,c in re.findall(r'/\*\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s*\*/',body)];rom=(R/'conker/conker.us.bin').read_bytes();blob=struct.pack('>'+str(len(rows))+'I',*[v for _,_,v in rows]);assert len(rows)==278 and blob==rom[rows[0][0]:rows[-1][0]+4]
 parent=[w for _,pc,w in rows if CALLER<=pc<END];assert parent==[0x0d40715f,0,0x93b8003c,0x3c02800c,0x240f0001]
 # Between return and the full LUI overwrite, no instruction reads V0.
 assert parent[2]>>21&31==29 and parent[2]>>16&31==24 and parent[3]>>26==15 and parent[3]>>16&31==2
 progs=child.programs();corpus=[child.Case(rq,ty,rq*13&255,mut,p,(0,2,258,-254)[rq&3],8*(rq&1),rq&3)for rq,ty,mut,p in itertools.product(range(256),(0,2),(0,15),range(2))];runs=0;visits=set()
 for idx,c in enumerate(corpus):
  memory=child.fixture(c);memory[child.STACK+c.phase+0x3c]=(c.request*17+3)&255;want,calls=child.reference(memory,c);expected_calls=[(child.ENTRY,()),*calls];models=[]
  for poison in(0,0xffffffff,0x76543210):
   for name,w in progs:
    m=run(Connected(parent,w,c,memory,poison));assert(child.public(m.memory),m.calls)==(want,expected_calls),(c,name,poison,'reference');assert m.poisoned and m.child_entries==1
    assert m.r[2]==0x800c0000 and m.r[24]==memory[child.STACK+c.phase+0x3c]and m.r[15]==1 and m.r[31]==CALLER+8
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==m.before_f[20:]
    models.append(m);runs+=1;visits.update(m.visits)
  assert all(child.post_state(m)==child.post_state(models[0])for m in models[1:]),(idx,c,'all streams/return poisons')
  if idx%512==0:print(json.dumps(dict(caller_cases=idx+1,total=len(corpus))),flush=True)
 controls=[];c=child.Case(1,2,128,0,1,2);memory=child.fixture(c);memory[child.STACK+0x3c]=3;memory[child.STACK+0x3d]=99;baseline=run(Connected(parent,progs[0][1],c,memory,0x76543210))
 for name,index,value in [('consume-child-return',3,0x00401025),('wrong-controller-byte',2,parent[2]^1),('skip-dispatcher',0,0)]:
  bad=list(parent);bad[index]=value;m=run(Connected(bad,progs[0][1],c,memory,0x76543210));assert child.post_state(m)!=child.post_state(baseline),name;controls.append(name)
 q=dict(original_parent_words_pinned=278,original_parent_ASM_ROM_equal=True,whole_parent_executed=False,caller_window_words=5,caller_window_words_executed=sum(CALLER+4*i in visits for i in range(5)),full_child_body_words=106,cases=len(corpus),streams=4,return_poisons=3,connected_runs=runs,all256_request_bytes=True,child_has_zero_argument_words=True,return_overwritten_before_use=True,complete_post_window_states_equal=True,independent_public_effects_and_ordered_calls_equal=True,effective_controls=controls,parent_sha256=hashlib.sha256(blob).hexdigest(),window_sha256=hashlib.sha256(struct.pack('>5I',*parent)).hexdigest(),scope='sole direct call window plus complete child; broader controller-loop/runtime acceptance not claimed',source_installed=target_packet.installed(),matching_credit=0)
 assert q['caller_window_words_executed']==5
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
