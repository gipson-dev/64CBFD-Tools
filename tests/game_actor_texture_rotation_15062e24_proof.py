"""Compose an affine private-frame lemma with universal live-state CFG edges.

Frame addresses are private modulo the explicit mapping; public storage cannot
alias the unpassed frame. Common helper effects obey the inspected C ABI and
do not export its physical SP. Raw hardware-fault/address parity is not claimed.
"""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
from collections import deque
import ast,hashlib,json,struct,sys,types
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_texture_rotation_15062e24_programs import streams, normalize, ENTRY, HELPER
BASE_NAME='tools/tests/game_actor_category_flags_15039cc8_proof.py'
BASE_SOURCE=target_packet.TOOLROOT/'tests/game_actor_category_flags_15039cc8_proof.py'
BASE_SHA=json.loads((O/'baseline/fingerprints.json').read_bytes())['inputs'][BASE_NAME]
assert hashlib.sha256(BASE_SOURCE.read_bytes()).hexdigest()==BASE_SHA
# Use an isolated copy of the qualified AST definitions. Never mutate the
# imported N101 module's globals or reach into another private task directory.
tree=ast.parse(BASE_SOURCE.read_bytes());nodes=[]
for node in tree.body:
    if isinstance(node,(ast.FunctionDef,ast.ClassDef))and node.name not in('main','termination','prove'):nodes.append(node)
    elif isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id in('U','K','F','OBS')or isinstance(t,ast.Tuple)and any(isinstance(v,ast.Name)and v.id=='CSR'for v in t.elts)for t in node.targets):nodes.append(node)
b=types.ModuleType('isolated_qualified_role_base');b.__dict__.update(deque=deque)
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(BASE_SOURCE),'exec'),b.__dict__)
K,F,CSR,CC,HI,LO=b.K,b.F,b.CSR,b.CC,b.HI,b.LO
BASE_MACHINE=b.Machine
b.OBS={K(i)for i in range(1,32)}|{F(i)for i in range(32)}|{CSR,CC,HI,LO}
b.roles=lambda pc:{21:22,22:23,23:21}if 26<=pc<=90 else{}
def frame_only(raw):
    words=list(raw);assert words[0]==0x27bdff98 and words[-1]==0x27bd0068
    words[0]+=8;words[-1]-=8
    for i,w in enumerate(words):
        if w>>26 in(35,43)and w>>21&31==29 and w&65535>=104:words[i]=(w&~65535)|((w&65535)-8)
    return words
def frame_lemma(raw,adjusted):
    assert len(raw)==len(adjusted)==103
    rf=(-b.imm(raw[0]));af=(-b.imm(adjusted[0]));assert(rf,af)==(104,96)
    assert b.imm(raw[-1])==rf and b.imm(adjusted[-1])==af
    accesses=[];incoming=[];private=[]
    def inspect(w,i,frame):
        op,rs,rt,rd,sa,fn=b.fields(w)
        if op in(35,43)and rs==29:
            offset=b.imm(w);assert offset%4==0
            tag=('private',offset)if offset<frame else('home',offset-frame)
            assert offset>=0 and(offset+4<=min(rf,af)if tag[0]=='private'else True)
            return(op,rt,tag)
        if op==9 and rs==rt==29:
            assert i in(0,102);return('push'if i==0 else'pop',)
        # No integer instruction may export an SP-derived value, compare it,
        # or pass it as a formal helper pointer. SP remains a memory base only.
        if op==0:
            reads=(rt,)if fn in(0,2,3)else(rs,)if fn in(8,9)else()if fn in(16,18)else(rs,rt)
        elif op==15 or op==3:reads=()
        elif op==17:reads=(rt,)if rs==4 else()
        elif op in(35,36,37):reads=(rs,)
        elif op in(4,5,20,21,43):reads=(rs,rt)
        else:reads=(rs,)
        assert 29 not in reads,('Frame address escapes or participates in a predicate',i,hex(w))
        return('same',w)
    for i,(x,y)in enumerate(zip(raw,adjusted)):
        a,c=inspect(x,i,rf),inspect(y,i,af);assert a==c,('Frame/home relation',i,a,c)
        if a[0]in(35,43):
            accesses.append(dict(word=i,operation='load'if a[0]==35 else'store',register=a[1],canonical_address=a[2]))
            (private if a[2][0]=='private'else incoming).append(a[2][1])
    # Verify every own saved-register pair and keep helper homes disjoint.
    saves={b.fields(raw[i])[2]:b.imm(raw[i])for i in range(1,11)}
    restores={b.fields(raw[i])[2]:b.imm(raw[i])for i in range(91,101)}
    assert saves==restores and set(saves)=={31,30,*range(16,24)}
    assert all(32<=v<=68 for v in saves.values())and set(private)=={16,20,*range(32,76,4)}
    for i,w in enumerate(raw):
        if w>>26==43 and w>>21&31==29 and 10<i<91:assert b.imm(w)not in saves.values()
    helper_words=struct.unpack('>250I',(O/'func_15094AB8-original.bin').read_bytes())
    assert(O/'func_15094AB8-original.bin').read_bytes()==(R/'conker/conker.us.bin').read_bytes()[0xc1f68:0xc2350]
    helper_calls=[]
    for i,w in enumerate(helper_words):
        op,rs,rt,rd,sa,fn=b.fields(w)
        if op==9 and rs==29:assert rt==29,('Original helper forms private pointer',i)
        if op in(40,41,43,57,61):assert rt!=29,('Original helper stores SP as data',i)
        if op==0:
            read=(rt,)if fn in(0,2,3)else(rs,)if fn in(8,9)else()if fn in(16,18)else(rs,rt)
            assert 29 not in read,('Original helper exports SP',i)
        if op==17 and rs==4:assert rt!=29
        if op==3:helper_calls.append(((HELPER+i*4+4)&0xf0000000)|((w&0x3ffffff)<<2))
    assert helper_calls==[0x15047d60,0x15047c00]
    return dict(raw_frame=rf,normalized_frame=af,unpassed_private_frame_shift_bytes=8,all_own_stack_accesses_checked=len(accesses),private_access_end_exclusive=max(private)+4,private_slot_offsets=sorted(set(private)),public_incoming_home_offsets=sorted(set(incoming)),all10_saved_register_pairs_equal=True,helper_argument_home_bytes=24,helper_saved_register_bytes_disjoint=True,no_own_private_pointer_export=True,original_helper_words_inspected=250,original_helper_forms_or_exports_SP_pointer=False,original_helper_calls=helper_calls,scope='Public storage excludes the unpassed frame; common floating math ABI effects do not observe/export physical SP',raw_physical_fault_addresses_or_private_bytes_equal_claimed=False,accesses=accesses)
