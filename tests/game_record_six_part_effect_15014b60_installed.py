from tools.experiments import game_record_six_part_effect_15014b60_packet as p
from tools.tests import game_record_six_part_effect_15014b60_reference as g
from tools.experiments.game_actor_classifier_candidates import sections
import json,struct
def main():
 p.prepare();assert p.installed();source=p.ROOT/p.MANIFEST['source'];obj=p.ROOT/p.MANIFEST['object'];elf=p.ROOT/'conker/build/conker.us.elf'
 assert p.sha(source)==p.MANIFEST['selected_sha256']and p.sha(obj)==p.MANIFEST['padded_sha256']and p.sha(elf)==p.MANIFEST['predicted_ELF_sha256']
 address,text=sections(elf)['.game'];words=list(struct.unpack_from('>259I',text,g.ENTRY-address))
 data,refs=g.payload(obj,'func_15014B60');syms={n:{'memcpy':g.COPY,'osGetCount':g.CLOCK}[n]if n in('memcpy','osGetCount')else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};padded=g.bound_blob(data,refs,syms)
 truth=list(struct.unpack('>259I',(p.OUT/'original-function.bin').read_bytes()));assert words==padded==truth
 count=0
 for c in g.cases():
  model=g.Semantics(c)
  try:model.run();wanted=None
  except g.MemoryBoundary as e:wanted=e.args
  for w in(words,padded):
   m=g.Oracle(w,c);failure=g.finish(m)
   assert(g.public(m.memory),m.calls,m.observed,m.children,failure)==(g.public(model.m),model.calls,model.observed,model.children,wanted),c
   if failure is None:assert m.r[2]==1
  count+=1
 q=dict(cases=count,executions=2*count,actual_production_ELF_and_padded_object=True,all259_words_equal_to_original=True,live_source_and_ABI_guard_files_pinned=True,independent_packet_model_aliases_and_faults=True,source_installed=True,matching_credit=0)
 (p.OUT/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
