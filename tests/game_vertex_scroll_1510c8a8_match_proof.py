"""Rebase the real objects, including LO16 carry transitions, and validate literal placement."""
from tools.tests.game_vertex_scroll_1510c8a8_match_qualify import *
def main():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v12.o',O/'selected-v12-generated.o')
    names=[TABLE,'D_800D9E64','D_800D9E60','D_800B0E10','D_800BE9E4']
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
            at=elf_slot_offset(data,ENTRY,604)
            values=list(struct.unpack_from('>151I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if j==0:
                off=elf_slot_offset(data,syms[TABLE],4)
                assert data[off:off+4]==bytes.fromhex('38c90fdb')
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v12-generated.o',FN)[1]
    ctrls=0
    for at,rs in refs.items():
        bad=dict(refs);bad[at]=[(rs[0][0],'D_80000000')]
        assert bad!=payload(O/'original-v12.o',FN)[1];ctrls+=1
    row=dict(passed=True,independent_GNU_links=links,carry_layouts=5,literal_load_checks=5,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
