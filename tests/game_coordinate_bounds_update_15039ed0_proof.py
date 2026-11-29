"""Closed connected CFG proof with functional public memory and exact FP order.

Public READ expressions retain the complete preceding write history, so public
pointer aliases are not assumed disjoint. Only the unexposed ABI private frame
is separate. One explicitly checked adjacent pair of nonvolatile reads from
the same bounds pointer at+8/+20 may commute without a store/FP/call between.
No scratch GPR/FPR or fault-EPC equality is claimed.
"""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from collections import deque
import hashlib,json,struct,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.experiments.game_coordinate_bounds_update_15039ed0_projection import project, branch, offset
from tools.tests.game_coordinate_bounds_update_15039ed0_reference import FN, PROVIDER, WRAPPER, LOOKUP
U=lambda n:n&0xffffffff

class NeedChoice(Exception):pass

def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if a==0:return b
    if b==0:return a
    if isinstance(a,int):a,b=b,a
    if isinstance(a,tuple)and a[0]=='+'and isinstance(a[-1],int)and isinstance(b,int):return add(a[1],U(a[-1]+b))
    return('+',a,b)
def sub(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a-b)
    if b==0:return a
    if a==b:return 0
    return('-',a,b)
def shift(a,n):return U(a<<n)if isinstance(a,int)else('<<32',a,n)
def equal(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return False
    return('eq',*sorted((a,b),key=repr))
def negate(p):return not p if isinstance(p,bool)else('not',p)

class Machine:
    def __init__(self,entry,bodies,choices,phase=0):
        self.h=0x1000000+phase;self.pc=entry;self.entry=entry;self.choices=choices;self.ci=0;self.predicates=[];self.visits=set();self.steps=0
        self.code={pc:w for address,words in bodies.items()for pc,w in zip(range(address,address+4*len(words),4),words)}
        self.r=[('initial-GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=self.h;self.r[31]=('root-return',)
        args=[('first',),('second',),('output-first',),('output-second',),('fallback-first',),('fallback-second',),('index',)]
        if entry==WRAPPER:args=[('mode',),*args]
        for i,v in enumerate(args[:4]):self.r[4+i]=v
        self.initial_r=self.r[:];self.memory={self.h+i:('initial-private',i)for i in range(-128,68,4)}
        for i,v in enumerate(args[4:],4):self.memory[self.h+4*i]=v
        self.f=[('initial-FPR',i)for i in range(32)];self.fcsr=('initial-FCSR',);self.condition=('initial-CC',);self.hi=('initial-HI',);self.lo=('initial-LO',)
        self.writes=[];self.events=[];self.calls=[]
    def private(self,p):return isinstance(p,int)and self.h-128<=p<self.h+68
    def load(self,p,tag=None):
        if self.private(p):assert p%4==0;value=self.memory[p]
        else:
            value=('READ32',tuple(self.writes),p)
        self.events.append(('R',p,4,value,tag));return value
    def store(self,p,value):
        if isinstance(value,int):value=U(value)
        if self.private(p):assert p%4==0;self.memory[p]=value
        else:self.writes.append((p,value))
        self.events.append(('W',p,4,value))
    def execute(self,pc):
        self.visits.add(pc);w=self.code[pc];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=offset(w)
        if w==0:pass
        elif op==9:self.r[rt]=add(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==0 and fn==0:self.r[rd]=shift(self.r[rt],fd)
        elif op==0 and fn==33:self.r[rd]=add(self.r[rs],self.r[rt])
        elif op==0 and fn==35:self.r[rd]=sub(self.r[rs],self.r[rt])
        elif op==0 and fn==37:
            assert self.r[rs]==0 or self.r[rt]==0
            self.r[rd]=self.r[rt]if self.r[rs]==0 else self.r[rs]
        elif op==35:self.r[rt]=self.load(add(self.r[rs],imm))
        elif op==43:self.store(add(self.r[rs],imm),self.r[rt])
        elif op==49:
            tag=('bounds-read',self.r[2],imm)if rs==2 and imm in(8,20)else None
            self.f[rt]=self.load(add(self.r[rs],imm),tag)
        elif op==57:self.store(add(self.r[rs],imm),self.f[rt])
        elif op==17 and rs==16 and fn==6:self.f[fd]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,1,60):
            a,b=self.f[rd],self.f[rt];self.events.append(('FP',fn,a,b));self.fcsr=('FCSR',self.fcsr,fn,a,b)
            if fn==60:self.condition=('LT',a,b)
            else:self.f[fd]=('FP32',fn,a,b)
        else:raise AssertionError(('Unsupported opcode',hex(pc),hex(w)))
        self.r[0]=0
    def choose(self,p):
        if isinstance(p,bool):return p
        self.predicates.append(p)
        if self.ci==len(self.choices):raise NeedChoice
        result=self.choices[self.ci];self.ci+=1;return result
    def call_args(self,n):return tuple(self.r[4:4+min(n,4)]+[self.memory[self.r[29]+4*i]for i in range(4,n)])
    def run(self):
        while self.pc is not None:
            self.steps+=1;assert self.steps<1024,'Unexpected cycle'
            pc=self.pc;w=self.code[pc];self.visits.add(pc);op,rs,rt=w>>26,w>>21&31,w>>16&31
            if branch(w):
                pred=self.condition if rt&1 else negate(self.condition)if op==17 else None
                if op!=17:
                    pred=equal(self.r[rs],self.r[rt]);pred=negate(pred)if op in(5,21)else pred
                take=self.choose(pred);likely=op in(20,21)or(op==17 and bool(rt&2))
                if take or not likely:self.execute(pc+4)
                self.pc=pc+4+4*offset(w)if take else pc+8
            elif op==3:
                target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=pc+8;self.execute(pc+4)
                assert target in(PROVIDER,LOOKUP)
                args=self.call_args(7 if target==PROVIDER else 2);self.calls.append((target,args));self.events.append(('CALL',target,args));self.pc=target
            elif op==0 and w&63==8:
                assert rs==31;target=self.r[31];self.execute(pc+4)
                if target==self.initial_r[31]:self.pc=None
                else:assert target in self.code;self.pc=target
            else:self.execute(pc);self.pc=pc+4
        assert self.ci==len(self.choices)
        return self

def canonical_events(events):
    result=[];i=0;swaps=0
    while i<len(events):
        a=events[i]
        if a[0]=='R'and i+1<len(events):
            b=events[i+1]
            if b[0]=='R'and a[4]and b[4]and a[4][:2]==b[4][:2]and {a[4][2],b[4][2]}=={8,20}:
                # Same stable bounds base, two distinct four-byte fields, no
                # intervening write/FP/call. Only this exact adjacent pair.
                assert a[1]!=b[1]and a[2]==b[2]==4
                pair=sorted((a,b),key=lambda e:e[4][2]);result.extend(e[:4]for e in pair)
                swaps+=int(a[4][2]==20);i+=2;continue
        result.append(a[:4]if a[0]=='R'else a);i+=1
    return result,swaps

def observation(m):
    events,swaps=canonical_events(m.events)
    return(events,m.memory,m.writes,m.calls,m.r[2],tuple(m.r[j]for j in(*range(16,24),26,27,28,29,30,31)),m.f[20:],m.fcsr,m.condition,m.hi,m.lo,m.predicates),swaps

def programs():
    original={address:list(struct.unpack('>'+str((out/(fn+'-original.bin')).stat().st_size//4)+'I',(out/(fn+'-original.bin')).read_bytes()))for address,fn in FN.items()}
    raw={LOOKUP:original[LOOKUP]};projected={LOOKUP:original[LOOKUP]}
    for address in(PROVIDER,WRAPPER):
        row=project(FN[address]);raw[address]=row['raw_words_bound'];projected[address]=row['projected']
    return original,raw,projected

def prove(original,other,entry,phase=0):
    pending=deque([[]]);cases=0;coverage=set();swaps=0
    while pending:
        choices=pending.popleft()
        try:a=Machine(entry,original,choices,phase).run()
        except NeedChoice:pending.extend([choices+[False],choices+[True]]);continue
        b=Machine(entry,other,choices,phase).run();left,n=observation(a);right,k=observation(b)
        assert left==right,('Structural mismatch',hex(entry),phase,choices,[(j,str(x)[:250],str(y)[:250])for j,(x,y)in enumerate(zip(left,right))if x!=y][:2])
        assert all(a.r[j]==a.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))
        cases+=1;coverage|=a.visits;swaps+=k
    return dict(terminal_cases=cases,original_covered_PCs=sorted(coverage),adjacent_nonvolatile_read_swaps=k if cases==1 else swaps)

def main():
    target_packet.prepare()
    original,raw,projected=programs();rows=[];coverage=set()
    for phase in(0,8):
        for entry in(PROVIDER,WRAPPER):
            for label,program in[('raw',raw),('projected',projected)]:
                row=prove(original,program,entry,phase);coverage|=set(row.pop('original_covered_PCs'));row.update(root=FN[entry],phase=phase,stream=label);rows.append(row)
    negative=[]
    variants=[]
    def changed(label,fn,index,value):
        program={k:list(v)for k,v in raw.items()};program[fn][index]=value;variants.append((label,program))
    changed('wrong-pointer-result',PROVIDER,145,0x00001025)
    changed('wrong-private-spill',PROVIDER,21,(raw[PROVIDER][21]&0xffff0000)|0x1c)
    changed('wrong-index-stride',PROVIDER,14,raw[PROVIDER][14]^(1<<6))
    changed('wrong-delay-home',PROVIDER,26,(raw[PROVIDER][26]&0xffff0000)|0x28)
    index=next(i for i,w in enumerate(raw[WRAPPER])if w>>26==17 and(w>>21&31)==16 and w&63==1)
    w=raw[WRAPPER][index];changed('reversed-FP-subtraction',WRAPPER,index,(w&~((31<<16)|(31<<11)))|((w>>16&31)<<11)|((w>>11&31)<<16))
    index=next(i for i,w in enumerate(raw[WRAPPER])if w>>26==57 and(w>>21&31)==3)
    changed('wrong-coordinate-output',WRAPPER,index,raw[WRAPPER][index]^4)
    for label,program in variants:
        try:
            for entry in(PROVIDER,WRAPPER):prove(original,program,entry)
        except AssertionError as error:negative.append(dict(control=label,rejected=True,diagnostic=str(error)[:500]))
        else:raise AssertionError(('Ineffective proof control',label))
    counts={FN[address]:len([pc for pc in coverage if address<=pc<address+4*len(words)])for address,words in original.items()}
    q=dict(rows=rows,total_terminal_pair_comparisons=sum(r['terminal_cases']for r in rows),
           original_CFG_covered_words=counts,effective_controls=negative,
           functional_public_memory_includes_arbitrary_alias_histories=True,
           exact_private_memory_call_arguments_pointer_return_preserved_ABI_and_FP_order=True,
           all_value_FCSR_and_masked_FP_operation_correspondence=True,
           allowed_reordering='Adjacent nonvolatile bounds+8/+20 reads with stable base and no intervening effects',
           private_frame_disjoint_scope=True,raw_literal_scratch_GPR_FPR_EPC_parity_claimed=False,
           proof_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (out/'pair-symbolic-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
