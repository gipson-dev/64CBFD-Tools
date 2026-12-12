"""Prove register allocation congruence on every path of the complete two CFGs."""
from tools.tests.game_visibility_collector_1518652c_match_structural import *
from collections import deque
N,ZERO_NODE=69,68
HI_A,HI_B,LO_A,LO_B=64,65,66,67
def partition(groups):
    result=list(range(N))
    for group in groups:
        if group:
            root=min(group)
            for n in group:result[n]=root
    return tuple(result)
def groups(state):
    out={}
    for n,v in enumerate(state):out.setdefault(v,set()).add(n)
    return list(out.values())
def meet(a,b):
    out={}
    for n in range(N):out.setdefault((a[n],b[n]),set()).add(n)
    return partition(out.values())
def assign(state,dests,copy=None):
    dests=set(dests)-{0,32,ZERO_NODE};before=groups(state);source=next((g for g in before if copy in g),set())if copy is not None else set()
    after=[g-dests for g in before];new=dests|(source-dests)
    if copy is not None:after=[g-new for g in after]
    after.append(new);return partition(after)
def reset_call(state):
    clobbered=(1,2,3,*range(4,16),24,25);kill={r+d for r in clobbered for d in(0,32)}|{HI_A,HI_B,LO_A,LO_B}
    out=[g-kill for g in groups(state)]+[{r,r+32}for r in clobbered]+[{HI_A,HI_B},{LO_A,LO_B}]
    return partition(out)
