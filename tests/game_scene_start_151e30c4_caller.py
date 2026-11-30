from tools.experiments import game_scene_start_151e30c4_packet as target_packet
"""Complete original fade parent through its live zero-argument callback."""
import itertools,json,struct
from dataclasses import replace
from tools.tests import game_scene_start_151e30c4_guest as g
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x151E4EE8;ALPHA=0x800E0B96;SPEED=0x8008FD74;FADE=0x8008FDD0;PROGRESS=0x800DDDC8;RATE=0x800DDDD8;TICKS=0x800BE9E4;CALLBACK=0x800E0A88;CONSTANTS=(0x800ABA2C,0x800ABA30,0x800ABA34)
class Parent(g.Machine):
 def __init__(self,words,c,memory,parent):
  super().__init__(parent,c,memory=memory,entry=PARENT,connected=dict(zip(range(g.ENTRY,g.ENTRY+440,4),words)),home=g.STACK+c.phase-24);self.entries=0;self.call_sites=set()
 def record_call(self,t):
  if t==g.ENTRY:self.calls.append((t,()));self.entries+=1;self.call_sites.add(self.r[31]-8)
  else:super().record_call(t)
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63 in(0,1,2,3):
   a,b=floating(self.f[w>>11&31]),floating(self.f[w>>16&31]);fn=w&63;self.f[w>>6&31]=bits(a+b if fn==0 else a-b if fn==1 else a*b if fn==2 else a/b)
  else:super().execute(w)
def main():
 target_packet.prepare()
 rom=(g.R/'conker/conker.us.bin').read_bytes();elf=(g.m.B/'conker/build/conker.us.elf').read_bytes();at=PARENT-0x15000000+0x2d4b0;raw=rom[at:at+332];off=elf_slot_offset(elf,PARENT,332);assert raw==elf[off:off+332];parent=list(struct.unpack('>83I',raw));(g.O/'original-parent.bin').write_bytes(raw)
 constants={}
 for va in CONSTANTS:off=elf_slot_offset(elf,va,4);constants[va]=struct.unpack_from('>I',elf,off)[0]
 seen=set();executions=entries=0;sites=set();rows=list(itertools.product((0,1,84,85,109,110,254,255),(0,1,8,255),(-1.,.5,1.,2.),(0,1,3,0xffffffff)))
 for i,(alpha,speed,progress,ticks)in enumerate(rows):
  c=g.Case(mode=i%3,mutation=i%16,private=i%2,phase=8*(i%2),seed=i%17);mem=g.fixture(c)
  for va,n in((ALPHA,1),(SPEED,1),(FADE,4),(PROGRESS,4),(RATE,4),(TICKS,4),(CALLBACK,4),*[(a,4)for a in CONSTANTS]):
   for j in range(n):mem.setdefault(va+j,(j*13+90)&255)
  for va,value,n in((ALPHA,alpha,1),(SPEED,speed,1),(PROGRESS,bits(progress),4),(TICKS,ticks,4),(CALLBACK,g.ENTRY,4),*[(a,v,4)for a,v in constants.items()]):g.put(mem,va,value,n)
  expected=dict(mem);calls=[];g.put(expected,FADE,bits(1.-floating(bits(float(alpha)/255.))))
  invoke=False
  if speed==255:
   if progress>floating(constants[CONSTANTS[0]]):
    alpha=(alpha+ticks)&255;expected[ALPHA]=alpha;g.put(expected,RATE,constants[CONSTANTS[1 if alpha<85 else 2]])
   invoke=progress>=1. and alpha>=110
  elif alpha!=255:
   value=g.signed(alpha+ticks*speed);expected[ALPHA]=(255 if value>=256 else value)&255
  else:invoke=True
  if invoke:
   expected[ALPHA]=255;expected[SPEED]=8;g.put(expected,FADE,bits(1.));after,childcalls=g.reference(expected,c,home=g.STACK+c.phase-24);expected.update(after);calls=[(g.ENTRY,()),*childcalls]
  xs=[]
  for words in g.streams():
   x=Parent(words,c,mem,parent).run();assert(g.public(x.memory,c),x.calls)==(g.public(expected,c),calls),('fade parent contract',i,alpha,speed,progress,ticks,x.calls,calls);assert x.entries==int(invoke);assert all(x.r[j]==x.before[j]for j in(*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];xs.append(x);seen.update(x.visits);sites.update(x.call_sites);entries+=x.entries;executions+=1
  assert all(g.state(x)==g.state(xs[0])for x in xs[1:])
 assert sites=={0x151E501C};own=set(range(PARENT,PARENT+332,4));missing=own-seen
 assert missing=={PARENT+4*i for i in(16,17,18)},sorted(hex(v)for v in missing)
 q=dict(cases=len(rows),executions=executions,callback_entries=entries,parent_words=83,parent_natural_words=80,unreachable_unsigned_byte_negative_fixup_words=[16,17,18],zero_argument_live_callback=True,indirect_site='0x151E501C',actual_parent_matches_frozen_ELF=True,full_child_call_contract=True,all_saved_registers=True,parent_FPU_finite_RN_model_only=True,not_hardware_or_gameplay=True,source_installed=target_packet.installed(),matching_credit=0);(g.O/'replay-caller.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
