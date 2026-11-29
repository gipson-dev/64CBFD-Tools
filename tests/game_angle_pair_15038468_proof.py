"""Whole-leaf symbolic correspondence with functional aliases and opaque calls.

Every ordered arithmetic/comparison is an uninterpreted binary32 operation with
its FCSR transition retained. Public reads include the entire prior write/call
history; pointer variables are not assumed mutually disjoint. Only the unpassed
callee frame is private. Explicit parameter-home aliases are checked separately.
The actual helper instructions are not executed: the identical pre-call prefix
and arbitrary matched ABI effects qualify a common unchanged helper boundary.
"""
from collections import deque
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import hashlib,json,sys
O=target_packet.OUT
from tools.experiments.game_angle_pair_15038468_programs import ENTRY, COEFFICIENT, ANGLE, streams
U=lambda x:x&0xffffffff
signed16=lambda x:((x&65535)^32768)-32768
class NeedChoice(Exception):pass
def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if b==0:return a
    if a==0:return b
    return ('add32',a,b)
def equal(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return False
    return ('eq',*sorted((a,b),key=repr))
def negate(p):return not p if isinstance(p,bool)else('not',p)
class Machine:
    def __init__(self,words,choices,phase=0,alias=0):
        self.code=words;self.i=0;self.choices=choices;self.ci=0;self.predicates=[];self.visits=set();self.steps=0
        self.h=0x1000000+phase;self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=self.h;self.r[31]=('ROOT_RETURN',)
        first,second=(('first',),('second',))
        if alias==1:first=COEFFICIENT
        elif alias==2:second=COEFFICIENT
        elif alias==3:first=second=COEFFICIENT
        elif alias==4:first=self.h+16
        elif alias==5:second=self.h+20
        elif alias==6:first=second=self.h+16
        elif alias==7:first=self.h;second=self.h+4
        elif alias==8:first=self.h+20;second=self.h+16
        self.r[4:8]=[first,second,('x',),('y',)]
        self.f=[('FPR',i)for i in range(32)];self.initial_r=self.r[:];self.initial_f=self.f[:]
        self.private_memory={self.h+i:('STACK',i)for i in range(-56,0,4)}
        self.public_parameter_homes={self.h+16:('z',),self.h+20:('mode',)}
        self.history=[];self.events=[];self.calls=[];self.fcsr=('FCSR',);self.cc=('CC',);self.hi=('HI',);self.lo=('LO',)
    def private(self,p):return isinstance(p,int)and self.h-56<=p<self.h
    def load(self,p):
        if self.private(p):assert p%4==0;value=self.private_memory[p]
        elif not self.history and isinstance(p,int)and p in self.public_parameter_homes:value=self.public_parameter_homes[p]
        else:value=('READ32',tuple(self.history),p)
        self.events.append(('R',p,4,value));return value
    def store(self,p,value):
        if self.private(p):assert p%4==0;self.private_memory[p]=value
        else:self.history.append(('WRITE32',p,value))
        self.events.append(('W',p,4,value))
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=signed16(w)
        if w==0:pass
        elif op==9:self.r[rt]=add(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==0 and fn in (33,37):
            assert self.r[rs]==0 or self.r[rt]==0
            self.r[fs]=self.r[rt]if self.r[rs]==0 else self.r[rs]
        elif op==35:self.r[rt]=self.load(add(self.r[rs],imm))
        elif op==43:self.store(add(self.r[rs],imm),self.r[rt])
        elif op==49:self.f[rt]=self.load(add(self.r[rs],imm))
        elif op==57:self.store(add(self.r[rs],imm),self.f[rt])
        elif op in (53,61):
            p=add(self.r[rs],imm);assert isinstance(p,int)and p%8==0 and rt%2==0 and self.private(p)and self.private(p+4)
            # Match the existing qualified big-endian O32 paired-register
            # oracle: odd register is the high memory word, even the low word.
            if op==61:
                high,low=self.f[rt+1],self.f[rt]
                self.private_memory[p]=high;self.private_memory[p+4]=low
                self.events.append(('W',p,8,(high,low)))
            else:
                high,low=self.private_memory[p],self.private_memory[p+4]
                self.f[rt+1],self.f[rt]=high,low
                self.events.append(('R',p,8,(high,low)))
        elif op==17 and rs==4:self.f[fs]=self.r[rt]
        elif op==17 and rs==0:self.r[rt]=self.f[fs]
        elif op==17 and rs==16 and fn==6:self.f[fd]=self.f[fs]
        elif op==17 and rs==16 and fn in (0,1,2,4,7,60):
            args=(self.f[fs],)if fn in (4,7)else(self.f[fs],self.f[rt])
            previous=self.fcsr
            self.events.append(('FP',fn,args,previous));self.fcsr=('FP_FCSR',previous,fn,args)
            if fn==60:self.cc=('LT32',args,previous)
            else:self.f[fd]=('FP32',fn,args,previous)
        else:raise AssertionError(('Unsupported opcode',i,hex(w)))
        self.r[0]=0
    def choose(self,p):
        if isinstance(p,bool):return p
        self.predicates.append(p)
        if self.ci==len(self.choices):raise NeedChoice
        v=self.choices[self.ci];self.ci+=1;return v
    def helper(self,target):
        assert target==ANGLE
        ordinal=len(self.calls);args=tuple(self.f[i]for i in (12,14))
        self.calls.append((target,args))
        # Complete physical call-boundary state agrees because all call words
        # and their incoming prefixes are identical in the two streams.
        self.events.append(('CALL',target,args,self.fcsr,self.cc,tuple(self.r),tuple(self.f),tuple(self.history)))
        state=('OPAQUE_EFFECT',target,ordinal,args,self.fcsr,tuple(self.history))
        self.history.append(state)
        for j in range(4):self.private_memory[self.r[29]+4*j]=('ABI_HOME',ordinal,j)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=('CALL_GPR',ordinal,j)
        for j in range(20):self.f[j]=('CALL_FPR',ordinal,j)
        self.f[0]=('CALL_RESULT',state);self.fcsr=('CALL_FCSR',state);self.cc=('CALL_CC',state)
        self.hi=('CALL_HI',ordinal);self.lo=('CALL_LO',ordinal)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<256,'Unexpected loop'
            i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op==4 or(op==17 and rs==8):
                pred=equal(self.r[rs],self.r[rt])if op==4 else self.cc if rt&1 else negate(self.cc)
                take=self.choose(pred);likely=op==17 and bool(rt&2)
                if take or not likely:self.execute(i+1)
                self.i=i+1+signed16(w)if take else i+2
            elif op==3:
                target=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)
                self.r[31]=ENTRY+4*i+8;self.execute(i+1);self.helper(target);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31]
                self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert self.ci==len(self.choices)
        return self
    def observation(self,full_fpr=False):
        return(self.events,self.private_memory,self.history,self.calls,self.r,self.f[:2],self.f if full_fpr else self.f[20:],self.fcsr,self.cc,self.hi,self.lo,self.predicates)
