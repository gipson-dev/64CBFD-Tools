"""Independent zone indices and provider-pointer changes, including native32."""
from pathlib import Path
import json,shutil
from unittest.mock import patch
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.tests import game_actor_death_state_15053430_guest as g
from tools.tests import game_actor_death_state_15053430_native as native
from tools.tests import game_actor_death_state_15053430_abi as abi

def main():
 base=p.O;original=tuple(g.cases());assert len(original)==1160
 def cases():
  yield from original
  for index in range(256):
   for mutation in (0,2):yield g.Case(flags=0x44,answer=2,zone=index,mutation=mutation,seed=index%8,phase=(index&1)*8,rm=index%4)
  for seed in range(8):
   for rm in range(4):yield g.Case(flags=0x64,answer=2,zone=seed,mutation=15,seed=seed,phase=8,rm=rm)
 work=base/'zone-boundary-native';assert not work.exists();work.mkdir()
 for name in ('selected-source.c','actual-before-commands.json','original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','actual-selected-raw.o'):
  shutil.copyfile(base/name,work/name);assert p.sha(base/name)==p.sha(work/name)
 assert p.sha(work/'selected-source.c')==p.MANIFEST['selected_sha256']
 with patch.object(p,'O',work),patch.object(g,'cases',cases):
  g.main();native.main();abi.main()
 guest=json.loads((work/'guest-screen.json').read_bytes());host=json.loads((work/'native.json').read_bytes());types=json.loads((work/'abi.json').read_bytes());assert guest['executions']==8520 and host['executions']==5049 and types['native_LTO_cases']==1683
 report=dict(function=p.FN,extra_independent_zone_cases=512,extra_provider_mutation_cases=32,both_zone_tables_all256_indices=True,guest_executions=8520,native_executions=5049,native_LTO_cases=1683,effective_native_controls=len(host['effective_source_controls']),source_sha256=p.sha(work/'selected-source.c'),same_semantic_source_and_layout_guards=True,source_installed=False,matching_credit=0)
 (base/'zone-boundary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