def edges(words,pc):
    if pc==22:return[(24,(22,23),None)]
    if pc==26:return[(31,(26,27,28,29,30),None)]
    if words[pc]>>26==3:return[(pc+2,(pc,pc+1),None)]
    w=words[pc];op,rs,rt,rd,sa,fn=b.fields(w)
    if b.branch(w):
        target=pc+1+b.imm(w);likely=op in(20,21,22,23)
        return[(target,(pc,pc+1),True),(pc+2,(pc,)if likely else(pc,pc+1),False)]
    if op==0 and fn==8:return[(None,(pc,pc+1),None)]
    return[(pc+1,(pc,),None)]
b.edges=edges
OLD_OPERANDS=b.operands
CALL_READS={K(i)for i in(4,5,6,7,29)}|{CSR,CC,HI,LO}
CALL_WRITES={K(i)for i in(1,2,3,*range(4,16),24,25)}|{F(i)for i in range(20)}|{CSR,CC,HI,LO}
def operands(w):
    op,rs,rt,rd,sa,fn=b.fields(w)
    if op==3:return set(),{K(31)}
    if op==0 and fn==25:return{K(rs),K(rt)},{HI,LO}
    if op==0 and fn==18:return{LO},{K(rd)}
    if op==17 and rs==0:return{F(rd)},{K(rt)}
    if op==17 and rs==20 and fn==32:return{F(rd),CSR},{F(sa),CSR}
    if op==32:return{K(rs)},{K(rt)}
    return OLD_OPERANDS(w)
b.operands=operands
def edge_uses(words,indices):
    uses=set();defs=set()
    for i in indices:
        read,write=operands(words[i]);uses|=read-defs;defs|=write
    if words[indices[0]]>>26==3:uses|=CALL_READS-defs;defs|=CALL_WRITES
    return uses,defs
b.edge_uses=edge_uses
class Machine(BASE_MACHINE):
    def execute(self,w):
        op,rs,rt,rd,sa,fn=b.fields(w);s=self.state;a=s[K(rs)];v=s[K(rt)]
        if op==0 and fn==35:s[K(rd)]=b.U(a-v)if isinstance(a,int)and isinstance(v,int)else('sub32',a,v)
        elif op==0 and fn==25:s[HI]=('umul_hi',a,v);s[LO]=('umul_lo',a,v)
        elif op==0 and fn==18:s[K(rd)]=s[LO]
        elif op==17 and rs==0:s[K(rt)]=s[F(rd)]
        elif op==17 and rs==20 and fn==32:
            value,previous=s[F(rd)],s[CSR];self.events.append(('CVT_S_W',value,previous));s[F(sa)]=('i32_to_f32',value,previous);s[CSR]=('CVT_FCSR',previous,value)
        elif op==32:s[K(rt)]=('sign_extend_8',self.load(b.add(a,b.imm(w)),1))
        elif op==3:s[K(31)]=ENTRY+4*self.pc+8
        else:return super().execute(w)
        s[K(0)]=0
    def helper(self,target):
        assert target==HELPER
        args=tuple(self.state[K(i)]for i in(4,5,6,7))+tuple(self.load(b.add(self.state[K(29)],off),4)for off in(16,20))
        effect=('opaque_helper',target,args,self.state[CSR],self.state[CC],self.state[HI],self.state[LO],tuple(self.writes))
        self.events.append(('CALL',target,args,self.state[CSR],self.state[CC],self.state[HI],self.state[LO],tuple(self.writes)))
        self.writes.append(effect)
        for k in CALL_WRITES:self.state[k]=('call_result',effect,k)
        for i in range(6):self.store(b.add(self.state[K(29)],4*i),('argument_home',effect,i),4)
