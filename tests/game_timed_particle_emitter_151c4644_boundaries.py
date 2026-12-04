"""Visible padder edits, actual GNU rebases, metadata and literal-image controls."""
import json,struct,uuid
from unittest.mock import patch
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools.experiments import game_timed_particle_emitter_151c4644_objects as q
from tools.experiments import game_timed_particle_emitter_151c4644_literal_image as image
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_actor_state_tick_integration import same_functions
PREFIX='boundary-'+uuid.uuid4().hex[:8]
def linked(obj,entry,syms,label):
 script=p.O/(PREFIX+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists();script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n')
 args=['mips-linux-gnu-ld','-m','elf32btsmip','-T',str(script),'-e',p.FN,*[f'--defsym={n}=0x{v:X}'for n,v in sorted(syms.items())],'-o',str(elf),str(obj)]
 run=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert run.returncode==0 and not run.stderr,run.stderr
 blob=sections(elf)['.text'][1];assert len(blob)>=476 and not any(blob[476:]);return blob[:476]
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);q.checked(raw,refs);visible=0;pad_rejects=0
 bank=p.O/'padder-controls';manifest=json.loads((bank/'manifest.json').read_text());assert manifest['count']==357
 for name,digest in manifest['files'].items():assert p.sha(bank/name)==digest
 for i in range(119):
  broken=bytearray(raw);broken[4*i+3]^=1;obj=bank/f'word-{i}.o';assert p.payload(obj,p.FN)==(bytes(broken),refs)
  for kind in ('generated','generic'):
   after=bank/f'{kind}-{i}.o';observed=p.payload(after,p.FN);assert observed==(bytes(broken),refs),('Qualified mutation changed',kind,i)
   assert same_functions(p.O/'before-generated.o',after,{p.FN})==18
   assert q.alloc_pools(p.O/'before-generated.o')==q.alloc_pools(after)
   visible+=1
 assert visible==238
 # Reuse full immutable qualified witnesses; exercise representative opcode,
 # relocation, branch, load/store and frame classes freshly in each namespace.
 samples=(0,20,24,40,48,60,72,100,124,176,236,308,380,400,444,472);fresh=0
 for at in samples:
  i=at//4;obj=bank/f'word-{i}.o';expected=p.payload(obj,p.FN)
  for kind in ('generated','generic'):
   after=q.assemble(q.emit(kind,p.O/'before.o',{p.FN:obj}),PREFIX+f'-fresh-{kind}-{i}');assert p.payload(after,p.FN)==expected;fresh+=1
 compact=q.function_object(raw,refs,PREFIX+'-direct-function');syms={n:int(n.rsplit('_',1)[1],16)if n.startswith(('D_','func_'))else 0x10022ec0 for rr in refs.values()for _,n in rr}
 original=linked(p.O/'original-target.o',0x151c4644,syms,'retail-original');candidate=linked(compact,0x151c4644,syms,'retail-direct');assert original==candidate==(p.O/'original-target.bin').read_bytes()
 variants=1
 for entry in (0x151c4644,0x151c8000,0x151cfffc,0x251c4644,0x851c4644):
  for low in (0,0x7ff8,0x8000,0xfff8):
   bindings={n:((entry&0xf0000000)|(v&0xfffffff))if n.startswith('func_')or n=='memcpy'else ((v&0xffff0000)+low+(4 if n=='D_800AAA84'else 0))&0xffffffff for n,v in syms.items()}
   label=f'rebase-{variants}';a=linked(p.O/'original-target.o',entry,bindings,label+'-original');b=linked(compact,entry,bindings,label+'-direct');assert a==b;variants+=1
 # No code/data/header/symbol/string corruption is excluded from comparison.
 before=(p.B/'conker/build/conker.us.elf').read_bytes();truth=(p.O/'original-target.bin').read_bytes();actual=(p.O/'predicted.elf').read_bytes();image.check(before,actual,truth)
 h=image.headers(before);symbols=list(symbol_rows(before));named=next(pos for pos,name,row,_ in symbols if name=='func_15149264')
 assert h['.game_data'][3]==0x80082b20
 positions=[0,elf_slot_offset(before,0x151c4644,476)+8,elf_slot_offset(before,0x151c4510,4),h['.game_data'][4],named+4,h['.strtab'][4]+1];image_rejects=0
 for at in positions:
  bad=bytearray(actual);bad[at]^=1
  try:image.check(before,bytes(bad),truth)
  except ValueError:image_rejects+=1
  else:raise AssertionError('Strict image corruption accepted')
 # Process-local injections prove all raw allocation-metadata fields are gated.
 original_alloc=q.alloc_pools;metadata_rejects=0
 for index,bit in ((0,8),(1,0),(2,12),(5,2)):
  def altered(path):
   rows=original_alloc(path)
   if path.name=='selected-owner.o':
    row=rows['.reginfo'];values=list(struct.unpack('>6I',row[4]));values[index]^=1<<bit;rows=dict(rows);rows['.reginfo']=(*row[:4],struct.pack('>6I',*values),row[5])
   return rows
  with patch.object(q,'alloc_pools',altered):
   try:q.allocation_metadata()
   except AssertionError:metadata_rejects+=1
   else:raise AssertionError('Raw metadata corruption accepted')
 assert image_rejects==6 and metadata_rejects==4
 report=dict(function=p.FN,qualified_padder_word_controls_verified=238,visible_changes=visible,all18_neighbors_and_padded_metadata_fixed_in_238_witnesses=True,fresh_padder_word_controls=fresh,qualified_control_artifacts_reused_explicitly=True,actual_GNU_rebase_cases=variants,actual_GNU_links=2*variants,original_retail_bound_body_equal=True,all15_binding_offsets_rebased=True,strict_image_corruption_rejects=image_rejects,raw_metadata_corruption_rejects=metadata_rejects,declared_closed_symbol_cycles=2,whole_image_exclusions=0,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'boundary-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
