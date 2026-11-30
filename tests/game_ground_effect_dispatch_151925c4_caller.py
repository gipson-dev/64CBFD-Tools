from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Both complete script handlers and both bounded query-engine call windows."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_ground_effect_dispatch_151925c4_guest as q
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
g=q.g;O=q.O;R=q.R;GLOBAL=0x800d154c
class Caller(q.Machine):
 def __init__(self,opening,c,mem,start,wrapper,context,frame):
  extra=dict(zip(range(q.ENTRY,q.ENTRY+440,4),wrapper));super().__init__(opening,c,mem,arguments=(0x12345678,),entry=start,extra=extra,home=q.STACK+c.phase-frame-80);self.context_value=context;self.forwarded=[];self.sites=set()
 def record_call(self,t):
  if t==q.ENTRY:
   a=tuple(map(q.u32,self.arguments(4)));want=(0 if self.c.null else g.OWNER,q.u32(g.s16(self.c.life)),self.c.priority&255,self.context);assert a==want,('script ABI',a,want);self.forwarded.append(a);self.sites.add(self.r[31]-8)
  else:super().record_call(t)
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();elf=(q.m.B/'conker/build/conker.us.elf').read_bytes();programs=q.streams();images={}
 for start,n in((0x1506f05c,13),(0x1506f090,13),(0x15027a1c,7),(0x150295a8,9)):
  at=start-0x15000000+0x2d4b0;raw=rom[at:at+4*n];images[start]=list(struct.unpack('>'+str(n)+'I',raw));(O/('original-parent-'+hex(start)[2:]+'.bin')).write_bytes(raw)
  if start>=0x1506f000:off=elf_slot_offset(elf,start,4*n);assert elf[off:off+4*n]==raw
 count=0;sites=set();all_private=[]
 for start,tag,null,outcome,phase in itertools.product(images,range(256),(0,1),(0,1),(0,8)):
  life=-1 if start==0x1506f090 else -32767 if start==0x15027a1c else 50;priority=128 if start<0x1506f000 else 255;context=0 if start==0x150295a8 else 1;frame=24 if start>=0x1506f000 else 0
  c=g.Case(seed=tag,life=life,priority=priority,null=null,outcome=outcome,mutation=4,phase=phase);mem=q.fixture(c,tag)
  for i in range(8):mem[GLOBAL-4+i]=(i*13+90)&255
  g.put(mem,GLOBAL,0 if null else g.OWNER);g.put(mem,q.STACK+phase+0x764,0 if null else g.OWNER);g.put(mem,q.STACK+phase+0x662,life,2);g.put(mem,q.STACK+phase+0x773,priority,1)
  xs=[]
  for words in programs:
   x=Caller(images[start],c,dict(mem),start,words,context,frame)
   if frame==0:
    x.r[2]=0x47;code=dict(x.code);code[0x15029ba4]=code[0x150295cc]=0;x.code=WindowCode(code,x);x.code.ends=(0x15029ba4,0x150295cc)
    try:x.run();raise RuntimeError('missing bounded script return')
    except WindowBoundary:pass
   else:x.run()
   want=x.expected if x.expected is not None else(g.public(mem),[],0,[])
   assert(g.public(x.memory),x.calls,x.observations)==(want[0],want[1],want[3]),('connected scripts',hex(start),tag,null,outcome)
   assert x.r[2]==(1 if frame==0 else want[2]);assert x.r[29]==q.STACK+phase and len(x.forwarded)==1
   assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30))and x.f[20:]==x.before_f[20:];xs.append(x);sites.update(x.sites)
  assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);count+=1
 assert sites=={0x15027a28,0x150295bc,0x1506f078,0x1506f0ac}
 report=dict(cases=count,executions=count*4,all_four_original_JAL_sites=[hex(v)for v in sorted(sites)],complete_C_handlers=2,words_per_C_handler=13,query_engine_windows=2,query_window_words=[7,9],full_query_engine_not_claimed=True,actual_wrapper_and93_word_constructor_connected=True,all256_tags_NULL_outcomes_phases=True,ABI_signed_lifetime_unsigned_priority_context=True,script_return_and_target_return_boundaries=True,source_installed=target_packet.installed(),matching_credit=0);(O/'replay-caller.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
