"""Actual GNU code/table links, independent globals and strict full-image controls."""
from pathlib import Path
from tools.experiments import game_preset_pointer_selector_1519003c_packet as target_packet
import json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_preset_pointer_selector_1519003c_match as objects
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);routes=[];ids=objects.validate_pool(O/'selected-owner.o')['.rodata'][1]
 pool='\n.section .rodata, "a"\n.balign 4\n'
 for i,(_,owner,offset)in enumerate(ids):
  assert owner==objects.FN
  if i in(0,122):name='jtbl_800A7DC0'if i==0 else'jtbl_800A7FA8';pool+='.globl '+name+'\n'+name+':\n'
  pool+=f'.word {objects.FN}+0x{offset:X}\n'
 for label,path in(('raw',O/'selected-owner.o'),('retail',O/'original-target.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  raw,refs=payload(path,objects.FN)
  text=(O/'original-target.s').read_text()if label=='retail'else assembly(raw,refs,objects.FN)
  obj=where/(label+'.o');objects.assemble(text+pool,obj);routes.append((label,obj,raw,refs))
 presets=sorted(set(objects.retail_map())-{0});links=0
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=objects.ENTRY+group*0x1000000;base=0x80500000+group*0x1000000+low
  syms={f'D_{v:08X}':0x80010000+group*0x1000000+i*0x20000+(0,0x7ffc,0x8000,0xfffc)[(i+group)%4]for i,v in enumerate(presets)}
  bound=dict(syms,**{'.rodata':base,'jtbl_800A7DC0':base,'jtbl_800A7FA8':base+488});wanted=bound_blob(routes[0][2],routes[0][3],bound)
  expected_tables=struct.pack('>145I',*[entry+offset for _,_,offset in ids])
  for label,obj,raw,refs in routes:
   script=where/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf')
   script.write_text(f'PHDRS {{ code PT_LOAD FLAGS(5); tables PT_LOAD FLAGS(4); }}\nSECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} :code\n.rodata 0x{base:X} : SUBALIGN(4) {{ *(.rodata) }} :tables\n/DISCARD/ : {{ *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.comment) *(.note*) }} }}\n')
   p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',objects.FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(obj)],capture_output=True,text=True);assert p.returncode==0,p.stderr
   data=sections(elf);assert list(struct.unpack_from('>120I',data['.text'][1]))==wanted
   assert data['.rodata'][0]==base and data['.rodata'][1][:580]==expected_tables and not any(data['.rodata'][1][580:]);links+=1
 actual=(O/'image-qualification/actual-selected.elf').read_bytes();wanted=(O/'image-qualification/predicted.elf').read_bytes();assert actual==wanted
 positions={name:elf_slot_offset(wanted,address,4)for name,address in(('target-entry',objects.ENTRY),('last-table-entry',objects.LOW+88),('adjacent-coefficient',objects.LOW+92),('matched-neighbor',0x1519021c),('first-original-JAL',0x15025510),('second-original-JAL',0x15027f88))};rejected=[]
 for name,at in positions.items():
  bad=bytearray(actual);bad[at]^=1
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('unexpected image mutation accepted',name))
 for name,symbol,field,value in(('wrong-target-extent',objects.FN,8,476),('wrong-anchor-cycle-definition','jtbl_800A7FA8',4,objects.LOW+4)):
  pos=next(p for p,n,_,_ in symbol_rows(wanted)if n==symbol);bad=bytearray(actual);struct.pack_into('>I',bad,pos+field,value)
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('changed named record accepted',name))
 bad=bytearray(actual);bad[24]^=4
 try:predict_metadata(wanted,bytes(bad))
 except AssertionError:rejected.append('changed-ELF-header')
 else:raise AssertionError('changed header accepted')
 q=dict(GNU_links=links,rebase_groups=4,all120_words_and42_external_bindings_exact=True,original_internal_PC16_bindings=2,table_R_MIPS_32_entries_per_link=145,table_pool_bytes=580,two_table_stride_bytes=488,
  code_table_and_independent_preset_rebases=True,signed_HI16_LO16_carries=True,strict_image_rejected_controls=rejected,whole_image_exclusions=0,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
