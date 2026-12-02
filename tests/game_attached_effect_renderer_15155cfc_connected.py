"""Connect original setup, cosine/sine and matrix-builder instruction bodies.

Euler-matrix construction and final fixed-point packing remain bounded providers.
The matrix builder's full scaled float packet is independently checked before
packing; no claim is made about the provider's dummy packed-matrix format.
"""
import json,struct
from functools import lru_cache
from tools.experiments import game_attached_effect_renderer_15155cfc_compile as r
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
from tools.tests import game_attached_effect_renderer_15155cfc_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
SINE,EULER,PACK=0x150489B0,0x150A8050,0x150A7790
ARITY={**g.ARITY,SINE:1,EULER:4,PACK:2}
@lru_cache(None)
def helpers():
 code={}
 for fn,at,n in(('func_15096934',g.SETUP,15),('func_15048A40',g.COS,12),('func_150489B0',SINE,36),('func_15043D90',g.MATRIX,54)):
  b=(r.O/('original-'+fn+'.bin')).read_bytes();assert len(b)==4*n;code.update({at+4*i:w for i,w in enumerate(struct.unpack('>%dI'%n,b))})
 return code
@lru_cache(None)
def lookup():
 base,b=sections(r.B/'conker/build/conker.us.elf')['.game_data'];return {p:b[p-base]for p in range(0x80099E00,0x8009A820)}
def cosine(phase):
 a=(phase-64)&255;m=lookup()
 if a<=64:return g.read(m,0x8009A220+4*a)
 if a<=128:return g.read(m,0x8009A420-4*a)^0x80000000
 if a<=192:return g.read(m,0x8009A020+4*a)^0x80000000
 return g.read(m,0x8009A620-4*a)
def initial_matrix():return [g.bits((i+1)*.125)for i in range(16)]
def expected_matrix(args):
 out=initial_matrix()
 for row in range(3):
  for col in range(3):out[row*4+col]=g.fp(out[row*4+col],args[4+row],'mul')
 out[12:15]=args[7:10];return out
class Connected(g.Oracle):
 def __init__(self,words,c,initial):
  super().__init__(words,initial,c,connected=helpers());self.snapshots=[];self.matrix_args=None
 def execute(self,w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  if op==17 and rs==16 and fn==7:self.f[w>>6&31]=self.f[rd]^0x80000000;self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(g.u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==g.MATRIX:self.matrix_args=a
  if t==EULER:assert a==(g.STACK+self.c.phase-168,0,self.matrix_args[2],0),('Euler ABI',a,self.matrix_args)
  if t==PACK:
   assert a==(g.STACK+self.c.phase-168,self.matrix_args[0]);self.snapshots.append(tuple(self.get(a[0]+4*i,4)for i in range(16)))
 def hook(self,t):
  a=self.calls[-1][1]
  if t==EULER:
   for i,v in enumerate(initial_matrix()):self.put(a[0]+4*i,v,4)
  else:
   assert t==PACK
   for i in range(16):self.put(a[1]+4*i,self.get(a[0]+4*i,4)^0x5A5A5A5A,4)
  self.clobber(0x87654321)
def main():
 target_packet.prepare()
 images=g.streams();cases=executions=0;seen=set()
 for phase in range(256):
  for frame in(0,1):
   c=g.Case(state=1+(phase&1)*2,slot=phase%26,kind=4+((phase>>1)&1),phaseByte=phase,view=(0,3,0xABCDFFFF)[phase%3],frame=frame,seed=phase,phase=frame*8)
   initial=g.fixture(c);initial.update(lookup());oldwave=g.wave
   try:g.wave=lambda _:cosine(phase);wanted,calls,answer=g.reference(initial,c)
   finally:g.wave=oldwave
   args=next(a for t,a in calls if t==g.MATRIX);matrix=expected_matrix(args)
   for i,v in enumerate(matrix):g.put(wanted,args[0]+4*i,v^0x5A5A5A5A)
   states=[]
   for label,words in images:
    m=Connected(words,c,dict(initial));m.run();seen.update(m.visits&set(helpers()))
    assert [(t,a)for t,a in m.calls if t in(g.SETUP,g.COS,g.MATRIX)]==calls
    assert m.snapshots==[tuple(matrix)]and m.r[2]==answer and g.public(m.memory)==g.public(wanted),(label,c)
    assert next(a for t,a in m.calls if t==SINE)==((phase-64)&255,)
    states.append((m.calls,g.public(m.memory),m.snapshots));executions+=1
   assert states.count(states[0])==4;cases+=1
 missing=set(helpers())-seen;assert missing==set(range(0x15096964,0x15096970,4))and all(helpers()[p]==0 for p in missing),[hex(p)for p in sorted(missing)]
 q=dict(function=r.FN,cases=cases,executions=executions,original_helper_words=len(helpers()),reachable_helper_words_visited=len(seen),unreachable_zero_alignment_words=3,all256_cosine_phase_bytes=True,independent_lookup_values_all_scaled_matrix_floats_and_public_state=True,private_matrix_provider_addresses_and_ABI_checked=True,bounded_services=['Euler matrix constructor','fixed-point matrix packer'],source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
 (r.O/'replay-connected-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
