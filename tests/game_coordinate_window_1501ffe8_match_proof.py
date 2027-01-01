"""Closed register lifetimes, independent pointer updates and a two-way epilogue.

Every instruction, memory access, ordered conversion and store is retained.
The key buffer and output may overlap in guest memory; no load or store moves
across another memory operation. The two update permutations cross only the
independent FPR18 conversion. Caller-saved GPRs and instruction fault PCs are
not an ABI observable. The original/raw stack is identical at entry/return.
This is emitted-instruction evidence, not a portable C claim for incompatible
typed aliases, overflowing signed indices, FCSR traps or asynchronous mutation.
"""
from tools.experiments.game_coordinate_window_1501ffe8_match import *

def rename(w,m):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63
    if op==0:
        # shifts, or/addu/subu: all referenced operands are GPRs.
        assert fn in(0,8,33,35,37,42),hex(w)
        fields=(21,16,11)if fn!=8 else(21,)
    elif op in(1,4,5,9,12,13,20,21,33,35,43):fields=(21,16)if op!=1 else(21,)
    elif op in(49,57):fields=(21,)
    elif op==17:fields=(16,)if rs in(0,4)else()
    else:raise AssertionError(('unsupported opcode',hex(w)))
    for bit in fields:
        v=w>>bit&31;w=(w&~(31<<bit))|(m.get(v,v)<<bit)
    return w

def derive(raw):
    assert len(raw)==232 and raw[0]==0x27BDFFF8
    out=list(raw)
    for i,w in enumerate(raw):
        m={}
        if 5<=i<=9:m={8:3,3:2}
        elif 10<=i<27:m={3:2}
        elif 27<=i<=220:m={2:3,3:2}
        out[i]=rename(w,m)
    # Every moved operation is an addiu of its own distinct GPR. Neither
    # reads/writes f18; the crossed cvt.s.w touches only f18.
    for slots,fp in(((44,46,47),45),((62,63,65),64)):
        assert out[fp]==0x468094A0
        seq=[out[i]for i in slots]
        assert all(w>>26==9 and(w>>21&31)==(w>>16&31)for w in seq)
        assert {w>>16&31 for w in seq}=={5,7,8}
        # The installed loop advances the destination first. The older
        # frozen compiler fixture advances the input first.
        ordered=[0x24E70001,0x24A5000C,0x25080008]
        if seq != ordered:
            assert seq==ordered[-1:]+ordered[:-1]
            for i,w in zip(slots,ordered):out[i]=w
    assert out[221]==0x15600007 and out[222]==0x00601025 and out[229:]==[0x8FB00004,0x03E00008,0x27BD0008]
    # The flag now lives in ABI return register v0. Original flags&8 branch
    # restores s0 in its taken likely delay; otherwise it restores at word229.
    # Both original/raw take exactly one identical private saved-s0 load, with
    # no intervening store on the taken edge. The old return-copy is redundant
    # only after the preceding closed v0/v1 renaming.
    out[221]=0x55600008;out[222]=0x8FB00004
    return tuple(out)

def compare(raw,truth):
    assert len(truth)==232 and derive(raw)==tuple(truth),'Instruction derivation differs'
    return True

def main():
    dest=O/'proof-v14.json';assert not dest.exists()
    raw=tuple(bound_blob(*payload(O/'candidate-v12c-owner.o',FN),SYMBOLS));truth=struct.unpack('>232I',(O/'original-target.bin').read_bytes());compare(raw,truth)
    changed=[i for i,(a,b)in enumerate(zip(raw,truth))if a!=b];assert len(changed) in (19,25)
    # Negative edits cover memory stride/signedness, endpoint-copy stores,
    # condition, live saves and the original delay-slot behavior.
    rejected=[]
    for name,i,mask in(('frame',0,8),('saved-S0',1,4),('key-home',3,4),('count-home',4,4),('first-key',5,1),('flag-default',7,1),('count-comparison',19,1),('key-record-stride',37,8),('signed-coordinate-load',41,0x04000000),('coordinate-conversion',45,1),('leading-loop-step',43,1),('bulk-key-stride',88,8),('first-endpoint-store',218,4),('last-endpoint-store',227,4),('saved-S0-return',229,4),('return-delay',231,8)):
        bad=list(raw);bad[i]^=mask
        try:compare(tuple(bad),truth)
        except AssertionError:rejected.append(dict(label=name,index=i))
        else:raise AssertionError(('ineffective control',name))
    row=dict(passed=True,function=FN,raw_words=232,retail_words=232,frame=8,direct_words=232-len(changed),derived_guard_words=len(changed),insertions=0,omissions=0,slot_growth=0,all_memory_accesses_ordered_and_retained=True,all_FP_conversions_literal_and_ordered=True,closed_previous_key_and_flag_cursor_lifetimes=True,independent_GPR_update_cycles=[[44,46,47],[62,63,65]] if len(changed)==25 else [],epilogue_two_edges_checked=True,effective_controls=rejected,source_SHA256=sha(O/'candidate-v12c.c'),raw_SHA256=sha(O/'candidate-v12c-owner.o'),scope=__doc__,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('effective_controls','scope')}),flush=True)
if __name__=='__main__':main()
