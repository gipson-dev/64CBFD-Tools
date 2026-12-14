"""Relink all eight callees and the table in five layouts and reject each changed call binding."""
from tools.tests.game_surface_burst_151511fc_match_qualify import *
def main():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v31.o',O/'selected-v31-generated.o')
    names=['func_15144E80','func_15145128','func_15144A74','func_150ADA20','func_150ADA68','func_15143874','func_1513D2F0','memcpy','D_800A4AA0']
    links=0
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        linked=[]
        for j,p in enumerate(programs):
            text,functions,refs=parse_object(p)
            offset=functions[FN]['value']
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            syms=dict(SYMBOLS)
            for name,f in functions.items():syms[name]=ENTRY-offset+f['value']
            for i,name in enumerate(names):syms[name]=0x15c00000+0x20000*i+low
            syms['D_800A4AA0']=0x80100000+low
            syms['.rodata']=0x80400000
            script=O/('link-v9-%d-%d.ld'%(layout,j))
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names==set(names) and root_names<=syms.keys(),root_names
            # The compiler can leave unused SDK externs in the object. They are
            # outside this relocation experiment and never supply the target.
            for i,name in enumerate(assignments):
                if name not in syms:
                    assert name not in root_names
                    syms[name]=0x80600000+i*4
            script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x%X : SUBALIGN(4) { *(.rodata) } }\n'%(ENTRY-offset,syms['.rodata'])+'\n'.join(name+' = 0x%X;'%syms[name] for name in assignments)+'\n')
            elf=script.with_suffix('.elf')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True)
            script.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes()
            at=elf_slot_offset(data,ENTRY,1140)
            values=list(struct.unpack_from('>285I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v31-generated.o',FN)[1]
    ctrls=0
    for at,rs in refs.items():
        if rs[0][0]!='R_MIPS_26':
            bad=dict(refs);bad[at]=[(rs[0][0],'D_800BE9E4')]
            assert bad!=payload(O/'original-v31.o',FN)[1]
            assert {v[0][1] for v in bad.values() if v[0][0]!='R_MIPS_26'}=={'D_800A4AA0','D_800BE9E4'}
            try:bound_blob(payload(RAW,FN)[0],bad,SYMBOLS)
            except AssertionError as err:assert err.__traceback__.tb_next.tb_frame.f_code.co_name=='bound_blob'
            else:raise AssertionError('split pair accepted')
            continue
        bad=dict(refs);bad[at]=[(rs[0][0],names[(names.index(rs[0][1])+1)%8])]
        assert list(bound_blob(payload(RAW,FN)[0],bad,SYMBOLS))!=list(bound_blob(*payload(RAW,FN),SYMBOLS))
        assert bad!=payload(O/'original-v31.o',FN)[1];ctrls+=1
    paired={at:([(rs[0][0],'D_800BE9E4')] if rs[0][0]!='R_MIPS_26' else rs) for at,rs in refs.items()}
    assert list(bound_blob(payload(RAW,FN)[0],paired,SYMBOLS))!=list(bound_blob(*payload(RAW,FN),SYMBOLS))
    assert ctrls==23 and len(refs)==25
    row=dict(wrong_pair_rejected=True,split_pairs_rejected=2,passed=True,independent_GNU_links=links,provider_layouts=5,distinct_providers=8,table_halves_checked=2,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
