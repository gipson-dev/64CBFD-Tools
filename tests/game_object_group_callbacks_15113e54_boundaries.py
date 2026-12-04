"""All word/binding corruptions, register-field containment and GNU carry rebases."""
import csv,io,json,struct
from unittest.mock import patch
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.experiments import game_object_group_callbacks_15113e54_objects as q
from tools.tests import game_object_group_callbacks_15113e54_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_object_group_callbacks_15113e54_relation import prove,fields
def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert refs==tr and len(raw)==len(truth)==508
 before=q.BASE_GUARDS.read_bytes();after=q.GUARDS.read_bytes();assert after.startswith(before);rows=list(csv.DictReader(io.StringIO(after.decode())));ours=[r for r in rows if r['function']==p.FN];assert len(ours)==17
 guarded={int(r['offset'],0) for r in ours};relocation_guards=set()
 for row in ours:
  at=int(row['offset'],0);old,new=int(row['expected'],0),int(row['replacement'],0);expected=refs.get(at,[])
  assert q.pg.parse_relocation_spec(row['expected_relocations'])==q.pg.parse_relocation_spec(row['replacement_relocations'])==expected
  assert row['omit']=='false' and not row['insert_after']
  if expected:relocation_guards.add(at)
  mask=sum(31<<s for s in fields(old));assert old&~mask==new&~mask
  for shift in fields(old):
   a,b=old>>shift&31,new>>shift&31
   if a!=b:assert a in {3,4,5,6,7} and b in {3,4,5,6,7}
 assert len(relocation_guards)==4
 layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();line=next(s for s in lines[1:] if s.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_bytes((lines[0]+'\n'+line+'\n').encode())
 scoped=p.O/'scoped-guards.csv';header=next(csv.reader(io.StringIO(after.decode())));stream=io.StringIO(newline='');writer=csv.DictWriter(stream,header,lineterminator='\n');writer.writeheader();writer.writerows(ours);scoped.write_bytes(stream.getvalue().encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=scoped),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=scoped)]
 visible=rejected=binding_visible=binding_rejected=0
 for at in range(0,508,4):
  blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4;struct.pack_into('>I',blob,at,word^mask);obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
  for i,emit in enumerate(emitters):
   if at in guarded:
    try:emit(obj)
    except ValueError:rejected+=1
    else:raise AssertionError(('Changed guard preimage accepted',at,i))
   else:
    out=q.assemble(emit(obj),'visible-word-%d-%d'%(at,i));assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
  for i,emit in enumerate(emitters):
   if at in relocation_guards:
    try:emit(obj)
    except ValueError:binding_rejected+=1
    else:raise AssertionError(('Changed relocation preimage accepted',at,i))
   else:
    out=q.assemble(emit(obj),'visible-binding-%d-%d'%(at,i));assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 left,right=[list(struct.unpack('>127I',x)) for x in (raw,truth)];relation_rejections=0
 for at in guarded:
  bad=right[:];bad[at//4]^=1
  try:prove(left,bad)
  except AssertionError:relation_rejections+=1
  else:raise AssertionError(('Changed operation accepted',at))
 try:prove(left,right,callback_argument_words=2)
 except AssertionError:pass
 else:raise AssertionError('Unpassed second argument treated as equal')
 groups=[];links=runs=0;base=g.SYMS;names=sorted({n for values in tr.values() for kind,n in values});assert len(names)==5
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x25113E54,0),(0x35113E54,0x7FF8),(0x45113E54,0x8000),(0x55113E54,0xFFF8))):
  mapped={n:base[n] if low is None else 0x81000000+i*0x20000+low for i,n in enumerate(names)};programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-extracted-%d-%d'%(group,i));script=p.O/('gnu-%d-%d.ld'%(group,i));script.write_bytes(('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry).encode());elf=script.with_suffix('.elf')
   args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*['--defsym=%s=0x%X'%(n,v) for n,v in mapped.items()],'-o',str(elf),str(obj)];result=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr[-1500:]
   text=sections(elf)['.text'][1];assert not any(text[len(blob):]);words=list(struct.unpack_from('>127I',text));assert words==g.bound_blob(blob,binding,mapped);programs.append(words);links+=1
  assert programs[0]==programs[2]==programs[3]
  if low is None:assert struct.pack('>127I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  with patch.multiple(g,ENTRY=entry,TOTAL=mapped['D_800DBEF0'],TAIL=mapped['D_800DBF98'],OBJECTS=mapped['D_800DBEF4'],GROUPS=mapped['D_80087380'],TABLE=mapped['D_800D23C0'],SYMS=dict(base,**mapped)):
   for c in (g.Case(first=2,groups=3,pattern=3,mode=2,phase=8),g.Case(first=0,groups=1,provider=1,scenario=2),g.Case(groups=1,alias=2)):
    machines=[g.verify(words,c,provider_raw=i==1) for i,words in enumerate(programs)];runs+=4;assert all(g.observable(m)==g.observable(machines[0]) for m in machines);assert all(entry in m.visits for m in machines)
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in mapped.items()}))
 assert rejected==34 and visible==220 and rejected+visible==254 and binding_rejected==8 and binding_visible+binding_rejected==2*len(refs) and relation_rejections==17
 report=dict(function=p.FN,guard_rows=17,relocation_aware_guard_words=4,only_register_operand_fields_change=True,changed_register_roles=[3,4,5,6,7],A0_equal_at_both_one_argument_calls=True,unpassed_second_argument_assumption_rejected=True,existing_guard_bytes_unchanged=True,guarded_expected_word_rejections=rejected,unguarded_word_corruptions_visible=visible,all_original_binding_sites=len(refs),binding_preimage_rejections=binding_rejected,binding_corruptions_visible=binding_visible,operation_relation_rejections=relation_rejections,GNU_links=links,guest_rebase_executions=runs,actual_rebased_entry_executed=True,groups=groups,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
