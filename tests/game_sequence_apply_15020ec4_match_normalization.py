"""Fail-closed normalization after semantic, expression, ABI and natural-frame qualification."""
from tools.tests.game_sequence_apply_15020ec4_match_proof import *
from tools.tests.game_owner_pool import sections
import io
RAW=O/(ROOT_LABEL+'-owner.o')
CAPTURE_MAP={0x78:0x7C,0x7C:0x80,0xAC:0x94,0xB0:0x98,0xB4:0x9C,0xC4:0xC0}
def captures(raw,truth,c):
    a=Oracle(truth,fixture(c),c);b=Oracle(raw,fixture(c),c);a.run();b.run();home=STACK+c.phase-200
    for new,old in CAPTURE_MAP.items():
        aa=[v for op,p,n,v in a.trace if op=='W'and p==home+old and n==4]
        bb=[v for op,p,n,v in b.trace if op=='W'and p==home+new and n==4]
        assert aa==bb,(c,'captured local',hex(new),hex(old),aa,bb)
    return a,b
def shape(raw,truth):
    assert len(raw)==len(truth)==562 and raw[0]==truth[0]==0x27BDFF38
    saved=lambda ws:sorted(w for w in ws if(w>>21&31)==29 and(w>>26 in(53,61)or w>>26 in(35,43)and(w>>16&31)in(*range(16,24),30,31)))
    assert saved(raw)==saved(truth),('saved register slots')
def main():
    dest=O/'normalization-v20.json';assert not dest.exists()
    for n in('proof-v14','model-v17','owner-sdk-v10','caller-owner-v13'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    rb,rr=payload(RAW,FN);ob=(O/'original-target.bin').read_bytes();truth=struct.unpack('>562I',ob)
    original=O/'original-reference-v20.s';original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);assert struct.pack('>562I',*bound_blob(tb,tr,SYMBOLS))==ob
    rw=tuple(bound_blob(rb,rr,dict(SYMBOLS,**{'.rodata':0x800969E0})));shape(rw,truth)
    local_cases=[Case(count=0),Case(gate=0),Case(count=8,kind=-1),*[Case(seed=1,kind=k,submode=s,pattern=p,group=g,phase=ph,reference=-128)for k,s,p,g,ph in itertools.product((1,2,3,4,5),(0,1,2,3),(0,3,6),(0,1),(0,8))if(k==1 or s==0)and(p+g+ph)%3==0]]
    for c in local_cases:captures(rw,truth,c)
    control_cases=[Case(seed=1,count=3,kind=k,submode=s,pattern=p,reference=-128,phase=8)for k,s,p in((1,0,3),(1,1,6),(1,2,3),(1,3,3),(3,0,3),(3,0,9),(4,0,0),(5,0,1))]
    control_cases += [Case(seed=1,count=3,kind=1,submode=0,pattern=1,cached=255)]
    controls=[]
    edits=[
        ('frame',lambda i,w:i==0,lambda w:w-8),
        ('saved-RA',lambda i,w:i<5 and w==0xAFBF0074,lambda w:w+4),
        ('selector-call',lambda i,w:w>>26==3 and((w&0x3FFFFFF)<<2)==(SELECT&0x0FFFFFFF),lambda w:w+1),
        ('minimum-clamp',lambda i,w:w==0x3C01C1A0,lambda w:w+1),
        ('maximum-clamp',lambda i,w:w==0x3C014220,lambda w:w-1),
        ('eye-X-store',lambda i,w:w>>26==57 and(w>>21&31)==18 and w&65535==0x14,lambda w:w+4),
        ('signed-channel-reference',lambda i,w:w>>26==32 and w&65535==3,lambda w:w^(4<<26)),
        ('signed-camera-height',lambda i,w:150<i<350 and w>>26==33 and w&65535==4,lambda w:w^(4<<26)),
        ('actor-focus-X-label',lambda i,w:w>>26==57 and w&65535==0x3620,lambda w:w+4),
        ('linked-flags-mask',lambda i,w:w>>26==12 and w&65535==127,lambda w:w+128),
        ('linked-X-halfword',lambda i,w:w>>26==41 and w&65535==16,lambda w:w+2),
        ('linked-scale-literal',lambda i,w:w>>26==49 and w&65535==0x69F4,lambda w:w-4),
        ('local-triplet-second-home',lambda i,w:w>>26==43 and(w>>21&31)==29 and w&65535==0xB0,lambda w:w-4),
        ('position-threshold',lambda i,w:w==0x3C013F80,lambda w:w+0x80),
        ('position-stack-argument-five',lambda i,w:w>>26==43 and(w>>21&31)==29 and w&65535==16,lambda w:w+4),
        ('completed-gate-byte',lambda i,w:i>500 and w>>26==40 and w&65535==0x3638,lambda w:w+1),
    ]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(rw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(rw);bad[i]=edit(bad[i]);assert bad[i]!=rw[i];failure=None
        try:shape(bad,truth)
        except AssertionError as e:failure=str(e)
        if failure is None:
            for c in control_cases:
                try:compare(c,bad);captures(bad,truth,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:200];break
        if failure is None:
            for c in control_cases:
                try:compare_expressions(tuple(bad),truth,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:200];break
        assert failure is not None,('ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    # The idempotent second store is a literal access obligation, even though
    # it does not change the final public byte under ordinary memory.
    hits=[i for i,w in enumerate(rw)if w>>26==40 and w&65535==111];assert len(hits)==2
    bad=list(rw);bad[hits[1]]=0
    try:compare_expressions(tuple(bad),truth,Case(seed=1,count=3,kind=3,pattern=3))
    except AssertionError as e:controls.append(dict(name='second-literal-flags-byte-store',index=hits[1],reason=str(e)[:200]))
    else:raise AssertionError('duplicate store control not effective')
    assert sections(RAW)['.rodata'][1]==bytes.fromhex('3c23d70a'*4+'c61c3c00'+'3c23d70a'*3)
    # Every newly used pool word corresponds exactly to the immutable retail
    # sentinel and three scale words at 0x800969F0..0x800969FC.
    literal_offsets=sorted({(w&65535)-0x69E0 for i,w in enumerate(rw)if any(n=='.rodata'and k=='R_MIPS_LO16'for k,n in rr.get(i*4,[]))})
    assert literal_offsets==[16,20,24,28],literal_offsets
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())))
    assert sum(r['filename']==OWNER for r in old)==1301 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>562I',rb),struct.unpack('>562I',tb))):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved two-pass channel scheduling, closed private captures and retail alias/literal bindings',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v20.csv').write_bytes(suffix);(O/'selected-guards-v20.csv').write_bytes(before+suffix)
    row=dict(passed=True,raw_words=562,retail_words=562,frame=200,natural_frame_and_saved_register_slots_equal=True,local_cases=len(local_cases),capture_home_map={hex(k):hex(v)for k,v in CAPTURE_MAP.items()},bounded_symbolic_expression_predicates_casts_calls_and_byte_write_sequences_qualified=True,independent_312_case_bitwise_public_model_passed=True,guard_rows=len(rows),raw_words_untouched=562-len(rows),direct_bound_words=sum(a==b for a,b in zip(rw,truth)),prior_owner_guards=1301,insertions=0,omissions=0,retirements=0,slot_growth=0,used_new_pool_offsets=literal_offsets,protected_pool_words=['C61C3C00','3C23D70A','3C23D70A','3C23D70A'],no_data_appended=True,effective_controls=controls,source_SHA256=sha(O/(ROOT_LABEL+'.c')),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
