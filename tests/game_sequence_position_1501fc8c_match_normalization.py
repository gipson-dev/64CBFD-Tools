"""Derive guarded scheduling and local roles only after complete path proof."""
from tools.tests.game_sequence_position_1501fc8c_match_proof import *
import io
def main():
    dest=O/'normalization-v13.json';assert not dest.exists()
    assert json.loads((O/'proof-v11.json').read_bytes())['passed']and json.loads((O/'parent-v14.json').read_bytes())['passed']
    rb,rr=payload(O/'candidate-v8-owner.o',FN);ob,orr=payload(O/'original-reference-v11.o',FN)
    raw,truth=streams();fresh=[];original=dict(SYMBOLS);keys=sorted({n for pairs in orr.values()for _,n in pairs})
    try:
        for low in(0,0x7FFC,0x8000,0xFFFC):
            SYMBOLS.update({n:(0x15200000 if n.startswith('func_')else 0x80400000)+j*0x10000+low for j,n in enumerate(keys)})
            a,av,bv,ap,bp=compare(*streams(SYMBOLS));fresh.append(dict(low=hex(low),paths=len(a),raw_reachable_words=len(av),retail_reachable_words=len(bv)))
    finally:SYMBOLS.clear();SYMBOLS.update(original)
    rejected=[]
    def control(label,predicate,edit):
        hits=[i for i,w in enumerate(raw)if predicate(w)];assert hits,label
        i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);assert bad[i]!=raw[i]
        try:compare(tuple(bad),truth)
        except(AssertionError,TypeError,KeyError)as error:
            assert not(str(error).startswith('0x')and len(error.args)==1),(label,'unsupported instruction',error)
            rejected.append(dict(label=label,index=i,old=f'{raw[i]:08X}',new=f'{bad[i]:08X}'))
        else:raise AssertionError(('Ineffective semantic control',label))
    def imm(label,op,rs,offset,new):control(label,lambda w:w>>26==op and(w>>21&31)==rs and(w&65535)==offset,lambda w:(w&0xFFFF0000)|(new&65535))
    control('signed-key-count',lambda w:w>>26==37 and(w&65535)==0,lambda w:(w&0x03FFFFFF)|(33<<26))
    imm('wrong-count-threshold',10,10,2,3)
    imm('wrong-group-stack-argument',35,29,116,112)
    imm('wrong-point-provider-output',9,29,64,68)
    imm('wrong-frame-provider-output',9,29,88,84)
    imm('wrong-frame-flag-halfword',37,14,6,4)
    imm('wrong-runtime-time-array',35,25,56,60)
    imm('wrong-interval-end',49,3,4,8)
    imm('wrong-output-X-pointer',35,29,104,108)
    imm('wrong-output-Z-pointer',35,29,112,108)
    imm('wrong-frame-reload',35,29,88,84)
    imm('wrong-saved-RA',35,29,28,24)
    control('wrong-final-add-operation',lambda w:w>>26==17 and(w>>21&31)==16 and(w&63)==0,lambda w:(w&~63)|1)
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));assert not any(r['function']==FN for r in csv.DictReader(io.StringIO(before.decode())))
    encode=lambda rs:';'.join(k+':'+n for k,n in rs)or'-';rw=struct.unpack('>118I',rb);ow=struct.unpack('>119I',ob);rows=[]
    # Retail materializes a separate +0 in f18 before its span comparison.
    # The raw compiler reuses the +0 already in f16. Insert exactly this
    # role-proved operation, then map the remaining schedule one word later.
    assert ow[73]==0x44809000 and 73*4 not in orr
    for i,a in enumerate(rw):
        j=i if i<=72 else i+1;b=ow[j];ar=rr.get(i*4,[]);br=orr.get(j*4,[])
        if a!=b or ar!=br or i==72:
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved sequence point local offset, FP/register roles and independent schedule',insert_after='',insert_after_relocations='',omit='false')
            if i==72:row['insert_after']='0x44809000';row['insert_after_relocations']='-'
            rows.append(row)
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);added=stream.getvalue().encode()
    (O/'guard-additions-v13.csv').write_bytes(added);(O/'selected-guards-v13.csv').write_bytes(before+added)
    (O/'derived-v13.bin').write_bytes(ob);(O/'derived-v13-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    row=dict(passed=True,function=FN,source_SHA256=sha(O/'candidate-v8.c'),raw_SHA256=sha(O/'candidate-v8-owner.o'),raw_words=118,retail_words=119,frame=96,guard_rows=len(rows),direct_same_slot_words=sum(a==b for a,b in zip(raw,truth)),exact_raw_words_retained_after_insert=118-sum(a!=ow[i if i<=72 else i+1]or rr.get(i*4,[])!=orr.get((i if i<=72 else i+1)*4,[])for i,a in enumerate(rw)),inserted_instructions=['mtc1 zero,f18'],insertions=1,omissions=0,retired_rows=0,slot_growth=0,prior_owner_guards=662,all_prior_CSV_bytes_unchanged_prefix=True,rebased_symbol_sets=fresh,effective_semantic_controls=rejected,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_semantic_controls'}),flush=True)
if __name__=='__main__':main()
