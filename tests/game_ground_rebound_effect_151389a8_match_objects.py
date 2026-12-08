"""Expected-word fail-closed controls and independent GNU symbol rebases."""
from tools.experiments.game_ground_rebound_effect_151389a8_match import *
from tools.tests.game_ground_rebound_effect_151389a8_match_selection import emit,assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg
import csv,io

def text_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob); hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11]) for i in range(h[12])]
    n=hs[h[13]];strings=blob[n[4]:n[4]+n[5]]
    return next(x[4] for x in hs if pg.read_c_string(strings,x[0])=='.text')

def main():
    dest=O/'objects-v30.json';assert not dest.exists()
    for name in('normalization-v22','transfer-v23','guest-v24','callers-v27'):
        assert json.loads((O/(name+'.json')).read_bytes())['passed']
    raw=O/'candidate-v12-owner.o';guards=O/'guards-v22.csv';truth=payload(O/'original-v22.o',FN);normalized=O/'normalized-v22.o'
    rows_all=list(csv.DictReader(guards.open()));owner=[r for r in rows_all if r['filename']==OWNER]
    rows=[r for r in owner if r['function']==FN];indices=[i for i,r in enumerate(owner) if r['function']==FN]
    assert len(rows)==30 and len(owner)==63
    def csvfile(changed,label):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=rows_all[0].keys(),lineterminator='\n');w.writeheader();w.writerows(changed)
        p=O/('guard-control-v30-'+label+'.csv');assert not p.exists();p.write_text(s.getvalue());return p
    positive=assemble(emit(raw,csvfile(owner,'positive'),O/'candidate-v12-effects.o'),'guard-positive-v30');assert positive.read_bytes()==normalized.read_bytes()
    _,functions,_=parse_object(raw);base=text_offset(raw.read_bytes())+functions[FN]['value'];controls=[]
    for i,row in enumerate(rows):
        for kind in('word','relocation','removed'):
            changed=[dict(r) for r in owner];at=indices[i]
            if kind=='word':changed[at]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[at]['expected_relocations']='R_MIPS_HI16:wrong_radial_binding'
            else:changed.pop(at)
            p=csvfile(changed,str(i)+'-'+kind)
            try:text=emit(raw,p,O/'candidate-v12-effects.o')
            except ValueError as e:assert FN in str(e);rejected=True
            else:
                assert kind=='removed';obj=assemble(text,'guard-control-v30-'+str(i)+'-'+kind);assert payload(obj,FN)!=truth;rejected=False
            controls.append(dict(row=i,kind=kind,rejected=rejected))
        data=bytearray(raw.read_bytes());at=base+int(row['offset'],0);struct.pack_into('>I',data,at,struct.unpack_from('>I',data,at)[0]^1)
        p=O/('raw-control-v30-'+str(i)+'.o');assert not p.exists();p.write_bytes(data)
        try:emit(p,guards,O/'candidate-v12-effects.o')
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source word accepted',i))
        controls.append(dict(row=i,kind='source-word',rejected=True))
    try:emit(raw,csvfile(owner+[rows[0]],'duplicate'),O/'candidate-v12-effects.o')
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate guard accepted')
    routes=[]
    for label,p in(('original',O/'original-v22.o'),('raw',raw),('normalized',normalized),('substitution',O/'original-substitution-v22.o')):
        data,refs=payload(p,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v30-'+label),data,refs))
    used={n for _,_,_,refs in routes for rr in refs.values() for _,n in rr};links=0
    for group in range(4):
        entry=0x151389A8+group*0x1000000;s={n:SYMBOLS[n] for n in used}
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1]
            s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(sorted(used)) if n.startswith('D_')})
        retail=tuple(bound_blob(*truth,s))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v30-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists() and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n' for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            addr,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,s));assert addr==entry and linked[:536]==struct.pack('>134I',*prediction) and not any(linked[536:])
            assert (prediction!=retail) if label=='raw' else (prediction==retail);links+=1
    result=dict(passed=True,guard_rows=30,effective_controls=len(controls)+1,controls=controls,positive_scoped_owner_ledger_equal=True,
        GNU_links=links,binding_layouts=4,relocated_symbols=len(used),signed_HI_LO_carries=True,insertions=0,omissions=0,
        normalized_literal_134_word_identity=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='controls'}),flush=True)
if __name__=='__main__':main()
