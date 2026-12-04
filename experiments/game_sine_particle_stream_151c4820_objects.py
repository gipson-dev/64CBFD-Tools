"""Qualify the complete guarded owner and every unchanged allocated neighbor."""
import csv,io,json,re
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments import game_sine_particle_stream_151c4820_owner as q
from tools.experiments import game_sine_particle_stream_151c4820_metadata as metadata
from tools.experiments import game_sine_particle_stream_151c4820_latch as latch
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
def main():
 selected=json.loads((p.O/'selected.json').read_bytes());assert selected['words']==163 and selected['frame']==296 and not selected['raw_exact']and not selected['changed_neighbors']and selected['pools_fixed']
 assert p.sha(p.O/'selected-source.c')==selected['source_sha256']and p.sha(p.O/'selected-owner.o')==selected['raw_object_sha256'];rows=json.loads((p.O/'selected-guard-rows.json').read_bytes());assert len(rows)==7 and sum(bool(r['insert_after'])for r in rows)==1 and all(r['omit']=='false'for r in rows)
 base=p.B/'conker/retail_word_patches.us.csv';assert(p.O/'selected-guards.csv').read_bytes().startswith(base.read_bytes())and not any(r['function']==p.FN for r in csv.DictReader(io.StringIO(base.read_text())))
 assert same_functions(p.O/'before.o',p.O/'selected-owner.o',{p.FN})==18 and p.normalized_pools(p.O/'before.o')==p.normalized_pools(p.O/'selected-owner.o');metadata.main();latch.main();reused=0
 def assemble(text,label):
  nonlocal reused
  path=p.O/(label+'.o');source=p.O/(label+'.s')
  if path.exists():assert source.read_bytes()==text.encode();reused+=1;return path
  return q.assemble(text,label)
 outputs=[]
 for kind in('generated','generic'):
  q.GUARDS=base;before=assemble(q.emit(kind,p.O/'before.o'),'screen-before-'+kind);assert before.read_bytes()==(p.O/'before-padded-owner.o').read_bytes();original=assemble(q.emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'}),'screen-original-'+kind)
  q.GUARDS=p.O/'selected-guards.csv';after=assemble(q.emit(kind,p.O/'selected-owner.o'),'screen-selected-'+kind);assert after.read_bytes()==original.read_bytes()and p.payload(after,p.FN)==p.payload(p.O/'original-target.o',p.FN)
  assert same_functions(before,after,{p.FN})==18 and alloc_pools(before)==alloc_pools(after)and p.normalized_pools(before)==p.normalized_pools(after);outputs.append(after)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()and len(q.retained())==14
 diag=(p.O/'candidate09-sine-first-products-diagnostics.txt').read_text();codes=re.findall(r'cfe: Warning (\d+):',diag);assert set(codes)=={'594','596','513'}and codes.count('594')==codes.count('596')==1 and codes.count('513')==2679
 report=dict(function=p.FN,words=163,retail_words=164,slot_words=164,frame=296,raw_direct_words=156,raw_byte_exact=False,new_guards=7,insertions=1,omissions=0,bindings=11,neighbors=18,retained_GLOBAL_ASM=14,all_raw_and_padded_neighbors_fixed=True,both_complete_padders_and_original_substitution_equal=True,all_padded_allocatable_metadata_and_pools_fixed=True,raw_allocation_metadata_explicitly_audited=True,source_sha256=p.sha(p.O/'selected-source.c'),raw_owner_sha256=p.sha(p.O/'selected-owner.o'),padded_owner_sha256=p.sha(outputs[0]),selected_guard_ledger_sha256=p.sha(p.O/'selected-guards.csv'),guard_ledger_prefix_preserved=True,owner_objects_reused_with_identical_assembly_inputs=reused,diagnostic_bytes=len(diag.encode()),documented_CRLF_header_warning_codes={n:codes.count(n)for n in set(codes)},shared_headers_unchanged=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
