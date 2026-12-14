"""Relink all five callees and 18 data bindings in five layouts and reject each changed call binding."""
from tools.tests.game_actor_effect_bursts_150be494_match_qualify import *
def link_checks():
    dest=O/'proof-v8.json'
    assert not dest.exists()
    programs=(RAW,O/'original-v31.o',O/'selected-v31-generated.o')
    names=sorted({n for row in payload(RAW,FN)[1].values() for _,n in row});assert len(names)==23 and sum(n.startswith('func_') for n in names)==5
    links=0
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        linked=[]
        for j,p in enumerate(programs):
            text,functions,refs=parse_object(p)
            offset=functions[FN]['value']
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            syms=dict(SYMBOLS)
            for name,f in functions.items():syms[name]=ENTRY-offset+f['value']
            for i,name in enumerate(names):syms[name]= (0x15c00000 if name.startswith("func_") else 0x80400000)+0x20000*i+low
            syms['.rodata']=0x80400000
            script=O/('link-v27-%d-%d.ld'%(layout,j))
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
            at=elf_slot_offset(data,ENTRY,952)
            values=list(struct.unpack_from('>238I',data,at))
            assert values==list(bound_blob(*payload(p,FN),syms))
            linked.append(values)
            links+=1
        order=list(range(238))
        for dst,src in [(152,154),(156,158),(160,162),(164,183),(205,206)]:order.insert(dst,order.pop(src))
        assert len([1 for x,y in zip(linked[0],linked[1])if x!=y])==31
        linked[0]=[linked[0][i]for i in order]
        assert linked[0]==linked[1]==linked[2],[(i,hex(a),hex(b),hex(c))for i,(a,b,c)in enumerate(zip(*linked))if a!=b or a!=c]
    refs=payload(O/'selected-v31-generated.o',FN)[1]
    ctrls=0
    for at,rs in refs.items():
        bad=dict(refs);bad[at]=[(rs[0][0],names[(names.index(rs[0][1])+1)%len(names)])]
        body=payload(O/'original-v31.o',FN)[0]
        variant=dict(syms);variant[rs[0][1]]-=0x10004
        assert bound_blob(body,refs,variant)[at//4]!=bound_blob(body,refs,syms)[at//4]
        if rs[0][0]=='R_MIPS_26':
            assert list(bound_blob(body,bad,syms))!=list(bound_blob(body,refs,syms))
        else:
            def balanced(bindings):
                return Counter(n for r in bindings.values()for k,n in r if k=='R_MIPS_HI16')==Counter(n for r in bindings.values()for k,n in r if k=='R_MIPS_LO16')
            assert balanced(refs) and not balanced(bad)
        assert bad!=payload(O/'original-v31.o',FN)[1];ctrls+=1
    assert ctrls==43 and len(refs)==43
    row=dict(passed=True,independent_scheduling_words=31,data_addresses=18,independent_GNU_links=links,provider_layouts=5,distinct_providers=5,distinct_binding_mutations=ctrls,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)


def stale_checks():
    dest=O/'guard-controls-v24.json';assert not dest.exists()
    original=GUARDS.read_bytes()
    flt=O/'selected-v31-float.o'
    lines=original.decode().splitlines(keepends=True)
    kept=[lines[0]]+[v for v in lines[1:] if v.startswith(OWNER+',') and FN not in v]
    assert len(kept)==53
    changes=[s for s in lines if s.startswith(OWNER+','+FN+',')]
    assert len(changes)==31
    rejects=[]
    for i,s in enumerate(changes):
        for j,kind in [(3,'word patch'),(5,'relocations')]:
            row=s.split(',')
            row[j]=f'0x{int(row[j],0)^1:08x}' if j==3 else ('R_MIPS_LO16:D_800A006C' if row[j]=='-' else '-')
            invalid=O/f'negative-v24-{i}-{j}.csv'
            with invalid.open('x')as f:f.writelines(kept+changes[:i]+[','.join(row)]+changes[i+1:])
            try:emit(RAW,invalid,flt)
            except ValueError as err:
                assert f'stale {kind} for {FN}+{row[2]}:' in str(err),err
                rejects.append(str(err))
            else:raise AssertionError('unexpected guard acceptance')
    w=assemble(emit(RAW,BEFORE_GUARDS,flt),'unguarded-v24')
    u=payload(w,FN)
    assert u==payload(RAW,FN)
    truth=payload(O/'original-v31.o',FN)
    diff=[i*4 for i,(a,b)in enumerate(zip(bound_blob(*u,SYMBOLS),bound_blob(*truth,SYMBOLS))) if a!=b]
    assert diff==[int(v.split(',')[2],0)for v in changes]
    assert payload(O/'selected-v31-generated.o',FN)==truth
    assert GUARDS.read_bytes()==original and (C/'retail_word_patches.us.csv').read_bytes()in (BEFORE_GUARDS.read_bytes(),original)
    j=dict(passed=True,rejections=rejects,omitting_guards_only_changed_offsets=diff,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(j,indent=2)+'\n');print(len(rejects),len(diff))


def independent_schedule():
    orig=payload(O/'original-v31.o',FN);candidate=payload(RAW,FN)
    assert orig==payload(O/'selected-v31-padded.o',FN)
    assert len(orig[0])==len(candidate[0])==238*4
    assert struct.pack('>238I',*bound_blob(*orig,SYMBOLS))==(O/'original-target.bin').read_bytes()
    assert (O/'original-target.bin').read_bytes()+bytes(4)==(O/'original-slot.bin').read_bytes()
    def rows(pair):
        raw,refs=pair
        assert len(refs)==43
        return [(w,tuple(refs.get(i*4,[])))for i,w in enumerate(struct.unpack('>238I',raw))]
    a,b=rows(orig),rows(candidate)
    assert Counter(a)==Counter(b)
    order=list(range(238))
    for dst,src in [(152,154),(156,158),(160,162),(164,183),(205,206)]:order.insert(dst,order.pop(src))
    assert a==[b[i] for i in order]
    delta=[i for i in range(238)if a[i]!=b[i]]
    assert len(delta)==31
    def rw(w):
        op,rs,rt,rd=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31
        if op==9:return {rs},{rt}
        if op==15:return set(),{rt}
        if op==0 and w&63==37:return {rs,rt},{rd}
        if op==17 and rs==4:return {rt},{rd+32}
        assert op in (35,43,49,57,41),hex(w)
        key=rt+32 if op in (49,57) else rt
        return ({rs},{key})if op in (35,49) else ({rs,key},set())
    count=0
    for j,i in enumerate(order):
        for h in order[j+1:]:
            if h>=i:continue
            # An inversion is legal only if its moving word performs no access
            # and neither word consumes or clobbers a result of the other.
            assert b[i][0]>>26 in (0,9)
            reads,writes=rw(b[i][0]);r,w=rw(b[h][0])
            assert not (writes&(r|w) or w&reads),(i,h)
            count+=1
    assert count==26
    assert [row for row in a if row[0]>>26 in(35,43,49,57,41)]==[row for row in b if row[0]>>26 in(35,43,49,57,41)]
    assert [(i,row)for i,row in enumerate(a) if row[0]>>26==3]==[(i,row)for i,row in enumerate(b) if row[0]>>26==3]
    for lo in (0,0x7ff8,0x7ffc,0x8000,0xfffc):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted({n for ref in orig[1].values() for _,n in ref})):
            syms[n]=(0x80400000 if n.startswith('D_')else 0x15c00000)+0x20000*i+lo
        bound=bound_blob(*candidate,syms)
        assert list(bound_blob(*orig,syms))==[bound[i]for i in order]
    controls=0
    for i in delta:
        changed=b.copy();u,v=changed[i];changed[i]=(u^1,v)
        assert a!=[changed[k]for k in order];controls+=1
    return dict(passed=True,raw_exact_without_guards=False,source_installed=False,new_matching_credit=0,
        typed_source_sha256=sha(O/'selected-v29.c'),original_body_words=238,alignment_words=1,raw_direct=207,word_differences=delta,
        relocated_refs=43,moved_relocation_words=sum(bool(a[i][1]) for i in delta),JALs_unchanged=7,
        dependency_independent_crossings=count,symbolic_rebases=5,negative_controls=controls,actual_memory_order_preserved=True)

def main():
    proof=independent_schedule()
    with (O/'permutation.json').open('x')as f:json.dump(proof,f,indent=2)
    link_checks()
    stale_checks()
if __name__=='__main__':main()
