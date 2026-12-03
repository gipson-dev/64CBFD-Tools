"""Real padder rejection controls and independent GNU carry-boundary links."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from tools.experiments import game_composite_record_preset_150f0a24_objects as q
from tools.tests import game_composite_record_preset_150f0a24_guest as g
from unittest.mock import patch
import csv,json,struct,subprocess
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);rows=list(csv.reader((p.O/'guard-additions.csv').read_text().splitlines()));pins={int(row[2],0) for row in rows};assert len(pins)==83
 layout_rows=[line for line in (p.B/'conker/retail_layout.us.txt').read_text().splitlines() if line.split(',')[1:3]==[q.OWNER,p.FN]];assert len(layout_rows)==1
 layout=p.O/'scoped-layout.csv';layout.write_text((p.B/'conker/retail_layout.us.txt').read_text().splitlines()[0]+'\n'+layout_rows[0]+'\n')
 guards=p.O/'scoped-guards.csv';guards.write_text((p.B/'conker/retail_word_patches.us.csv').read_text().splitlines()[0]+'\n'+(p.O/'guard-additions.csv').read_text())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=guards),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=guards)]
 word_rejects=binding_rejects=visible=0
 for at in range(0,456,4):
  bad=bytearray(raw);bad[at+3]^=4;obj=q.assemble(q.assembly(bad,refs),'word-control')
  for i,emit in enumerate(emitters):
   if at in pins:
    try:emit(obj)
    except ValueError as e:assert 'expected' in str(e).lower() or 'patch' in str(e).lower();word_rejects+=1
    else:raise AssertionError(('Guard word accepted',at,i))
   else:
    out=q.assemble(emit(obj),'unguarded-control');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
 for at in refs:
  bad={k:list(v) for k,v in refs.items()};kind,name=bad[at][0];bad[at]=[(kind,name+'_wrong')];obj=q.assemble(q.assembly(raw,bad),'binding-control')
  for emit in emitters:
   if at in pins:
    try:emit(obj)
    except ValueError as e:assert 'expected' in str(e).lower() or 'patch' in str(e).lower();binding_rejects+=1
    else:raise AssertionError(('Guard binding accepted',at))
   else:
    out=q.assemble(emit(obj),'visible-binding-control');assert p.payload(out,p.FN)!=(truth,tr)
 rawobj=q.assemble(q.assembly(raw,refs),'raw-target');links=runs=0;linkreports=[]
 names=sorted({n for a in tr.values() for k,n in a if k!='R_MIPS_26'});coefficient_values=g.coefficients()
 for group,(entry,low) in enumerate(((g.ENTRY,0),(0x250f0a24,0x7ff8),(0x350f0a24,0x8000),(0x450f0a24,0xfff8))):
  submit=(entry&0xf0000000)+0x210000+low;coeff=tuple(0x80100000+0x20000*i+low for i in range(3));symbols=dict(func_15152B38=submit,**dict(zip(names,coeff)));programs=[]
  for i,obj in enumerate((p.O/'original-target.o',p.O/'normalized-target.o',p.O/'selected-generic.o',p.O/'selected-generated.o',rawobj)):
   # Full owners retain neighbors, so link only the exact extracted target.
   data,binding=p.payload(obj,p.FN);standalone=q.assemble(q.assembly(data,binding),'gnu-extracted');script=p.O/f'gnu-{group}-{i}.ld';script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf')
   p.run(['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*[f'--defsym={n}=0x{a:X}' for n,a in symbols.items()],'-o',str(elf),str(standalone)],cwd=p.R)
   text=sections(elf)['.text'][1];assert not any(text[456:]);words=list(struct.unpack_from('>114I',text));assert words==g.g.bound_blob(data,binding,symbols);programs.append(words);links+=1
  assert all(v==programs[0] for v in programs[1:-1])
  # Fixture coefficients may be arbitrary bits here; the packet is an exact copy.
  readcoeff=lambda:coefficient_values
  with patch.multiple(g,ENTRY=entry,COEFF=coeff,SUBMIT=submit),patch.multiple(g.g,ENTRY=entry,COEFF=coeff,SUBMIT=submit,coefficient_words=readcoeff,expected_packet=g.expected_packet,reference=g.reference):
   for c in (g.g.Case(),g.g.Case(seed=15,phase=8,mutation=7,rm=3)):
    models=[g.g.check(words,c,entry=entry) for words in programs];a=models[0]
    assert all((a.memory,a.calls,a.observations,a.r,a.f,a.fcsr,a.hi,a.lo)==(m.memory,m.calls,m.observations,m.r,m.f,m.fcsr,m.hi,m.lo) for m in models[1:]);runs+=len(models)
  linkreports.append(dict(entry=hex(entry),low16=hex(low),symbols={n:hex(a) for n,a in symbols.items()}))
 report=dict(function=p.FN,checked_guard_words=len(pins),guard_word_corruptions_rejected=word_rejects,guard_binding_corruptions_rejected=binding_rejects,unguarded_word_corruptions_visible=visible,all_ref_sites_checked=len(refs),GNU_links=links,guest_rebase_executions=runs,carry_groups=linkreports,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
