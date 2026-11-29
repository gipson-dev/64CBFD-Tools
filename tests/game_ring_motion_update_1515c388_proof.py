"""Universal live-state CFG bisimulation, including the ring back edge.

The SDK value/pointer callback ABI observes two formal pointers and shared
storage, not unpassed volatile scratch registers. All own physical accesses,
FP operands/environment, saved state and s32 result are compared. Raw scratch
register fault-state identity is not claimed; normalized words are retail.
"""
from pathlib import Path
from tools.experiments import game_ring_motion_update_1515c388_packet as target_packet
from collections import deque
import ast,hashlib,json,sys,types
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_ring_motion_update_1515c388_programs import streams, ENTRY
BASE_NAME='tools/tests/game_actor_category_flags_15039cc8_proof.py';BASE=target_packet.TOOLROOT/BASE_NAME[6:]
BASE_SHA=json.loads((O/'baseline/fingerprints.json').read_bytes())['inputs'][BASE_NAME]
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==BASE_SHA
nodes=[]
for n in ast.parse(BASE.read_bytes()).body:
    if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name not in('main','prove','termination'):nodes.append(n)
    elif isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in('U','K','F','OBS')or isinstance(t,ast.Tuple)and any(isinstance(v,ast.Name)and v.id=='CSR'for v in t.elts)for t in n.targets):nodes.append(n)
b=types.ModuleType('isolated_ring_role_engine');b.__dict__.update(deque=deque);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(BASE),'exec'),b.__dict__)
K,F,CSR,CC,HI,LO=b.K,b.F,b.CSR,b.CC,b.HI,b.LO
b.OBS={K(i)for i in(2,*range(16,24),26,27,28,29,30,31)}|{F(i)for i in range(32)}|{CSR,CC,HI,LO}
def roles(pc):
    d={}
    if pc==16:d[11]=12
    if pc in(21,22):d[12]=13
    if pc==29:d[13]=14
    if pc==60:d[14]=24
    if pc==64:d[24]=25
    if pc==88:d[11]=12
    if 89<=pc<=93:d[12]=13
    if pc==92:d[14]=24
    return d
b.roles=roles
def add(a,c):
    terms=[];constant=0
    for x in(a,c):
        if isinstance(x,int):constant+=x
        elif isinstance(x,tuple)and x[0]=='PLUS32':terms.extend(x[1]);constant+=x[2]
        else:terms.append(x)
    constant=b.U(constant)
    if not terms:return constant
    if len(terms)==1 and constant==0:return terms[0]
    return('PLUS32',tuple(sorted(terms,key=repr)),constant)
b.add=add
OLD_OPERANDS=b.operands
CALL_READS={K(4),K(5),K(25),K(29),CSR,CC,HI,LO}
CALL_WRITES={K(i)for i in(1,2,3,*range(4,16),24,25)}|{F(i)for i in range(20)}|{CSR,CC,HI,LO}
def operands(w):
    op,rs,rt,rd,sa,fn=b.fields(w)
    if op==32 or op==11:return{K(rs)},{K(rt)}
    if op==57:return{K(rs),F(rt)},set()
    if op==17 and rs==16 and fn in(0,2):return{F(rd),F(rt),CSR},{F(sa),CSR}
    if op==0 and fn==9:return{K(rs)},{K(rd)}
    return OLD_OPERANDS(w)
b.operands=operands
def edges(words,pc):
    if pc==68:
        if words[68]>>26==15:return[(82,(68,69,70),True),(73,(68,69,70,71,72),False)]
        assert words[68]>>26==4
        return[(82,(68,69),True),(73,(68,69,70,71,72),False)]
    w=words[pc];op,rs,rt,rd,sa,fn=b.fields(w)
    if op==0 and fn==9:return[(pc+2,(pc,pc+1),None)]
    if b.branch(w):
        dest=pc+1+b.imm(w);likely=op in(20,21,22,23)
        if op in(4,20)and rs==rt:return[(dest,(pc,pc+1),True)]
        if op in(5,21)and rs==rt:return[(pc+2,(pc,)if likely else(pc,pc+1),False)]
        return[(dest,(pc,pc+1),True),(pc+2,(pc,)if likely else(pc,pc+1),False)]
    if op==0 and fn==8:return[(None,(pc,pc+1),None)]
    return[(pc+1,(pc,),None)]
def cfg(words):
    todo=deque([0]);g={}
    while todo:
        pc=todo.popleft()
        if pc in g:continue
        assert 0<=pc<len(words);g[pc]=edges(words,pc)
        for nxt,indices,take in g[pc]:
            assert all(0<=i<len(words)for i in indices)
            if nxt is not None:todo.append(nxt)
    assert not(set(range(69,73))&set(g)),'Alternate entry to address-setup packet'
    return g
