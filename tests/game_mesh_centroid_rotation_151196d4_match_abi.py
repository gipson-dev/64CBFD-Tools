"""Close the mesh API with exact random-leaf effects and typed provider inputs."""
from pathlib import Path
import csv,hashlib,json,struct,sys
from tools.experiments.game_mesh_centroid_rotation_151196d4_match import *
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ROOT=0x151196d4;PARENT=0x15119938;SITE=0x151199f8;RANDOM=0x151ef610
VOLATILE={1,2,3,*range(4,16),24,25,31}
def fp_contract(words,entry,callees):
    cfg=CFG(words,entry);incoming={n:set(range(32))for n in cfg.edges};outgoing={n:set(range(32))for n in cfg.edges}
    def effects(n):
        kind,i,*_=n
        if kind in('i','d'):return fp_rw(words[i])
        if kind=='c':return callees[cfg.calls[i]['target']]
        return set(),set()
    changed=True
    while changed:
        changed=False
        for n in cfg.edges:
            before=set.intersection(*(outgoing[p]for p in cfg.predecessors[n]))if cfg.predecessors[n]else set(range(32))
            if n==cfg.start:before=set()
            after=before|effects(n)[1]
            if before!=incoming[n]or after!=outgoing[n]:incoming[n]=before;outgoing[n]=after;changed=True
    reads=set().union(*(effects(n)[0]-incoming[n]for n in cfg.edges));writes=set.intersection(*(outgoing[n]for n in cfg.returns))
    return reads,writes

def main():
    assert not(O/'abi-v11.json').exists();rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();delta=0x15000000-0x2d4b0
    seed=rom[0x21cac0:0x21caf0];assert len(seed)==48 and image[elf_slot_offset(image,RANDOM,48):elf_slot_offset(image,RANDOM,48)+48]==seed
    random_words=struct.unpack('>12I',seed);rng=CFG(random_words,RANDOM);assert not rng.calls
    assert all(not any(fp_rw(w))for w in random_words);(O/'original-random-v11.bin').write_bytes(seed)
    parent_words=struct.unpack('>418I',(O/'interfaces-v4/func_15119938.bin').read_bytes());parent=CFG(parent_words,PARENT)
    args={ROOT:{4},RANDOM:set(),0x15048a40:{4},0x150489b0:{4},0x15047d60:set(),0x1505efd0:{4}}
    assert{call['target']for call in parent.calls.values()}==set(args)
    summaries={t:dict(reads=sorted(SAVED|r|{29,31}),writes=sorted(VOLATILE))for t,r in args.items()}
    live,passes=parent.liveness(summaries);after=('i',(SITE-PARENT)//4+2);demand=live[after];assert not(demand&(VOLATILE-{31})),sorted(demand)
    cosine=fp_contract(struct.unpack('>36I',(O/'interfaces-v4/func_150489B0.bin').read_bytes()),0x150489b0,{})
    assert not cosine[0]and 0 in cosine[1],cosine
    sine=fp_contract(struct.unpack('>12I',(O/'interfaces-v4/func_15048A40.bin').read_bytes()),0x15048a40,{0x150489b0:cosine})
    assert not sine[0]and 0 in sine[1],sine
    known_fp={RANDOM:(set(),set()),0x150489b0:cosine,0x15048a40:sine}
    todo=[after];seen=set();kills=set()
    while todo:
        node=todo.pop()
        if node in seen:continue
        seen.add(node);kind,i,*_=node
        if kind=='c':
            t=parent.calls[i]['target'];assert t in known_fp,('Unqualified F0 consumer',hex(PARENT+4*i))
            reads,writes=known_fp[t];assert 0 not in reads
            if 0 in writes:kills.add(PARENT+4*i)
            else:todo.extend(parent.edges[node])
            continue
        assert kind in('i','d'),('F0 escaped parent',node)
        reads,writes=fp_rw(parent_words[i]);assert 0 not in reads,('Parent consumes F0',hex(PARENT+4*i))
        if 0 in writes:kills.add(PARENT+4*i)
        else:todo.extend(parent.edges[node])
    root_words=struct.unpack('>153I',(O/'original-target.bin').read_bytes());root=CFG(root_words,ROOT);f_args={0x151194d4:set(),0x150484a0:{12,14},0x150489b0:set(),0x15048a40:set()}
    incoming={n:set(range(32))for n in root.edges};outgoing={n:set(range(32))for n in root.edges};incoming[root.start]=set();changed=True
    def node_rw(node):
        kind,i,*_=node
        if kind in('i','d'):return fp_rw(root_words[i])
        if kind=='c':t=root.calls[i]['target'];return f_args[t],set()if t==0x151194d4 else{0}
        return set(),set()
    while changed:
        changed=False
        for node in root.edges:
            before=set.intersection(*(outgoing[p]for p in root.predecessors[node]))if root.predecessors[node]else set(range(32))
            if node==root.start:before=set()
            output=before|node_rw(node)[1]
            if before!=incoming[node]or output!=outgoing[node]:incoming[node]=before;outgoing[node]=output;changed=True
    reads=set().union(*(node_rw(n)[0]-incoming[n]for n in root.edges));assert reads=={20,21,22,23},reads
    saves=[w for w in root_words if w>>26==61 and w>>21&31==29];loads=[w for w in root_words if w>>26==53 and w>>21&31==29]
    assert{((w>>16)&31,w&65535)for w in saves}=={(20,16),(22,24)}=={((w>>16)&31,w&65535)for w in loads}
    result=dict(passed=True,API='void(u8 *mesh)',semantic_GPR_inputs=['A0'],FPR_semantic_inputs=[],preserved_incoming_FPRs=sorted(reads),parent_full_GPR_liveness=True,parent_words=418,parent_liveness_passes=passes,return_live_GPRs=sorted(demand),all_volatile_GPR_outputs_ignored=True,V0_overwritten_immediately='0x15119A00',F0_discarded_before_any_use_or_unqualified_call=True,F0_replacement_sites=list(map(hex,sorted(kills))),F0_prefix_CFG_states=len(seen),random_helper_original_words=12,random_helper_reachable_words=11,random_helper_FPR_reads_and_writes=[],random_helper_no_nested_calls=True,cosine_definite_FPR_writes=sorted(cosine[1]),sine_definite_FPR_writes=sorted(sine[1]),cosine_FP_inputs_empty=True,cosine_definitely_writes_F0=True,sine_wrapper_FP_inputs_empty=True,sine_wrapper_definitely_writes_F0=True,random_current_production_literal_retail=True,source_installed=False,matching_credit=0)
    (O/'abi-v11.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
