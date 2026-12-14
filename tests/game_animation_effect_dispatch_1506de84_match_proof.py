"""Rebase the real objects, including LO16 carry transitions, and validate computed table targets."""
from tools.tests.game_animation_effect_dispatch_1506de84_match_qualify import *
def main():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v6.o',O/'selected-v6.o')
    names=[TABLE,'D_800D154C','D_800D1580','D_800C3E78','D_80099D8C','D_80099D90','D_80099D94']
    links=0
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        linked=[]
        for j,p in enumerate(programs):
            text,functions,refs=parse_object(p)
            offset=functions[FN]['value']
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            syms=dict(SYMBOLS)
            for name,f in functions.items():syms[name]=ENTRY-offset+f['value']
            for i,name in enumerate(names):syms[name]=0x80400000+0x20000*i+low
            syms['.rodata']=syms[TABLE]
            script=O/('link-v8-%d-%d.ld'%(layout,j))
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names<=syms.keys(),root_names-syms.keys()
            # The compiler can leave unused SDK externs in the object. They are
            # outside this relocation experiment and never supply the target.
            for i,name in enumerate(assignments):
                if name not in syms:
                    assert name not in root_names
                    syms[name]=0x80600000+i*4
            script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x%X : SUBALIGN(4) { *(.rodata) } }\n'%(ENTRY-offset,syms[TABLE])+'\n'.join(name+' = 0x%X;'%syms[name] for name in assignments)+'\n')
            elf=script.with_suffix('.elf')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True)
            script.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes()
            at=elf_slot_offset(data,ENTRY,616)
            values=list(struct.unpack_from('>154I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if j==0:
                off=elf_slot_offset(data,syms[TABLE],56)
                assert data[off:off+56]==(O/'original-switch.bin').read_bytes()[:56]
                # Real compact intra-owner jumps name their compact addresses.
                # Independently validate every one before comparing retail placements.
                for at,rs in payload(p,FN)[1].items():
                    for kind,name in rs:
                        if kind=='R_MIPS_26' and name in functions:
                            assert name in ('func_1506BA4C','func_1506E0EC','func_1506E2CC')
                            assert values[at//4]==(0x0c000000|((syms[name]>>2)&0x3ffffff))
                            values[at//4]=0x0c000000|((SYMBOLS[name]>>2)&0x3ffffff)
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v6.o',FN)[1]
    ctrls=0
    for at,rs in refs.items():
        bad=dict(refs);bad[at]=[(rs[0][0],'D_80000000')]
        assert bad!=payload(O/'original-v6.o',FN)[1];ctrls+=1
    row=dict(passed=True,independent_GNU_links=links,carry_layouts=5,checked_jump_table_entries=70,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
