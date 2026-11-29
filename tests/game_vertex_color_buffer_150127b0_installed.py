from tools.experiments import game_vertex_color_buffer_150127b0_packet as p
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
from tools.experiments.game_actor_classifier_candidates import sections
import itertools,json,struct
def main():
 p.prepare();assert p.installed()
 source=p.ROOT/p.MANIFEST['source'];obj=p.ROOT/p.MANIFEST['object'];elf=p.ROOT/'conker/build/conker.us.elf'
 assert p.sha(source)==p.MANIFEST['selected_sha256']and p.sha(obj)==p.MANIFEST['padded_sha256']and p.sha(elf)==p.MANIFEST['predicted_ELF_sha256']
 address,text=sections(elf)['.game'];words=list(struct.unpack_from('>309I',text,g.ENTRY-address))
 d,refs=g.payload(obj,'func_150127B0');special=dict(allocate_memory=g.ALLOC,bzero=g.ZERO);syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};padded=g.bound_blob(d,refs,syms)
 truth=list(struct.unpack('>309I',(p.OUT/'original-function.bin').read_bytes()));assert words==padded==truth
 cases=[g.Case(flags=f,mask=m,actors=a,groups=n)for f,m,a,n in itertools.product((0,1,2,4,7,8),(1,15),(0,3),(0,7))]
 cases +=[g.Case(mutation=m)for m in range(1,9)]+[g.Case(flags=4,groups=1,pattern=1,alias=a)for a in range(1,6)]+[g.Case(flags=1,mutation=m)for m in(9,10)]+[g.Case(fail=1)]
 for c in cases:
  expected=g.Semantics(g.fixture(c),c)
  try:expected.run();wanted=None
  except g.MemoryBoundary as e:wanted=e.args
  for w in(words,padded):
   machine=g.Oracle(w,c);failure=g.finish(machine);assert(g.public(machine.memory),machine.calls,failure)==(g.public(expected.m),expected.calls,wanted),c
 q=dict(cases=len(cases),executions=2*len(cases),actual_production_ELF_and_padded_object=True,all309_words_equal_to_original=True,live_source_and_ABI_guard_files_pinned=True,independent_model_faults_and_aliases=True,source_installed=True,matching_credit=0)
 (p.OUT/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
