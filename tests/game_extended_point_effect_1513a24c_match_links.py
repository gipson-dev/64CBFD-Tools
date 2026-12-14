"""Actual GNU carry links and literal full-state instruction fault boundaries."""
from tools.tests.game_extended_point_effect_1513a24c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def main():
    dest=O/'links-v23b.json';assert not dest.exists()
    canonical=root_view(O/'selected-v19-canonical.o','canonical-root-view-v23b')
    objects=(O/'selected-root-view-v19.o',ORIGINAL,O/'selected-v19-generated-target.o',canonical)
    refs=payload(objects[0],FN)[1];names=sorted({name for rows in refs.values()for kind,name in rows});links=0
    for index,low in enumerate((0,0x7FFC,0x8000,0xFFF8)):
        symbols=dict(SYMBOLS)
        for i,name in enumerate(names):symbols[name]=(0x15700000+i*0x10000+low)if name.startswith('func_')else(0x80700000+i*0x10000+low)
        script=O/('link-v23b-'+str(index)+'.ld');script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%ENTRY+'\n'.join(n+' = 0x%X;'%symbols[n]for n in names)+'\n')
        images=[]
        for j,obj in enumerate(objects):
            elf=O/('link-v23b-%d-%d.elf'%(index,j));binary=elf.with_suffix('.bin')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(obj)],cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            subprocess.run(['mips-linux-gnu-objcopy','-O','binary','-j','.text',str(elf),str(binary)],cwd=C,check=True,capture_output=True)
            blob=binary.read_bytes();assert len(blob)==576;assert struct.unpack('>144I',blob)==tuple(bound_blob(*payload(obj,FN),symbols))
            hit=[r for _,n,r,_ in symbol_rows(elf.read_bytes())if n==FN];assert len(hit)==1 and hit[0][1:3]==(ENTRY,576);images.append(blob);links+=1
        assert len(set(images))==1
    programs_=programs();cuts=0;runs=0
    for kind,index,level in ((0,0,60),(1,0,60),(1,3,60),(1,4,60),(1,255,60),(13,0,60),(19,0,60),(19,0,59)):
        for enabled in(0,255):
            c=Case(seed=kind+index,kind=kind,index=index,level=level,enabled=enabled,scale=0x80000000,mutation=3)
            full=check(programs_[1],c)
            for cut in range(full.all_accesses):
                mm=[]
                for words in programs_:
                    m=Machine(words,c);m.cut=cut
                    try:m.run()
                    except AccessBoundary:pass
                    else:raise AssertionError(('Fault control did not fire',c,cut))
                    assert m.all_accesses==cut;mm.append(m);runs+=1
                assert state(mm[0])==state(mm[1])==state(mm[2]);cuts+=1
    row=dict(passed=True,GNU_links=links,GNU_layouts=4,low_half_cases=[hex(n)for n in(0,0x7FFC,0x8000,0xFFF8)],all_original_raw_generated_and_canonical_bindings_identical=True,original_four_byte_entry_alignment_explicit=True,
        raw_views_losslessly_pinned_to_whole_owner_payload_and_relocations=True,literal_access_cut_sets=cuts,fault_runs=runs,complete_original_raw_and_natural_fault_state_equal=True,
        portable_C_fault_semantics_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
