"""Rebase the real objects, including LO16 carry transitions, and prove the schedule."""
from tools.tests.game_material_animation_1511a494_match_qualify import *
def main():
    dest=O/'proof-v45.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v40.o',O/'selected-v40-generated.o')
    names=['D_80089324','D_80089444','D_800BE9F0']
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
            script=O/('link-v45-%d-%d.ld'%(layout,j))
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names<=syms.keys(),root_names-syms.keys()
            # The compiler can leave unused SDK externs in the object. They are
            # outside this relocation experiment and never supply the target.
            for i,name in enumerate(assignments):
                if name not in syms:
                    assert name not in root_names
                    syms[name]=0x80600000+i*4
            script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-offset)+'\n'.join(name+' = 0x%X;'%syms[name] for name in assignments)+'\n')
            elf=script.with_suffix('.elf')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True)
            script.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes()
            at=elf_slot_offset(data,ENTRY,616)
            values=list(struct.unpack_from('>154I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if j==0:values[10],values[12]=values[12],values[10]
            linked.append(values)
            links+=1
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    raw,refs=payload(RAW,FN)
    words=struct.unpack('>154I',raw)
    controls=0
    for pos in (24,28,32,40,44,48):
        bad=dict(refs);bad[pos]=[('R_MIPS_LO16','D_80000000')]
        try:permute(words,bad)
        except AssertionError:controls+=1
        else:raise AssertionError('Bad binding accepted')
    row=dict(passed=True,independent_GNU_links=links,carry_layouts=5,effective_relocation_controls=controls,disjoint_nontrapping_address_additions_only=True,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
