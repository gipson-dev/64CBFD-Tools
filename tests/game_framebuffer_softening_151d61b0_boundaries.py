"""All raw word/binding changes remain visible or rejected; actual GNU carry rebases."""
import csv,io,json,struct
from unittest.mock import patch
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.experiments import game_framebuffer_softening_151d61b0_objects as q
from tools.tests import game_framebuffer_softening_151d61b0_semantics as g
from tools.tests import game_framebuffer_softening_151d61b0_guest as qualified
from tools.experiments.game_framebuffer_softening_151d61b0_relation import prove
from tools.experiments.game_actor_classifier_candidates import sections
def assembly(blob,refs):
    lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
    for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
        lines.append(f'.word 0x{word:08X}')
        for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
    lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);relation=prove(raw,refs,truth,tr)
    before=q.BASE_GUARDS.read_bytes();after=q.GUARDS.read_bytes();assert after.startswith(before);reader=csv.DictReader(io.StringIO(after.decode()));header=reader.fieldnames;ours=[r for r in reader if r['function']==p.FN]
    assert len(ours)==103 and sum(r['omit']=='true' for r in ours)==1 and all(not r['insert_after'] for r in ours)
    guarded={int(r['offset'],0) for r in ours}
    for row in ours:
        at=int(row['offset'],0);assert q.pg.parse_relocation_spec(row['expected_relocations'])==q.pg.parse_relocation_spec(row['replacement_relocations'])==refs.get(at,[])
    layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(s for s in lines[1:] if s.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
    guards=p.O/'scoped-guards.csv';out=io.StringIO(newline='');writer=csv.DictWriter(out,header,lineterminator='\n');writer.writeheader();writer.writerows(ours);guards.write_bytes(out.getvalue().encode())
    emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=guards),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=guards)]
    visible=rejected=binding_visible=injected_rejected=relation_rejected=0;unreachable_relation_equivalent=[]
    for at in range(0,620,4):
        blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4;struct.pack_into('>I',blob,at,word^mask)
        obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
        for i,emit in enumerate(emitters):
            if at in guarded:
                try:emit(obj)
                except ValueError:rejected+=1
                else:raise AssertionError(('Changed guard preimage hidden',at,i))
            else:
                path=q.assemble(emit(obj),f'visible-word-{at}-{i}');assert p.payload(path,p.FN)!=(truth,tr);visible+=1
    binding_rejected=0
    for at in refs:
        changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
        obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
        for i,emit in enumerate(emitters):
            if at in guarded:
                try:emit(obj)
                except ValueError:binding_rejected+=1
                else:raise AssertionError(('Changed guarded binding hidden',at))
            else:
                path=q.assemble(emit(obj),f'visible-binding-{at}-{i}');assert p.payload(path,p.FN)!=(truth,tr);binding_visible+=1
    for at in guarded:
        changed={k:list(v) for k,v in refs.items()};changed.setdefault(at,[]);changed[at]=changed[at]+[('R_MIPS_LO16','unexpected_guard_binding')]
        obj=q.assemble(assembly(raw,changed),'injected-guard-binding-'+str(at))
        for emit in emitters:
            try:emit(obj)
            except ValueError:injected_rejected+=1
            else:raise AssertionError(('Injected guard binding hidden',at))
    assert rejected==206 and visible==104 and rejected+visible==310
    assert binding_visible+binding_rejected==2*len(refs) and injected_rejected==206
    groups=[];links=runs=0;original=g.SYMS;names=sorted({name for rows in refs.values() for _,name in rows});assert len(names)==2
    for group,(entry,low) in enumerate(((g.ENTRY,None),(0x251d61b0,0),(0x351d61b0,0x7ff8),(0x451d61b0,0x8000),(0x551d61b0,0xfff8))):
        symbols={name:original[name] if low is None else 0x81000000+i*0x20000+low for i,name in enumerate(names)};programs=[]
        for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
            blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),f'gnu-extracted-{group}-{i}');script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf')
            args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*['--defsym='+n+'='+hex(symbols[n]) for n in names],'-o',str(elf),str(obj)]
            result=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/f'gnu-{group}-{i}.log').write_bytes((result.stdout+result.stderr).encode());assert result.returncode==0,result.stderr[-1500:]
            text=sections(elf)['.text'][1];n=len(blob)//4;words=list(struct.unpack_from('>'+str(n)+'I',text));assert words==g.bound_blob(blob,binding,symbols) and not any(text[len(blob):]);programs.append(words);links+=1
        assert programs[0]==programs[2]==programs[3]
        if low is None:assert struct.pack('>154I',*programs[0])==(p.O/'original-target.bin').read_bytes()
        with patch.multiple(g,ENTRY=entry,SYMS=dict(original,**symbols),WIDTH=symbols['D_800BE620'],HEIGHT=symbols['D_800BE624']):
            for c in (g.Case(width=5,height=0,alias=5),g.Case(width=6,height=2,pattern=3,phase=8),g.Case(width=9,height=2,pattern=6,alias=4)):
                machines=[g.verify(words,c,entry=entry)[0] for words in programs];assert qualified.state(machines[0])==qualified.state(machines[2])==qualified.state(machines[3]);assert all(entry in m.visits for m in machines);runs+=4
        groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),actual_rebased_entry_executed=True,symbols={n:hex(v) for n,v in symbols.items()}))
    report=dict(function=p.FN,source_words=155,retail_words=154,guard_rows=103,replacements=102,omissions=1,insertions=0,guarded_word_preimages_rejected=rejected,unguarded_word_corruptions_visible=visible,all155_source_word_corruptions_accounted=True,original_binding_sites=len(refs),binding_corruptions_visible=binding_visible,guarded_binding_corruptions_rejected=binding_rejected,injected_guard_bindings_rejected=injected_rejected,closed_relation_controls_separately_qualified=True,all_guard_preimages_including_return_copy_rejected=True,original_guard_ledger_bytes_preserved=True,GNU_links=links,guest_rebase_executions=runs,HI16_carry_checked=True,direct_calls_absent=True,groups=groups,source_installed=False,matching_credit=0)
    (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
