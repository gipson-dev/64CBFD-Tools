"""Original child factory/list removal, cosine/sine and audio wrapper bodies.

Heap allocation/free, byte clearing and audio submission are bounded services.
Their arguments, effects, child initialization, linked lists and callback public
state are checked independently. No audio playback or render acceptance claim.
"""
import json,struct
from functools import lru_cache
from tools.experiments import game_attached_effect_updater_1515589c_compile as r
from tools.experiments import game_attached_effect_updater_1515589c_packet as target_packet
from tools.tests import game_attached_effect_updater_1515589c_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
SINE,FACTORY,ALLOC,ZERO,FREE,SUBMIT=0x150489B0,0x1515D520,0x10003C40,0x100226F0,0x10004074,0x10010BE8
HEAD,AUDIOFLAG=0x800DCD78,0x80041FD9
ARITY={**g.ARITY,SINE:1,FACTORY:0,ALLOC:4,ZERO:2,FREE:1,SUBMIT:7}
@lru_cache(None)
def helpers():
 code={}
 for fn,at,n in(('func_15048A40',g.COS,12),('func_150489B0',SINE,36),('func_1515D5F8',g.CREATE,41),('func_1515D520',FACTORY,35),('func_1515F10C',g.REMOVE,25),('func_10010F30',g.SOUND,22)):
  b=(r.O/('original-'+fn+'.bin')).read_bytes();assert len(b)==4*n;code.update({at+4*i:w for i,w in enumerate(struct.unpack('>%dI'%n,b))})
 return code
@lru_cache(None)
def lookup():
 base,b=sections(r.B/'conker/build/conker.us.elf')['.game_data'];return{p:b[p-base]for p in range(0x80099E00,0x8009A820)}
def cosine(phase):
 a=(phase-64)&255;m=lookup()
 if a<=64:return g.read(m,0x8009A220+4*a)
 if a<=128:return g.read(m,0x8009A420-4*a)^0x80000000
 if a<=192:return g.read(m,0x8009A020+4*a)^0x80000000
 return g.read(m,0x8009A620-4*a)
class Connected(g.Oracle):
 def __init__(self,words,c,initial):super().__init__(words,initial,c,connected=helpers())
 def execute(self,w):
  op,rs,rd,fn=w>>26,w>>21&31,w>>11&31,w&63
  if op==17 and rs==16 and fn==7:self.f[w>>6&31]=self.f[rd]^0x80000000;self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(g.u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  a=self.calls[-1][1];value=0xABCD1234
  if t==ALLOC:
   assert a==(52,1,2,2);value=g.CHILD if self.c.outcome else 0
  elif t==ZERO:
   assert a==(g.CHILD,52)
   for i in range(52):self.put(a[0]+i,0,1)
  elif t==FREE:assert a==(g.CHILD,)
  else:
   assert t==SUBMIT and a==(0,491,32767,64,0,0,g.read(self.memory,AUDIOFLAG,1))
   value=g.provider(self.memory,self.c,g.SOUND,(491,32767,64,0,0))
  self.clobber(value)
def nodes(m,chain):
 g.put(m,HEAD,chain[0]if chain else 0)
 for i,p in enumerate(chain):
  for j in range(52):m[p+j]=(i*17+j*11)&255
  g.put(m,p,chain[i+1]if i+1<len(chain)else 0)
def run_case(images,c,initial,wanted,calls,expected_extra,seen):
 for label,words in images:
  m=Connected(words,c,dict(initial)).run();seen.update(m.visits&set(helpers()))
  assert[(t,a)for t,a in m.calls if t in(g.COS,g.SOUND,g.CREATE,g.REMOVE)]==calls,(label,c,'top calls')
  assert[(t,a)for t,a in m.calls if t not in(g.COS,g.SOUND,g.CREATE,g.REMOVE)]==expected_extra,(label,c,'nested calls',m.calls,expected_extra)
  assert g.public(m.memory)==g.public(wanted),(label,c,'public',[(hex(p),v,wanted.get(p))for p,v in g.public(m.memory).items()if wanted.get(p)!=v][:8])
def main():
 target_packet.prepare()
 images=g.streams();seen=set();cases=0
 for phase in range(256):
  for state in(1,3):
   c=g.Case(state=state,slot=phase%26,kind=4+(phase&1),phaseByte=phase,seed=phase,phase=(phase&1)*8);initial=g.fixture(c);initial.update(lookup());old=g.wave
   try:g.wave=lambda _:cosine((phase+2)&255);wanted,calls=g.reference(initial,c)
   finally:g.wave=old
   run_case(images,c,initial,wanted,calls,[(SINE,(((phase+2)-64)&255,))],seen);cases+=1
 for state in(1,3):
  for outcome in(0,1):
   for length in(0,1,3):
    c=g.Case(state=state,child=0,outcome=outcome);initial=g.fixture(c);chain=[0x60000+i*64 for i in range(length)];nodes(initial,chain);wanted,calls=g.reference(initial,c)
    extra=[(FACTORY,()),(ALLOC,(52,1,2,2))]
    if outcome:
     extra.append((ZERO,(g.CHILD,52)))
     for i in range(52):wanted[g.CHILD+i]=0
     for i in range(5,9):g.put(wanted,g.CHILD+i,255,1)
     g.put(wanted,g.CHILD+44,127,1);g.put(wanted,g.CHILD+47,2,1);g.put(wanted,chain[-1]if chain else HEAD,g.CHILD)
    run_case(images,c,initial,wanted,calls,extra,seen);cases+=1
 for state,kind in((0,42),(2,0),(2,5)):
  for pos in range(3):
   c=g.Case(state=state,kind=kind);initial=g.fixture(c);chain=[0x60000,0x60040];chain.insert(pos,g.CHILD);nodes(initial,chain);wanted,calls=g.reference(initial,c)
   g.put(wanted,chain[pos-1]if pos else HEAD,chain[pos+1]if pos+1<len(chain)else 0)
   run_case(images,c,initial,wanted,calls,[(FREE,(g.CHILD,))],seen);cases+=1
 for flag in(0,1,255):
  for mutation in range(4):
   c=g.Case(state=0,kind=5,mutation=mutation);initial=g.fixture(c);g.put(initial,AUDIOFLAG,flag,1);wanted,calls=g.reference(initial,c)
   run_case(images,c,initial,wanted,calls,[(SUBMIT,(0,491,32767,64,0,0,flag))],seen);cases+=1
 missing=set(helpers())-seen;assert missing=={0x1515D590,0x1515F150},[hex(p)for p in sorted(missing)]
 q=dict(function=r.FN,cases=cases,executions=cases*4,original_helper_words=len(helpers()),reachable_helper_words_visited=len(seen),unreachable_duplicate_words=len(missing),all256_cosine_phase_bytes=True,child_factory_success_failure_and_three_list_lengths=True,head_middle_tail_child_removal=True,audio_wrapper_widths_and_all_four_mutation_masks=True,all_public_state_and_nested_calls_equal=True,bounded_services=['heap allocate','heap free','byte clear','audio submit'],source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
 (r.O/'replay-connected-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
