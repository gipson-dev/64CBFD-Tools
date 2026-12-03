"""Bounded instruction-driven proof using the established packet-frame core."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from collections import Counter
from unittest.mock import patch
import json,sys
from tools.tests import game_sibling_preset_150b5c38_symbolic as old
core=old.core;ENTRY=0x150f0a24;POINT=0x30000;SUBMIT=0x15152b38;COEFF=(0x800a1854,0x800a1858,0x800a185c)
class Machine(old.Machine):
 def __init__(self,words):self.reads=Counter();super().__init__(words)
 def load(self,a,n):
  if not core.STACK-144<=a<core.STACK:self.reads[a,n,self.epoch]+=1
  return super().load(a,n)
 def call(self,t):assert t==old.SUBMIT;super().call(t)
def observe(m):return old.observe(m),m.reads
def model(words):
 m=Machine(words).finish();assert len(m.calls)==1 and len(set(m.visits))==114 and not m.public_writes
 return m
def main():
 raw,refs=p.payload(p.O/'candidate07-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert len(raw)==len(truth)==456
 symbols=dict(func_15152B38=SUBMIT,**dict(zip(('D_800A1854','D_800A1858','D_800A185C'),COEFF)))
 with patch.multiple(old,ENTRY=ENTRY,POINT=POINT,SUBMIT=SUBMIT,COEFF=COEFF),patch.object(core,'ENTRY',ENTRY):
  words=old.bound_blob(raw,refs,symbols);original=old.bound_blob(truth,tr,symbols);reference=model(original);m=model(words);assert observe(m)==observe(reference)
  controls=[]
  for name,find,change in (
   ('count',lambda w:w>>26==9 and w&65535==9,lambda w:w+1),
   ('range',lambda w:w>>26==9 and w&65535==6,lambda w:w+1),
   ('resource',lambda w:w>>26==13 and w&65535==5,lambda w:w^1),
   ('position',lambda w:w>>26==35 and w>>21&31==7 and w&65535==0,lambda w:w+4),
   ('mode',lambda w:w>>26==9 and w>>16&31==5 and w&65535==255,lambda w:w-1),
   ('extra',lambda w:w>>26==9 and w>>16&31==6 and w&65535==1,lambda w:w-1),
   ('tail',lambda w:w>>26==40 and w&65535==0x8f,lambda w:w-1)):
   bad=words[:];at=next(i for i,w in enumerate(bad)if find(w));bad[at]=change(bad[at]);changed=model(bad);assert observe(changed)!=observe(reference);controls.append(dict(name=name,word=at,supported_complete_execution=True,rejected=True))
  changed=dict(symbols);changed['D_800A1854']=COEFF[1];m=model(old.bound_blob(raw,refs,changed));assert observe(m)!=observe(reference);controls.append(dict(name='coefficient-binding',supported_complete_execution=True,rejected=True))
 rebases=0
 for group,(entry,low) in enumerate(((ENTRY,0),(0x250f0a24,0x7ff8),(0x350f0a24,0x8000),(0x450f0a24,0xfff8))):
  coeff=tuple(0x80100000+0x20000*i+low for i in range(3));submit=(entry&0xf0000000)+0x210000+low;syms=dict(func_15152B38=submit,**dict(zip(('D_800A1854','D_800A1858','D_800A185C'),coeff)))
  with patch.multiple(old,ENTRY=entry,POINT=POINT+group*0x20000,SUBMIT=submit,COEFF=coeff),patch.multiple(core,ENTRY=entry,STACK=0x42008+group*0x20000):
   a=model(old.bound_blob(raw,refs,syms));b=model(old.bound_blob(truth,tr,syms));assert observe(a)==observe(b);rebases+=1
 q=dict(function=p.FN,words=114,frame=144,full_private_frame_at_call_and_return=True,all_return_registers_and_FCSR_equal=True,all_words_executed=True,symbolic_public_bytes=True,public_read_multisets_equal=True,provider_complete_packet_mutation=True,provider_outgoing_home_writes=True,void_result_not_constrained=True,rebased_proofs=rebases,effective_controls=controls,raw_private_store_and_fault_order_equal_not_claimed=True,scope='Bounded complete branchless target and actual three-argument provider boundary; reused instruction core, not an SMT proof of all contexts',source_installed=False,matching_credit=0)
 (p.O/'symbolic-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
