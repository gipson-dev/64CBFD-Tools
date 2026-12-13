"""Normalize measured CSE/address/cursor/spill scheduling, with fourteen insertions.

All inserted words are existing retail address/cursor or private-spill work.
They introduce no public load/store, FP arithmetic, call, comparison or branch.
The complete C behavior is qualified before this guarded object reconstruction.
"""
from tools.tests.game_path_coordinate_transform_15022ba4_match_model import *
import io
INSERTIONS=(74,76,78,82,108,129,160,188,210,230,240,264,268,275)
ROOT_LABEL='candidate-final-v23'
def roots():
    truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})));return truth,raw
def shape(raw,truth):
    assert len(raw)==418 and len(truth)==432 and raw[0]==truth[0]==0x27BDFF48
    saved=lambda ws:sorted(w for w in ws if w>>26 in(35,43,53,61)and w>>21&31==29 and(w>>26 in(53,61)and w>>16&31>=20 or w>>26 in(35,43)and (w>>16&31 in(*range(16,24),30)or w>>16&31==31 and w&65535==0x34)))
    # Both routines use RA as a temporary group/table base after saving the
    # real incoming return address at SP+0x34. Other RA spills are working
    # values and are compared by the full guest and symbolic checks.
    assert saved(raw)==saved(truth),(saved(raw),saved(truth))
    for i in INSERTIONS:
        w=truth[i];op=w>>26
        assert op in(9,15)or op==0 and w&63 in(0,33,35,37)or op in(35,43,49,57)and w>>21&31==29,(i,hex(w),'effectful insertion forbidden')
    assert len(INSERTIONS)==14 and len(set(INSERTIONS))==14 and all(j-i>1 for i,j in zip(INSERTIONS,INSERTIONS[1:]))
def compare_initial(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,writes=reference(initial,c);m=Oracle(words,c);m.memory=dict(initial);m.run()
    assert public(m.memory)==public(want)and m.calls==calls
    assert[e for e in m.trace if e[0]=='W'and not STACK-512<=e[1]<STACK+512]==writes
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
def main():
    dest=O/'normalization-v29.json';assert not dest.exists()
    for n in('selected-source-v23','model-v23','proof-v24','owner-sdk-final-v46','width-v26'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth,raw=roots();shape(raw,truth)
    original=O/'original-reference-v29.s';assert not original.exists();original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/(ROOT_LABEL+'-owner.o'),FN);assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    witnesses=[Case(kind=k,mode=m,origin=o,mutation=u,preferred=p,angle=a,group=g,reference=255)for k,m,o,u,p,a,g in ((6,0,0,0,0,0,0),(6,1,1,0,0,0,1),(7,0,0,0,0,2,0),(7,0,1,3,7,0,1),(7,1,1,4,0,-1,0),(7,0,1,5,0,0,1),(6,0,1,2,0,0,1))]+[Case(count=255,selected=0,kind=6,mode=0,lookup=0,group=1)]
    edits=[
      ('frame',lambda i,w:i==0,lambda w:w-8),('saved-home',lambda i,w:w>>26==43 and w>>21&31==29 and w>>16&31==16,lambda w:w+4),
      ('unsigned-count',lambda i,w:i<25 and w>>26==36 and w&65535==0,lambda w:(w&0x03FFFFFF)|(32<<26)),
      ('gate-halfword',lambda i,w:i<45 and w>>26==37 and w&65535==0,lambda w:(w&0x03FFFFFF)|(36<<26)),
      ('translation-kind',lambda i,w:w>>26==9 and w>>21&31==0 and w&65535==6,lambda w:w+1),('rotation-kind',lambda i,w:w>>26==9 and w>>21&31==0 and w&65535==7,lambda w:w+1),
      ('unsigned-actor-reference',lambda i,w:i<100 and w>>26==36 and w&65535==3,lambda w:(w&0x03FFFFFF)|(32<<26)),
      ('actor-Y',lambda i,w:i<100 and w>>26==49 and w&65535==24,lambda w:w-4),
      ('linked-coordinate-offset',lambda i,w:i<130 and w>>26==33 and w&65535==16,lambda w:w+2),
      ('coordinate-truncation-input',lambda i,w:w>>26==17 and w>>21&31==16 and w&63==13,lambda w:w^(2<<11)),
      ('rotation-negation',lambda i,w:w>>26==17 and w>>21&31==16 and w&63==7,lambda w:(w&~63)|6),
      ('angle-kind-offset',lambda i,w:i>330 and w>>26==36 and w&65535==5,lambda w:w-1),
      ('preferred-kind-offset',lambda i,w:i>300 and w>>26==32 and w&65535==32,lambda w:w-1),
      ('radians-cosine-target',lambda i,w:w>>26==3 and((ENTRY&0xF0000000)|((w&0x3FFFFFF)<<2))==COS,lambda w:(w&0xFC000000)|((SIN>>2)&0x3FFFFFF)),
    ]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(raw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);failure=None
        try:shape(bad,truth)
        except AssertionError as e:failure=str(e)or'ABI/frame shape rejected'
        if failure is None:
            for c in witnesses:
                try:compare_initial(bad,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:280]or'public/call/write/ABI mismatch';break
        assert failure is not None,('ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in old)==2111 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rwords=struct.unpack('>418I',rb);twords=struct.unpack('>432I',tb);rows=[];mapping=[];j=0
    for i,a in enumerate(rwords):
        at=j;b=twords[j];ar=rr.get(4*i,[]);br=tr.get(4*j,[]);j+=1;insert=j in INSERTIONS;after=j if insert else None
        mapping.append(dict(raw=i,retail=at,inserted_retail=after))
        if a!=b or ar!=br or insert:
            rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified path-transform CSE, register, cursor and private-spill scheduling',insert_after=f'0x{twords[j]:08X}'if insert else'',insert_after_relocations=encode(tr.get(4*j,[]))if insert else'',omit='false'))
        if insert:j+=1
    assert j==432 and sum(bool(r['insert_after'])for r in rows)==14
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v29.csv').write_bytes(suffix);(O/'selected-guards-v29.csv').write_bytes(before+suffix);(O/'instruction-map-v29.json').write_text(json.dumps(mapping,indent=2)+'\n')
    row=dict(passed=True,retained_failed_control='signed-to-unsigned linked-X changes delta by 65536 and is invisible after the final halfword wrap on these paths; the effective control uses the adjacent coordinate instead',scope=__doc__,raw_words=418,retail_words=432,frame=184,all_actual_saved_GPR_FPR_slots_equal=True,raw_words_untouched=418-len(rows),direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),prior_owner_guards=2111,prior_rows_identical_prefix=True,insertions=14,inserted_original_indices=INSERTIONS,inserted_words_have_no_public_access_FP_arithmetic_call_predicate_branch=True,omissions=0,retirements=0,slot_growth=0,independent_behavior_and_symbolic_coordinate_proof_passed=True,effective_controls=controls,source_SHA256=sha(O/'candidate-final-v23.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
