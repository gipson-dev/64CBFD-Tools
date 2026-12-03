"""Literal-stream visibility controls and independently resolved GNU links."""
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.experiments import game_actor_state_update_15052590_objects as q
from tools.tests import game_actor_state_update_15052590_guest as g
import json,struct
from unittest.mock import patch
from tools.experiments.game_actor_classifier_candidates import sections

def assembly(data,refs):
 text='.set noat\n.set noreorder\n.text\n.globl '+p.FN+'\n.type '+p.FN+',@function\n'+p.FN+':\n'
 for i,(word,) in enumerate(struct.iter_unpack('>I',data)):
  for kind,name in refs.get(4*i,[]):text+=f'.reloc ., {kind}, {name}\n'
  text+=f'.word 0x{word:08X}\n'
 return text+'.size '+p.FN+',.-'+p.FN+'\n'

def main():
 truth,refs=p.payload(p.O/'original-target.o',p.FN)
 assert p.payload(p.O/'actual-owner-selected-raw.o',p.FN)==(truth,refs)
 lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();rows=[s for s in lines if s.split(',')[1:3]==['game_77AD0',p.FN]];assert len(rows)==1
 layout=p.O/'scoped-layout.csv';layout.write_text(lines[0]+'\n'+rows[0]+'\n')
 guards=p.O/'scoped-guards.csv';guards.write_text((p.B/'conker/retail_word_patches.us.csv').read_text().splitlines()[0]+'\n')
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,'game_77AD0',word_patches_path=guards),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename='game_77AD0',word_patches_path=guards)]
 visible=bindings=0
 for at in range(0,464,4):
  bad=bytearray(truth);bad[at+3]^=4;obj=q.assemble(assembly(bad,refs),'word-control')
  for emit in emitters:
   out=q.assemble(emit(obj),'word-visible');assert p.payload(out,p.FN)!=(truth,refs);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(assembly(truth,changed),'binding-control')
  for emit in emitters:
   out=q.assemble(emit(obj),'binding-visible');assert p.payload(out,p.FN)!=(truth,refs);bindings+=1
 links=executions=0;groups=[];base=g.symbols();coefficient=g.coefficient()
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x25052590,0),(0x35052590,0x7ff8),(0x45052590,0x8000),(0x55052590,0xfff8))):
  names=sorted({name for values in refs.values() for kind,name in values});symbols={name:base[name] for name in names}
  if low is not None:
   for i,name in enumerate(names):symbols[name]=((entry&0xf0000000)+0x200000+0x20000*i+low if name.startswith('func_') else 0x81000000+0x20000*i+low)
  programs=[]
  for i,source in enumerate(('original-target.o','actual-owner-selected-raw.o','owner-selected-generic.o','owner-selected-generated.o')):
   data,binding=p.payload(p.O/source,p.FN);obj=q.assemble(assembly(data,binding),'gnu-extracted');script=p.O/f'gnu-{group}-{i}.ld';script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf')
   q.run(['mips-linux-gnu-ld','-T',script,'-e',p.FN,*[f'--defsym={name}=0x{value:X}' for name,value in symbols.items()],'-o',elf,obj],p.R)
   text=sections(elf)['.text'][1];assert not any(text[464:]);words=list(struct.unpack_from('>116I',text));assert words==g.bound_blob(data,binding,symbols);programs.append(words);links+=1
  assert all(words==programs[0] for words in programs)
  if low is None:assert struct.pack('>116I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  rebased=dict(base,**symbols)
  with patch.multiple(g,ENTRY=entry,MODE=symbols['D_800C35EA'],GATE=symbols['D_800C3654'],CURRENT=symbols['D_800C3E78'],COEFF=symbols['D_80099344'],symbols=lambda:rebased,coefficient=lambda:coefficient):
   for c in (g.Case(),g.Case(flags=0x80,mutation=31,phase=8,seed=7,rm=3)):
    models=[]
    for words in programs:
     m=g.Machine(words,c,entry=entry).run();expected,calls,obs,env=g.reference(m.initial,c);assert m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected) and m.env.value()==env;models.append(m);executions+=1
    assert all((m.memory,m.r,m.f,m.calls,m.observations,m.trace)==(models[0].memory,models[0].r,models[0].f,models[0].calls,models[0].observations,models[0].trace) for m in models[1:])
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in symbols.items()}))
 report=dict(function=p.FN,new_guards=0,all116_word_corruptions_visible_in_both_padders=visible,all_binding_corruptions_visible_in_both_padders=bindings,relocation_sites=len(refs),GNU_links=links,guest_rebase_executions=executions,carry_groups=groups,original_GNU_resolved_bytes_equal_prepared_image=True,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
