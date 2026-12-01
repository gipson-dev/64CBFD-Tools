from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Conservative full-caller CFG reaching definitions at the two direct sites.

This proves static argument origins and buffer/home separation, not the
complete 587-word caller's gameplay or its other provider implementations.
"""
from collections import deque
import json,struct
from tools.tests import game_segment_child_constructor_151c8fcc_boundary as g
def main():
    target_packet.prepare()
    ENTRY=0x151C756C
    FN=g.ENTRY
    words=struct.unpack(">587I",(g.O/"original-func_151c756c.bin").read_bytes())
    LOADS={32:"signed-byte",33:"signed-half",35:"word",36:"unsigned-byte",37:"unsigned-half"}
    def control(w):
        op=w>>26
        return op in(1,2,3,4,5,6,7,20,21)or op==17 and w>>21&31==8 or op==0 and w&63 in(8,9)
    units={};delays=set();i=0
    while i<len(words):
        pair=control(words[i]);units[i]=(words[i],words[i+1]if pair else None)
        if pair:delays.add(i+1)
        i+=2 if pair else 1
    assert i==len(words)

    def fresh(kind,pc,*values):return frozenset(((kind,hex(ENTRY+pc*4),*values),))
    initial=tuple(frozenset((("entry-register",r),))for r in range(32))+tuple(
        frozenset((("entry-stack",off),))for off in range(16,40,4))
    initial=list(initial);initial[0]=frozenset((("zero",),));initial=tuple(initial)
    seen={0:initial};todo=deque((0,));observed={};iterations=0

    def instruction(i,state):
        state=list(state);w=words[i];op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
        imm=w&65535;off=imm if imm<32768 else imm-65536
        if w==0:return tuple(state)
        if op==0:
            fn=w&63
            if fn==37 and rt==0:state[rd]=state[rs]
            elif fn==37 and rs==0:state[rd]=state[rt]
            elif fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43):
                state[rd]=fresh("opaque-word",i)
            else:assert fn in(8,9,17,19,24,25,26,27),hex(w)
        elif op==9:
            state[rt]=fresh("SP-address",i,off)if rs==29 and rt!=29 else fresh("word-add",i)
        elif op in LOADS:
            state[rt]=fresh("load-"+LOADS[op],i,("SP+"+hex(off))if rs==29 else"external")
        elif op in(8,10,11,12,13,14,15,34,38):
            state[rt]=fresh("opaque-word",i)
        elif op==17:
            if w>>21&31 in(0,2):state[rt]=fresh("FP-transfer-word",i)
        elif op in(40,41,42,43,46,57,61):
            n={40:1,41:2,42:4,43:4,46:4,57:4,61:8}[op]
            offset=off if rs==29 else None
            if rs!=29 and len(state[rs])==1:
                value=next(iter(state[rs]))
                if value[0]=="SP-address":offset=value[2]+off
            if offset is not None and op in(42,46):offset=offset//4*4
            for slot in range(16,40,4):
                if offset is None or max(slot,offset)<min(slot+4,offset+n):
                    state[32+(slot-16)//4]=state[rt]if op==43 and offset==slot else fresh("partial-stack-word",i,slot)
        elif op in(1,2,3,4,5,6,7,20,21,49,53,40,41,43,57,61):pass
        else:raise AssertionError(("unknown caller instruction",i,hex(w)))
        state[0]=initial[0]
        return tuple(state)

    def merge(a,b):return tuple(x|y for x,y in zip(a,b))
    def successors(i,state):
        w,delay=units[i];op=w>>26;rs,rt=w>>21&31,w>>16&31
        if delay is None:return[(i+1,instruction(i,state))]
        if op==3 or op==0 and w&63==9:
            ready=instruction(i+1,state)
            target=((ENTRY+i*4+4)&0xF0000000)|((w&0x3FFFFFF)<<2)if op==3 else None
            if target==FN:
                observed[i]=merge(observed[i],ready)if i in observed else ready
            changed=list(ready)
            for r in(1,2,3,*range(4,16),24,25,31):changed[r]=fresh("callee-word",i,r)
            for slot in range(16,40,4):changed[32+(slot-16)//4]=fresh("callee-stack-word",i,slot)
            return[(i+2,tuple(changed))]
        if op==0 and w&63==8:return[]
        if op==2:
            dst=(((ENTRY+i*4+4)&0xF0000000)|((w&0x3FFFFFF)<<2))-ENTRY
            assert dst%4==0
            return[(dst//4,instruction(i+1,state))]
        off=w&65535
        if off&32768:off-=65536
        dst=i+1+off
        likely=op in(20,21)or op==1 and bool(rt&2)or op==17 and bool(rt&2)
        taken=instruction(i+1,state)
        if op==4 and rs==rt:return[(dst,taken)]
        return[(dst,taken),(i+2,state if likely else taken)]

    while todo:
        i=todo.popleft();iterations+=1
        for nxt,state in successors(i,seen[i]):
            assert nxt in units,("target is not an instruction unit",i,nxt)
            if nxt in seen:
                combined=merge(seen[nxt],state)
                if combined==seen[nxt]:continue
            else:combined=state
            seen[nxt]=combined;todo.append(nxt)
        assert iterations<30000
    sites=[]
    for i,state in sorted(observed.items()):
        arguments=state[4:8]+state[32:]
        assert len(arguments)==10 and all(len(v)==1 for v in arguments),(i,arguments)
        origins=[next(iter(v))for v in arguments]
        for arg in(1,2):
            assert origins[arg][0]=="SP-address"
            assert origins[arg][2]>=0x40 and origins[arg][2]+12<=480
        for arg in(3,4,5,7,8):assert origins[arg][0]=="load-unsigned-byte",(i,arg,origins[arg])
        for arg in(0,6,9):assert origins[arg][0]=="load-word",(i,arg,origins[arg])
        assert state[29]==fresh("word-add",0),"Parent SP was changed before constructor call"
        sites.append(dict(address=hex(ENTRY+i*4),arguments=origins,
            point0_SP_offset=origins[1][2],point1_SP_offset=origins[2][2],
            all_ten_argument_origins_unique=True,input_vectors_outside_outgoing_homes_and_child_frames=True))
    assert [s["address"]for s in sites]==["0x151c7dac","0x151c7df8"]
    q=dict(original_caller_words=587,instruction_units=len(units),reachable_units=len(seen),
        delay_slots=len(delays),fixed_point_iterations=iterations,sites=sites,
        narrowed_unsigned_byte_arguments=[3,4,5,7,8],opaque_word_arguments=[0,6,9],
        pointer_arguments=[1,2],parent_frame=480,retail_child_frame=240,raw_child_frame=248,
        pointer_input_extents=12,extra_raw_frame_bytes_cannot_alias_these_caller_vectors=True,
        conservative_call_clobbers_and_branch_likely_delay_paths=True,
        complete_caller_runtime_or_other_provider_implementation_claimed=False,
        source_installed=target_packet.installed(),matching_credit=0)
    (g.O/"replay-caller-abi-screen.json").write_text(json.dumps(q,indent=2)+"\n")
    print(json.dumps(q),flush=True)
    return q
