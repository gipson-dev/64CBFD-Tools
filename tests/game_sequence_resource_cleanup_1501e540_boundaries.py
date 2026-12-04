"""Direct literal/binding visibility and real GNU carry/direct-call rebases."""
import csv,json,struct
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.experiments import game_sequence_resource_cleanup_1501e540_objects as q
from tools.tests import game_sequence_resource_cleanup_1501e540_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
def assembly(blob,refs):
    lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+p.FN]
    for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
        lines.append(f'.word 0x{word:08X}')
        for kind,name in refs.get(i*4,[]):lines.append('.reloc .-4,'+kind+','+name)
    lines.append('.size '+p.FN+',.-'+p.FN);return '\n'.join(lines)+'\n'
def main():
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);assert (raw,refs)==(truth,tr)
    lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(s for s in lines[1:] if s.split(',')[1:3]==[q.OWNER,p.FN])
    layout=p.O/'scoped-layout.csv';layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
    original=q.GUARDS.read_text();assert not any(r['function']==p.FN for r in csv.DictReader(original.splitlines()))
    guards=p.O/'scoped-guards.csv';guards.write_bytes((original.splitlines()[0]+'\n').encode())
    emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=guards),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=guards)]
    visible=binding_visible=0
    for at in range(0,508,4):
        blob=bytearray(raw);word=struct.unpack_from('>I',blob,at)[0];mask=1<<16 if word>>26 in (1,4,5,6,7,20,21,22,23) else 4
        struct.pack_into('>I',blob,at,word^mask);obj=q.assemble(assembly(blob,refs),'boundary-word-'+str(at))
        for i,emit in enumerate(emitters):
            out=q.assemble(emit(obj),f'visible-word-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
    for at in refs:
        changed={key:list(v) for key,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
        obj=q.assemble(assembly(raw,changed),'boundary-binding-'+str(at))
        for i,emit in enumerate(emitters):
            out=q.assemble(emit(obj),f'visible-binding-{at}-{i}');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
    links=runs=0;groups=[];old_syms=g.SYMS;old_base=g.GLOBALS
    try:
        for group,(entry,shift) in enumerate(((g.ENTRY,0),(0x1501fff8,0x4800),(0x2501e540,0x8000),(0x35018000,-0x10000),(0x4501fff8,0x08000000))):
            syms=dict(old_syms);names={name for pairs in refs.values() for _,name in pairs}
            for name in names:
                syms[name]=(entry&0xf0000000)|0x4074 if name=='func_10004074' else g.U(old_syms[name]+shift)
            free=syms['func_10004074'];programs=[]
            for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
                blob,binding=p.payload(p.O/name,p.FN);obj=q.assemble(assembly(blob,binding),f'gnu-extracted-{group}-{i}')
                script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf')
                args=['mips-linux-gnu-ld','-T',str(script),'-e',p.FN,*['--defsym='+n+'='+hex(syms[n]) for n in sorted(names)],'-o',str(elf),str(obj)]
                result=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/f'gnu-{group}-{i}.log').write_bytes((result.stdout+result.stderr).encode());assert result.returncode==0,result.stderr[-2000:]
                data=sections(elf)['.text'][1];words=list(struct.unpack_from('>127I',data));assert words==g.bound_blob(raw,refs,syms);assert not any(data[508:]);programs.append(words);links+=1
            g.SYMS=syms;g.GLOBALS=old_base+shift
            for c in (g.Case(root=0),g.Case(slot=1,count=3,mode=2,phase=8),g.Case(count=1,mode=4)):
                machines=[g.verify(words,c,entry=entry,free=free) for words in programs];assert all(g.state(m)==g.state(machines[0]) for m in machines[1:]);assert all(entry in m.visits for m in machines);runs+=4
            groups.append(dict(entry=hex(entry),free=hex(free),data_shift=shift,actual_rebased_entry_visited=True))
    finally:g.SYMS=old_syms;g.GLOBALS=old_base
    report=dict(function=p.FN,guard_rows=0,all127_word_corruptions_visible=visible,original_binding_sites=len(refs),binding_corruptions_visible=binding_visible,GNU_links=links,guest_rebase_executions=runs,groups=groups,HI16_carry_and_JAL_region_relocation_checked=True,source_installed=False,matching_credit=0)
    (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
