"""Universal CFG-edge proof for one closed three-GPR allocation cycle."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
from collections import deque
import ast,hashlib,json,sys,types
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_ring_parameter_decay_1515c534_programs import streams, ENTRY
BASE_NAME='tools/tests/game_actor_category_flags_15039cc8_proof.py';BASE=target_packet.TOOLROOT/BASE_NAME[6:]
BASE_SHA=json.loads((O/'baseline/fingerprints.json').read_bytes())['inputs'][BASE_NAME];assert hashlib.sha256(BASE.read_bytes()).hexdigest()==BASE_SHA
nodes=[]
for n in ast.parse(BASE.read_bytes()).body:
    if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name not in('main','prove','termination'):nodes.append(n)
    elif isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in('U','K','F','OBS')or isinstance(t,ast.Tuple)and any(isinstance(v,ast.Name)and v.id=='CSR'for v in t.elts)for t in n.targets):nodes.append(n)
b=types.ModuleType('isolated_decay_role_engine');b.__dict__.update(deque=deque);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(BASE),'exec'),b.__dict__)
K,F,CSR,CC,HI,LO=b.K,b.F,b.CSR,b.CC,b.HI,b.LO
b.OBS={K(i)for i in(2,*range(16,24),26,27,28,29,30,31)}|{F(i)for i in range(32)}|{CSR,CC,HI,LO}
def roles(pc):return{2:4,3:2,4:3}if 24<=pc<=41 else{}
b.roles=roles
OLD_OPERANDS=b.operands
CALL_READS={K(4),K(5),K(25),K(29),CSR,CC,HI,LO}
CALL_WRITES={K(i)for i in(1,2,3,*range(4,16),24,25)}|{F(i)for i in range(20)}|{CSR,CC,HI,LO}
def operands(w):
    op,rs,rt,rd,sa,fn=b.fields(w)
    if op in(32,33,11):return{K(rs)},{K(rt)}
    if op==57:return{K(rs),F(rt)},set()
    if op==17 and rs==16 and fn==2:return{F(rd),F(rt),CSR},{F(sa),CSR}
    if op==0 and fn==9:return{K(rs)},{K(rd)}
    if op==0 and fn==25:return{K(rs),K(rt)},{HI,LO}
    if op==0 and fn==18:return{LO},{K(rd)}
    return OLD_OPERANDS(w)
b.operands=operands
def edges(words,pc):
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
    todo=deque([0]);graph={}
    while todo:
        pc=todo.popleft()
        if pc in graph:continue
        assert 0<=pc<len(words);graph[pc]=edges(words,pc)
        for nxt,indices,take in graph[pc]:
            assert all(0<=i<len(words)for i in indices)
            if nxt is not None:todo.append(nxt)
    return graph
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
        op,rs,rt,rd,sa,fn=b.fields(w);s=self.state;a=s[K(rs)];c=s[K(rt)]
        if op in(32,33):s[K(rt)]=('sign'+str(8 if op==32 else 16),self.load(b.add(a,b.imm(w)),1 if op==32 else 2))
        elif op==11:s[K(rt)]=('ltu32',a,b.U(b.imm(w)))
        elif op==57:self.store(b.add(a,b.imm(w)),s[F(rt)],4)
        elif op==17 and rs==16 and fn==2:
            event=('ordered-FMUL',s[F(rd)],s[F(rt)],s[CSR]);self.events.append(event);s[F(sa)]=('FP-result',event);s[CSR]=('FP-status',event)
        elif op==0 and fn==9:s[K(rd)]=ENTRY+self.pc*4+8
        elif op==0 and fn==35:s[K(rd)]=b.U(a-c)if isinstance(a,int)and isinstance(c,int)else('sub32',a,c)
        elif op==0 and fn==42:s[K(rd)]=('signed-lt',a,c)
        elif op==0 and fn==25:s[HI]=('MULTU-high',a,c);s[LO]=('MULTU-low',a,c)
        elif op==0 and fn==18:s[K(rd)]=s[LO]
        else:return super().execute(w)
        s[K(0)]=0
    def helper(self):
        s=self.state;event=('SDK-callback',s[K(25)],(s[K(4)],s[K(5)]),s[CSR],s[CC],s[HI],s[LO],tuple(self.writes));self.events.append(event);self.writes.append(event)
        for k in CALL_WRITES:s[k]=('callback-result',event,k)
        for i in range(2):self.store(b.add(s[K(29)],i*4),('callback-home',event,i),4)
b.Machine=Machine
def prove(original,raw):
    left,right=cfg(original),cfg(raw);assert left==right,'CFG changed';ol,rl=b.liveness(original,left),b.liveness(raw,right);covered=set();count=0
    for pc,ee in left.items():
        assert ol[pc]=={b.mapped(k,pc)for k in rl[pc]},('Live interface',pc,ol[pc]^{b.mapped(k,pc)for k in rl[pc]})
        for nxt,indices,take in ee:
            x,y=Machine(pc,ol[pc]),Machine(pc,rl[pc],raw=True)
            for m,ws in((x,original),(y,raw)):
                for i in indices:m.pc=i;m.execute(ws[i]);covered.add(i)
                if pc==14:m.helper()
            assert x.events==y.events and x.writes==y.writes and x.predicate==y.predicate,('Ordered effects/predicate',pc,nxt)
            for k in b.OBS if nxt is None else ol[nxt]:
                rk=k if nxt is None else b.inverse(k,nxt);assert x.state[k]==y.state[rk],('Live result',pc,nxt,k,rk,x.state[k],y.state[rk])
            count+=1
    assert covered==set(range(112)),covered
    return dict(CFG_packets=len(left),universal_edges=count,all112_words_covered=True,loop_back_edges=[(pc,n)for pc,ee in left.items()for n,_,_ in ee if n is not None and n<=pc])
def termination(words):
    anchors={53:0x8c42e9e4,55:0x30440003,56:0x00042023,58:0x00821821,61:0x2442ffff,67:0x2442ffff,76:0x2442fffc,82:0x2442fffc}
    for i,w in anchors.items():assert words[i]==w,(i,hex(words[i]),hex(w))
    for i,dest in{54:105,57:74,63:72,69:66,72:105,78:96,93:81}.items():assert i+1+b.imm(words[i])==dest
    first=(77,);bulk=(83,86,89,92);tail=(97,100,103)
    for i in(62,68,*first,*bulk,*tail):assert words[i]>>26==17 and words[i]>>21&31==16 and words[i]&63==2
    prefix_step=-b.imm(words[61]);bulk_step=-b.imm(words[76]);assert prefix_step==1 and bulk_step==4
    # Every unsigned32 count uniquely has n=4*q+r with bounded q and r.
    # A nonzero bulk has first + (q-1)*body + tail operations. Compare the
    # two linear polynomials in arbitrary q, separately for all four residues.
    for residue in range(4):
        observed=(len(bulk),prefix_step*residue+len(first)+len(tail)-len(bulk))
        expected=(bulk_step,residue);assert observed==expected
        for q in(0,1,0x3fffffff):
            n=4*q+residue;assert 0<=n<=0xffffffff and n&3==residue
            assert residue+(1+4*(q-1)+3 if q else 0)==n
    return dict(count_domain='all cached unsigned32 bit patterns',quotient_bound='0..2^30-1',residues=4,prefix='r',nonzero_bulk='1 + 4*(q-1) + 3 = 4*q',total_multiplications='4*q+r = n',source_uses_u32_counter=True,huge_counts_not_concretely_executed=True)
def main():
    target_packet.prepare()
    original,raw,norm=streams();q=prove(original,raw);controls=[]
    for label,i,mask in [('flags-offset',23,1),('role-cycle',24,1<<21),('signed-lifetime-width',27,1<<26),('product-source',34,1<<21),('MFLO-result',35,1<<11),('limit-byte-store',39,1),('callback-payload',3,4),('decay-factor',59,4),('peel-step',61,1),('bulk-step',82,1),('zero-result',108,1<<11)]:
        wrong=list(raw);wrong[i]^=mask
        try:prove(original,wrong)
        except(AssertionError,KeyError,IndexError)as e:controls.append(dict(control=label,rejected=True,diagnostic=str(e)[:220]))
        else:raise AssertionError(('Ineffective control',label))
    report=dict(role_bisimulation=q,termination=termination(original),effective_controls=controls,all_physical_own_accesses_and_private_homes_equal=True,all_FP_operations_operands_and_environment_equal=True,
      standard_s32_result_and_saved_state_observer=True,all_final_FPRs_HILO_FCSR_compared=True,arbitrary_shared_memory_histories_and_loop_iterations=True,callback_ABI_two_formal_pointers=True,
      unpassed_volatile_GPR_observers_excluded=True,raw_volatile_GPR_literal_fault_or_return_parity_claimed=False,normalized_all112_words_literal_retail=True,base_engine_SHA256=BASE_SHA,source_installed=target_packet.installed(),matching_credit=0)
    (O/'role-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
