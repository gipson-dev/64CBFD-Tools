"""Every guard expectation and complete symbolic GNU links at independent carries."""
from tools.experiments.game_spatial_target_1507ffd8_match import *
from tools.tests.game_spatial_target_1507ffd8_match_selection import emit,assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg
import io
def text_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob);hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11]) for i in range(h[12])];n=hs[h[13]];strings=blob[n[4]:n[4]+n[5]]
    return next(x[4] for x in hs if pg.read_c_string(strings,x[0])=='.text')
def main():
    dest=O/'objects-v20.json';assert not dest.exists()
    for n in('normalization-v15','transfer-v16','guest-v17','native-v19'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    raw=O/'candidate-v7-owner.o';guards=O/'guards-v15.csv';truth=payload(O/'original-v3.o',FN)
    allrows=list(csv.DictReader(guards.open()));owner=[r for r in allrows if r['filename']==OWNER];rows=[r for r in owner if r['function']==FN];indices=[i for i,r in enumerate(owner) if r['function']==FN]
    assert len(rows)==66 and len(owner)==98
    def csvfile(changed,label):
        out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=allrows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(changed)
        p=O/('guard-control-v20-'+label+'.csv');assert not p.exists();p.write_text(out.getvalue());return p
    assert assemble(emit(raw,csvfile(owner,'positive')),'guard-positive-v20').read_bytes()==(O/'normalized-v15.o').read_bytes()
    _,functions,_=parse_object(raw);base=text_offset(raw.read_bytes())+functions[FN]['value'];controls=0
    for i,row in enumerate(rows):
        for kind in('word','relocation','removed','replacement'):
            changed=[dict(r) for r in owner];at=indices[i]
            if kind=='word':changed[at]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[at]['expected_relocations']='R_MIPS_HI16:wrong_ray_provider_binding'
            elif kind=='removed':changed.pop(at)
            else:changed[at]['replacement']=hex(int(row['replacement'],0)^1)
            try:text=emit(raw,csvfile(changed,str(i)+'-'+kind))
            except ValueError as e:assert FN in str(e)
            else:
                assert kind in('removed','replacement')
                obj=assemble(text,'guard-control-v20-'+str(i)+'-'+kind);assert payload(obj,FN)!=truth
            controls+=1
        data=bytearray(raw.read_bytes());at=base+int(row['offset'],0);struct.pack_into('>I',data,at,struct.unpack_from('>I',data,at)[0]^1)
        p=O/('raw-control-v20-'+str(i)+'.o');assert not p.exists();p.write_bytes(data)
        try:emit(p,guards)
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source accepted',i))
        controls+=1
    insertion_controls=0
    for i,row in enumerate(rows):
        if not row.get('insert_after'):continue
        for kind in('insert-word','insert-removed','insert-register'):
            changed=[dict(r) for r in owner];at=indices[i]
            if kind=='insert-removed':changed[at]['insert_after']='';changed[at]['insert_after_relocations']=''
            else:changed[at]['insert_after']=hex(int(row['insert_after'],0)^(1 if kind=='insert-word' else 0x20000))
            obj=assemble(emit(raw,csvfile(changed,str(i)+'-'+kind)),'guard-control-v20-'+str(i)+'-'+kind);assert payload(obj,FN)!=truth
            controls+=1;insertion_controls+=1
    assert insertion_controls==6
    try:emit(raw,csvfile(owner+[rows[0]],'duplicate'))
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate accepted')
    controls+=1;routes=[]
    for label,p in(('original',O/'original-v3.o'),('raw',raw),('normalized',O/'normalized-v15.o'),('substitution',O/'original-substitution-v15.o')):
        data,refs=payload(p,FN);routes.append((label,assemble(assembly(data,refs,FN),'rebase-v20-'+label),data,refs))
    used={n for _,_,_,refs in routes for rr in refs.values() for _,n in rr};links=0
    for group in range(4):
        entry=0x1507ffd8+group*0x1000000;syms={n:SYMBOLS[n] for n in used}
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1]
            syms.update({n:0x81000000+j*0x20000+low for j,n in enumerate(sorted(used)) if n.startswith('D_')})
        retail=tuple(bound_blob(*truth,syms))
        for label,obj,data,refs in routes:
            script=O/f'rebase-v20-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists() and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n' for n,v in sorted(syms.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            addr,linked=sections(elf)['.text'];prediction=tuple(bound_blob(data,refs,syms));size=len(data)
            assert addr==entry and linked[:size]==struct.pack('>'+str(size//4)+'I',*prediction) and not any(linked[size:])
            assert (prediction!=retail) if label=='raw' else(prediction==retail);links+=1
    result=dict(passed=True,guard_rows=66,effective_controls=controls,effective_inserted_pair_controls=insertion_controls,positive_scoped_owner_ledger_equal=True,GNU_links=links,binding_layouts=4,
        relocated_symbols=len(used),signed_HI_LO_carries=True,insertions=2,omissions=0,normalized_literal_135_word_identity=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
