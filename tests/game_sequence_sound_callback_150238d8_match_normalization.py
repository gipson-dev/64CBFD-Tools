"""One measured retail register-copy insertion; complete semantic C stays intact."""
from tools.tests.game_sequence_sound_callback_150238d8_match_model import *
import io
INSERTIONS=(112,)
def roots():return struct.unpack('>182I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS))
def shape(raw,truth):
    assert len(raw)==181 and len(truth)==182 and raw[:6]==truth[:6]and raw[-4:]==truth[-4:]
    saved=lambda ws:sorted(w for w in ws if w>>26 in(35,43)and w>>21&31==29 and w>>16&31==31)
    assert saved(raw)==saved(truth)==[0x8FBF0014,0xAFBF0014]
    assert truth[112]==0x01A0C025 # OR t8,t5,zero; no memory, call, predicate or FP operation.
    assert sum(w>>26==3 for w in raw)==sum(w>>26==3 for w in truth)==3
def main():
    dest=O/'normalization-v10.json';assert not dest.exists()
    for n in('model-v7','proof-v8','owner-sdk-v23'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    truth,raw=roots();shape(raw,truth);original=O/'original-reference-v10.s';assert not original.exists();original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/(ROOT_LABEL+'-owner.o'),FN);assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    chosen=cases()+[Case(stop=1,current=10,end=10),Case(remaining=0,step=-65536),Case(remaining=100,fadein=30),Case(remaining=5,fadeout=30),Case(flags=128),Case(remaining=65535,generation=255,channel=255),Case(remaining=100,fading=1,rate=128),Case(step=-2147483648),Case(remaining=20,step=0,fadeout=20)]
    vis=set()
    for c in chosen:
        a=compare(truth,c);compare(raw,c);vis.update(a.visits)
    edits=[('frame',lambda i,w:i==0,lambda w:w-8),('saved-RA',lambda i,w:w==0xAFBF0014,lambda w:w+4),('unsigned-generation',lambda i,w:w>>26==36 and w&65535==14,lambda w:(w&0x03FFFFFF)|(32<<26)),('unsigned-channel',lambda i,w:w>>26==36 and w&65535==1,lambda w:(w&0x03FFFFFF)|(32<<26)),('flag-mask',lambda i,w:w>>26==12 and w&65535==128,lambda w:w^128),('position-X',lambda i,w:w>>26==49 and w&65535==0,lambda w:w+4),('Y-offset',lambda i,w:w>>26==49 and w&65535==56,lambda w:w-4),('finite-truncation',lambda i,w:w>>26==17 and w>>21&31==16 and w&63==13,lambda w:w^(2<<11)),('timer-width',lambda i,w:w>>26==37 and w&65535==4,lambda w:(w&0x03FFFFFF)|(33<<26)),('sentinel',lambda i,w:w==0x3408FFFF,lambda w:w^1),('frame-step-sign',lambda i,w:w>>26==0 and w&63==42 and i>80,lambda w:w^1),('volume-offset',lambda i,w:w>>26==37 and w&65535==12,lambda w:w-2),('fade-divisor',lambda i,w:w>>26==0 and w&63==27,lambda w:w^(1<<16)),('global-fade-divisor',lambda i,w:w==0x2401001E,lambda w:w+1),('sound-ID-output',lambda i,w:w>>26==41 and w>>21&31!=4 and w&65535==0,lambda w:(w&0x03FFFFFF)|(40<<26)),('release-return',lambda i,w:w==0x24020001,lambda w:w-1)]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(raw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);failure=None
        try:shape(bad,truth)
        except AssertionError as e:failure=str(e)or'frame/saved role rejected'
        if failure is None:
            for c in chosen:
                try:compare(bad,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:500]or'public/call/write/ABI mismatch';break
        assert failure is not None,('ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in old)==136 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rows=[];mapping=[];j=0;twords=struct.unpack('>182I',tb)
    for i,a in enumerate(struct.unpack('>181I',rb)):
        at=j;b=twords[j];ar=rr.get(4*i,[]);br=tr.get(4*j,[]);j+=1;insert=j in INSERTIONS;mapping.append(dict(raw=i,retail=at,inserted_retail=j if insert else None))
        if a!=b or ar!=br or insert:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified sequence-sound callback register and branch scheduling',insert_after=f'0x{twords[j]:08X}'if insert else'',insert_after_relocations=encode(tr.get(4*j,[]))if insert else'',omit='false'))
        if insert:j+=1
    assert j==182 and sum(bool(r['insert_after'])for r in rows)==1
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v10.csv').write_bytes(suffix);(O/'selected-guards-v10.csv').write_bytes(before+suffix);(O/'instruction-map-v10.json').write_text(json.dumps(mapping,indent=2)+'\n')
    row=dict(passed=True,raw_words=181,retail_words=182,frame=24,opening_six_saved_RA_and_argument_home_words_equal=True,raw_words_untouched=181-len(rows),direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),prior_owner_guards=136,prior_rows_identical_prefix=True,insertions=1,inserted_original_indices=INSERTIONS,pure_register_copy_only=True,omissions=0,retirements=0,slot_growth=0,effective_controls=controls,extra_cases=len(chosen),retail_words_visited=sum(ENTRY<=p<ENTRY+728 for p in vis),unvisited_retail_indices=[j for j in range(182)if ENTRY+4*j not in vis],unvisited_dead_fallthrough_and_retained_nonzero_division_BREAKs=True,source_SHA256=sha(O/'candidate-final-v22.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
