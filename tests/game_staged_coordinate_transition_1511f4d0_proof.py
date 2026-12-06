"""Parametric full-function proof for the coordinate-transition leaf.

Public memory is versioned and supports uncertain aliases. Private frame loads
must have a preceding store, and private addresses cannot escape. FP operations
are exact ordered uninterpreted instruction/environment functions. Integer
division is signed word division by the proved literal thirteen.
"""
from tools.experiments.game_staged_coordinate_transition_1511f4d0_match import *
from collections import deque
from tools.tests import game_staged_coordinate_transition_1511f4d0_symbolic as core
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
Rejected=core.Rejected
require=core.require
base_binary=core.binary
def mask_bound(v):
    if isinstance(v,int):return v&0xffffffff
    if isinstance(v,tuple):
        if v[0]=='READ':return(1<<(8*v[2]))-1
        if v[0]=='and':
            if isinstance(v[1],int):return v[1]
            if isinstance(v[2],int):return v[2]
        if v[0]in('slt','sltu'):return 1
    return 0xffffffff
def binary(op,a,b):
    if op=='sub'and b==0:return a
    if op=='sub'and a==b:return 0
    if op=='and':
        if isinstance(a,int):a,b=b,a
        if isinstance(b,int):
            b&=0xffffffff
            if b==0xffffffff or mask_bound(a)&~b==0:return a
            if isinstance(a,tuple)and a[0]=='and':
                if isinstance(a[1],int):return binary('and',a[2],a[1]&b)
                if isinstance(a[2],int):return binary('and',a[1],a[2]&b)
    return base_binary(op,a,b)
core.binary=binary
def different(a,n,b,k):
    if isinstance(a,tuple)and isinstance(b,tuple)and a[0]==b[0]=='address':
        if a[1]==b[1]:
            if not isinstance(a[2],int)or not isinstance(b[2],int):return False
            return a[2]+n<=b[2]or b[2]+k<=a[2]
        if a[1]=='frame'or b[1]=='frame':return True
    return False
def frame_address(v):
    if isinstance(v,tuple):return v[:2]==('address','frame')or any(frame_address(x)for x in v)
    return False
class Memory(core.Memory):
    def __init__(self,frame_size):super().__init__();self.frame_size=frame_size
    def load(self,a,n):
        if isinstance(a,tuple)and a[:2]==('address','frame'):
            require(-self.frame_size<=a[2]and a[2]+n<=0,('Private load outside owned frame',a,n));require(self.initialized(a[2],n),('Uninitialized private load',a,n));return super().load(a,n)
        relevant=[]
        for b,k,v in reversed(self.public_writes):
            if different(a,n,b,k):continue
            if a==b and n==k and not relevant:
                self.trace.append(('R',a,n,v));return v
            relevant.append((b,k,v))
        value=('READ',tuple(reversed(relevant)),n,a);self.trace.append(('R',a,n,value));return value
    def store(self,a,v,n):
        v=binary('and',v,(1<<(8*n))-1)
        if isinstance(a,tuple)and a[:2]==('address','frame'):
            require(-self.frame_size<=a[2]and a[2]+n<=0,('Private store outside owned frame',a,n));return super().store(a,v,n)
        require(not frame_address(v),('Private frame address escaped',a,v));return super().store(a,v,n)
