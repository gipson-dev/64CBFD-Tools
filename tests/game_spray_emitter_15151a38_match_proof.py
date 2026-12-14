"""Relink all four providers in five layouts and reject each changed call binding."""
from tools.tests.game_spray_emitter_15151a38_match_qualify import *
def main():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v41.o',O/'selected-v41-generated.o')
    names=['func_150ADA20','func_150ADA68','func_151423D8','func_15147DA0']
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
            syms['.rodata']=0x80400000
            script=O/('link-v8-%d-%d.ld'%(layout,j))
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
            at=elf_slot_offset(data,ENTRY,820)
            values=list(struct.unpack_from('>205I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if p!=O/'original-v41.o':
                peer=functions[PEER]['value']-offset+ENTRY
                pos=elf_slot_offset(data,peer,808)
                assert list(struct.unpack_from('>202I',data,pos))==list(bound_blob(*payload(B/('conker/build/'+SOURCE+'.o'),PEER),syms))
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v41-generated.o',FN)[1]
    ctrls=0
    for at,rs in refs.items():
        bad=dict(refs);bad[at]=[(rs[0][0],names[(names.index(rs[0][1])+1)%4])]
        assert list(bound_blob(payload(RAW,FN)[0],bad,SYMBOLS))!=list(bound_blob(*payload(RAW,FN),SYMBOLS))
        assert bad!=payload(O/'original-v41.o',FN)[1];ctrls+=1
    row=dict(passed=True,independent_GNU_links=links,provider_layouts=5,neighbor_rebased_checks=10,distinct_providers=4,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
