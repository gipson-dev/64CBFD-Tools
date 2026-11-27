"""Complete original 68-word parent and the other parent's four-word window."""
from pathlib import Path
from tools.experiments import game_vertex_texture_offset_15062fc0_packet as target_packet
from dataclasses import replace
import hashlib,itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_vertex_texture_offset_15062fc0_guest as child
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x150ed638;WINDOW=0x15062270;END=0x150623a8
def pin(fn,path):
 s=path.read_text().split('glabel '+fn+'\n',1)[1].split('endlabel '+fn,1)[0];rows=[tuple(int(v,16)for v in row)for row in re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',s)];blob=struct.pack('>'+str(len(rows))+'I',*[w for _,_,w in rows]);rom=(R/'conker/conker.us.bin').read_bytes();assert rom[rows[0][0]:rows[-1][0]+4]==blob;return rows,hashlib.sha256(blob).hexdigest()
class Connected(child.Oracle):
 def __init__(self,parent,words,c,memory,a1=0,a2=0,poison=None,window=False):
  entry=WINDOW if window else PARENT;args=child.arguments(c)if window else(child.locations(c)[0],a1,a2)
  super().__init__(parent,c,memory,entry=entry,connected=dict(zip(range(child.ENTRY,child.ENTRY+424,4),words)),args=args)
  self.poison=poison;self.window=window;self.poisoned=0
  if window:
   self.r[2]=child.u32(c.dt);self.r[19]=child.locations(c)[0];self.before=self.r[:];self.code[END]=0;self.code=WindowCode(self.code,self);self.code.ends=(END,)
 def record_call(self,t):
  assert t==child.ENTRY;args=tuple(map(child.u32,self.arguments(8)));self.calls.append((t,args));self.events.append(('CALL',t,args))
 def execute(self,w):
  if self.poison is not None and self.current_pc in((WINDOW+12,)if self.window else(0x150ed6fc,0x150ed730)):
   self.r[2]=self.poison;self.poisoned+=1
  super().execute(w)
def run(m):
 if not m.window:m.run();return m
 try:m.run()
 except WindowBoundary:return m
 raise AssertionError('Window did not reach original cleanup boundary')
def public(memory):return{a:b for a,b in memory.items()if not child.STACK-2048<=a<child.STACK+4096}
def reference(initial,c,a1,a2):
 memory=dict(initial);a1=max(-45,min(45,child.s32(a1)));a2=max(-45,min(45,child.s32(a2)));count=124 if c.identity==40 else 28
 if c.identity!=40:a1,a2=a2,a1
 calls=[];value=0
 for part,unused,offset in[(0,0,-a2*7),(1,count,-a1*7)]:
  cc=replace(c,phase=c.phase-56,part=part,unused=unused,sp=2048,tp=2048,count=count,ds=child.u32(offset),dt=0)
  for i,v in enumerate(child.arguments(cc)[4:]):child.put(memory,child.STACK+cc.phase+16+4*i,v)
  memory,_,value=child.reference(memory,cc);calls.append((child.ENTRY,child.arguments(cc)))
 return public(memory),calls,value
def main():
 target_packet.prepare()
 rows,sha=pin('func_150ED638',B/'conker/asm/nonmatchings/game_11A680/func_150ED638.s');assert len(rows)==68;parent=[w for _,_,w in rows];other,other_sha=pin('func_15061B4C',B/'conker/asm/nonmatchings/game_83300/func_15061B4C.s');assert len(other)==554;window=[w for _,pc,w in other if WINDOW<=pc<WINDOW+16];assert window==[0x0d418bf0,0xafa2001c,0x1000004b,0]
 progs=child.programs();angles=(-0x80000000,-46,-45,-44,-1,0,1,44,45,46,0x7fffffff);runs=0;seen=set();child_seen=set();cases=0
 # Include every clamp boundary and both type-dependent axes/counts. The
 # return is poisoned after each child; the parent never reads it, and its
 # final V0 forwards the last poison through the epilogue.
 for identity,bank,phase,present,a1,a2 in itertools.product((40,7),range(2),(0,8),range(2),angles,angles):
  c=child.Case(identity=identity,mesh=2,bank=bank,phase=phase,present=present,count=124 if identity==40 else 28,part=-1,alias=0,seed=(a1+a2)&3);memory=child.fixture(c);wanted,calls,value=reference(memory,c,a1,a2)
  for poison in(0,0xffffffff,0x76543210):
   models=[]
   for name,words in progs:
    m=run(Connected(parent,words,c,memory,a1,a2,poison));assert(public(m.memory),m.calls)==(wanted,calls),(identity,bank,a1,a2,present,name,'parent reference');assert m.poisoned==2 and m.r[2]==poison
    models.append(m);seen.update(m.visits);child_seen.update(pc for pc in m.visits if child.ENTRY<=pc<child.ENTRY+424);runs+=1
   assert all(child.state(m)==child.state(models[0])for m in models[2:]),('Normalized parent state',c,a1,a2,poison)
  cases+=1
  if cases%256==0:print(json.dumps(dict(caller_cases=cases,total=1936)),flush=True)
 assert sum(PARENT+4*i in seen for i in range(68))==68
 window_runs=0;window_seen=set()
 for identity,part,dt,bank,phase in itertools.product((0,255),(-1,0,1),(0,-40,0x80000000),range(2),(0,8)):
  c=child.Case(identity=identity,mesh=2,bank=bank,phase=phase,part=part,count=12,sp=4096,tp=4096,ds=0,dt=child.u32(dt),unused=0,alias=2);memory=child.fixture(c);want,_,value=child.reference(memory,c)
  for poison in(0,0xffffffff,0x76543210):
   models=[]
   for name,words in progs:
    m=run(Connected(window,words,c,memory,poison=poison,window=True));assert(public(m.memory),m.calls)==(public(want),[(child.ENTRY,child.arguments(c))]),(identity,part,dt,name,'window reference');assert m.poisoned==1 and m.r[2]==poison;models.append(m);window_runs+=1;window_seen.update(m.visits)
   assert all(child.state(m)==child.state(models[0])for m in models[2:]),('Normalized window state',c,poison)
 controls=[];c=child.Case(identity=40,mesh=2,count=124);memory=child.fixture(c);wanted,calls,value=reference(memory,c,46,1)
 for name,index,value in [('wrong-upper-clamp',parent.index(0x2a21002e),0x2a21002f),('wrong-special-count',parent.index(0x2410007c),0x2410007b),('consume-child-return',parent.index(0x00114823),0x00024823)]:
  bad=list(parent);assert bad[index]!=value;bad[index]=value;m=run(Connected(bad,progs[0][1],c,memory,46,1,0));assert(public(m.memory),m.calls)!=(wanted,calls),name;controls.append(name)
 c=child.Case(identity=7,mesh=2,count=12,sp=4096,tp=4096,ds=0,dt=child.u32(-40));memory=child.fixture(c);wanted,_,value=child.reference(memory,c)
 for name,index,value in [('skip-child',0,0),('wrong-outgoing-T-home',1,window[1]^4),('consume-window-return',3,0xae620004)]:
  bad=list(window);assert bad[index]!=value;bad[index]=value;m=run(Connected(bad,progs[0][1],c,memory,poison=0x76543210,window=True));assert(public(m.memory),m.calls)!=(public(wanted),[(child.ENTRY,child.arguments(c))]),name;controls.append(name)
 q=dict(original_complete_parent_words=68,complete_original_parent_executed=True,original_other_parent_words_pinned=554,whole_other_parent_executed=False,original_other_parent_window_words=4,original_other_parent_window_words_executed=sum(WINDOW+4*i in window_seen for i in range(4)),full_child_body_words=106,child_words_executed_in_complete_parent=len(child_seen),parent_cases=cases,parent_runs=runs,window_runs=window_runs,connected_runs=runs+window_runs,streams=4,return_poisons=3,last_child_V0_forwarded_without_explicit_read=True,independent_public_memory_and_eight_word_calls_equal=True,all_normalized_complete_states_equal=True,parent_sha256=sha,other_parent_sha256=other_sha,effective_controls=controls,scope='complete original68-word parent plus original4-word window of554-word parent, each connected to complete child; no whole-program runtime acceptance',source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
