"""N194 private reachable-loop proof and guarded source-offset normalization."""
import csv,io,json,struct
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
from tools.experiments.game_actor_interaction_request_150597fc_normalization import branch,expand

def enc(refs):return ';'.join(k+':'+n for k,n in refs) or '-'
def dec(value):return [] if value in ('','-') else [tuple(x.split(':',1)) for x in value.split(';')]
def normalize(data,refs,rows):
    raw=struct.unpack('>'+str(len(data)//4)+'I',data);patches={int(r['offset'],0):r for r in rows}
    assert len(patches)==len(rows);out=[];bindings={};seen=set()
    for i,w in enumerate(raw):
        r=patches.get(i*4);reflist=refs.get(i*4,[])
        if r:
            seen.add(i*4);assert w==int(r['expected'],0) and reflist==dec(r['expected_relocations'])
            assert r['omit']=='false';w=int(r['replacement'],0);reflist=dec(r['replacement_relocations'])
        at=len(out)*4;out.append(w)
        if reflist:bindings[at]=reflist
        if r and r['insert_after']:
            at=len(out)*4;out.append(int(r['insert_after'],0));extra=dec(r['insert_after_relocations'])
            if extra:bindings[at]=extra
    assert seen==set(patches)
    return struct.pack('>'+str(len(out))+'I',*out),bindings

def prove(raw,refs,retail,trefs):
    assert len(raw)==114 and len(retail)==115
    assert raw[:9]==(0x27bdffe8,0xafbf0014,0xafa40018,0x3c070000,0x80e70000,0x3c030000,0x8c630000,0x18e00020,0x00002825)
    assert refs[16]==[('R_MIPS_LO16','D_8008FD8C')]
    assert refs[24]==[('R_MIPS_LO16','D_800CC268')]
    assert raw[11:15]==(0x2409032c,0x240600ff,0x24040001,0x240e0001)
    assert raw[15:17]==(0x00ae7804,0x01e3c024)
    assert raw[38:40]==(0x54a7ffe8,0x240e0001)
    # Exhaust every syntactic branch path of ONE iteration. Branch-likely
    # untaken delays are annulled; the final ordinary BNE executes its NOP.
    reject={17:18,23:24,26:27,29:30,32:33};increments=set(reject.values())|{37}
    for i in increments:assert raw[i]==0x24a50001
    assert raw[35:38]==(0x14ce0004,0,0x24a50001)
    paths=[]
    def walk(pc,trace,inc):
        assert pc not in trace and 15<=pc<=40
        if pc in (38,40):paths.append((pc,inc,trace));return
        w=raw[pc];trace=trace+[pc]
        if pc in reject:
            assert w>>26 in (20,21) and pc+1==reject[pc]
            dest=pc+1+(((w&65535)^32768)-32768);assert dest==38
            walk(dest,trace+[pc+1],inc+1);walk(pc+2,trace,inc);return
        if pc==35:
            walk(40,trace+[36],inc);walk(37,trace+[36],inc);return
        assert not branch(w) and w>>26 not in (2,3,40,41,43,57)
        # Every count is captured outside the loop; only ADDIU A1,A1,1
        # may update its index. No unknown register writer is tolerated.
        op=w>>26;dest=(w>>11&31) if op==0 else (w>>16&31)
        if op==0 and (w&63)==25:dest=None # MULTU writes HI/LO only
        assert dest!=7
        if dest==5:assert pc in increments
        walk(pc+1,trace,inc+(pc in increments))
    walk(15,[],0)
    assert len(paths)==7 and sum(p[0]==38 for p in paths)==6
    assert all(inc==(1 if end==38 else 0) for end,inc,_ in paths)
    assert set(i for _,_,path in paths for i in path)==set(range(15,38))
    # Entry starts at zero. Count is an immutable signed byte. A rejecting
    # iteration increments once, with no call/store, and a selected iteration
    # exits without incrementing. Induction gives 1 <= index <= count <=127
    # at the shared test, so != and signed < are equivalent without wrap.
    witnesses=sum((index!=count)==(index<count) for count in range(1,128) for index in range(1,count+1))
    assert witnesses==8128
    # The independent pair has disjoint register read/write sets; its store
    # belongs to a different declared object than the current-player byte.
    assert raw[103:106]==(0xe440003c,0x916b0000,0x25780064)
    assert refs[104*4]==[('R_MIPS_LO16','D_800C3E78')] and 103*4 not in refs
    syms={n:f[1] for _,n,f,_ in q.symbol_rows((q.B/'conker/build/conker.us.elf').read_bytes()) if n}
    for index in range(128):
        a=syms['D_800CC2D0']+812*index+60;b=syms['D_800C3E78']
        assert 0<=a<a+4<=0x100000000 and not a<=b<a+4
    expanded,bindings,_=expand(struct.pack('>114I',*raw),refs)
    expanded[104],expanded[105]=expanded[105],expanded[104]
    bindings[104*4]=bindings.pop(105*4)
    assert tuple(expanded)==retail and bindings==trefs
    return dict(iteration_paths=len(paths),reject_paths=6,selected_paths=1,
        all_reject_paths_increment_once=True,all_selected_paths_increment_zero=True,
        count_and_mask_immutable=True,loop_calls_and_stores=0,
        branch_likely_annulment_checked=True,inductive_comparison_witnesses=witnesses,
        negative_and_zero_counts_bypass_loop=True,frame=24,incoming_actor_home=24,
        saved_return_address=20,helper_arguments=['actor','selected_index'],
        no_counter_wrap=True,schedule_pair=[104,105],schedule_binding_moved=True,
        full_115_word_stream_and_bindings_literal_original=True)

def main():
    data,refs=q.payload(q.O/'selected-owner.o',q.FN);truth,trefs=q.payload(q.O/'original-target.o',q.FN)
    raw=struct.unpack('>114I',data);retail=struct.unpack('>115I',truth);proof=prove(raw,refs,retail,trefs)
    controls=[]
    for name,index,xor in [('count-width',4,0x10000000),('reject-delay-increment',18,1),('loop-test',38,0x04000000),('halfword-clear',107,0x08000000),('pair-operand',103,0x00200000)]:
        mutated=list(raw);mutated[index]^=xor
        try:prove(tuple(mutated),refs,retail,trefs)
        except AssertionError:controls.append(name)
        else:raise AssertionError('Ineffective proof control '+name)
    prior=(q.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())))
    assert not [r for r in csv.DictReader(io.StringIO(prior.decode())) if r['function']==q.FN]
    # Source offsets are interpreted before insertion. These explicit branch
    # replacements account for every edge crossing the new comparison word.
    rows=[]
    for i,w in enumerate(raw):
        j=i+(i>=38);replacement=retail[j];rrefs=trefs.get(j*4,[])
        if i==103:replacement=retail[104];rrefs=trefs.get(104*4,[])
        if i==104:replacement=retail[105];rrefs=trefs.get(105*4,[])
        if w!=replacement or refs.get(i*4,[])!=rrefs or i==37:
            rows.append(dict(filename='game_83300',function=q.FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{replacement:08X}',expected_relocations=enc(refs.get(i*4,[])),replacement_relocations=enc(rrefs),note='Restore proved bounded signed loop test and independent current-player load schedule',insert_after='0x00A7082A' if i==37 else '',insert_after_relocations='-' if i==37 else '',omit='false'))
    assert [int(r['offset'],0)//4 for r in rows]==[7,35,37,38,103,104]
    assert normalize(data,refs,rows)==(truth,trefs)
    for label,index,key,value in [('word-guard',0,'expected','0'),('binding-guard',5,'expected_relocations','-')]:
        changed=[dict(r) for r in rows];changed[index][key]=value
        try:normalize(data,refs,changed)
        except AssertionError:controls.append(label)
        else:raise AssertionError('Ineffective guard control '+label)
    buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows)
    for path,content in [(q.O/'guard-additions.csv',buf.getvalue().encode()),(q.O/'proposed-guards.csv',prior+buf.getvalue().encode())]:
        if path.exists():assert path.read_bytes()==content
        else:path.write_bytes(content)
    report=dict(function=q.FN,raw_words=114,retail_words=115,guard_rows=6,
        insertions=1,omissions=0,proof=proof,effective_controls=controls,
        source_installed=False,matching_credit=0)
    (q.O/'normalization-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
