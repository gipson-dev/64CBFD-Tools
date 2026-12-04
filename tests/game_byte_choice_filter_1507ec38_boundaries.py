"""Every direct word/injected binding remains visible; verify actual GNU links."""
import csv, json, struct
from unittest.mock import patch
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.experiments import game_byte_choice_filter_1507ec38_objects as q
from tools.tests import game_byte_choice_filter_1507ec38_guest as g
from tools.experiments.game_actor_classifier_candidates import sections

def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append(f'.word 0x{word:08X}')
  for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'

def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert (raw,refs)==(truth,tr)
 lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(s for s in lines[1:] if s.split(',')[1:3]==['generated_AC030',p.FN])
 layout=p.O/'scoped-layout.csv';layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
 original_guards=q.GUARDS.read_text();assert not any(row['function']==p.FN for row in csv.DictReader(original_guards.splitlines()))
 scoped=p.O/'scoped-guards.csv';scoped.write_bytes((original_guards.splitlines()[0]+'\n').encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=scoped),
           lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=scoped)]
 visible=binding_visible=0
 for at in range(0,544,4):
  blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4
  struct.pack_into('>I',blob,at,word^mask);obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
  for i,emit in enumerate(emitters):
   out=q.assemble(emit(obj),f'visible-word-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
  for i,emit in enumerate(emitters):
   out=q.assemble(emit(obj),f'visible-binding-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 assert refs==tr=={},'This leaf has no original relocation bindings'
 injected={0:[('R_MIPS_LO16','unexpected_binding')]};obj=q.assemble(assembly(raw,injected),'injected-binding')
 for i,emit in enumerate(emitters):
  out=q.assemble(emit(obj),'visible-injected-binding-'+str(i));assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 links=runs=0;groups=[]
 for group,entry in enumerate((g.ENTRY,0x2507ec38,0x35078000,0x4507fff8,0x55070000)):
  programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);assert not binding
   obj=q.assemble(assembly(blob,binding),f'gnu-extracted-{group}-{i}')
   script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf')
   result=p.subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,'-o',str(elf),str(obj)],cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr[-1500:]
   text=sections(elf)['.text'][1];assert not any(text[len(blob):]);words=list(struct.unpack_from('>136I',text));assert struct.pack('>136I',*words)==truth;programs.append(words);links+=1
  for c in (g.Case(0,0,0),g.Case(4,1,5,phase=8),g.Case(7,2,12,10)):
   machines=[g.verify(words,c,entry=entry)[0] for words in programs];runs+=4
   assert all(g.literal_state(m)==g.literal_state(machines[0]) for m in machines[1:]) and all(entry in m.visits for m in machines)
  groups.append(dict(entry=hex(entry),literal_words_unchanged=True,actual_rebased_entry_visited=True))
 report=dict(function=p.FN,guard_rows=0,all136_word_corruptions_visible=visible,original_binding_sites=0,injected_binding_corruptions_visible=binding_visible,GNU_links=links,guest_rebase_executions=runs,groups=groups,HI16_carry_or_direct_call_relocation_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
