"""Actual independent GNU links and strict whole-image mutation controls."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_type_parameter_defaults_151216f8_match as objects
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
FN='func_151216F8'
def main():
 target_packet.prepare()
 w=O/'rebases';w.mkdir(exist_ok=True);routes=[]
 for label,p in(('raw',O/'selected-owner.o'),('retail',O/'original-target.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  raw,refs=payload(p,FN);path=w/(label+'.o');objects.assemble(assembly(raw,refs,FN),path);routes.append((label,path,raw,refs))
 assert all(rs==routes[0][3]for _,_,_,rs in routes)
 links=0
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=0x151216f8+group*0x1000000;syms={'D_800BE9F0':0x80010000+group*0x1000000+low};wanted=bound_blob(routes[1][2],routes[1][3],syms)
  for label,path,raw,refs in routes:
   script=w/(str(group)+'-'+label+'.ld');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf')
   q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(path)],capture_output=True,text=True);assert q.returncode==0,q.stderr
   blob=sections(elf)['.text'][1];assert not any(blob[460:]);words=list(struct.unpack_from('>115I',blob))
   assert words==bound_blob(raw,refs,syms)
   if label=='raw':words[38],words[39]=words[39],words[38]
   assert words==wanted;links+=1
 good=(O/'image-qualification/predicted.elf').read_bytes();actual=(O/'image-qualification/actual-selected.elf').read_bytes();assert good==actual
 positions={name:elf_slot_offset(good,address,4)for name,address in(
  ('unreachable-word-106',0x151216f8+4*106),('matched-reset-neighbor',0x151218c4),('first-original-JAL',0x1511fef4),('second-original-JAL',0x1512036c),('target-return-word',0x151216f8+4*11),('protected-initialized-data',0x80082b20))}
 rejected=[]
 for name,offset in positions.items():
  bad=bytearray(actual);bad[offset]^=1
  try:predict_metadata(good,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('unplanned executable/data mutation accepted',name))
 pos=next(p for p,n,_,_ in symbol_rows(good)if n==FN);bad=bytearray(actual);struct.pack_into('>I',bad,pos+8,456)
 try:predict_metadata(good,bytes(bad))
 except AssertionError:rejected.append('wrong-named-symbol-extent')
 else:raise AssertionError('changed symbol extent accepted')
 bad=bytearray(actual);bad[24]^=4
 try:predict_metadata(good,bytes(bad))
 except AssertionError:rejected.append('changed-ELF-header')
 else:raise AssertionError('changed header accepted')
 q=dict(GNU_links=links,rebase_groups=4,raw_direct_words=113,independent_schedule_words=2,normalized115_words_and_bindings_exact=True,signed_HI16_LO16_carries=True,independent_global_addresses=True,strict_image_rejected_controls=rejected,whole_image_exclusions=0,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
