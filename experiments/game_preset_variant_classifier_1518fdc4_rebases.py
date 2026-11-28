"""Actual GNU links for both functions and all four contiguous jump tables."""
from pathlib import Path
from tools.experiments import game_preset_variant_classifier_1518fdc4_packet as target_packet
import json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_preset_variant_classifier_1518fdc4_match as objects
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata
def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);ids=objects.validate_pool(O/'screen-owner.o')['.rodata'][1];pool='\n.section .rodata,"a"\n.balign 4\n';table_names=('jtbl_800A7B7C','jtbl_800A7D64','jtbl_800A7DC0','jtbl_800A7FA8')
 for i,(_,owner,offset)in enumerate(ids):
  if i in(0,122,145,267):name=table_names[(0,122,145,267).index(i)];pool+='.globl '+name+'\n'+name+':\n'
  pool+=f'.word {owner}+0x{offset:X}\n'
 poolobj=where/'pool.o';objects.assemble(pool,poolobj);routes=[];master=(B/'conker/asm/1BA1D0.s').read_text()
 for label,path in(('raw','screen-owner.o'),('retail','original-target.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):
  pair=[];parts=[]
  for fn,section in((objects.FN,'.text'),(objects.OTHER,'.retained')):
   if label=='retail':
    body=master.split('glabel '+fn+'\n',1)[1].split('endlabel '+fn,1)[0];text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+fn+'\n'+body+'endlabel '+fn+'\n.size '+fn+',.-'+fn+'\n';obj=where/(label+'-'+fn+'.o');truth=obj.with_suffix('.truth.o');objects.assemble(text,truth);raw,refs=payload(truth,fn);objects.assemble(text.replace('.text\n','.section '+section+',"ax"\n',1),obj)
   else:
    raw,refs=payload(O/path,fn);text=assembly(raw,refs,fn).replace('.text\n','.section '+section+',"ax"\n',1);obj=where/(label+'-'+fn+'.o');objects.assemble(text+'\n.section .rodata,"a"\n',obj)
   pair.append(obj);parts.append((raw,refs))
  routes.append((label,pair,parts))
 presets=sorted({n for raw,refs in routes[0][2]for rows in refs.values()for _,n in rows if n.startswith('D_')});assert len(presets)==19;links=0
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=objects.ENTRY+group*0x1000000;other=0x2519003c+group*0x1000000;base=0x80500000+group*0x1000000+low
  syms={n:0x80010000+group*0x1000000+i*0x20000+(0,0x7ffc,0x8000,0xfffc)[(i+group)%4]for i,n in enumerate(presets)};bindings=dict(syms,**{'.rodata':base,**dict(zip(table_names,(base,base+488,base+580,base+1068)))})
  wanted=[objects.prior.bound_blob(raw,refs,bindings)for raw,refs in routes[0][2]];table_expected=struct.pack('>290I',*[(entry if owner==objects.FN else other)+offset for _,owner,offset in ids])
  for label,pair,parts in routes:
   script=where/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text(f'PHDRS {{ code PT_LOAD FLAGS(5); retained PT_LOAD FLAGS(5); tables PT_LOAD FLAGS(4); }}\nSECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} :code\n.retained 0x{other:X} : SUBALIGN(4) {{ *(.retained) }} :retained\n.rodata 0x{base:X} : SUBALIGN(4) {{ *(.rodata) }} :tables\n/DISCARD/ : {{ *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.comment) *(.note*) }} }}\n')
   p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',objects.FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),*[str(p)for p in pair],str(poolobj)],capture_output=True,text=True);assert p.returncode==0,p.stderr
   data=sections(elf);assert list(struct.unpack_from('>158I',data['.text'][1]))==wanted[0]and list(struct.unpack_from('>120I',data['.retained'][1]))==wanted[1]
   assert data['.rodata'][0]==base and data['.rodata'][1][:1160]==table_expected and not any(data['.rodata'][1][1160:]);links+=1
 actual=(O/'image-qualification/actual-selected.elf').read_bytes();wanted=(O/'image-qualification/predicted.elf').read_bytes();assert actual==wanted
 positions={n:elf_slot_offset(wanted,a,4)for n,a in(('target-entry',objects.ENTRY),('classifier-first-table-entry',objects.HIGH),('classifier-last-table-entry',objects.LOW+88),('retained-first-table-entry',objects.OLDHIGH),('retained-last-table-entry',objects.OLDHIGH+576),('adjacent-coefficient',objects.OLDHIGH+580),('retained-selector',0x1519003c),('original-wrapper-JAL',0x1518f544))};rejected=[]
 for name,at in positions.items():
  bad=bytearray(actual);bad[at]^=1
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('image mutation accepted',name))
 for name,symbol,field,value in(('wrong-target-extent',objects.FN,8,628),('wrong-table-definition','jtbl_800A7B7C',4,objects.HIGH+4)):
  pos=next(p for p,n,_,_ in symbol_rows(wanted)if n==symbol);bad=bytearray(actual);struct.pack_into('>I',bad,pos+field,value)
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('changed named definition accepted',name))
 bad=bytearray(actual);bad[24]^=4
 try:predict_metadata(wanted,bytes(bad))
 except AssertionError:rejected.append('changed-ELF-header')
 else:raise AssertionError('changed header accepted')
 q=dict(GNU_links=links,rebase_groups=4,classifier158_and_retained120_words_exact=True,classifier_external_bindings=4,retained_external_bindings=42,original_classifier_internal_PC16_bindings=2,table_R_MIPS_32_entries_per_link=290,table_pool_bytes=1160,two_table_stride_bytes=488,retained_pool_shift_bytes=580,independent_function_table_and_preset_rebases=True,signed_HI16_LO16_carries=True,strict_image_rejected_controls=rejected,whole_image_exclusions=0,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
