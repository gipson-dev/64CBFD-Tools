"""Qualify the complete same-sized event routine before word normalization."""
from tools.tests.game_sequence_event_dispatch_150242f8_match_model import *
import io

def shape(raw,truth):
    assert len(raw)==len(truth)==197
    assert raw[:13]==truth[:13] and raw[-12:]==truth[-12:]
    saved=lambda ws:sorted(w for w in ws if w>>26 in(35,43) and w>>21&31==29 and (16<=w>>16&31<=23 or w>>16&31 in(30,31)))
    assert saved(raw)==saved(truth)
    assert 0xAFA00088 in raw and 0x27A50088 in raw and 0x8FA40088 in raw
    assert sum(w>>26==3 for w in raw)==sum(w>>26==3 for w in truth)==2

def main():
    dest=O/'normalization-v21b.json';assert not dest.exists()
    for n in('model-v14','proof-v16','owner-sdk-v27','caller-owner-v12'):
        assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));shape(raw,truth)
    original=O/'original-reference-v21b.s';assert not original.exists();original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);rb,rr=payload(O/(ROOT_LABEL+'-owner.o'),FN);assert tuple(bound_blob(tb,tr,SYMBOLS))==truth
    chosen=cases()+[Case(pass_=0,capacity=20,channels=1),Case(pass_=1,capacity=20,channels=1),Case(pass_=65536,channels=1),Case(start=32700,current=33300,previous=32600,pattern=1,channels=1),Case(start=-32768,current=10,previous=-32769,channels=1),Case(mutation=1,capacity=1)]
    vis=set()
    for c in chosen:vis.update(compare(truth,c).visits);compare(raw,c)
    # The redundant branch at 118 is only reached after the identical nonzero
    # check at 116 has established zero. Its taken-only delay 119 is dead.
    # The other three words follow unconditional branches and no target names
    # them. None is removed from the fitted binary.
    targets=set()
    for i,w in enumerate(truth):
        op=w>>26
        if op in(1,4,5,6,7,20,21,22,23):targets.add(i+1+((w&65535)^32768)-32768)
    assert truth[118]>>26==21 and truth[116]>>26==21 and truth[118]>>21&31==truth[116]>>21&31
    assert truth[118]>>26==21 and 119 not in targets
    for i in(126,140,152):
        assert truth[i-2]>>16==0x1000 and i not in targets
    assert [i for i in range(197) if ENTRY+4*i not in vis]==[119,126,140,152]
    edits=[('frame',lambda i,w:i==0,lambda w:w-8),('saved-S0',lambda i,w:w==0xAFB00028,lambda w:w+4),('count-address',lambda i,w:w==0x27A50088,lambda w:w+4),('pass-tag',lambda i,w:w==0x24120011,lambda w:w-1),('signed-delta',lambda i,w:w>>26==36 and w>>21&31==16 and w&65535==1,lambda w:(w&0x03FFFFFF)|(32<<26)),('unsigned-initial-time',lambda i,w:w>>26==33 and w>>21&31==6 and w&65535==2,lambda w:(w&0x03FFFFFF)|(37<<26)),('unsigned-channel',lambda i,w:w>>26==36 and w>>16&31==2 and w&65535==0,lambda w:(w&0x03FFFFFF)|(32<<26)),('count-width',lambda i,w:w>>26==37 and w>>16&31==4 and w&65535==0,lambda w:(w&0x03FFFFFF)|(36<<26)),('time-add-subtract',lambda i,w:w==0x02288821,lambda w:w+2),('command-index',lambda i,w:w==0xAFA80010,lambda w:w+4),('root-busy-store',lambda i,w:w>>26==40 and w>>16&31==2,lambda w:w+1)]
    controls=[]
    for name,pred,edit in edits:
        hits=[i for i,w in enumerate(raw)if pred(i,w)];assert hits,name;i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);failure=None
        try:shape(bad,truth)
        except AssertionError:failure='frame/save/private-count shape rejected'
        if failure is None:
            for c in chosen:
                try:compare(bad,c)
                except(AssertionError,KeyError,ValueError,OverflowError,TypeError)as e:failure=str(e)[:500]or'public/helper/ABI mismatch';break
        assert failure is not None,('ineffective control',name,i);controls.append(dict(name=name,index=i,reason=failure))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in old)==194 and not any(r['function']==FN for r in old)
    encode=lambda vs:';'.join(k+':'+n for k,n in vs)or'-';rows=[];mapping=[];twords=struct.unpack('>197I',tb)
    for i,a in enumerate(struct.unpack('>197I',rb)):
        b=twords[i];ar=rr.get(4*i,[]);br=tr.get(4*i,[]);mapping.append(dict(raw=i,retail=i,inserted_retail=None))
        if a!=b or ar!=br:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize qualified sequence event traversal register allocation and branch scheduling',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v21b.csv').write_bytes(suffix);(O/'selected-guards-v21b.csv').write_bytes(before+suffix);(O/'instruction-map-v21b.json').write_text(json.dumps(mapping,indent=2)+'\n')
    row=dict(passed=True,raw_words=197,retail_words=197,frame=152,opening13_and_entire_saved_register_frame_lifetimes_equal=True,private_count_SP136_and_outgoing_homes_preserved=True,raw_words_untouched=197-len(rows),direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),prior_owner_guards=194,prior_rows_identical_prefix=True,insertions=0,omissions=0,retirements=0,slot_growth=0,effective_controls=controls,extra_cases=len(chosen),retail_words_visited=sum(ENTRY<=p<ENTRY+788 for p in vis),unvisited_retail_indices=[119,126,140,152],unvisited_redundant_branch_delay_and_dead_fallthrough_pinned_and_retained=True,source_SHA256=sha(O/'candidate-final-v24.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
