from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Describe closed frame/register changes before attempting any guard table."""
from collections import Counter
import json, struct
from tools.tests import game_segment_child_constructor_151c8fcc_boundary as g

def register_fields(w):
    op=w>>26
    if op==0:return (21,16,11)
    if op==15:return (16,)
    if op==17:
        assert w>>21&31==4,hex(w)
        return(16,)
    if op in(49,57):return(21,)
    if op in(2,3):return()
    return(21,16)

def main():
    target_packet.prepare()
    original,_,_=g.load()
    elf=(g.O/"baseline/conker/build/conker.us.elf").read_bytes()
    syms={n:row[1]for _,n,row,_ in g.symbol_rows(elf)if n}
    data,refs=g.payload(g.O/"selected-snapshot-owner.o","func_151C8FCC")
    raw=tuple(g.bound_blob(data,refs,syms))
    assert len(raw)==len(original)==115
    def find(w):
        assert raw.count(w)==1,hex(w)
        return raw.index(w)
    intervals=[
        (24,8,find(0x241800FF),find(0xA3B80053)),
        (15,24,find(0x93AF010B),find(0xA3AF0051)),
        (8,15,find(0x93A8010F),find(0xA3A80052)),
    ]
    renamed=[];changes=[]
    fp={12:2,0:12,2:0}
    for i,w in enumerate(raw):
        word=w;op=w>>26
        mapping={old:new for old,new,a,b in intervals if a<=i<=b}
        for shift in register_fields(w):
            old=(w>>shift)&31
            if old in mapping:word=word&~(31<<shift)|(mapping[old]<<shift)
        if op in(49,57):
            old=w>>16&31
            word=word&~(31<<16)|(fp.get(old,old)<<16)
        elif op==17:
            old=w>>11&31
            word=word&~(31<<11)|(fp.get(old,old)<<11)
        if op in(9,32,33,35,36,37,40,41,43,49,57) and w>>21&31==29:
            offset=w&65535
            if offset&0x8000:offset-=65536
            if op==9 and w>>16&31==29:
                assert offset in(-248,248)
                offset= -240 if offset<0 else 240
            elif offset>=0x38:offset-=8
            word=word&0xFFFF0000|(offset&65535)
        renamed.append(word)
        if w!=word:changes.append(i)
    missing=Counter(original)-Counter(renamed)
    extra=Counter(renamed)-Counter(original)
    report=dict(raw_words=115,raw_frame=248,retail_frame=240,
        raw_direct_words=sum(a==b for a,b in zip(raw,original)),
        after_frame_and_register_direct_words=sum(a==b for a,b in zip(renamed,original)),
        changed_by_closed_frame_or_register_mapping=changes,
        GPR_role_intervals=intervals,FP_mapping=fp,
        missing=[(f"{w:08X}",n)for w,n in missing.items()],
        extra=[(f"{w:08X}",n)for w,n in extra.items()],
        multiset_equal=not missing and not extra,
        scheduling_proof_complete=False,new_guard_rows=0,
        source_installed=target_packet.installed(),matching_credit=0)
    (g.O/"replay-normalization-screen.json").write_text(json.dumps(report,indent=2)+"\n")
    (g.O/"replay-normalization-frame-register-words.json").write_text(json.dumps(renamed)+"\n")
    print(json.dumps(report),flush=True)
    return report
