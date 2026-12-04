"""All word/binding boundaries, actual GNU carries and strict whole-image controls."""
import csv,io,json,struct
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments import game_view_coefficient_commands_1515d6d0_objects as q
from tools.tests import game_view_coefficient_commands_1515d6d0_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_view_coefficient_commands_1515d6d0_image import check_literal_image
def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(4*i,[]):lines.append('.reloc .-4,'+kind+','+name)
 return '\n'.join(lines+['.size '+p.FN+',.-'+p.FN])+'\n'
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=q.checked(raw,refs)
 source=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(line for line in source[1:] if line.split(',')[1:3]==[q.OWNER,p.FN]);layout=p.O/'scoped-layout.csv';layout.write_text(source[0]+'\n'+row+'\n')
 reader=csv.DictReader(q.GUARDS.open());fields=reader.fieldnames;rows=[r for r in reader if r['function']==p.FN];assert len(rows)==45;guarded={int(r['offset'],0) for r in rows}
 out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writeheader();writer.writerows(rows);ledger=p.O/'scoped-guards.csv';ledger.write_text(out.getvalue())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=ledger),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=ledger)]
 rejected=visible=preimages=bindings=injected=0
 for at in range(0,580,4):
  changed=bytearray(raw);w=struct.unpack_from('>I',changed,at)[0];struct.pack_into('>I',changed,at,w^4)
  try:q.checked(changed,refs)
  except ValueError:rejected+=1
  else:raise AssertionError('Raw word checker accepted mutation')
  obj=q.assemble(assembly(changed,refs),'word-control-'+str(at))
  for i,emit in enumerate(emitters):
   if at in guarded:
    try:emit(obj)
    except ValueError:preimages+=1
    else:raise AssertionError('Guard accepted wrong preimage')
   else:
    padded=q.assemble(emit(obj),'word-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  try:q.checked(raw,changed)
  except ValueError:pass
  else:raise AssertionError('Raw checker accepted changed binding')
  obj=q.assemble(assembly(raw,changed),'binding-control-'+str(at))
  for i,emit in enumerate(emitters):
   padded=q.assemble(emit(obj),'binding-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);bindings+=1
 for at in sorted(guarded):
  changed={k:list(v) for k,v in refs.items()};changed[at]=[('R_MIPS_32','injected_symbol')];obj=q.assemble(assembly(raw,changed),'injected-'+str(at))
  for emit in emitters:
   try:emit(obj)
   except ValueError:injected+=1
   else:raise AssertionError('Guard accepted injected binding')
 assert (rejected,visible,preimages,bindings,injected)==(145,200,90,14,90)
 links=0;groups=[]
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x2515d6d0,0),(0x3515d6d0,0x7ff8),(0x4515d6d0,0x8000),(0x5515d6d0,0xfff8))):
  symbols=dict(g.SYMS)
  if low is not None:
   symbols.update({name:0x81000000+i*0x100000+low for i,name in enumerate(n for n in symbols if n.startswith('D_'))});symbols['func_1515EF74']=(entry&0xf0000000)|(g.HELPER&0x0fffffff)
  programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-'+str(group)+'-'+str(i));ld=p.O/('gnu-'+str(group)+'-'+str(i)+'.ld');ld.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry);elf=ld.with_suffix('.elf')
   result=p.subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-e',p.FN,*['--defsym='+n+'='+hex(v) for n,v in symbols.items()],'-o',str(elf),str(obj)],cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr[-1200:]
   text=sections(elf)['.text'][1];words=list(struct.unpack_from('>145I',text));assert not any(text[580:]) and words==g.bound(blob,binding,symbols);programs.append(words);links+=1
  assert programs[0]==programs[2]==programs[3]
  assert all((a==b)==(4*i not in guarded) for i,(a,b) in enumerate(zip(programs[0],programs[1])))
  if low is None:assert struct.pack('>145I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low)))
 before=(p.O/'independent-baseline.elf').read_bytes();actual=(p.O/'predicted.elf').read_bytes();truth_rom=(p.O/'original-target.bin').read_bytes();assert check_literal_image(before,actual,truth_rom)==440
 code=elf_slot_offset(actual,g.ENTRY,580);data=elf_slot_offset(actual,0x80082b20,4);controls=0
 for at in (0,code,code+579,code+580,data,len(actual)-1):
  changed=bytearray(actual);changed[at]^=1
  try:check_literal_image(before,changed,truth_rom)
  except ValueError:controls+=1
  else:raise AssertionError('Whole-image corruption hidden')
 metadata=0;blob=(p.O/'selected-owner.o').read_bytes();h=q.pg.ELF_HEADER.unpack_from(blob);ss=[q.pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11]) for i in range(h[12])];ns=ss[h[13]];names=blob[ns[4]:ns[4]+ns[5]];sec=next(r for r in ss if q.pg.read_c_string(names,r[0])=='.reginfo')
 for offset in (0,4,8,20):
  changed=bytearray(blob);at=sec[4]+offset;struct.pack_into('>I',changed,at,struct.unpack_from('>I',changed,at)[0]^1);path=p.O/('metadata-control-'+str(offset)+'.o');path.write_bytes(changed)
  try:assert q.alloc_pools(p.O/p.BEFORE)==q.alloc_pools(path)
  except AssertionError:metadata+=1
  else:raise AssertionError('Allocatable metadata corruption hidden')
 report=dict(function=p.FN,words=145,frame=24,guard_words=45,all145_word_controls_rejected=rejected,unguarded_word_edits_visible=visible,guard_preimage_rejects=preimages,all_seven_binding_edits_visible=bindings,injected_bindings_rejected=injected,raw_allocatable_metadata_controls=metadata,GNU_links=links,HI16_carry_cases=groups,rebased_body_comparisons=20,strict_image_controls=controls,raw_byte_exact=False,source_installed=False,matching_credit=0)
 assert metadata==4 and links==20 and controls==6
 (p.O/'boundaries.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
