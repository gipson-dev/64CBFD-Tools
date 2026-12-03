"""Every unguarded word/binding remains visible; verify actual GNU relocations."""
import csv, json, struct
from unittest.mock import patch
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools.experiments import game_object_height_modes_1511dbc4_objects as q
from tools.tests import game_object_height_modes_1511dbc4_guest as g
from tools.experiments.game_actor_classifier_candidates import sections

def assembly(blob,refs):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append(f'.word 0x{word:08X}')
  for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'

def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert (raw,refs)==(truth,tr)
 lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(s for s in lines[1:] if s.split(',')[1:3]==['generated_142560',p.FN])
 layout=p.O/'scoped-layout.csv';layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
 original_guards=q.GUARDS.read_text();assert not any(row['function']==p.FN for row in csv.DictReader(original_guards.splitlines()))
 scoped=p.O/'scoped-guards.csv';scoped.write_bytes((original_guards.splitlines()[0]+'\n').encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=scoped),
           lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=scoped)]
 visible=binding_visible=0
 for at in range(0,468,4):
  blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4
  struct.pack_into('>I',blob,at,word^mask);obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
  for i,emit in enumerate(emitters):
   out=q.assemble(emit(obj),f'visible-word-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
  obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
  for i,emit in enumerate(emitters):
   out=q.assemble(emit(obj),f'visible-binding-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
 links=runs=0;groups=[];base=g.SYMS;names=sorted({n for rows in tr.values() for kind,n in rows});calls={n for rows in tr.values() for kind,n in rows if kind=='R_MIPS_26'}
 for group,(entry,low) in enumerate(((g.ENTRY,None),(0x2511dbc4,0),(0x3511dbc4,0x7ff8),(0x4511dbc4,0x8000),(0x5511dbc4,0xfff8))):
  mapped={name:base[name] for name in names}
  if low is not None:
   for i,name in enumerate(names):mapped[name]=(entry&0xf0000000)+0x200000+0x20000*i+low if name in calls else 0x81000000+0x20000*i+low
  programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),f'gnu-extracted-{group}-{i}')
   script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf')
   args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*[f'--defsym={n}=0x{v:X}' for n,v in mapped.items()],'-o',str(elf),str(obj)]
   result=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr[-1500:]
   text=sections(elf)['.text'][1];assert not any(text[len(blob):]);words=list(struct.unpack_from('>117I',text))
   assert words==g.bound_blob(blob,binding,mapped);programs.append(words);links+=1
  assert all(words==programs[0] for words in programs)
  if low is None:assert struct.pack('>117I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  with patch.multiple(g,ENTRY=entry,ALLOCATE=mapped['allocate_memory'],COS=mapped['cosf'],INIT=mapped['D_800A3210'],SCALE=mapped['D_800A3214'],TICKS=mapped['D_800BE9E4'],SYMS=dict(base,**mapped)):
   for case in (g.Case(),g.Case(mode=3,fresh=1,value=15,rm=3,mutation=1,phase=8),g.Case(mode=2,alias=3,value=4,rm=2)):
    machines=[g.verify(words,case) for words in programs];runs+=4;assert all(g.state(m)==g.state(machines[0]) for m in machines)
  groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in mapped.items()}))
 report=dict(function=p.FN,guard_rows=0,all117_word_corruptions_visible=visible,all_original_binding_sites=len(refs),binding_corruptions_visible=binding_visible,
             GNU_links=links,guest_rebase_executions=runs,groups=groups,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
