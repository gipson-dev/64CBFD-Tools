from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
import contextlib,io,json,sys
O=target_packet.OUT;from tools.tests import game_actor_ring_proximity_151987cc_symbolic as proof
def rename(words,mapping,fp=False):
 out=[]
 for w in words:
  op,rs,fn=w>>26,w>>21&31,w&63
  if fp:
   fields=(16,)if op in(49,57,53,61)else (11,)if op==17 and rs in(0,4)else(11,6)if op==17 and rs==20 else(11,16,6)if op==17 and rs==16 else()
  else:
   fields=(21,16,11)if op==0 and fn not in(16,18,25,27)else(11,)if op==0 and fn in(16,18)else(21,16)if op==0 else(16,)if op==15 else(16,)if op==17 and rs in(0,4)else(21,)if op in(49,57,53,61)else()if op==17 else(21,16)
  for shift in fields:
   reg=w>>shift&31
   if reg in mapping:w=(w&~(31<<shift))|(mapping[reg]<<shift)
  out.append(w)
 return out

def main():
 target_packet.prepare()
 raw,retail=proof.programs()
 with contextlib.redirect_stdout(io.StringIO()):expected=proof.prove(raw,retail)
 positive=[]
 for label,words in [('temporary-GPR-cycle',rename(raw,{11:12,12:11})),('temporary-FPR-cycle',rename(raw,{4:6,6:4},True))]:
  with contextlib.redirect_stdout(io.StringIO()):assert proof.prove(words,retail)==expected
  positive.append(label)
 find=lambda pred:next(i for i,w in enumerate(raw)if pred(w))
 changes={
  'frame':(0,lambda w:w-8),
  'point-home':(16,lambda w:w+4),
  'unsigned-offset':(find(lambda w:w>>26==33 and w&65535==0xe8),lambda w:(w&0x03ffffff)|(37<<26)),
  'actor-stride':(find(lambda w:w>>26==9 and w&65535==812),lambda w:w+4),
  'backward-index':(31,lambda w:(w&0xffff0000)|1),
  'identity-gate':(26,lambda w:(w&0x03ffffff)|(21<<26)),
  'head-store':(find(lambda w:w>>26==40 and w&65535==0x2d),lambda w:w+1),
  'counter-store':(find(lambda w:w>>26==40 and w&65535==0x2c),lambda w:w-1),
  'FP-multiply':(find(lambda w:w>>26==17 and w>>21&31==16 and w&63==2),lambda w:w+1),
  'result':(103,lambda w:w-1),
 }
 rejected=[]
 for label,(i,fn)in changes.items():
  words=raw[:];words[i]=fn(words[i]);assert words!=raw
  try:
   with contextlib.redirect_stdout(io.StringIO()):proof.prove(words,retail)
  except AssertionError:rejected.append(label)
  else:raise AssertionError(('Accepted wrong transfer',label))
 q=dict(positive_register_controls=positive,effective_semantic_controls=rejected,complete_inductive_transfer=expected)
 (O/'proof-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
 return q
if __name__=="__main__":main()
