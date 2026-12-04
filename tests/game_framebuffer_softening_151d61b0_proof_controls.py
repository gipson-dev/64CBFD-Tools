"""Mutated actual words/bindings plus direct dependency and RAM-alias controls."""
import json,struct
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.experiments.game_framebuffer_softening_151d61b0_relation import prove,commute,U
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);positive=prove(raw,refs,truth,tr);values=[w[0] for w in struct.iter_unpack('>I',raw)];rejected=[]
 specs=[('wrong-return-copy',149,0x00401025),('wrong-saved-register',2,values[2]^(1<<16)),('wrong-height-predicate',9,values[9]^(1<<26)),('wrong-stack-pop',154,0x27bd0018),('reserved-shift-encoding',12,values[12]|(1<<21))]
 for label,predicate,change in [('wrong-pixel-mask',lambda w:w>>26==12 and w&65535==62,lambda w:(w&~65535)|30),('wrong-output-position',lambda w:w>>26==41 and w&65535==2,lambda w:w&~65535),('wrong-right-prefetch',lambda w:w>>26==37 and w&65535==6,lambda w:(w&~65535)|2)]:
  index=next(i for i,w in enumerate(values) if predicate(w));specs.append((label,index,change(values[index])))
 for label,index,word in specs:
  assert values[index]!=word;bad=bytearray(raw);struct.pack_into('>I',bad,index*4,word)
  try:prove(bytes(bad),refs,truth,tr)
  except AssertionError:rejected.append(dict(label=label,source_index=index))
  else:raise AssertionError(('Ineffective schedule proof control',label))
 binding={k:list(v) for k,v in refs.items()};at=next(iter(binding));kind,name=binding[at][0];binding[at]=[(kind,name+'_wrong')]
 try:prove(raw,binding,truth,tr)
 except AssertionError:rejected.append(dict(label='wrong-dimension-binding',source_index=at//4))
 else:raise AssertionError('Changed binding unexpectedly accepted')
 dependencies=[('GPR-read-write',0x01204025,0x01004825),('overlapping-halfwords',0xa48f0002,0x94890002),('unknown-distinct-bases',0xa48f0002,0x94a90006),('branch-barrier',0x94890006,0x10000002)]
 for label,x,y in dependencies:assert not commute(x,y)[0],label
 assert commute(0xa48f0002,0x94890006)[0]
 wraps=[0,1,2,0x50000,0x7ffffffe,0x80000000,0xfffffffa,0xfffffffc,0xfffffffe,0xffffffff]
 for base in wraps:
  a={U(base+2+i) for i in range(2)};b={U(base+6+i) for i in range(2)};assert not a&b
 # For every32-bitbase, translation modulo2^32 is bijective. Therefore
 # offset-byte sets disjoint before translation remain disjoint afterward.
 assert not {U(2+i) for i in range(2)}&{U(6+i) for i in range(2)}
 swaps=positive['adjacent_dependency_preserving_swaps'];memory_swaps=[row for row in swaps if row['memory_left'] and row['memory_right'] and 'store' in (row['memory_left']['kind'],row['memory_right']['kind'])]
 report=dict(function=p.FN,effective_word_binding_controls=rejected,direct_dependency_controls=[row[0] for row in dependencies],positive_disjoint_RAM_commutation=True,explicit_wrap_bases=len(wraps),arbitrary_base_disjointness_uses_modular_translation_bijection=True,scheduled_adjacent_swaps=len(swaps),memory_store_commutations=memory_swaps,proof_core_unmodified=True,source_installed=False,matching_credit=0)
 (p.O/'proof-controls.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='memory_store_commutations'}),flush=True)
if __name__=='__main__':main()