class State(core.State):
    def __init__(self,frame):
        super().__init__();self.r[4]=core.addr('record');self.r[29]=core.addr('frame');self.memory=Memory(frame);self.initial_r=self.r[:];self.initial_f=self.f[:]
    def step(self,w,site=None,refs=None):
        if w>>26==0 and w&63==26:
            a,b=self.r[(w>>21)&31],self.r[(w>>16)&31];require(b==13,('Division denominator is not the recovered thirteen',site,b))
            if isinstance(a,int):
                q=(abs(core.S(a))//13)*(-1 if core.S(a)<0 else 1);self.lo=core.U(q);self.hi=core.U(core.S(a)-q*13)
            else:self.lo=('SIGNED-QUOTIENT',a,13);self.hi=('SIGNED-REMAINDER',a,13)
        else:super().step(w,site,refs)
class NeedChoice(Exception):pass
def invert(p):return not p if isinstance(p,bool)else p[1]if isinstance(p,tuple)and p[0]=='NOT'else('NOT',p)
def equal(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return a==b
    if isinstance(a,int):a,b=b,a
    if isinstance(b,int)and isinstance(a,tuple)and a[0]in('slt','sltu')and b in(0,1):return('LT',a[0],a[1],a[2])if b else invert(('LT',a[0],a[1],a[2]))
    if repr(a)>repr(b):a,b=b,a
    return('EQ',a,b)
def lt(a,b):
    if isinstance(a,int)and isinstance(b,int):return core.S(a)<core.S(b)
    return('LT','slt',a,b)
def predicate(s,w):
    op,rs,rt=w>>26,(w>>21)&31,(w>>16)&31;a,b=s.r[rs],s.r[rt]
    if op in(4,5,20,21):v=equal(a,b);return invert(v)if op in(5,21)else v
    if op in(6,22):return invert(lt(0,a))
    if op in(7,23):return lt(0,a)
    if op==1:return invert(lt(a,0))if rt&1 else lt(a,0)
    raise Rejected(('Unknown branch',hex(w)))
def choose(p,choices):
    if isinstance(p,bool):return p
    if p[0]=='NOT':return not choose(p[1],choices)
    if p not in choices:raise NeedChoice(p)
    return choices[p]
def execute(words,refs,choices):
    require(words[0]>>16==0x27bd,'Unexpected prologue');frame=(-words[0])&65535;s=State(frame);pc=0;visited=set();steps=0
    while pc is not None:
        steps+=1;require(steps<300,'A supposedly leaf finite routine did not terminate');require(0<=pc<len(words),('Outside complete body',pc));w=words[pc];op,rs,fn=w>>26,(w>>21)&31,w&63;visited.add(pc)
        if op in(1,4,5,6,7,20,21,22,23):
            take=choose(predicate(s,w),choices);likely=op in(20,21,22,23)or op==1 and ((w>>16)&31)in(2,3)
            if take or not likely:s.step(words[pc+1],pc+1,refs);visited.add(pc+1)
            pc=pc+1+(((w&65535)^32768)-32768)if take else pc+2
        elif op==0 and fn==8:
            require(rs==31 and s.r[31]==s.initial_r[31],'Return address changed');s.step(words[pc+1],pc+1,refs);visited.add(pc+1);pc=None
        elif op==0 and fn==13:raise Rejected(('Unexpected reachable division trap',pc))
        else:s.step(w,pc,refs);pc+=1
    require(all(s.r[k]==s.initial_r[k]for k in(*range(16,24),26,27,28,29,30,31)),'Saved GPR/SP/RA differs at return');require(s.f[20:]==s.initial_f[20:],'Saved FPR lifetime differs')
    return s,visited
def certify(raw,refs):
    b,rr=payload(O/'original-qualified-v12.o',FN);truth=tuple(bound_blob(b,rr,SYMBOLS));words=tuple(bound_blob(raw,refs,SYMBOLS));require(len(truth)==len(words)==166,'Wrong body length');require(sorted(x for v in refs.values()for x in v)==sorted(x for v in rr.values()for x in v),'Binding multiset changed')
    pending=deque([{}]);records=[];seen=[set(),set()]
    while pending:
        choices=pending.popleft();require(len(records)+len(pending)<4096,'Branch overapproximation did not close')
        try:a,av=execute(truth,rr,choices);z,zv=execute(words,refs,choices)
        except NeedChoice as ex:
            for value in(False,True):pending.append({**choices,ex.args[0]:value})
            continue
        pairs={'public_writes':(a.memory.public_writes,z.memory.public_writes),'ordered_FP_operations':(a.fp_trace,z.fp_trace),'FP_environment':(a.csr,z.csr),'HILO':((a.hi,a.lo),(z.hi,z.lo))}
        for label,(x,y)in pairs.items():require(x==y,(label,'Correspondence failed',len(records),len(choices),repr(x)[:900],repr(y)[:900]))
        seen[0]|=av;seen[1]|=zv;records.append(dict(predicates=len(choices),written_public_fields=len(a.memory.public_writes),FP_operations=len(a.fp_trace),observation_sha256=hashlib.sha256(repr(pairs).encode()).hexdigest()))
    require(seen[0]==set(range(166))-set([11, 105, 109, 110, 111, 123, 127, 128, 129, 143, 147, 148, 149]),'Original complete reachable-word coverage changed')
    require(seen[1]==set(range(166))-set([11, 105, 109, 110, 111, 124, 128, 129, 130, 142, 146, 147, 148]),'Raw complete reachable-word coverage changed')
    require(len(records)==32,'The complete leaf path partition changed')
    return dict(function=FN,raw_words=166,retail_words=166,raw_frame=(-words[0])&65535,retail_frame=40,terminal_symbolic_paths=len(records),all_word_values_and_FP_environments_parametric=True,uninterpreted_FP_instructions_and_operands_literal_order=True,all_private_reads_initialized=True,private_addresses_do_not_escape=True,fresh_private_frame_disjoint_from_public_objects=True,uncertain_public_aliases_retained_in_memory_versions=True,public_write_values_and_order_equal=True,saved_GPRs_SP_RA_FPRs_and_HILO_equal=True,raw_fault_and_private_frame_identity_claimed=False,raw_all_volatile_return_GPRs_identity_claimed=False,original_covered_words=sorted(seen[0]),raw_covered_words=sorted(seen[1]),paths=records,source_installed=False,matching_credit=0)
def main():
    report=json.loads((O/'candidate-v9-progress-extraction-order-report.json').read_bytes());b,r=payload(R/report['raw_object'],FN);row=certify(b,r);(O/'closed-progress-proof-v14.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('paths','original_covered_words','raw_covered_words')}),flush=True)
if __name__=='__main__':main()
