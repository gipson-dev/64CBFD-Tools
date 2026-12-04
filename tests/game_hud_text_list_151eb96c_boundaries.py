"""Guard containment, every word/binding mutation, and independent GNU rebases."""
import csv,io,json,struct
from unittest.mock import patch
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.experiments import game_hud_text_list_151eb96c_objects as q
from tools.tests import game_hud_text_list_151eb96c_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_hud_text_list_151eb96c_relation import prove
def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert refs==tr
 before=q.BASE_GUARDS.read_bytes();after=q.GUARDS.read_bytes();assert after.startswith(before)
 rows=list(csv.DictReader(io.StringIO(after.decode())));ours=[r for r in rows if r['function']==p.FN];assert len(ours)==34
 guarded={int(row['offset'],0) for row in ours};scratch={9,10,11,12,13,14,15,24,25}
 from tools.tests.game_hud_text_list_151eb96c_relation import fields
 for row in ours:
  old,new=int(row['expected'],0),int(row['replacement'],0)
  assert row['expected_relocations']==row['replacement_relocations']=='-' and row['omit']=='false' and not row['insert_after']
  for shift in fields(old):
   a,b=old>>shift&31,new>>shift&31
   if a!=b:assert a in scratch and b in scratch
 layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines()
 line=next(s for s in lines[1:] if s.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_text(lines[0]+'\n'+line+'\n')
 scoped=p.O/'scoped-guards.csv';header=next(csv.reader(io.StringIO(after.decode())));stream=io.StringIO(newline='')
 writer=csv.DictWriter(stream,header,lineterminator='\n');writer.writeheader();writer.writerows(ours);scoped.write_text(stream.getvalue())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=scoped),
  lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=scoped)]
 visible=rejected=binding_visible=0
 for at in range(0,484,4):
  blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,20,21) else 4
  struct.pack_into('>I',blob,at,word^mask);obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
  for i,emit in enumerate(emitters):
   if at in guarded:
    try:emit(obj)
    except ValueError:rejected+=1
    else:raise AssertionError(('Changed expected guard accepted',at,i))
   else:
    out=q.assemble(emit(obj),'visible-word-%d-%d'%(at,i));assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
  for i,emit in enumerate(emitters):
   out=q.assemble(emit(obj),'visible-binding-%d-%d'%(at,i));assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 left,right=[list(struct.unpack('>121I',x)) for x in (raw,truth)];relation_rejections=0
 for at in guarded:
  bad=right[:];bad[at//4]^=1
  try:prove(left,bad)
  except AssertionError:relation_rejections+=1
  else:raise AssertionError(('changed normalized operation accepted',at))
 links=runs=0;groups=[];base=g.SYMS;names=sorted({n for rows in tr.values() for kind,n in rows});calls={n for rows in tr.values() for kind,n in rows if kind=='R_MIPS_26'}
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x251eb96c,0),(0x351eb96c,0x7ff8),(0x451eb96c,0x8000),(0x551eb96c,0xfff8))):
  mapped={name:base[name] for name in names}
  if low is not None:
   for i,name in enumerate(names):mapped[name]=(entry&0xf0000000)+0x200000+0x20000*i+low if name in calls else 0x81000000+0x20000*i+low
  programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-extracted-%d-%d'%(group,i))
   script=p.O/('gnu-%d-%d.ld'%(group,i));script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry);elf=script.with_suffix('.elf')
   args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*['--defsym=%s=0x%X'%(n,v) for n,v in mapped.items()],'-o',str(elf),str(obj)]
   result=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr[-1500:]
   text=sections(elf)['.text'][1];assert not any(text[len(blob):]);words=list(struct.unpack_from('>121I',text))
   assert words==g.bound_blob(blob,binding,mapped);programs.append(words);links+=1
  assert programs[0]==programs[2]==programs[3]
  if low is None:assert struct.pack('>121I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  with patch.multiple(g,ENTRY=entry,COLOR=mapped['func_1504332C'],TEXT=mapped['func_15042D94'],INDEX=mapped['D_800E0A80'],TIMER=mapped['D_800E0A90'],TABLE=mapped['D_800E0BD8'],SYMS=dict(base,**mapped)):
   for case in (g.Case(),g.Case(index=32767,rows=14,timer=-1,mode=1,phase=8),g.Case(index=1,rows=2,timer=400,mode=2)):
    machines=[g.verify(words,case) for words in programs];runs+=4;assert all(g.observable(m)==g.observable(machines[0]) for m in machines)
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in mapped.items()}))
 report=dict(function=p.FN,guard_rows=34,existing_guard_bytes_unchanged=True,only_scratch_register_fields_change=True,
  guarded_expected_word_rejections=rejected,unguarded_word_corruptions_visible=visible,all_original_binding_sites=len(refs),binding_corruptions_visible=binding_visible,
  changed_operation_relation_rejections=relation_rejections,GNU_links=links,guest_rebase_executions=runs,groups=groups,source_installed=False,matching_credit=0)
 assert rejected+visible==242 and rejected==68 and relation_rejections==34
 (p.O/'boundaries.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
