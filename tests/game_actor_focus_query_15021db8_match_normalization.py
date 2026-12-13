"""Guard only the qualified natural leaf; preserve all 1,981 previous rows."""
from tools.tests.game_actor_focus_query_15021db8_match_proof import *
from tools.tests.game_owner_pool import sections
import io
def shape(words,truth):
    assert len(words)==len(truth)==155 and words[:3]==truth[:3]and words[-3:]==truth[-3:]
    saved=lambda ws:sorted(w for w in ws if w>>26 in(35,43)and w>>21&31==29 and w>>16&31 in(*range(16,24),30,31))
    assert saved(words)==saved(truth)==[0x8FB00004,0xAFB00004]
    assert not any(w>>26==3 or w>>26==0 and w&63==9 for w in words)
def compare_initial(words,c,initial):
    want,result,writes=reference(initial,c);m=Oracle(words,initial,c);m.run()
    assert public(m.memory)==public(want)and m.r[2]==result
    assert[e for e in m.trace if e[0]=='W'and not STACK-256<=e[1]<STACK+512]==writes
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
    return m
def main():
    dest=O/'normalization-v16.json';assert not dest.exists()
    for n in('model-v14','proof-v15','owner-sdk-final-v30'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth,raw=roots();shape(raw,truth)
    original=O/'original-reference-v16.s';assert not original.exists();original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/(ROOT_LABEL+'-owner.o'),FN)
    assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    witnesses=[Case(count=2,selected=1,primary=0,reference=-128,height=-32768,actor_index=1),Case(count=2,selected=1,fallback=254,reference=0,actor_index=1),Case(count=2,selected=1,fallback=0,reference=127,height=-32768,actor_index=1),Case(count=2,selected=1,actor_index=1),Case(count=2,selected=1,gates=2,actor_index=1),Case(count=2,selected=1,primary=128,reference=127,actor_index=1)]
    gate_cases=[]
    for gate in(1,0x100,0x8000):
        c=witnesses[0];initial=fixture(c);put(initial,GATES+2*c.selected,gate,2)
        for words in(truth,raw):compare_initial(words,c,initial)
        gate_cases.append((c,initial))
    # Both initial count captures remain single reads on every ordinary path.
    for c in witnesses+[Case(enabled=0),Case(count=0)]:
        for words in(truth,raw):
            m=compare(c,words);reads=[e for e in m.trace if e[0]=='R'and e[1]==0x800C363A+c.group]
            assert len(reads)==(1 if c.enabled==1 else 0),(c,reads)
    edits=[
      ('frame',lambda i,w:i==0,lambda w:w-8),
      ('saved-S0',lambda i,w:i==1,lambda w:w+4),
      ('incoming-output-home',lambda i,w:i==2,lambda w:w+4),
      ('enabled-value',lambda i,w:i<20 and w==0x24010001,lambda w:w+1),
      ('gate-halfword-width',lambda i,w:20<i<50 and w>>26==37 and w&65535==0,lambda w:(w&0x03FFFFFF)|(36<<26)),
      ('descriptor-kind',lambda i,w:w>>26==9 and w&65535==2 and w>>21&31==0,lambda w:w+1),
      ('actor-stride',lambda i,w:w>>26==9 and w&65535==812,lambda w:w+4),
      ('unsigned-actor-ID',lambda i,w:w>>26==36 and w&65535==0x3B,lambda w:(w&0x03FFFFFF)|(32<<26)),
      ('signed-key-reference',lambda i,w:w>>26==32 and w&65535==5,lambda w:(w&0x03FFFFFF)|(36<<26)),
      ('signed-key-height',lambda i,w:w>>26==33 and w&65535==6,lambda w:(w&0x03FFFFFF)|(37<<26)),
      ('first-direct-field',lambda i,w:w>>26==49 and w&65535==40,lambda w:w-4),
      ('direct-return',lambda i,w:w==0x24020001,lambda w:w-1),
      ('camera-Y',lambda i,w:w>>26==49 and w&65535==0x2FC,lambda w:w-4),
      ('missing-literal',lambda i,w:w>>26==49 and any(k=='R_MIPS_LO16'and n=='.rodata'for k,n in rr.get(4*i,[])),lambda w:w+4),
      ('gate-cursor-step',lambda i,w:i>140 and w>>26==9 and w&65535==2,lambda w:w+1),
      ('channel-cursor-step',lambda i,w:i>140 and w>>26==9 and w&65535==1,lambda w:w+1),
      ('output-reload-home',lambda i,w:i>50 and w>>26==35 and w>>21&31==29 and w&65535==8,lambda w:w+4),
    ]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(raw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);failure=None
        try:shape(bad,truth)
        except AssertionError as e:failure=str(e)or'ABI/frame shape rejected'
        if failure is None:
            for c,initial in gate_cases+[(c,fixture(c))for c in witnesses]:
                try:compare_initial(bad,c,initial)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:280]or'public/return/write/ABI mismatch';break
        assert failure is not None,('ineffective control',name,i)
        controls.append(dict(name=name,index=i,reason=failure))
    pool=sections(O/(ROOT_LABEL+'-owner.o'))['.rodata'][1];assert pool[48:52]==bytes.fromhex('c7c34f80')and not any(pool[52:])and len(pool)==64
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())))
    assert sum(r['filename']==OWNER for r in old)==1981 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>155I',rb),struct.unpack('>155I',tb))):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified focus-query register scheduling, loop branches and retail literal binding',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v16.csv').write_bytes(suffix);(O/'selected-guards-v16.csv').write_bytes(before+suffix)
    row=dict(passed=True,raw_words=155,retail_words=155,frame=8,natural_frame_saved_S0_and_incoming_A0_home_equal=True,raw_words_untouched=155-len(rows),direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),prior_owner_guards=1981,prior_rows_identical_prefix=True,insertions=0,omissions=0,retirements=0,slot_growth=0,independent188_case_byte_model_and_symbolic_float_height_proof_passed=True,positive_gate_width_witnesses=6,captured_count_reads_freshly_measured=True,new_literal_word='C7C34F80',immutable_literal_address='0x80096A10',no_data_appended=True,effective_controls=controls,source_SHA256=sha(O/'candidate-final-v10.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
