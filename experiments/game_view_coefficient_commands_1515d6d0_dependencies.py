"""Fresh full structural audits of the fingerprinted 410-compile header witnesses."""
import ast,collections,hashlib,json,struct,types
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.experiments.game_record_address_relocator_match import dependent_sections
def main():
 T=getattr(p,'TOOLROOT',p.R/'tools');path=T/'experiments/game_channel_command_poller_header_audit.py'
 fn=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit_owner')
 ns=dict(collections=collections,struct=struct,same_functions=same_functions,symbol_rows=symbol_rows,dependent_sections=dependent_sections,match=types.SimpleNamespace(sha=lambda b:hashlib.sha256(b).hexdigest()))
 exec(compile(ast.Module(body=[fn],type_ignores=[]),str(path),'exec'),ns);audit=ns['audit_owner']
 report=json.loads((p.O/'header-dependency-audit.json').read_bytes());assert report['owners']==198 and not report['errors'] and report['actual_compiler_invocations']==410
 raw_count=functions=0
 for row in report['consumers']:
  before=p.R/row['before_object'];after=p.R/row['after_object'];frozen=p.B/row['object']
  assert p.sha(before)==row['before_sha256'] and p.sha(after)==row['after_sha256'] and p.sha(frozen)==row['baseline_padded_sha256']
  assert json.loads(json.dumps(audit(frozen,before)))==row['frozen_comparison']
  result=audit(before,after);assert json.loads(json.dumps(result))==row['prototype_effect'];functions+=result['functions_fixed']
  root=before.parents[len(p.Path(row['object'].removeprefix('conker/build/')).parts)-1]
  for raw in row['raw_objects']:
   x=root/raw['path'];y=root.parent/'after'/raw['path'];assert p.sha(x)==raw['before_sha256'] and p.sha(y)==raw['after_sha256']
   result=audit(x,y);assert json.loads(json.dumps(result))=={k:v for k,v in raw.items() if k not in ('path','before_sha256','after_sha256')};raw_count+=1
 ld=(p.B/'conker/build/conker.ld').read_text();assert '/DISCARD/ :' in ld and '*(*);' in ld
 result=dict(function=p.FN,header_consumers=198,fingerprinted_actual_compiler_invocations_reused=410,fresh_complete_padded_pair_audits=198,fresh_raw_pair_audits=raw_count,padded_functions_and_bindings_fixed=functions,all_retained_sections_flags_symbols_and_relocations_fixed=True,stale_baseline_debug_only=5,new_header_debug_only=5,unchanged_original_linker_debug_discard_policy=True,added_image_exclusions=0,production_dependencies_preserved=True,source_installed=False,matching_credit=0)
 (p.O/'header-dependency-recheck.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
