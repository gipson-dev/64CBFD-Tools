"""Relink all ten callees and six data symbols in five layouts and reject each changed call binding."""
from tools.tests.game_effect_rectangle_15154d80_match_qualify import *
def main():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v31.o',O/'selected-v31-generated.o')
    names=["func_15181CC8","func_1517EF00","func_15142E24","func_15142B7C","func_151441A4","func_151442FC","func_15142C10","func_15142CF0","func_1513F4E4","func_15142FBC","D_80082FA4","D_800BE628","D_800C35EA","D_80090B60","D_800D2C9C","D_800A4AC8"]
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
            for i,name in enumerate(names[10:]):syms[name]=0x80100000+0x20000*i+low
            syms['.rodata']=0x80400000
            script=O/('link-v10-%d-%d.ld'%(layout,j))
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
            at=elf_slot_offset(data,ENTRY,1804)
            values=list(struct.unpack_from('>451I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v31-generated.o',FN)[1]
    def require_pairs(table):
        # GNU ld may associate multiple pending HI16 sites with a later LO16.
        # Each of the two texture table uses here must keep its own LO16.
        for hi,lo,name in [[8,9,"D_80082FA4"],[10,11,"D_800BE628"],[29,30,"D_800C35EA"],[71,72,"D_80090B60"],[167,168,"D_800D2C9C"],[179,180,"D_800A4AC8"],[189,196,"D_80090B60"]]:
            assert table[hi*4]==[('R_MIPS_HI16',name)] and table[lo*4]==[('R_MIPS_LO16',name)]
        return bound_blob(payload(RAW,FN)[0],table,SYMBOLS)
    require_pairs(refs)
    ctrls=0
    for at,rs in refs.items():
        if rs[0][0]!='R_MIPS_26':
            bad=dict(refs);bad[at]=[(rs[0][0],'D_800BE9E4')]
            assert bad!=payload(O/'original-v31.o',FN)[1]
            assert 'D_800BE9E4' in {v[0][1] for v in bad.values()}
            try:require_pairs(bad)
            except AssertionError as err:assert err.__traceback__.tb_next.tb_frame.f_code.co_name=='require_pairs'
            else:raise AssertionError('split pair accepted')
            continue
        bad=dict(refs);bad[at]=[(rs[0][0],names[(names.index(rs[0][1])+1)%10])]
        assert list(bound_blob(payload(RAW,FN)[0],bad,SYMBOLS))!=list(bound_blob(*payload(RAW,FN),SYMBOLS))
        assert bad!=payload(O/'original-v31.o',FN)[1];ctrls+=1
    for hi,lo,name in [[8,9,"D_80082FA4"],[10,11,"D_800BE628"],[29,30,"D_800C35EA"],[71,72,"D_80090B60"],[167,168,"D_800D2C9C"],[179,180,"D_800A4AC8"],[189,196,"D_80090B60"]]:
        paired={at:([(rs[0][0],'D_800BE9E4')] if at in (4*hi,4*lo) else rs) for at,rs in refs.items()}
        assert list(bound_blob(payload(RAW,FN)[0],paired,SYMBOLS))!=list(bound_blob(*payload(RAW,FN),SYMBOLS))
    assert ctrls==10 and len(refs)==24
    row=dict(wrong_pairs_rejected=7,split_pairs_rejected=14,passed=True,independent_GNU_links=links,provider_layouts=5,distinct_providers=10,table_halves_checked=14,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
