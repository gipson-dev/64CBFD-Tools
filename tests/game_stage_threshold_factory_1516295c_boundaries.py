"""Fail-closed word/binding controls and independent GNU HI/LO carry rebases."""
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
from tools.experiments import game_stage_threshold_factory_1516295c_objects as q
from tools.tests import game_stage_threshold_factory_1516295c_guest as g
from tools.tests import game_stage_threshold_factory_1516295c_fp32 as fp
import csv,json,struct
from unittest.mock import patch
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    saved=p.O;p.O=saved/'boundaries-fp';p.O.mkdir(exist_ok=True)
    try:fp.prepare()
    finally:p.O=saved
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);rows=list(csv.reader((p.O/'guard-additions.csv').read_text().splitlines()));pins={int(r[2],0) for r in rows};assert len(pins)==23
    lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();owner=[s for s in lines if s.split(',')[1:3]==[q.OWNER,p.FN]];assert len(owner)==1;layout=p.O/'scoped-layout.csv';layout.write_bytes((lines[0]+'\n'+owner[0]+'\n').encode());header=(p.B/'conker/retail_word_patches.us.csv').read_text().splitlines()[0];guards=p.O/'scoped-guards.csv';guards.write_bytes((header+'\n'+(p.O/'guard-additions.csv').read_text()).encode())
    def emitters(path):return [lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=path),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=path)]
    rejects=visible=badbind=0
    for at in range(0,460,4):
        bad=bytearray(raw);w=struct.unpack_from('>I',bad,at)[0];mask=1<<16 if w>>26 in (1,4,5,6,7,20,21,22,23) else 4;struct.pack_into('>I',bad,at,w^mask);obj=q.assemble(q.assembly(bad,refs),'word-control')
        for emit in emitters(guards):
            if at in pins:
                try:emit(obj)
                except ValueError as e:assert 'patch' in str(e).lower() or 'expected' in str(e).lower();rejects+=1
                else:raise AssertionError(('Guard accepted word',at))
            else:
                out=q.assemble(emit(obj),'word-visible');assert p.payload(out,p.FN)!=(truth,tr);visible+=1
    for at in pins:
        changed={k:list(v) for k,v in refs.items()}
        changed[at]=[(changed[at][0][0],changed[at][0][1]+'_wrong')] if at in changed else [('R_MIPS_26','unexpected')]
        obj=q.assemble(q.assembly(raw,changed),'binding-control')
        for emit in emitters(guards):
            try:emit(obj)
            except ValueError as e:assert 'relocation' in str(e).lower();badbind+=1
            else:raise AssertionError(('Guard accepted binding',at))
    binding_visible=0
    for at in set(refs)-pins:
        changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(q.assembly(raw,changed),'unguarded-binding-control')
        for emit in emitters(guards):out=q.assemble(emit(obj),'binding-visible');assert p.payload(out,p.FN)!=(truth,tr);binding_visible+=1
    base=g.symbols();links=runs=0;groups=[];entry0=g.ENTRY
    for group,(entry,low) in enumerate(((entry0,None),(0x2516295c,0),(0x3516295c,0x7ff8),(0x4516295c,0x8000),(0x5516295c,0xfff8))):
        names=sorted({n for a in tr.values() for kind,n in a});calls={n for a in tr.values() for kind,n in a if kind=='R_MIPS_26'};symbols={n:base[n] for n in names}
        if low is not None:
            for i,name in enumerate(names):symbols[name]=((entry&0xf0000000)+0x200000+0x20000*i+low if name in calls else 0x81000000+0x20000*i+low)
        programs=[]
        for i,name in enumerate(('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','selected-owner.o')):
            data,binding=p.payload(p.O/name,p.FN);obj=q.assemble(q.assembly(data,binding),'gnu-extracted');script=p.O/f'gnu-{group}-{i}.ld';script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());elf=script.with_suffix('.elf');q.run(['mips-linux-gnu-ld','-T',script,'-e',p.FN,*[f'--defsym={n}=0x{v:X}' for n,v in symbols.items()],'-o',elf,obj],p.R);text=sections(elf)['.text'][1];assert not any(text[len(data):]);words=list(struct.unpack_from('>'+str(len(data)//4)+'I',text));assert words==g.bound_blob(data,binding,symbols);programs.append(words);links+=1
        assert all(s==programs[0] for s in programs[:4])
        if low is None:assert struct.pack('>115I',*programs[0])==(p.O/'original-target.bin').read_bytes()
        rebased=dict(base,**symbols)
        with patch.multiple(g,ENTRY=entry,CREATE=symbols['func_1516037C'],COPY=symbols['memcpy'],symbols=lambda:rebased):
            for c in (g.Case(value=fp.bits(9.),outcome=0),g.Case(value=fp.bits(13.),mutation=7,phase=8,seed=4,rm=3)):
                models=[]
                for words in programs:
                    m=g.Machine(words,c).run();expected,wanted,obs,env,value=g.reference(m.initial,c);public=lambda memory:{a:b for a,b in memory.items() if not g.STACK-1024<=a<g.STACK+1024}
                    assert m.calls==wanted and m.observations==obs and public(m.memory)==public(expected) and m.env.flags==env.flags and m.r[2]==value;models.append(m);runs+=1
                a=models[0]
                for b in models[1:]:assert a.memory==b.memory and a.calls==b.calls and a.observations==b.observations and a.env.flags==b.env.flags
        groups.append(dict(entry=hex(entry),low16='original' if low is None else hex(low),symbols={n:hex(v) for n,v in symbols.items()}))
    report=dict(function=p.FN,checked_guard_words=23,guard_word_corruptions_rejected=rejects,guard_binding_corruptions_rejected=badbind,unguarded_word_corruptions_visible=visible,unguarded_binding_corruptions_visible=binding_visible,all_ref_sites_checked=len(refs),GNU_links=links,guest_rebase_executions=runs,carry_groups=groups,no_insertions_or_omissions=True,source_installed=False,matching_credit=0)
    (p.O/'boundaries.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
