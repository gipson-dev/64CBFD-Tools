"""All guarded words/bindings fail closed; every original reference independently rebased."""
import csv,json,struct,subprocess
from unittest.mock import patch
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.experiments import game_directional_menu_records_150b7220_objects as q
from tools.tests import game_directional_menu_records_150b7220_guest_qualification as gq
from tools.experiments.game_actor_classifier_candidates import sections
def assembly(blob,refs):
    lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
    for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
        lines.append(f'.word 0x{word:08X}')
        for kind,name in refs.get(4*i,[]):lines.append('.reloc .-4,'+kind+','+name)
    lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
    rows=list(csv.reader((p.O/'guard-additions.csv').read_text().splitlines()));pins={int(row[2],0) for row in rows};assert len(pins)==106
    lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(s for s in lines[1:] if s.split(',')[1:3]==['generated_E4070',p.FN]);layout=p.O/'scoped-layout.csv';layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
    guards=p.O/'scoped-guards.csv';guards.write_bytes(((p.B/'conker/retail_word_patches.us.csv').read_text().splitlines()[0]+'\n'+(p.O/'guard-additions.csv').read_text()).encode())
    emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=guards),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=guards)]
    rejected=visible=badbind=0
    for at in range(0,464,4):
        blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4;struct.pack_into('>I',blob,at,word^mask)
        obj=q.assemble(assembly(blob,refs),'boundary-word-control')
        for emit in emitters:
            if at in pins:
                try:emit(obj)
                except ValueError as error:assert 'expected' in str(error).lower() or 'patch' in str(error).lower();rejected+=1
                else:raise AssertionError(('Guard accepted changed word',at))
            else:
                out=q.assemble(emit(obj),'boundary-word-visible');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
    for at in sorted(pins):
        changed={k:list(v) for k,v in refs.items()};changed[at]=[(changed[at][0][0],changed[at][0][1]+'_wrong')] if at in changed else [('R_MIPS_26','unexpected')]
        obj=q.assemble(assembly(raw,changed),'boundary-binding-control')
        for emit in emitters:
            try:emit(obj)
            except ValueError as error:assert 'relocation' in str(error).lower();badbind+=1
            else:raise AssertionError(('Guard accepted changed binding',at))
    binding_visible=0
    for at in set(refs)-pins:
        changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(assembly(raw,changed),'boundary-unguarded-binding')
        for emit in emitters:out=q.assemble(emit(obj),'boundary-binding-visible');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
    links=runs=0;groups=[];base=gq.g.syms;names=sorted({n for rows in tr.values() for kind,n in rows});calls={n for rows in tr.values() for kind,n in rows if kind=='R_MIPS_26'}
    for group,(entry,low) in enumerate(((gq.g.ENTRY,None),(0x250b7220,0),(0x350b7220,0x7ff8),(0x450b7220,0x8000),(0x550b7220,0xfff8))):
        mapped={name:base[name] for name in names}
        if low is not None:
            for i,name in enumerate(names):mapped[name]=((entry&0xf0000000)+0x200000+0x20000*i+low if name in calls else 0x81000000+0x20000*i+low)
        programs=[]
        for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
            blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),'gnu-extracted');script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf')
            args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*[f'--defsym={n}=0x{v:X}' for n,v in mapped.items()],'-o',str(elf),str(obj)]
            result=subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert result.returncode==0,result.stderr;text=sections(elf)['.text'][1];assert not any(text[len(blob):]);words=list(struct.unpack_from('>116I',text));assert words==gq.g.bound_blob(blob,binding,mapped);programs.append(words);links+=1
        assert programs[0]==programs[2]==programs[3]
        if low is None:assert struct.pack('>116I',*programs[0])==(p.O/'original-target.bin').read_bytes()
        with patch.multiple(gq.g,ENTRY=entry,CREATE=mapped['func_15169900'],WIDTH=mapped['D_800BE638'],ASSET=mapped['D_80091924'],syms=dict(base,**mapped)):
            for case in (gq.Case(),gq.Case(x=0x7fffffff,y=0x80000000,width=-1,rm=3,environment=1,mutation=1,phase=8)):
                machines=[gq.verify(words,case) for words in programs];runs+=4
                assert gq.state(machines[0])==gq.state(machines[2])==gq.state(machines[3])
        groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in mapped.items()}))
    report=dict(function=p.FN,checked_guard_words=106,guard_word_corruptions_rejected=rejected,guard_binding_corruptions_rejected=badbind,unguarded_word_corruptions_visible=visible,unguarded_binding_corruptions_visible=binding_visible,all_original_ref_sites_checked=len(tr),GNU_links=links,guest_rebase_executions=runs,groups=groups,source_installed=False,matching_credit=0)
    (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
