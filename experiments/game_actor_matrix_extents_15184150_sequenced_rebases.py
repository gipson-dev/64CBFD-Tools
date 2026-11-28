"""Real GNU links, closed spill-slot proof, and effective guard/image controls."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
import csv,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_match as objects
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_resource_record_query_150eb484_image import predict_metadata

def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);routes=[];guards=json.loads((O/'selected.json').read_bytes())['guards'];raw_words=objects.bound(O/'selected-owner.o')
 offsets=[]
 for i,w in enumerate(raw_words):
  if (w>>21)&31==29 and w>>26 in(35,43,49,57):offsets.append((i,w&65535))
 assert [(i,n)for i,n in offsets if n in(24,28,56,60)]==[(17,56),(25,56),(34,28),(39,28)]
 assert [((raw_words[g['index']]>>26),(raw_words[g['index']]>>16)&31,g['replacement']&65535)for g in guards]==[(43,24,60),(35,4,60)]
 for g in guards:assert g['replacement']-g['expected']==4 and (g['replacement']&65535)+4<=64
 for label,path in(('raw-four-guarded','selected-owner.o'),('retail','original-target.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):
  raw,refs=payload(O/path,objects.FN)
  if label=='raw-four-guarded':
   raw=bytearray(raw)
   for g in guards:assert struct.unpack_from('>I',raw,g['index']*4)[0]==g['expected'];struct.pack_into('>I',raw,g['index']*4,g['replacement'])
   raw=bytes(raw)
  text=(O/'original-target.s').read_text()if label=='retail'else assembly(raw,refs,objects.FN);obj=where/(label+'.o');objects.assemble(text,obj);routes.append((label,obj,raw,refs))
 names=sorted({n for rows in routes[0][3].values()for _,n in rows});assert len(names)==4 and len(routes[0][3])==7;links=0
 for group in range(4):
  entry=objects.ENTRY+group*0x1000000;syms={n:(0x16010000+group*0x1000000+i*0x10000+(0,0x7ffc,0x8000,0xfffc)[(group+i)%4])if n.startswith('func_')else(0x80020000+group*0x1000000+i*0x20000+(0,0x7ffc,0x8000,0xfffc)[(group+i)%4])for i,n in enumerate(names)};wanted=objects.prior.bound_blob(routes[0][2],routes[0][3],syms)
  for label,obj,_,_ in routes:
   script=where/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',objects.FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(obj)],capture_output=True,text=True);assert q.returncode==0,q.stderr;data=sections(elf)['.text'][1];assert list(struct.unpack_from('>134I',data))==wanted and not any(data[536:]);links+=1
 actual=(O/'image-qualification/actual-selected.elf').read_bytes();wanted=(O/'image-qualification/predicted.elf').read_bytes();assert actual==wanted
 points=(('target-entry',objects.ENTRY),('saved-RA-store',objects.ENTRY+8),('model-spill',objects.ENTRY+68),('actor-spill',objects.ENTRY+136),('ordered-y-negation',objects.ENTRY+280),('retained-unreachable-word',objects.ENTRY+120),('matched-parent',0x15184df0),('original-caller-JAL',0x15184eec),('preserved-parent-coefficient',0x800a7378));rejected=[]
 for name,va in points:
  at=elf_slot_offset(wanted,va,4);bad=bytearray(actual);bad[at]^=1
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('Image mutation accepted',name))
 for name,symbol,field,value in(('wrong-target-extent',objects.FN,8,532),('wrong-dimension-table-definition','D_800D1C90',4,0x800d1c94)):
  pos=next(p for p,n,_,_ in symbol_rows(wanted)if n==symbol);bad=bytearray(actual);struct.pack_into('>I',bad,pos+field,value)
  try:predict_metadata(wanted,bytes(bad))
  except AssertionError:rejected.append(name)
  else:raise AssertionError(('Named mutation accepted',name))
 bad=bytearray(actual);bad[24]^=4
 try:predict_metadata(wanted,bytes(bad))
 except AssertionError:rejected.append('changed-ELF-header')
 else:raise AssertionError('Header mutation accepted')
 csvtext=(O/'selected-guards.csv').read_text();reader=csv.DictReader(io.StringIO(csvtext));fields=reader.fieldnames;rows=list(reader);guard_controls=[]
 for index,row in enumerate(rows):
  if row['function']!=objects.FN:continue
  mutated=[dict(r)for r in rows];mutated[index]['expected']=f"0x{int(row['expected'],0)^1:08X}";path=where/('wrong-expected-'+row['offset']+'.csv')
  with path.open('w',newline='')as out:writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writeheader();writer.writerows(mutated)
  for kind in('generic','generated'):
   try:
    if kind=='generic':objects.pc.emit_padded_assembly(O/'selected-owner.o',O/'baseline/conker/retail_layout.us.txt',objects.OWNER,word_patches_path=path)
    else:objects.pg.emit_padded_assembly(O/'selected-owner.o',O/'baseline/conker/asm/1B1600.s',filename=objects.OWNER,word_patches_path=path)
   except(ValueError,AssertionError):guard_controls.append(kind+':'+row['offset'])
   else:raise AssertionError(('Incorrect guard expected word accepted',kind,row['offset']))
 q=dict(GNU_links=links,rebase_groups=4,all134_words_and7_bindings_exact=True,independent_global_and_call_rebases=True,signed_HI16_LO16_carries=True,private_spill_pairs=1,all_other_private_offsets_unchanged=True,private_slots_disjoint_from_RA_and_outgoing_homes=True,strict_image_rejected_controls=rejected,expected_word_guard_controls_rejected=guard_controls,whole_image_exclusions=0,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()