def reference():
    obj=O/'original-reference-v27.o'
    if not obj.exists():
        source=O/'original-reference-v27.s';assert not source.exists();source.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n'+(O/'original-target.s').read_text()+'\n.type '+FN+',@function\n.size '+FN+',.-'+FN+'\n')
        cmd=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=str(obj);cmd[-1]=str(source)
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/'original-reference-v27.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    data,refs=payload(obj,FN);assert tuple(bound_blob(data,refs,SYMBOLS))==struct.unpack('>154I',(O/'original-target.bin').read_bytes());return struct.unpack('>154I',data),refs
def prove(stage,retail,stage_refs,retail_refs):
    init=partition([{r,r+32}for r in range(32)]+[{HI_A,HI_B},{LO_A,LO_B}]);init=assign(init,(),copy=None)
    # Architectural zero is immutable in both programs.
    gg=groups(init);zero={0,32,ZERO_NODE};init=partition([g-zero for g in gg]+[zero])
    states={(0,None):init};todo=deque(states);checks=0;returns=set();calls=set();visited=set()
    def propagate(key,state):
        assert 0<=key[0]<154,key
        prior=states.get(key);merged=state if prior is None else meet(prior,state)
        if prior!=merged:states[key]=merged;todo.append(key)
    while todo:
        key=todo.popleft();pc,pending=key;s=states[key];a,b=retail[pc],stage[pc];visited.add(pc);checks+=1
        op=a>>26;assert op==b>>26,(pc,'opcode');ars,art,ard,ash,afn=a>>21&31,a>>16&31,a>>11&31,a>>6&31,a&63;brs,brt,brd,bsh,bfn=b>>21&31,b>>16&31,b>>11&31,b>>6&31,b&63
        ar,at,ad=ars,art,ard;rr,rt,rd=32+brs,32+brt,32+brd
        def eq(x,y):assert s[x]==s[y],(pc,'Unproved register values',x,y,key)
        def pair(x,y,commutative=False):
            if commutative and s[ar]==s[y]and s[at]==s[x]:return
            eq(ar,x);eq(at,y)
        assert sorted(stage_refs.get(pc*4,[]))==sorted(retail_refs.get(pc*4,[])),(pc,'bindings',stage_refs.get(pc*4),retail_refs.get(pc*4))
        if op not in(0,2,3):assert a&65535==b&65535,(pc,'immediate')
        nexts=None
        if op==0:
            assert afn==bfn and ash==bsh,(pc,'R operator')
            if afn in(33,35,37,43):
                pair(rr,rt,afn in(33,37));copy=None
                if afn in(33,37):
                    if s[ar]==s[ZERO_NODE]:copy=at
                    elif s[at]==s[ZERO_NODE]:copy=ar
                elif afn==35 and s[ar]==s[at]:copy=ZERO_NODE
                s=assign(s,(ad,rd),copy)
            elif afn in(0,2):eq(at,rt);s=assign(s,(ad,rd),at if ash==0 else None)
            elif afn==4:pair(rr,rt);s=assign(s,(ad,rd))
            elif afn==26:
                pair(rr,rt);s=assign(s,(HI_A,HI_B));s=assign(s,(LO_A,LO_B))
            elif afn==18:eq(LO_A,LO_B);s=assign(s,(ad,rd),LO_A)
            elif afn==8:
                eq(ar,rr);assert ars==brs==31 and pending is None;nexts=[((pc+1,('return',)),s)]
            else:raise AssertionError((pc,'Unsupported SPECIAL',afn))
        elif op in(9,12,15):
            if op!=15:eq(ar,rr)
            else:assert ars==brs==0
            copy=ar if op==9 and a&65535==0 and not retail_refs.get(pc*4)else None
            s=assign(s,(at,rt),copy)
        elif op==11:eq(ar,rr);s=assign(s,(at,rt))
        elif op in(35,36):eq(ar,rr);s=assign(s,(at,rt))
        elif op==43:eq(ar,rr);eq(at,rt)
        elif op in(4,5,20,21):
            pair(rr,rt,True);assert pending is None;off=((a&65535)^32768)-32768;target=pc+1+off
            same=s[ar]==s[at];known=True if same and op in(4,20)else False if same else None
            nexts=[]
            if known is not False:nexts.append(((pc+1,('branch',target)),s))
            if known is not True:nexts.append(((pc+2,None),s)if op in(20,21)else((pc+1,('branch',pc+2)),s))
        elif op==3:
            assert pending is None and(a&0x3ffffff)==(b&0x3ffffff);s=assign(s,(31,63));nexts=[((pc+1,('call',pc)),s)]
        else:raise AssertionError((pc,'Unsupported opcode',op))
        if pending is not None:
            assert nexts is None,(pc,'Nested delay control')
            if pending[0]=='branch':nexts=[((pending[1],None),s)]
            elif pending[0]=='return':
                for r in (2,*range(16,24),28,29,30,31):eq(r,r+32)
                returns.add(pc);nexts=[]
            else:
                assert pending[0]=='call';callpc=pending[1];name=retail_refs[4*callpc][0][1];n={'func_1510F800':1,'func_1510F720':4,'bzero':2,'func_150A5B90':4}[name]
                for r in range(4,4+n):assert s[r]==s[r+32],(pc,'Call argument',name,r)

                for r in (*range(16,24),28,29,30,31):assert s[r]==s[r+32],(pc,'Provider preserved input',name,r)
                calls.add((callpc,name));s=reset_call(s);nexts=[((pc+1,None),s)]
        if nexts is None:nexts=[((pc+1,None),s)]
        for target,state in nexts:propagate(target,state)
    assert visited==set(range(154))and len(calls)==4 and returns,(len(visited),calls,returns)
    return dict(states=len(states),instruction_checks_to_fixed_point=checks,all154_instruction_nodes_proved=True,all_CFG_branches_and_loop_joins_proved=True,aligned_memory_addresses_widths_and_store_values_proved=True,arbitrary_equal_initial_memory_and_GPRs=True,all_four_named_provider_argument_boundaries_proved=True,provider_return_and_clobber_values_are_common_arbitrary_ABI_values=True,return_value_saved_registers_and_SP_cross_program_equal=True,external_bindings_and_all_immediates_fixed=True,calls=sorted(calls),return_delay_slots=sorted(returns))
def main():
    dest=O/'allocation-proof-v26.json';assert not dest.exists();rows,refs,structural=build();stage=tuple(r['word']for r in rows);retail,origrefs=reference();proof=prove(stage,retail,refs,origrefs)
    rewritten=[]
    for raw,expected in zip(stage,retail):
        mask=0x03fff800 if raw>>26==0 else 0x03ff0000 if raw>>26 not in(2,3)else 0
        rewritten.append((raw&~mask)|(expected&mask))
    data=struct.pack('>154I',*rewritten);assert data==struct.pack('>154I',*retail)and tuple(bound_blob(data,refs,SYMBOLS))==struct.unpack('>154I',(O/'original-target.bin').read_bytes())
    (O/'derived-v26.bin').write_bytes(data);(O/'derived-v26-relocations.json').write_text(json.dumps(refs,indent=2)+'\n')
    result=dict(passed=True,register_fields_only_rewritten_after_static_proof=True,allocation_words=sum(a!=b for a,b in zip(stage,retail)),proof=proof,structural_proof=structural,all154_words_and_bindings_byte_exact=True,no_arithmetic_opcode_constant_or_external_symbol_substitutions=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='structural_proof'},indent=2),flush=True)
