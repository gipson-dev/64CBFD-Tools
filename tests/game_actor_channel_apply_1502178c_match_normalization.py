"""Fail-closed word/binding guards after natural shape and independent semantics."""
from tools.tests.game_actor_channel_apply_1502178c_match_proof import *
from tools.tests.game_owner_pool import sections
import io
RAW=O/(ROOT_LABEL+'-owner.o')
CAPTURE_MAP={0xA8:0xAC,0xC4:0xBC,0xC8:0xC4,0xCC:0xC8,0xD0:0xCC,0xD8:0xD8}
def captures(raw,truth,c):
    a,b=Oracle(truth,fixture(c),c),Oracle(raw,fixture(c),c);a.run();b.run();home=STACK+c.phase-232
    for new,old in CAPTURE_MAP.items():
        aa=[v for op,p,n,v in a.trace if op=='W'and p==home+old and n==4];bb=[v for op,p,n,v in b.trace if op=='W'and p==home+new and n==4]
        assert aa==bb,(c,'captured local',hex(new),hex(old),aa,bb)
    return a,b
def shape(raw,truth):
    assert len(raw)==len(truth)==395 and raw[0]==truth[0]==0x27BDFF18
    saved=lambda ws:sorted(w for w in ws if(w>>21&31)==29 and(w>>26 in(53,61)or w>>26 in(35,43)and(w>>16&31)in(*range(16,24),30,31)))
    assert saved(raw)==saved(truth),'saved register slots'
    assert [w for w in raw if w>>16==0x27A6]==[0x27A600E0],'escaped height home'
def main():
    dest=O/'normalization-v32.json';assert not dest.exists()
    for n in('model-v29','proof-v30','owner-sdk-final-v31','caller-owners-v20'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    rb,rr=payload(RAW,FN);ob=(O/'original-target.bin').read_bytes();truth=struct.unpack('>395I',ob)
    original=O/'original-reference-v32.s';assert not original.exists();original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);assert struct.pack('>395I',*bound_blob(tb,tr,SYMBOLS))==ob
    rw=tuple(bound_blob(rb,rr,dict(SYMBOLS,**{'.rodata':0x800969E0})));shape(rw,truth)
    local_cases=[Case(count=0),Case(enabled=0),Case(count=3,kind=-1),*[Case(seed=1,count=2,pattern=p,mutation=u,group=g,phase=ph)for p,u,g,ph in itertools.product((0,1,3,6),(0,1,3,5,6),(0,1),(0,8))if(p+u+g+ph)%5==0]]
    for c in local_cases:captures(rw,truth,c)
    control_cases=[Case(seed=1,count=3,pattern=p,mutation=u,group=g)for p,u,g in((0,0,0),(1,1,1),(3,0,0),(6,5,1),(3,6,0),(6,0,0))]
    control_cases.append(Case(seed=1,count=3,index=1,pattern=3))
    edits=[
      ('frame',lambda i,w:i==0,lambda w:w-8),
      ('saved-RA',lambda i,w:i<5 and w==0xAFBF008C,lambda w:w+4),
      ('probe-output-home',lambda i,w:w==0x27A600E0,lambda w:w-4),
      ('descriptor-kind',lambda i,w:i<85 and w==0x24010002,lambda w:w+1),
      ('unsigned-actor-argument',lambda i,w:i<100 and w>>26==36 and w&65535==2,lambda w:w^(4<<26)),
      ('actor-stride',lambda i,w:w==0x2401032C,lambda w:w+4),
      ('motion-disable-byte',lambda i,w:w>>26==36 and w&65535==0x3C88,lambda w:w+1),
      ('probe-formal-Y',lambda i,w:90<i<175 and w>>26==49 and(w>>21&31)==21 and w&65535==24,lambda w:w+4),
      ('water-clear-halfword',lambda i,w:w>>26==41 and w&65535==0xB2,lambda w:w-2),
      ('scale-literal',lambda i,w:w>>26==49 and w&65535==0x6A08,lambda w:w+4),
      ('heading-bias',lambda i,w:w>>26==9 and w&65535==0xC000,lambda w:w+1),
      ('conversion-truncate-control',lambda i,w:w>>26==17 and(w>>21&31)==6 and(w>>11&31)==31,lambda w:(w&~(31<<16))|(3<<16)),
      ('previous-Y-snapshot-home',lambda i,w:w>>26==57 and(w>>21&31)==29 and w&65535==0xCC,lambda w:w-4),
      ('captured-loop-limit-home',lambda i,w:w>>26==43 and(w>>21&31)==29 and w&65535==0xD8,lambda w:w-4),
      ('previous-Y-output',lambda i,w:i>350 and w>>26==57 and(w>>21&31)==16 and w&65535==0x30,lambda w:w+4),
      ('completed-gate-byte',lambda i,w:i>350 and w>>26==40 and w&65535==0x3638,lambda w:w+1),
    ]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(rw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(rw);bad[i]=edit(bad[i]);assert bad[i]!=rw[i];failure=None
        try:shape(bad,truth)
        except AssertionError as e:failure=str(e)
        if failure is None:
            for c in control_cases:
                try:compare(c,bad);captures(bad,truth,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:240];break
        if failure is None:
            for c in control_cases[:2]:
                try:compare_expressions(tuple(bad),truth,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:240];break
        assert failure is not None,('ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    pool=sections(RAW)['.rodata'][1];assert pool==bytes.fromhex('3c23d70a'*4+'c61c3c00'+'3c23d70a'*3+'c61c3c00c61c40003c23d70a43360b61')
    literal_offsets=sorted({(w&65535)-0x69E0 for i,w in enumerate(rw)if any(n=='.rodata'and k=='R_MIPS_LO16'for k,n in rr.get(i*4,[]))});assert literal_offsets==[32,36,40,44],literal_offsets
    assert SYMBOLS['D_7FFFC000']==0x7FFFC000,'synthetic conversion/bias integer must remain fixed'
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())))
    assert sum(r['filename']==OWNER for r in old)==1717 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>395I',rb),struct.unpack('>395I',tb))):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved actor-channel scheduling, closed private captures and retail literal bindings',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v32.csv').write_bytes(suffix);(O/'selected-guards-v32.csv').write_bytes(before+suffix)
    row=dict(passed=True,raw_words=395,retail_words=395,frame=232,natural_frame_saved_registers_and_slots_equal=True,escaped_probe_height_entrySP_minus8=True,local_cases=len(local_cases),capture_home_map={hex(k):hex(v)for k,v in CAPTURE_MAP.items()},independent152_case_model_and_finite_expression_proof_passed=True,guard_rows=len(rows),raw_words_untouched=395-len(rows),direct_bound_words=sum(a==b for a,b in zip(rw,truth)),prior_owner_guards=1717,insertions=0,omissions=0,retirements=0,slot_growth=0,used_new_pool_offsets=literal_offsets,protected_pool_words=['C61C3C00','C61C4000','3C23D70A','43360B61'],synthetic_integer_binding_fixed='0x7FFFC000',no_data_appended=True,effective_controls=controls,source_SHA256=sha(O/(ROOT_LABEL+'.c')),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
