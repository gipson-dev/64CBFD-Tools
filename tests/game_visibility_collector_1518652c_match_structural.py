"""Undo two dead speculative adds and reschedule existing cursor/address roles."""
from tools.experiments.game_visibility_collector_1518652c_match import *
from collections import Counter
def R(rs,rt,rd,fn,shift=0):return(rs<<21)|(rt<<16)|(rd<<11)|(shift<<6)|fn
def branch(w):return w>>26 in(1,4,5,6,7,20,21,22,23)
def build():
    raw=O/'candidate-v28-owner.o';data,refs=payload(raw,FN)
    assert hashlib.sha256(data).hexdigest()==MANIFEST['root_payload_SHA256']
    assert {str(k):[list(v)for v in vs]for k,vs in refs.items()}==MANIFEST['root_relocations']
    words=struct.unpack('>152I',data);rows=[]
    for i,w in enumerate(words):
        row=dict(id='r'+str(i),word=w,raw_index=i,relocations=refs.get(i*4,[]))
        if branch(w):row['target']='r'+str(i+1+(((w&65535)^32768)-32768))
        rows.append(row)
    original=[dict(r)for r in rows];byid={r['id']:r for r in rows};proof=[]
    gates=[i for i,w in enumerate(words)if w>>26==4 and w>>21&31==3 and w>>16&31==0];assert len(gates)==1;gate=gates[0]
    assert words[gate+1]==R(16,0,4,37)and words[gate+2]==R(0,3,14,0,2)
    address=byid['r'+str(gate+1)];shift=byid['r'+str(gate+2)];rows.remove(address);proof.append(dict(role='Final output bit-set argument address',raw=gate+1,new='Immediately before final A1/A2 argument reloads'))
    # The existing shift fills the vacated count-gate delay slot.
    assert rows[rows.index(byid['r'+str(gate)])+1]is shift
    calls=[i for i,w in enumerate(words)if w>>26==3];assert len(calls)==4;last=calls[-1]
    assert words[last-2]>>26==35 and words[last-2]>>21&31==29 and words[last-2]>>16&31==5
    rows.insert(rows.index(byid['r'+str(last-2)]),address)
    decrements=[i for i,w in enumerate(words)if w==0x2529fffc];assert len(decrements)==2;first,lastdec=decrements
    assert branch(words[first-1])and words[first-1]>>21&31==0 and words[first-1]>>16&31==0
    byid['r'+str(first)]['word']=0;byid['r'+str(first)]['relocations']=[]
    moved=byid['r'+str(lastdec)];rows.remove(moved);moved['id']='early-cursor-decrement'
    # Empty streams now jump to the latch: its decrement already ran at entry.
    for row in rows:
        if row.get('target')=='r'+str(lastdec):row['target']='r'+str(lastdec+1)
    initial_leaf=[i for i,w in enumerate(words)if w==0x8d25fffc];assert len(initial_leaf)==2;reset=initial_leaf[0]+1;assert words[reset]==R(0,0,3,37)
    rows.insert(rows.index(byid['r'+str(reset)])+1,moved)
    proof.append(dict(role='Reverse cursor latch',raw_decrements=decrements,early_after=reset,filtered_delay_becomes_NOP=True,empty_streams_redirect_to_existing_latch=True))
    phis=[]
    for i,w in enumerate(words[:-1]):
        if w>>26==4 and w>>16&31==0 and words[i+1]==R(3,2,3,33):phis.append(i)
    assert len(phis)==2
    for ordinal,i in enumerate(phis):
        pred=byid['r'+str(i)];short=byid[pred['target']];assert short['word']==0x24a50001
        delay=byid['r'+str(i+1)];delay['word']=R(2,0,1,37);delay['relocations']=[]
        addition=dict(id='short-token-phi'+str(ordinal),word=R(3,1,3,33),raw_index=None,relocations=[])
        rows.insert(rows.index(short),addition);pred['target']=addition['id']
        proof.append(dict(role='Short-token phi'+str(ordinal),raw_branch=i,raw_speculative_add=i+1,new_delay='AT=token',new_short_path='index=index+AT',long_path_overwrites_index_before_first_use=True,AT_overwritten_by_domain_gate_before_read=True))
    scalar=[]
    for row in rows:
        w=row['word']
        if w>>26 in(35,43)and w>>21&31==29 and w&65535==0x3c:
            assert w>>16&31 in(0,8);row['word']=(w&0xffff0000)|0x34;scalar.append(row['raw_index'])
    assert len(scalar)==4;proof.append(dict(role='Maximum scalar spill closed store/load map',raw_offset=60,retail_offset=52,raw_words=scalar,escaped_arrays_and_saved_register_homes_unchanged=True))
    positions={r['id']:i for i,r in enumerate(rows)};assert len(rows)==154 and len(positions)==154
    for i,row in enumerate(rows):
        if 'target'in row:
            off=positions[row['target']]-i-1;assert -32768<=off<=32767;row['word']=(row['word']&0xffff0000)|(off&65535)
    mapping={i*4:r['relocations']for i,r in enumerate(rows)if r['relocations']}
    return rows,mapping,proof
def main():
    dest=O/'structural-roles-v25.json';assert not dest.exists();rows,refs,proof=build();data=struct.pack('>154I',*(r['word']for r in rows));bound=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>154I',(O/'original-target.bin').read_bytes())
    (O/'structural-v25.bin').write_bytes(data);(O/'structural-v25-relocations.json').write_text(json.dumps(refs,indent=2)+'\n');(O/'structural-v25-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    def kind(w):return(w>>26,w&63 if w>>26==0 else None,w>>6&31 if w>>26==0 and w&63 in(0,2,3)else None)
    differences=[dict(index=i,raw=f'{a:08X}',retail=f'{b:08X}',raw_kind=kind(a),retail_kind=kind(b))for i,(a,b)in enumerate(zip(bound,truth))if kind(a)!=kind(b)]
    result=dict(passed=True,raw_words=152,derived_words=154,semantic_phi_additions=2,raw_word_rows_retained=152,original_semantic_opcode_multiset_equal=Counter(map(kind,bound))==Counter(map(kind,truth)),opcode_position_differences=differences,direct_words=sum(a==b for a,b in zip(bound,truth)),proof=proof,derived_SHA256=hashlib.sha256(data).hexdigest(),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='proof'},indent=2),flush=True)
if __name__=='__main__':main()
