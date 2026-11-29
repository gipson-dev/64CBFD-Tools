"""Prove concrete dead return-carrier traffic and screen a delay-safe projection.

This produces no production guards and no matching credit. ABI scratch GPR/EPC
fault-state equality is not asserted. The source keeps explicit pointer returns.
"""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from collections import deque
import hashlib,json,struct,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
OBJECT=out/'selected-owner.o'
CONFIG={'func_15039A78':(148,28,145,8),'func_15039ED0':(111,31,107,5)}

def gpr_roles(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if w==0:return set(),set()
    if op==0:
        if fn==0:return {rt},{rd}
        if fn==8:return {rs},set()
        if fn==9:return {rs},{rd}
        if fn in(33,35,37):return {rs,rt},{rd}
    elif op==3:return set(),{31}
    elif op in(4,5,20,21):return {rs,rt},set()
    elif op==9:return {rs},{rt}
    elif op==15:return set(),{rt}
    elif op==35:return {rs},{rt}
    elif op==43:return {rs,rt},set()
    elif op==49:return {rs},set()
    elif op==57:return {rs},set()
    elif op==17:
        if rs in(8,16):return set(),set()
        if rs==0:return set(),{rt}
        if rs==4:return {rt},set()
    raise AssertionError(('Unqualified opcode for GPR role proof',hex(w)))

def branch(w):return w>>26 in(4,5,20,21)or(w>>26==17 and(w>>21&31)==8)
def offset(w):return ((w&65535)^32768)-32768

def domination(words,first,last):
    todo=deque([(0,False)]);seen=set();last_paths=0
    while todo:
        i,has_first=todo.popleft()
        if (i,has_first)in seen:continue
        seen.add((i,has_first));assert 0<=i<len(words)
        w=words[i];op=w>>26
        if branch(w):
            likely=op in(20,21)or(op==17 and(w>>16&2)!=0)
            successors=[(i+1+offset(w),[i,i+1]),(i+2,[i]if likely else[i,i+1])]
            if op in(4,20)and(w>>21&31)==(w>>16&31):successors=successors[:1]
            elif op in(5,21)and(w>>21&31)==(w>>16&31):successors=successors[1:]
        elif op==3:successors=[(i+2,[i,i+1])]
        elif op==0 and w&63==8:successors=[(None,[i,i+1])]
        else:successors=[(i+1,[i])]
        for target,visits in successors:
            state=has_first
            for j in visits:
                if j==first:state=True
                if j==last:assert state,('Return read not dominated',i);last_paths+=1
            if target is not None:todo.append((target,state))
    assert last_paths
    return dict(reachable_packet_states=len(seen),dominated_return_read_edges=last_paths)

def project(fn,obj=OBJECT):
    count,first,last,carrier=CONFIG[fn]
    blob,refs=payload(obj,fn);syms={name:int(name.rsplit('_',1)[1],16)for entries in refs.values()for _,name in entries}
    words=bound_blob(blob,refs,syms)
    assert len(words)==count+2
    assert words[first]==(2<<21)|(carrier<<11)|37
    assert words[last]==(carrier<<21)|(2<<11)|37
    for i in range(first+1,last):
        reads,writes=gpr_roles(words[i])
        assert carrier not in reads|writes and 2 not in writes,('Carrier or V0 changed',fn,i,hex(words[i]))
        assert words[i]>>26!=3,'An intervening call invalidates the lemma'
    assert carrier not in range(16,24)and carrier not in(26,27,28,29,30,31)
    dominated=domination(words,first,last)
    order=[i for i in range(len(words))if i not in(first,last)]
    if fn=='func_15039A78':
        # first is the original branch's delay copy. Move the independent
        # existing A3-home load into that slot before dropping the copy.
        assert words[26]==0x8fa7002c and words[27]>>26==4 and first==28
        assert words[27]>>21&31==3 and words[27]>>16&31==0
        a,b=order.index(26),order.index(27);order[a],order[b]=order[b],order[a]
    index={old:new for new,old in enumerate(order)}
    def target(old):
        while old not in index:old+=1
        return index[old]
    projected=[]
    for new,old in enumerate(order):
        w=words[old]
        if branch(w):
            dest=old+1+offset(w);imm=target(dest)-new-1
            assert -32768<=imm<32768
            w=(w&0xffff0000)|(imm&65535)
        projected.append(w)
    assert len(projected)==count
    truth=list(struct.unpack('>'+str(count)+'I',(out/(fn+'-original.bin')).read_bytes()))
    row=dict(raw_words=len(words),projected_words=len(projected),retail_words=count,
             raw_frame=(-words[0])&65535,omitted_raw_indices=[first,last],carrier=carrier,
             V0_unmodified_between_copies=True,carrier_only_read_by_final_copy=True,
             final_read_dominated_by_first_copy=True,domination=dominated,
             delay_safe_home_schedule=fn=='func_15039A78',
             direct_projected_same_index=sum(a==b for a,b in zip(projected,truth)),
             residual_differences=[dict(index=i,original=hex(a),projected=hex(b))for i,(a,b)in enumerate(zip(truth,projected))if a!=b],
             raw_sha256=hashlib.sha256(blob).hexdigest(),raw_words_bound=words,
             projected=projected,raw_index_order=order,refs=refs)
    return row

def main():
    target_packet.prepare()
    rows={fn:project(fn)for fn in CONFIG}
    (out/'return-projection.json').write_text(json.dumps(dict(functions=rows,source_installed=target_packet.installed(),matching_credit=0,production_guards_created=False,full_semantic_qualification_pending=True),indent=2)+'\n')
    print(json.dumps({fn:{k:v for k,v in row.items()if k not in('raw_words_bound','projected','raw_index_order','residual_differences')}for fn,row in rows.items()}),flush=True)
if __name__=='__main__':main()
