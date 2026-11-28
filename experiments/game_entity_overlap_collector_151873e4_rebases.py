"""Actual GNU independent bindings and rejection of full-image mutations."""
from pathlib import Path
from tools.experiments import game_entity_overlap_collector_151873e4_packet as target_packet
import json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_entity_overlap_collector_151873e4_match as objects
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);routes=[]
 for label,path in(('raw','selected-owner.o'),('retail','original-target.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):
  raw,refs=payload(O/path,objects.FN);text=(O/'original-target.s').read_text()if label=='retail'else assembly(raw,refs,objects.FN);obj=where/(label+'.o');objects.assemble(text,obj);routes.append((label,obj,raw,refs))
 names=sorted({n for rows in routes[0][3].values()for _,n in rows});assert len(names)==13;links=0
 for group in range(4):
  entry=objects.ENTRY+group*0x1000000;syms={n:(0x16010000+group*0x1000000+i*0x10000+(0,0x7ffc,0x8000,0xfffc)[(group+i)%4])if n.startswith('func_')else(0x80020000+group*0x1000000+i*0x20000+(0,0x7ffc,0x8000,0xfffc)[(group+i)%4])for i,n in enumerate(names)};wanted=objects.prior.bound_blob(routes[0][2],routes[0][3],syms)
  for label,obj,_,_ in routes:
   script=where/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',objects.FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(obj)],capture_output=True,text=True);assert p.returncode==0,p.stderr;data=sections(elf)['.text'][1];assert list(struct.unpack_from('>127I',data))==wanted and not any(data[508:]);links+=1
 actual=(O/'image-qualification/actual-selected.elf').read_bytes();wanted=(O/'image-qualification/predicted.elf').read_bytes();assert actual==wanted
 positions={n:elf_slot_offset(wanted,a,4)for n,a in(('target-entry',objects.ENTRY),('saved-register-store',objects.ENTRY+4),('private-count-spill',objects.ENTRY+404),('signed-pointer-delta-divide',objects.ENTRY+468),('retained-unreachable-word',objects.ENTRY+52),('matched-neighbor',0x15185454),('original-caller-JAL',0x15186c48),('external-coefficient',0x800a7378),('related-provider-argument-store',0x150a5e44))};rejected=[]
 for name,at in positions.items():
  bad=bytearray(actual);bad[at]^=1
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('image mutation accepted',name))
 for name,symbol,field,value in(('wrong-target-extent',objects.FN,8,504),('wrong-provider-definition','func_150A5E44',4,0x150a5e48),('wrong-provider-extent','func_150A5E44',8,24)):
  pos=next(p for p,n,_,_ in symbol_rows(wanted)if n==symbol);bad=bytearray(actual);struct.pack_into('>I',bad,pos+field,value)
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('named mutation accepted',name))
 bad=bytearray(actual);bad[24]^=4
 try:predict_metadata(wanted,bytes(bad))
 except AssertionError:rejected.append('changed-ELF-header')
 else:raise AssertionError('header mutation accepted')
 q=dict(GNU_links=links,rebase_groups=4,all127_words_and29_bindings_exact=True,independent_global_and_call_rebases=True,signed_HI16_LO16_carries=True,strict_image_rejected_controls=rejected,whole_image_exclusions=0,source_installed=target_packet.installed(),matching_credit=0);(O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