def first_difference(a,b,path=()):
    if a==b:return None
    if isinstance(a,(tuple,list))and isinstance(b,type(a))and len(a)==len(b):
        return next(first_difference(x,y,path+(i,))for i,(x,y)in enumerate(zip(a,b))if x!=y)
    if isinstance(a,dict)and isinstance(b,dict)and a.keys()==b.keys():
        return next(first_difference(a[k],b[k],path+(k,))for k in a if a[k]!=b[k])
    return dict(path=path,original=repr(a)[:200],other=repr(b)[:200])
def prove(original,other,phase=0,alias=0,full_fpr=False):
    pending=deque([[]]);terminal=0;coverage=set()
    while pending:
        choices=pending.popleft()
        try:a=Machine(original,choices,phase,alias).run()
        except NeedChoice:pending.extend([choices+[False],choices+[True]]);continue
        b=Machine(other,choices,phase,alias).run();x,y=a.observation(full_fpr),b.observation(full_fpr)
        assert x==y,('Structural mismatch',phase,alias,choices,first_difference(x,y))
        assert all(a.r[i]==a.initial_r[i]for i in (*range(16,24),26,27,28,29,30,31))and a.f[20:]==a.initial_f[20:]
        terminal+=1;coverage|=a.visits
    return terminal,coverage
def main():
    target_packet.prepare()
    original,raw,projected=streams();records=[];coverage=set()
    for phase in (0,8):
        for alias in range(9):
            for label,words in [('raw',raw),('normalized',projected)]:
                n,visits=prove(original,words,phase,alias,label=='normalized');coverage|=visits
                records.append(dict(phase=phase,alias=alias,stream=label,terminal_paths=n))
    controls=[]
    mutations=[('invalid-mode-delay-constant',24,raw[24]^0x334),('coefficient-address',75,raw[75]^4),('scale-operand',78,raw[78]^(1<<16)),('second-output',82,raw[82]^4),('wrap-subtraction-order',90,(raw[90]&~((31<<16)|(31<<11)))|((raw[90]>>16&31)<<11)|((raw[90]>>11&31)<<16)),('mode-home',9,raw[9]^4),('first-call-x',3,raw[3]^(1<<16)),('saved-FPR-image',105,raw[105]^8),('lost-branch-likely-annulment',86,raw[86]&~(2<<16))]
    for label,index,value in mutations:
        changed=list(raw);changed[index]=value
        try:prove(original,changed)
        except AssertionError as error:controls.append(dict(control=label,rejected=True,diagnostic=str(error)[:400]))
        else:raise AssertionError(('Ineffective proof control',label))
    assert coverage==set(range(110)),sorted(set(range(110))-coverage)
    row=dict(terminal_path_comparisons=sum(v['terminal_paths']for v in records),runs=records,all110_reachable_words_covered=True,private_frame_bytes=56,arbitrary_public_pointer_aliases_from_full_write_history=True,explicit_coefficient_and_parameter_home_alias_classes=8,opaque_common_helper_calls_with_arbitrary_ABI_effects=True,all_calls_precede_the_changed_region=True,all_GPRs_and_preserved_FPRs_and_FCSR_CC_HI_LO_equal=True,all_V0_F0_F1_machine_return_channels_preserved=True,FP_results_depend_on_incoming_FCSR=True,branch_likely_fallthrough_delay_annulment_explicit=True,ordered_memory_and_FP_operations_equal=True,normalized_complete_FPR_state_equal=True,raw_scratch_FPR_or_hardware_trap_parity_claimed=False,effective_controls=controls,proof_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
