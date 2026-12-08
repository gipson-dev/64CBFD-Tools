from tools.tests.game_animation_event_walker_1506ad30_match_guest import *
from tools.tests.game_animation_event_walker_1506ad30_match_selection import emit,assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools import pad_generated_object as pg
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from unittest.mock import patch
import csv,io
def text_offset(blob):
    h=pg.ELF_HEADER.unpack_from(blob);hs=[pg.SECTION_HEADER.unpack_from(blob,h[6]+i*h[11])for i in range(h[12])];n=hs[h[13]];strings=blob[n[4]:n[4]+n[5]]
    return next(x[4]for x in hs if pg.read_c_string(strings,x[0])=='.text')
def fullstate(m):return (dict(m.memory),m.r,m.f,m.calls,m.observations,m.trace,m.events,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'objects-v40.json';assert not dest.exists();assert json.loads((O/'guest-v37.json').read_bytes())['passed']and json.loads((O/'native-v39.json').read_bytes())['passed']
    raw=O/'candidate-v32-owner.o';guards=O/'trial-guards-v34.csv';truth=payload(O/'original-v33.o',FN);normalized=O/'trial-normalized-v34.o'
    rows_all=list(csv.DictReader(guards.open()));owner=[r for r in rows_all if r['filename']==OWNER];rows=[r for r in owner if r['function']==FN];indices=[i for i,r in enumerate(owner)if r['function']==FN]
    assert len(rows)==62 and len(owner)==487
    def csvfile(changed,label):
        out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=rows_all[0].keys(),lineterminator='\n');w.writeheader();w.writerows(changed)
        p=O/('guard-control-v40-'+label+'.csv');assert not p.exists();p.write_text(out.getvalue());return p
    positive=assemble(emit(raw,csvfile(owner,'positive-owner')),'guard-positive-v40');assert positive.read_bytes()==normalized.read_bytes()
    _,functions,_=parse_object(raw);base=text_offset(raw.read_bytes())+functions[FN]['value'];controls=[]
    for i,row in enumerate(rows):
        for kind in('word','relocation','removed'):
            changed=[dict(r)for r in owner];at=indices[i]
            if kind=='word':changed[at]['expected']=hex(int(row['expected'],0)^1)
            elif kind=='relocation':changed[at]['expected_relocations']='R_MIPS_HI16:wrong_animation_binding'
            else:changed.pop(at)
            p=csvfile(changed,str(i)+'-'+kind)
            try:text=emit(raw,p)
            except ValueError as e:assert FN in str(e);rejected=True
            else:
                assert kind=='removed';obj=assemble(text,'guard-control-v40-'+str(i)+'-'+kind);assert payload(obj,FN)!=truth;rejected=False
            controls.append(dict(row=i,kind=kind,rejected=rejected))
        data=bytearray(raw.read_bytes());at=base+int(row['offset'],0);struct.pack_into('>I',data,at,struct.unpack_from('>I',data,at)[0]^1)
        p=O/('raw-control-v40-'+str(i)+'.o');assert not p.exists();p.write_bytes(data)
        try:emit(p,guards)
        except ValueError as e:assert FN in str(e)
        else:raise AssertionError(('Mutated source word accepted',i))
        controls.append(dict(row=i,kind='source-word',rejected=True))
        if i%16==0:print(json.dumps(dict(guard_rows_completed=i+1)),flush=True)
    duplicate=csvfile(owner+[rows[0]],'duplicate')
    try:emit(raw,duplicate)
    except ValueError as e:assert FN in str(e)
    else:raise AssertionError('Duplicate guard accepted')
    controls.append(dict(kind='duplicate',rejected=True));routes=[]
    for label,p in(('original',O/'original-v33.o'),('raw',raw),('normalized',normalized),('substitution',O/'original-substitution-v34.o')):
        blob,refs=payload(p,FN);routes.append((label,assemble(assembly(blob,refs,FN),'rebase-v40-'+label),blob,refs))
    used={n for _,_,_,refs in routes for rr in refs.values()for _,n in rr};assert all(n.startswith('D_')for n in used)
    links=0
    for group in range(4):
        entry=0x1506AD30+group*0x1000000;s={n:SYMBOLS[n]for n in used}
        if group:
            low=(0x7FFC,0x8000,0xFFFC)[group-1];s={n:0x81000000+j*0x20000+low for j,n in enumerate(sorted(used))}
        retail=tuple(bound_blob(*truth,s))
        for label,obj,blob,refs in routes:
            script=O/f'rebase-v40-{group}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            addr,linked=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s));assert addr==entry and linked[:len(blob)]==struct.pack('>145I',*prediction)and not any(linked[len(blob):])
            assert (prediction!=retail)if label=='raw'else(prediction==retail);links+=1
    original,_,normalized_words=streams();pairs=0;maximum=0;cut_cases=[]
    for c in(Case(),Case(27,0xABCD0000,255,105,95,0,8),Case(97,0xFFFF00FF,3,122,127,3,0)):
        complete=Machine(original,c).run();complete.verify();maximum=max(maximum,complete.all_accesses)
        for cut in range(complete.all_accesses+1):
            models=[];outcomes=[]
            for ws in(original,normalized_words):
                m=Machine(ws,c);m.cut=cut
                try:m.run()
                except AccessBoundary:outcomes.append('cut')
                else:assert cut==complete.all_accesses;outcomes.append('returned')
                models.append(m)
            assert outcomes[0]==outcomes[1]and fullstate(models[0])==fullstate(models[1]),('Access cut',asdict(c),cut);pairs+=1
        cut_cases.append(dict(case=asdict(c),accesses=complete.all_accesses));print(json.dumps(dict(access_case_completed=asdict(c),pairs=pairs)),flush=True)
    result=dict(passed=True,guard_rows=62,effective_controls=len(controls),controls=controls,positive_owner_scoped_table_equal=True,
      GNU_links=links,binding_layouts=4,data_symbols=len(used),signed_HI_LO_carries=True,insertions=0,omissions=0,
      original_normalized_access_cut_pairs=pairs,maximum_accesses=maximum,cut_cases=cut_cases,raw_fault_prefix_equivalence_not_claimed=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('controls','cut_cases')}),flush=True)
if __name__=='__main__':main()