b.cfg=cfg;b.edges=edges
def edge_uses(words,indices):
    used=set();defined=set()
    for i in indices:
        read,write=operands(words[i]);used|=read-defined;defined|=write
    if words[indices[0]]>>26==0 and words[indices[0]]&63==9:used|=CALL_READS-defined;defined|=CALL_WRITES
    return used,defined
b.edge_uses=edge_uses
class Machine(b.Machine):
    def execute(self,w):
        op,rs,rt,rd,sa,fn=b.fields(w);s=self.state
        if op==32:s[K(rt)]=('sign8',self.load(add(s[K(rs)],b.imm(w)),1))
        elif op==11:s[K(rt)]=('ltu32',s[K(rs)],b.U(b.imm(w)))
        elif op==57:self.store(add(s[K(rs)],b.imm(w)),s[F(rt)],4)
        elif op==17 and rs==16 and fn in(0,2):
            event=('ordered-FP',fn,s[F(rd)],s[F(rt)],s[CSR]);self.events.append(event);s[F(sa)]=('FP-result',event);s[CSR]=('FP-status',event)
        elif op==0 and fn==9:s[K(rd)]=ENTRY+self.pc*4+8
        else:return super().execute(w)
        s[K(0)]=0
    def helper(self):
        s=self.state;target=s[K(25)];args=(s[K(4)],s[K(5)])
        event=('SDK-callback',target,args,s[CSR],s[CC],s[HI],s[LO],tuple(self.writes));self.events.append(event);self.writes.append(event)
        for k in CALL_WRITES:s[k]=('callback-result',event,k)
        for i in range(2):self.store(add(s[K(29)],i*4),('callback-home',event,i),4)
b.Machine=Machine
def prove(original,raw):
    left,right=cfg(original),cfg(raw);assert set(left)==set(right)
    ol,rl=b.liveness(original,left),b.liveness(raw,right);covered=[set(),set()];count=0
    for pc,ee in left.items():
        assert ol[pc]=={b.mapped(k,pc)for k in rl[pc]},('Live interface',pc,ol[pc]^{b.mapped(k,pc)for k in rl[pc]})
        assert[(n,t)for n,_,t in ee]==[(n,t)for n,_,t in right[pc]]
        for(nxt,aa,take),(_,cc,_)in zip(ee,right[pc]):
            x,y=Machine(pc,ol[pc]),Machine(pc,rl[pc],raw=True)
            for m,ws,indices,seen in((x,original,aa,covered[0]),(y,raw,cc,covered[1])):
                for i in indices:m.pc=i;m.execute(ws[i]);seen.add(i)
                if pc==75:m.helper()
            assert x.events==y.events and x.writes==y.writes and x.predicate==y.predicate,('Ordered effects/predicate',pc,nxt)
            for k in b.OBS if nxt is None else ol[nxt]:
                rk=k if nxt is None else b.inverse(k,nxt)
                assert x.state[k]==y.state[rk],('Live result',pc,nxt,k,rk,x.state[k],y.state[rk])
            count+=1
    assert covered==[set(range(107))-{96}]*2,covered
    return dict(CFG_packets=len(left),universal_edges=count,reachable_original_and_raw_words=106,retained_unreachable_word_indices=[96],loop_back_edges=[(pc,n)for pc,ee in left.items()for n,_,_ in ee if n is not None and n<=pc])
def main():
    target_packet.prepare()
    original,raw,norm=streams();proof=prove(original,raw);controls=[]
    for label,i,mask in [('owner-count-offset',3,1),('first-position-copy-role',15,1<<16),('loop-end-role',22,1<<16),('record-stride',28,1<<6),('trapping-ADD',29,1),('FADD-order',57,(2^18)<<11|(2^18)<<16),('callback-payload',4,4),('saved-point-home',76,4),('post-callback-cursor',86,1),('zero-result',104,1<<11)]:
        bad=list(raw);bad[i]^=mask
        try:prove(original,bad)
        except(AssertionError,IndexError,KeyError)as e:controls.append(dict(control=label,rejected=True,diagnostic=str(e)[:220]))
        else:raise AssertionError(('Ineffective proof control',label))
    q=dict(role_bisimulation=proof,all_physical_own_accesses_and_private_homes_equal=True,all_FP_operations_operands_and_environment_equal=True,
      standard_s32_result_and_saved_state_observer=True,all_final_FPRs_HILO_FCSR_compared=True,arbitrary_shared_memory_histories_and_loop_iterations=True,
      callback_ABI_two_formal_pointers=True,unpassed_volatile_GPR_observers_excluded=True,raw_volatile_GPR_literal_fault_or_return_parity_claimed=False,
      normalized_all107_words_literal_retail=True,effective_controls=controls,base_engine_SHA256=BASE_SHA,source_installed=target_packet.installed(),matching_credit=0)
    (O/'role-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
