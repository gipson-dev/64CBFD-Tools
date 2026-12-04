"""Every direct word/binding remains visible; real GNU carry and whole-image controls."""
import csv,io,json,struct
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.experiments import game_framebuffer_texture_strips_151d6418_objects as q
from tools.tests import game_framebuffer_texture_strips_151d6418_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_framebuffer_texture_strips_151d6418_image import check_literal_image
def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(4*i,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);q.checked(raw,refs,truth,tr)
 layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(line for line in lines[1:] if line.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
 reader=csv.DictReader(q.GUARDS.open());fields=reader.fieldnames;assert not any(row['function']==p.FN for row in reader)
 ledger=p.O/'scoped-no-target-guards.csv';out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writeheader();ledger.write_bytes(out.getvalue().encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=ledger),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=ledger)]
 visible=rejected=0
 for at in range(0,728,4):
  changed=bytearray(raw);w=struct.unpack_from('>I',changed,at)[0];struct.pack_into('>I',changed,at,w^4)
  try:q.checked(changed,refs,truth,tr)
  except ValueError:rejected+=1
  else:raise AssertionError('Direct body checker hid an altered word')
  obj=q.assemble(assembly(changed,refs),'word-control-'+str(at))
  for i,emit in enumerate(emitters):
   padded=q.assemble(emit(obj),'word-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);visible+=1
 bindings=0
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  try:q.checked(raw,changed,truth,tr)
  except ValueError:pass
  else:raise AssertionError('Direct checker hid an altered binding')
  obj=q.assemble(assembly(raw,changed),'binding-control-'+str(at))
  for i,emit in enumerate(emitters):
   padded=q.assemble(emit(obj),'binding-visible-'+str(at)+'-'+str(i));assert p.payload(padded,p.FN)!=(truth,tr);bindings+=1
 assert (rejected,visible,bindings)==(182,364,8)
 links=runs=0;groups=[]
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x251d6418,0),(0x351d6418,0x7ff8),(0x451d6418,0x8000),(0x551d6418,0xfff8))):
  symbols=dict(g.SYMS) if low is None else dict(D_800BE620=0x81000000+low,D_800BE624=0x82000000+low);programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-'+str(group)+'-'+str(i));ld=p.O/('gnu-'+str(group)+'-'+str(i)+'.ld');ld.write_bytes(('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry).encode());elf=ld.with_suffix('.elf')
   r=p.subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-e',p.FN,*['--defsym='+n+'='+hex(v) for n,v in symbols.items()],'-o',str(elf),str(obj)],cwd=p.R,capture_output=True,text=True);assert r.returncode==0,r.stderr[-1500:]
   text=sections(elf)['.text'][1];program=list(struct.unpack_from('>182I',text));assert not any(text[728:]) and program==g.bound(blob,binding,symbols);programs.append(program);links+=1
  assert programs[0]==programs[1]==programs[2]==programs[3]
  if low is None:assert struct.pack('>182I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  for c in (g.Case(height=0),g.Case(width=0,height=1,texture=0xffffffff),g.Case(width=0xffffffff,height=5,crop=0x80000000,alpha=0xdeadbeef,phase=8),g.Case(width=513,height=9)):
   machines=[g.verify(w,c,s=symbols,entry=entry)[0] for w in programs];assert all(g.state(m)==g.state(machines[0]) for m in machines);runs+=4
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in symbols.items()}))
 before=(p.O/'independent-baseline.elf').read_bytes();actual=(p.O/'predicted.elf').read_bytes();truth=(p.O/'original-target.bin').read_bytes();assert check_literal_image(before,actual,truth)==552
 code=elf_slot_offset(actual,g.ENTRY,728);data=elf_slot_offset(actual,0x80082b20,4);controls=0
 for at in (0,code,code+727,code+728,data,len(actual)-1):
  changed=bytearray(actual);changed[at]^=1
  try:check_literal_image(before,changed,truth)
  except ValueError:controls+=1
  else:raise AssertionError('Whole-image gate hid a corruption')
 out=dict(function=p.FN,source_words=182,retail_words=182,raw_byte_exact=True,guard_rows=0,insertions=0,omissions=0,all182_word_controls_rejected=rejected,all_word_edits_visible_in_both_padders=visible,all4_binding_controls_visible=bindings,unreachable_word124_included=True,guard_ledger_unchanged=True,GNU_links=links,guest_rebase_executions=runs,HI16_carry_checked=True,groups=groups,strict_image_controls=controls,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
