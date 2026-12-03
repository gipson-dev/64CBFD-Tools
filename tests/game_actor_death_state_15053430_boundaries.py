"""Fail-closed guard controls, insertion visibility and independent GNU rebases."""
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.experiments import game_actor_death_state_15053430_objects as q
from tools.tests import game_actor_death_state_15053430_guest as g
import csv,io,json,struct
from unittest.mock import patch
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);rows=list(csv.reader((p.O/'guard-additions.csv').read_text().splitlines()));pins={int(r[2],0) for r in rows};assert len(pins)==9
 lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();owner=[s for s in lines if s.split(',')[1:3]==[q.OWNER,p.FN]];assert len(owner)==1;layout=p.O/'scoped-layout.csv';layout.write_text(lines[0]+'\n'+owner[0]+'\n');header=(p.B/'conker/retail_word_patches.us.csv').read_text().splitlines()[0];guards=p.O/'scoped-guards.csv';guards.write_text(header+'\n'+(p.O/'guard-additions.csv').read_text())
 def emitters(path):return [lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=path),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=path)]
 rejects=visible=badbind=0
 for at in range(0,444,4):
  bad=bytearray(raw);bad[at+3]^=4;obj=q.assemble(q.assembly(bad,refs),'word-control')
  for emit in emitters(guards):
   if at in pins:
    try:emit(obj)
    except ValueError as e:assert 'patch' in str(e).lower() or 'expected' in str(e).lower();rejects+=1
    else:raise AssertionError(('Guard accepted bad word',at))
   else:out=q.assemble(emit(obj),'word-visible');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in pins:
  changed={k:list(v) for k,v in refs.items()};assert at not in changed;changed[at]=[('R_MIPS_26','unexpected')];obj=q.assemble(q.assembly(raw,changed),'binding-control')
  for emit in emitters(guards):
   try:emit(obj)
   except ValueError as e:assert 'relocation' in str(e).lower();badbind+=1
   else:raise AssertionError(('Guard accepted binding',at))
 binding_visible=0
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(q.assembly(raw,changed),'unguarded-binding-control')
  for emit in emitters(guards):out=q.assemble(emit(obj),'binding-visible');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 insertion_visible=0;raw_target=q.assemble(q.assembly(raw,refs),'raw-target')
 for index,row in enumerate(rows):
  if not row[8]:continue
  changed=[r[:] for r in rows];changed[index][8]=hex(int(row[8],0)^4);buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(changed);path=p.O/'wrong-insertion.csv';path.write_text(header+'\n'+buf.getvalue())
  for emit in emitters(path):out=q.assemble(emit(raw_target),'insertion-visible');assert p.payload(out,p.FN)!=(truth,tr);insertion_visible+=1
 base=g.symbols();links=runs=0;groups=[]
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x25053430,0),(0x35053430,0x7ff8),(0x45053430,0x8000),(0x55053430,0xfff8))):
  names=sorted({n for a in tr.values() for kind,n in a});symbols={n:base[n] for n in names}
  if low is not None:
   for i,name in enumerate(names):symbols[name]=((entry&0xf0000000)+0x200000+0x20000*i+low if name.startswith('func_') else 0x81000000+0x20000*i+low)
  programs=[]
  for i,name in enumerate(('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','selected-owner.o')):
   data,binding=p.payload(p.O/name,p.FN);obj=q.assemble(q.assembly(data,binding),'gnu-extracted');script=p.O/f'gnu-{group}-{i}.ld';script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf');q.run(['mips-linux-gnu-ld','-T',script,'-e',p.FN,*[f'--defsym={n}=0x{v:X}' for n,v in symbols.items()],'-o',elf,obj],p.R);text=sections(elf)['.text'][1];assert not any(text[len(data):]);words=list(struct.unpack_from('>'+str(len(data)//4)+'I',text));assert words==g.bound_blob(data,binding,symbols);programs.append(words);links+=1
  assert all(s==programs[0] for s in programs[:4])
  if low is None:assert struct.pack('>113I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  rebased=dict(base,**symbols)
  with patch.multiple(g,ENTRY=entry,TABLE=symbols['D_800D1C90'],ZONEPTR=symbols['D_800D2110'],symbols=lambda:rebased):
   for c in (g.Case(),g.Case(flags=0x64,answer=2,mutation=15,phase=8,seed=7,rm=3)):
    models=[]
    for words in programs:
     m=g.Machine(words,c,entry=entry).run();expected,calls,obs,env,value=g.reference(m.initial,c);assert m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected) and m.env.value()==env and m.r[2]==value;models.append(m);runs+=1
    a=models[0]
    for b in models[1:]:assert (a.memory,a.r,a.f,a.calls,a.observations,a.trace,a.env.value())==(b.memory,b.r,b.f,b.calls,b.observations,b.trace,b.env.value())
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in symbols.items()}))
 report=dict(function=p.FN,checked_guard_words=9,guard_word_corruptions_rejected=rejects,guard_binding_corruptions_rejected=badbind,unguarded_word_corruptions_visible=visible,unguarded_binding_corruptions_visible=binding_visible,insertion_value_corruptions_visible=insertion_visible,all_ref_sites_checked=len(refs),GNU_links=links,guest_rebase_executions=runs,carry_groups=groups,source_installed=False,matching_credit=0);(p.O/'boundaries.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
