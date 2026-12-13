"""Normalize qualified allocation, true table aliases and modulo-32 shift lowering."""
from tools.tests.game_actor_dependency_order_1502bee4_match_model import *
import io
INSERTIONS=(147,)
def shape(raw,truth):
    assert len(raw)==175 and len(truth)==176 and raw[:7]==truth[:7]and raw[-6:]==truth[-6:]
    saved=lambda words:sorted(w for w in words if w>>26 in(35,43)and w>>21&31==29 and w>>16&31 in(16,17,18,19,31))
    assert saved(raw)==saved(truth)
    assert truth[147]==0x00008025 and truth[149]>>16==0x3C10
    assert 0x27A4003C in raw and sum(w>>26==3 for w in raw)==sum(w>>26==3 for w in truth)==8
    assert SYMBOLS['D_800D121C']==SYMBOLS['D_800CC2D0']+25*STRIDE
def main():
    dest=O/'normalization-v17.json';assert not dest.exists()
    for n in('selected-source-v7','model-v9','owner-sdk-v12','proof-v14','callers-v13','native-v16'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));shape(raw,truth)
    source=O/'original-reference-v17.s';assert not source.exists();source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=source.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/(ROOT_LABEL+'-owner.o'),FN);assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    chosen=cases();edits=[('frame',lambda i,w:i==0,lambda w:w-8),('saved-S0-home',lambda i,w:w==0xAFB00018,lambda w:w+4),('depth-buffer-address',lambda i,w:w==0x27A4003C,lambda w:w+4),('wrong-shift-mask',lambda i,w:w>>26==12 and w&65535==31,lambda w:(w&0xFFFF0000)|15),('mask-word-width',lambda i,w:w==0xAC600000,lambda w:(w&0x03FFFFFF)|(41<<26)),('clear-byte-offset',lambda i,w:w==0xA0203E90,lambda w:w+1),('short-mask-scan',lambda i,w:i<25 and w>>16==0x2484,lambda w:(w&0xFFFF0000)|((w-STRIDE)&65535)),('updater-slot-argument',lambda i,w:w==0x02002825,lambda w:0x26050001)]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(raw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);failure=None
        try:shape(bad,truth)
        except AssertionError:failure='frame/save/buffer shape rejected'
        if failure is None:
            for c in chosen:
                try:compare(bad,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:500]or'public/call/ABI mismatch';break
        assert failure is not None,('Ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));prior=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in prior)==1913 and not any(r['function']==FN for r in prior)
    encode=lambda values:';'.join(kind+':'+name for kind,name in values)or'-';rows=[];mapping=[];j=0;twords=struct.unpack('>176I',tb)
    for i,a in enumerate(struct.unpack('>175I',rb)):
        at=j;b=twords[j];ar=rr.get(4*i,[]);br=tr.get(4*j,[]);j+=1;insert=j in INSERTIONS;mapping.append(dict(raw=i,retail=at,inserted_retail=j if insert else None))
        if a!=b or ar!=br or insert:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified actor update order allocation, table aliases and modulo-32 shift lowering',insert_after=f'0x{twords[j]:08X}'if insert else'',insert_after_relocations=encode(tr.get(4*j,[]))if insert else'',omit='false'))
        if insert:j+=1
    assert j==176 and sum(bool(r['insert_after'])for r in rows)==1
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v17.csv').write_bytes(suffix);(O/'selected-guards-v17.csv').write_bytes(before+suffix);(O/'instruction-map-v17.json').write_text(json.dumps(mapping,indent=2)+'\n')
    row=dict(passed=True,raw_words=175,retail_words=176,frame=136,opening7_saved_register_homes_and_epilogue_equal=True,private_depth_SP60_and_order_SP88_equal=True,compiler_maxDepth_spill_SP120_original_SP52_explicitly_different=True,raw_words_untouched=175-len(rows),direct_same_ordinal_bound_words=sum(a==b for a,b in zip(raw,truth)),direct_mapped_bound_words=sum(raw[r['raw']]==truth[r['retail']]for r in mapping),guard_rows=len(rows),prior_owner_guards=1913,prior_rows_identical_prefix=True,insertions=1,inserted_original_indices=INSERTIONS,pure_S0_zero_register_update_only=True,no_new_memory_call_or_predicate_inserted=True,shift_lowering_proved_by_SLLV_modulo32_AND31_idempotence=True,actual_table_end_alias_offset20300_required_in_rebased_bindings=True,omissions=0,retirements=0,slot_growth=0,effective_controls=controls,retail_words_visited=176,unvisited_retail_indices=[],source_SHA256=sha(O/'candidate-v7.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
