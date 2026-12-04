"""Every direct word/binding remains visible; real GNU carry and whole-image controls."""
import csv,io,json,struct
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.experiments import game_view_actor_display_pass_151135c4_objects as q
from tools.tests import game_view_actor_display_pass_151135c4_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_view_actor_display_pass_151135c4_image import check_literal_image
def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(4*i,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);q.checked(raw,refs,truth,tr)
 layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(line for line in lines[1:] if line.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
 reader=csv.DictReader(q.GUARDS.open());fields=reader.fieldnames;rows=[row for row in reader if row['function']==p.FN];assert len(rows)==9
 ledger=p.O/'scoped-nine-guards.csv';out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writeheader();writer.writerows(rows);ledger.write_bytes(out.getvalue().encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=ledger),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=ledger)]
 visible=rejected=preimages=0
 for at in range(0,528,4):
  changed=bytearray(raw);w=struct.unpack_from('>I',changed,at)[0];struct.pack_into('>I',changed,at,w^4)
  try:q.checked(changed,refs,truth,tr)
  except ValueError:rejected+=1
  else:raise AssertionError('Cycle checker hid an altered word')
  obj=q.assemble(assembly(changed,refs),'word-control-'+str(at))
  for i,emit in enumerate(emitters):
   if at//4 in q.CYCLE:
    try:emit(obj)
    except ValueError:preimages+=1
    else:raise AssertionError('Guard accepted wrong word preimage')
   else:
    padded=q.assemble(emit(obj),'word-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);visible+=1
 bindings=binding_preimages=injected=0
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  try:q.checked(raw,changed,truth,tr)
  except ValueError:pass
  else:raise AssertionError('Cycle checker hid an altered binding')
  obj=q.assemble(assembly(raw,changed),'binding-control-'+str(at))
  for i,emit in enumerate(emitters):
   if at//4 in q.CYCLE:
    try:emit(obj)
    except ValueError:binding_preimages+=1
    else:raise AssertionError('Guard accepted wrong relocation preimage')
   else:
    padded=q.assemble(emit(obj),'binding-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);bindings+=1
 for index in q.CYCLE:
  changed={k:list(v) for k,v in refs.items()};changed.setdefault(4*index,[]).append(('R_MIPS_32','injected_symbol'));obj=q.assemble(assembly(raw,changed),'injected-'+str(index))
  for emit in emitters:
   try:emit(obj)
   except ValueError:injected+=1
   else:raise AssertionError('Guard accepted injected binding')
 assert (rejected,visible,preimages,bindings,binding_preimages,injected)==(132,246,18,34,12,18)
 links=runs=0;groups=[]
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x251135c4,0),(0x351135c4,0x7ff8),(0x451135c4,0x8000),(0x551135c4,0xfff8))):
  symbols=dict(g.SYMS);programs=[]
  if low is not None:
   data_names=[n for n in symbols if n.startswith('D_')];symbols.update({n:0x81000000+i*0x100000+low for i,n in enumerate(data_names)});segment=entry&0xf0000000;symbols.update({n:segment+(v&0x0fffffff) for n,v in g.SYMS.items() if not n.startswith('D_')})
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-'+str(group)+'-'+str(i));ld=p.O/('gnu-'+str(group)+'-'+str(i)+'.ld');ld.write_bytes(('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry).encode());elf=ld.with_suffix('.elf')
   r=p.subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-e',p.FN,*['--defsym='+n+'='+hex(v) for n,v in symbols.items()],'-o',str(elf),str(obj)],cwd=p.R,capture_output=True,text=True);assert r.returncode==0,r.stderr[-1528:]
   text=sections(elf)['.text'][1];program=list(struct.unpack_from('>132I',text));assert not any(text[528:]) and program==g.bound(blob,binding,symbols,entry);programs.append(program);links+=1
  assert programs[0]==programs[2]==programs[3] and programs[1][:60]==programs[0][:60] and programs[1][69:]==programs[0][69:] and programs[1][60:69]==[programs[0][68],*programs[0][60:68]]
  if low is None:assert struct.pack('>132I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  for c in (g.Case(count=0),g.Case(count=3,mutation=127),g.Case(count=1,mutation=256,phase=8),g.Case(view=1,count=3,real_setup=1)):
   machines=[g.verify(w,c,s=symbols,entry=entry) for w in programs];assert all(g.observable(m)==g.observable(machines[0]) for m in machines);runs+=4
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in symbols.items()}))
 before=(p.O/'independent-baseline.elf').read_bytes();actual=(p.O/'predicted.elf').read_bytes();truth=(p.O/'original-target.bin').read_bytes();assert check_literal_image(before,actual,truth)==422
 code=elf_slot_offset(actual,g.ENTRY,528);data=elf_slot_offset(actual,0x80082b20,4);controls=0
 for at in (0,code,code+527,code+528,data,len(actual)-1):
  changed=bytearray(actual);changed[at]^=1
  try:check_literal_image(before,changed,truth)
  except ValueError:controls+=1
  else:raise AssertionError('Whole-image gate hid a corruption')
 metadata_controls=0
 data=(p.O/'selected-owner.o').read_bytes();h=q.pg.ELF_HEADER.unpack_from(data);rows=[q.pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11]) for i in range(h[12])];names=rows[h[13]];strings=data[names[4]:names[4]+names[5]];section=next(r for r in rows if q.pg.read_c_string(strings,r[0])=='.reginfo')
 for offset in (0,4,8,20):
  changed=bytearray(data);at=section[4]+offset;word=struct.unpack_from('>I',changed,at)[0];struct.pack_into('>I',changed,at,word^1);obj=p.O/('metadata-control-'+str(offset)+'.o');obj.write_bytes(changed)
  try:assert q.alloc_pools(p.O/'before.o')==q.alloc_pools(obj)
  except AssertionError:metadata_controls+=1
  else:raise AssertionError('Raw allocation metadata audit hid corruption')
 assert metadata_controls==4
 out=dict(function=p.FN,source_words=132,retail_body_words=132,retail_slot_words=132,alignment_words=0,raw_byte_exact=False,guard_rows=9,insertions=0,omissions=0,all132_word_controls_rejected=rejected,raw_metadata_controls_rejected=metadata_controls,all_word_edits_visible_in_both_padders=visible,all23_binding_controls_visible=bindings,word_preimage_controls_rejected=preimages,binding_preimage_controls_rejected=binding_preimages,injected_bindings_rejected=injected,all132_body_and_slot_words_checked=True,prior_guard_prefix_unchanged=True,GNU_links=links,guest_rebase_executions=runs,HI16_carry_checked=True,groups=groups,strict_image_controls=controls,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
