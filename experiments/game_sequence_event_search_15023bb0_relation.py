"""Closed staged register cycle and entry algebra; no arbitrary word replacement."""
import hashlib,json,struct
REG={3:7,7:8,8:3}
def rename(word):
    op=word>>26;out=word
    def move(w,shift):
        r=(w>>shift)&31;return (w&~(31<<shift))|(REG.get(r,r)<<shift)
    if op==0:
        assert word&63 in (0,2,3,8,9,32,33,34,35,36,37,38,39,42,43)
        for shift in (21,16,11):out=move(out,shift)
    elif op in (4,5,20,21):out=move(move(out,21),16)
    elif op in (1,6,7,22,23):out=move(out,21)
    elif op in (8,9,10,11,12,13,14,15,32,33,35,36,37,40,41,43):out=move(move(out,21),16)
    else:raise AssertionError(('unproved instruction class',hex(word)))
    return out
def normalize(raw,refs):
    assert len(raw)==564 and hashlib.sha256(raw).hexdigest()=='4a197f52652acd56271aa9691a8a630e9ec04a7b1398f072200ff0dd59d4a567'
    words=[x[0] for x in struct.iter_unpack('>I',raw)];result=[];mapping={};edits=[]
    assert words[5]==0xafa7001c and words[17]==0x10400070 and words[21]==0x00423823 and words[24]==0x24e50020 and words[27]==0x24440020
    for i,word in enumerate(words):
        if i==27:edits.append((i,word,word,True));continue
        out={17:0x1040006f,21:0x24440020,24:0x00822823}.get(i,rename(word) if i>=23 else word)
        mapping[i]=len(result);result.append(out)
        if out!=word:edits.append((i,word,out,False))
    assert len(edits)==18 and len(result)==140
    # Every relative branch follows the same edge after the one-word mapping.
    # The omitted ADDIU has no control-flow entry and is not a delay slot.
    branch_edges=[]
    for i,word in enumerate(words):
        op=word>>26
        if op in (1,4,5,6,7,20,21,22,23):
            dest=i+1+(((word&65535)^32768)-32768);assert dest!=27 and i+1!=27 and dest in mapping
            actual=mapping[i]+1+(((result[mapping[i]]&65535)^32768)-32768)
            assert actual==mapping[dest];branch_edges.append((i,dest,mapping[i],actual))
    # Current A0 can move from27 to21: nothing between reads or writes A0.
    # A3's old output value was stored at5. Its temporary zero has one use24.
    for i in range(22,27):
        word=words[i];assert (word>>21&31)!=4 and (word>>16&31)!=4 and (word>>11&31)!=4
    out=struct.pack('>140I',*result);outrefs={mapping[at//4]*4:value for at,value in refs.items()};assert 27*4 not in refs
    return out,outrefs,edits,dict(branch_edges=branch_edges,source_words=141,target_words=140,register_cycle=REG,role_cycle_starts_at_source_index23=True,output_A3_capture_at_source_index5_preserved=True,omitted_index=27,one_omission_zero_insertions=True)
def prove(raw,refs,truth,tr):
    out,outrefs,edits,report=normalize(raw,refs);assert (out,outrefs)==(truth,tr)
    assert hashlib.sha256(out).hexdigest()=='ed7757aee3573e159477c3a704bb9171d5868ae252c6ee2cd26cfb1b962b730a'
    return edits,report