b.Machine=Machine
def prove(original,raw):
    left,right=b.cfg(original),b.cfg(raw);assert left==right
    ol,rl=b.liveness(original,left),b.liveness(raw,right);count=0;coverage=set()
    for pc,ee in left.items():
        assert ol[pc]=={b.mapped(k,pc)for k in rl[pc]},('Live interface',pc)
        for nxt,indices,take in ee:
            a,c=Machine(pc,ol[pc]),Machine(pc,rl[pc],raw=True)
            for i in indices:
                a.pc=c.pc=i;a.execute(original[i]);c.execute(raw[i]);coverage.add(i)
            if original[pc]>>26==3:
                for machine,program in((a,original),(c,raw)):
                    target=((ENTRY+4*pc+4)&0xf0000000)|((program[pc]&0x3ffffff)<<2);machine.helper(target)
            assert a.events==c.events and a.writes==c.writes and a.predicate==c.predicate,('Ordered edge effects',pc,nxt)
            for key in b.OBS if nxt is None else ol[nxt]:
                rawkey=key if nxt is None else b.inverse(key,nxt)
                assert a.state[key]==c.state[rawkey],('Live result',pc,nxt,key,rawkey,a.state[key],c.state[rawkey])
            count+=1
    assert coverage==set(range(103)),sorted(set(range(103))-coverage)
    return dict(reachable_packets=len(left),universally_quantified_edges=count,CFG_words_covered=len(coverage),loop_back_edges=[(pc,nxt)for pc,ee in left.items()for nxt,_,_ in ee if nxt is not None and nxt<=pc])
def main():
    target_packet.prepare()
    original,raw,normalized=streams();adjusted=frame_only(raw);frame=frame_lemma(raw,adjusted);proof=prove(original,adjusted)
    # The pinned index has exactly one increment on every iteration path;
    # ordinary/likely delay semantics select the three exclusive increments.
    assert original[23]==0x00008825 and original[30]==0x24150019
    assert [i for i,w in enumerate(original)if w==0x26310001]==[37,40,88]
    assert original[89]==0x1635ffc8 and original[90]==0x2610032c
    controls=[]
    for label,index,mask in [('loop-bound',29,1),('actor-state-gate',36,1<<26),('actor-id-byte',38,1),('enabled-byte',41,1),('section-stride',30,1),('span-offset',64,2),('private-slot-load',73,4),('CVT-input',79,1<<11),('helper-coordinate-destination',87,1<<11),('helper-target',86,1)]:
        bad=list(adjusted);bad[index]^=mask
        try:prove(original,bad)
        except (AssertionError,IndexError,KeyError)as e:controls.append(dict(control=label,rejected=True,diagnostic=str(e)[:260]))
        else:raise AssertionError(('Ineffective role control',label,index))
    frame_controls=[]
    for label,index,mask in [('incorrect-frame-only',0,8),('wrong-private-slot',20,4),('incorrect-restore-SP',102,8)]:
        bad=list(adjusted);bad[index]^=mask
        try:frame_lemma(raw,bad)
        except AssertionError as e:frame_controls.append(dict(control=label,rejected=True,diagnostic=str(e)[:260]))
        else:raise AssertionError(('Ineffective frame control',label,index))
    q=dict(frame_relation=frame,role_bisimulation=proof,termination=dict(initial_index=0,bound=25,exclusive_increment_word_indices=[37,40,88],maximum_iterations=25,maximum_helper_calls=25,all_helper_preserved_counter=True),all_GPRs_FPRs_V0_F0_F1_FCSR_CC_HI_LO_equal_after_frame_relation=True,arbitrary_public_alias_histories=True,dead_inputs_independently_poisoned=True,effective_controls=controls,effective_frame_controls=frame_controls,original_normalized_literal_words_equal=True,raw_literal_physical_stack_fault_or_hardware_trap_parity_claimed=False,base_engine_sha256=BASE_SHA,source_installed=target_packet.installed(),matching_credit=0,proof_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (O/'role-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='frame_relation'}),flush=True)
if __name__=='__main__':main()
