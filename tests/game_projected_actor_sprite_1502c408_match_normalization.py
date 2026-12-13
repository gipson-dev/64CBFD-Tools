"""Qualify full sprite allocation/scheduling normalization, including private spills."""
from tools.tests.game_projected_actor_sprite_1502c408_match_model import *
import io
INSERTIONS=(27,48,50,52,54,56,58,60,62,64,79,81)
OMISSIONS=(83,96)
def shape(raw,truth):
    assert(len(raw),len(truth))==(118,128)and raw[:7]==truth[:7]and raw[-6:]==truth[-6:]
    assert all(raw[i]==0 for i in OMISSIONS)
    assert [i for i,w in enumerate(raw)if w>>26==3]==[44,71,105]
    assert [i for i,w in enumerate(truth)if w>>26==3]==[45,83,115]
    for word in(0x27A7006C,0x27A5006C):assert word in raw and word in truth
    saved=lambda words:sorted(w for w in words if w>>26 in(35,43)and w>>21&31==29 and w>>16&31 in(*range(16,24),31))
    assert saved(raw)==saved(truth)
    stack=lambda words:sum(w>>21&31==29 and w>>26 in(32,33,35,36,37,40,41,43,49,57)for w in words)
    assert stack(truth)-stack(raw)==10
    return stack(raw),stack(truth)
def main():
    dest=O/'normalization-v16.json';assert not dest.exists()
    for n in('selected-source-v5','model-v10','owner-sdk-v11','proof-v13','callers-v12'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS));raw_stack,retail_stack=shape(raw,truth)
    source=O/'original-reference-v16.s';assert not source.exists();source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=source.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/'candidate-v5-owner.o',FN);assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    controls=[]
    for name,pred,change in(('frame',lambda i,w:i==0,lambda w:w-8),('saved-S0-home',lambda i,w:w==0xAFB00030,lambda w:w+4),('prepare-packet-address',lambda i,w:w==0x27A7006C,lambda w:w+4),('render-packet-address',lambda i,w:w==0x27A5006C,lambda w:w+4),('signed-width',lambda i,w:w>>26==36 and w&65535==0x122,lambda w:(w&0x03FFFFFF)|(32<<26)),('unsigned-frame',lambda i,w:w>>26==33 and w&65535==0x60,lambda w:(w&0x03FFFFFF)|(37<<26)),('wrong-alpha-value',lambda i,w:w>>26==40 and w>>21&31==29 and w&65535==0x76,lambda w:w&~(31<<16))):
        indices=[i for i,w in enumerate(raw)if pred(i,w)];assert indices,name;bad=list(raw);bad[indices[0]]=change(bad[indices[0]]);reason=None
        try:shape(bad,truth)
        except AssertionError:reason='frame/saved-home/packet shape rejected'
        if reason is None:
            try:compare(bad,Case(width=255,frame=-32768,asset=1,projection=3))
            except(AssertionError,KeyError,ValueError,OverflowError)as e:reason=str(e)[:500]or'private packet/public/call mismatch'
        assert reason is not None,('Ineffective normalization control',name);controls.append(dict(name=name,raw_index=indices[0],reason=reason))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));prior=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in prior)==2001 and not any(r['function']==FN for r in prior)
    encode=lambda values:';'.join(kind+':'+name for kind,name in values)or'-';rows=[];mapping=[];j=0;twords=struct.unpack('>128I',tb)
    for i,a in enumerate(struct.unpack('>118I',rb)):
        ar=rr.get(4*i,[])
        if i in OMISSIONS:
            assert a==0 and not ar;rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected='0x00000000',replacement='0x00000000',expected_relocations='-',replacement_relocations='-',note='Omit compiler MFC1 latency nop; retail fills the dependency delay with independent work',insert_after='',insert_after_relocations='',omit='true'));mapping.append(dict(raw=i,retail=None,omitted_latency_NOP=True));continue
        at=j;b=twords[j];br=tr.get(4*j,[]);j+=1;insert=j in INSERTIONS;mapping.append(dict(raw=i,retail=at,inserted_retail=j if insert else None))
        if a>>26==3:assert b>>26==3 and ar==br,'Every actual JAL retains its semantic source position under the instruction map'
        if a!=b or ar!=br or insert:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified sprite renderer allocation and full schedule; retail includes additional private spill accesses',insert_after=f'0x{twords[j]:08X}'if insert else'',insert_after_relocations=encode(tr.get(4*j,[]))if insert else'',omit='false'))
        if insert:j+=1
    assert j==128 and sum(bool(r['insert_after'])for r in rows)==12 and sum(r['omit']=='true'for r in rows)==2
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v16.csv').write_bytes(suffix);(O/'selected-guards-v16.csv').write_bytes(before+suffix);(O/'instruction-map-v16.json').write_text(json.dumps(mapping,indent=2)+'\n')
    row=dict(passed=True,raw_words=118,retail_words=128,frame=128,opening7_saved_homes_epilogue_and_packet_SP108_equal=True,guard_rows=len(rows),raw_words_untouched=118-len(rows),direct_same_ordinal_bound_words=sum(a==b for a,b in zip(raw,truth)),direct_mapped_bound_words=sum(raw[r['raw']]==truth[r['retail']]for r in mapping if r['retail']is not None),prior_owner_guards=2001,prior_rows_identical_prefix=True,insertions=12,inserted_original_indices=INSERTIONS,omissions=2,omitted_raw_latency_NOP_indices=OMISSIONS,retirements=0,slot_growth=0,net_body_growth_words=10,raw_private_stack_memory_instructions=raw_stack,retail_private_stack_memory_instructions=retail_stack,net_additional_private_spill_memory_accesses=10,pure_independent_register_schedule_not_claimed=True,other_private_scalar_homes_and_lifetimes_explicitly_differ=True,all_three_actual_JALs_mapped_to_same_original_calls=True,effective_controls=controls,source_SHA256=sha(O/'candidate-v5.c'),native_and_fitted_literal_qualification_still_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
