from tools.experiments import game_record_radial_effect_15013de8_packet as p
from tools.tests import game_record_radial_effect_15013de8_reference as g
from tools.experiments.game_actor_classifier_candidates import sections
import json,struct
def main():
 p.prepare();assert p.installed()
 source=p.ROOT/p.MANIFEST['source'];obj=p.ROOT/p.MANIFEST['object'];elf=p.ROOT/'conker/build/conker.us.elf'
 assert p.sha(source)==p.MANIFEST['selected_sha256']and p.sha(obj)==p.MANIFEST['padded_sha256']and p.sha(elf)==p.MANIFEST['predicted_ELF_sha256']
 address,text=sections(elf)['.game'];words=list(struct.unpack_from('>109I',text,g.ENTRY-address))
 data,refs=g.payload(obj,'func_15013DE8');syms={n:int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};padded=g.bound_blob(data,refs,syms)
 truth=list(struct.unpack('>109I',(p.OUT/'original-function.bin').read_bytes()));assert words==padded==truth
 count=0
 for c in g.cases():
  expected,calls,packet=g.reference(c)
  for w in(words,padded):
   m=g.Oracle(w,c);assert g.run(m)is None
   assert(g.public(m.memory),m.calls,m.observed,m.r[2])==(expected,calls,[packet],1),c
  count+=1
 q=dict(cases=count,executions=2*count,actual_production_ELF_and_padded_object=True,all109_words_equal_to_original=True,live_source_and_ABI_guard_files_pinned=True,independent_packet_model_and_aliases=True,source_installed=True,matching_credit=0)
 (p.OUT/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
