"""Effective controls for signed coordinates, late reads, size and call ABI."""
from tools.experiments import game_record_quad_effect_1501474c_packet as target_packet
import json
from tools.tests import game_record_quad_effect_1501474c_reference as g
def main():
 target_packet.prepare()
 words=g.streams()[1];controls=[]
 fixtures=[('missing-flag',9,lambda w:w&~4,g.Case()),('unsigned-center',4,lambda w:(w&0x03ffffff)|(37<<26),g.Case(dims=(-32768,1,2,3,4,5))),('wrong-dimension',27,lambda w:(w&~65535)|8,g.Case()),('float-negation-integer-direction',60,lambda w:w^0x800,g.Case()),('wrong-height',162,lambda w:(w&~65535)|6,g.Case()),('wrong-packed-byte',174,lambda w:(w&~65535)|127,g.Case(second=0xffffffff)),('wrong-factory-class',229,lambda w:w+1,g.Case()),('wrong-copy-size',254,lambda w:w-4,g.Case()),('wrong-return',255,lambda w:w+1,g.Case())]
 # Locate semantic operations by their guarded stream rather than assume a
 # scheduler's instruction index for the call size and class controls.
 target=g.streams()[2]
 fixtures=[(label, next(i for i,w in enumerate(words)if w==target[225])if label=='wrong-factory-class'else next(i for i,w in enumerate(words)if w==0x24060040)if label=='wrong-copy-size'else next(i for i,w in enumerate(words)if w==0x24020001)if label=='wrong-return'else index,change,c)for label,index,change,c in fixtures]
 for label,index,change,c in fixtures:
  altered=words[:];assert change(altered[index])!=altered[index];altered[index]=change(altered[index]);m=g.Oracle(altered,c);failure=g.finish(m);model=g.Semantics(c);model.run()
  assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),('ineffective',label,index)
  controls.append(label)
 # Prove the scheduling block's complete memory/FP effects and all live GPR
 # outputs directly, without consulting retail words. Dead caller temporaries
 # may differ; A0..A3 and every callee-saved register must remain identical.
 from tools.experiments.game_record_quad_effect_1501474c_normalize import normalize
 data,refs=g.payload(g.O/'qualified-owner.o','func_1501474C');changed,newrefs=normalize(data,refs)
 raw=list(__import__('struct').unpack('>261I',data));mapped=list(__import__('struct').unpack('>261I',changed))
 live=(0,4,5,6,7,*range(16,24),26,27,28,29,30,31)
 for seed in range(32):
  pair=[]
  for stream in(raw,mapped):
   m=g.Oracle(stream,g.Case(first=(seed*0x19283741)&0xffffffff));m.r[16]=m.c.record
   m.f[0]=g.bits((seed-16)/8);m.f[8]=g.bits((seed+3)/16)
   for w in stream[225:247]:m.execute(w)
   pair.append(m)
  assert pair[0].memory==pair[1].memory and pair[0].f==pair[1].f and all(pair[0].r[i]==pair[1].r[i]for i in live),seed
 q=dict(effective_instruction_controls=controls,count=len(controls),closed_schedule_block_state_cases=32,closed_block_uses_no_retail_words=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
