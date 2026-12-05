"""Loop-free raw/source correspondence, functional memory, arbitrary ABI effects.

FP add/multiply are modeled as commutative masked binary32 operations. This
qualifies the finite arithmetic contract; it does not equate hardware NaN
payload choice or raw instruction-fault states. Literal normalized words are
qualified separately. The unpassed frame is private; public pointers may alias.
"""
from collections import deque
from pathlib import Path
import hashlib,json,math,struct,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.experiments import game_matrix_position_query_15037698_match as p
U=lambda x:x&0xffffffff
signed16=lambda x:((x&65535)^32768)-32768
class NeedChoice(Exception):pass
def parts(x):
    if isinstance(x,int):return {},U(x)
    if isinstance(x,tuple)and x and x[0]=='A':return dict(x[1]),x[2]
    return {x:1},0
def linear(a,b=0,factor=1):
    aa,ac=parts(a);bb,bc=parts(b)
    for atom,n in bb.items():aa[atom]=U(aa.get(atom,0)+factor*n)
    aa={k:v for k,v in aa.items()if v};c=U(ac+factor*bc)
    if not aa:return c
    if not c and len(aa)==1 and next(iter(aa.values()))==1:return next(iter(aa))
    return ('A',tuple(sorted(aa.items(),key=lambda r:repr(r[0]))),c)
def scale(a,n):return linear(0,a,n)
def eq(a,b):
    if a==b:return True
    delta=linear(a,b,-1);terms,const=parts(delta)
    if not terms:return False
    modulus=math.gcd(1<<32,*terms.values())
    if const%modulus:return False
    return ('EQ',*sorted((a,b),key=repr))
def inverse(v):
    if isinstance(v,bool):return not v
    if v[0]=='NOT':return v[1]
    return ('NOT',v)
def ite(cond,a,b):
    if cond is True:return a
    if cond is False:return b
    return a if a==b else ('ITE',cond,a,b)
def fpnode(fn,args,env):
    if fn in(0,2):args=tuple(sorted(args,key=repr))
    return ('FP32',fn,args,env),args
class Machine:
    def __init__(self,words,choices,phase=0):
        self.code=words;self.i=0;self.choices=choices;self.visits=set();self.steps=0;self.h=0x1000000+phase
        self.r=[('GPR',j)for j in range(32)];self.r[0]=0;self.r[29]=self.h;self.r[31]=('ROOT_RETURN',)
        self.r[4:8]=[('actor',),('source-index',),('basis-index',),('x',)]
        self.initial_r=self.r[:];self.f=[('FPR',j)for j in range(32)];self.initial_f=self.f[:]
        self.private={self.h+at:('STACK',at)for at in range(-104,0,4)}
        self.homes={self.h+at:('ARG',at)for at in range(0,40,4)}
        self.homes[self.h+16]=('y',);self.homes[self.h+20]=('z',);self.homes[self.h+24]=('output',);self.homes[self.h+28]=('limit',);self.homes[self.h+32]=('bypass',);self.homes[self.h+36]=('mode',)
        self.history=[];self.reads=[];self.fp_events=[];self.calls=[];self.fcsr=('FCSR',);self.cc=('CC',);self.hi=('HI',);self.lo=('LO',)
    def is_private(self,address):return isinstance(address,int)and self.h-104<=address<self.h
    def public_read(self,address,history=None):
        history=self.history if history is None else history
        for at in range(len(history)-1,-1,-1):
            event=history[at]
            if event[0]=='CALL_EFFECT':return ('READ_AFTER_CALL',event[1],address)
            _,dest,value=event;condition=eq(address,dest)
            if condition is True:return value
            if condition is False:continue
            return ite(condition,value,self.public_read(address,history[:at]))
        return self.homes.get(address,('MEMORY',address))
    def load(self,address):
        assert not isinstance(address,int)or address%4==0
        result=self.private[address]if self.is_private(address)else self.public_read(address)
        self.reads.append((address,result));return result
    def store(self,address,value):
        assert not isinstance(address,int)or address%4==0
        if self.is_private(address):self.private[address]=value
        else:self.history.append(('W',address,value))
    def choose(self,predicate):
        if isinstance(predicate,bool):return predicate
        if predicate[0]=='NOT':return not self.choose(predicate[1])
        if predicate not in self.choices:raise NeedChoice(predicate)
        return self.choices[predicate]
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=signed16(w)
        if not w:pass
        elif op==9:self.r[rt]=linear(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==0 and fn==0:self.r[rd]=scale(self.r[rt],1<<(w>>6&31))
        elif op==0 and fn in(33,35):self.r[rd]=linear(self.r[rs],self.r[rt],1 if fn==33 else-1)
        elif op==0 and fn==37:
            assert self.r[rs]==0 or self.r[rt]==0;self.r[rd]=self.r[rt]if self.r[rs]==0 else self.r[rs]
        elif op==35:self.r[rt]=self.load(linear(self.r[rs],imm))
        elif op==43:self.store(linear(self.r[rs],imm),self.r[rt])
        elif op==49:self.f[rt]=self.load(linear(self.r[rs],imm))
        elif op==57:self.store(linear(self.r[rs],imm),self.f[rt])
        elif op==17 and rs==4:self.f[rd]=self.r[rt]
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,1,2,7,60):
            args=(self.f[rd],)if fn==7 else(self.f[rd],self.f[rt]);result,args=fpnode(fn,args,self.fcsr)
            self.fp_events.append((fn,args,self.fcsr))
            if fn==60:self.cc=('LT',args,self.fcsr)
            else:self.f[fd]=result
            if fn!=7:self.fcsr=('FP_FCSR',self.fcsr,fn,args)
        else:raise AssertionError(('Unsupported instruction',i,hex(w)))
        self.r[0]=0
    def helper(self,target):
        assert target==0x15038468
        args=tuple(self.r[4:8])+tuple(self.load(self.r[29]+at)for at in(16,20))
        assert args[:2]==(self.h-104+0x38,self.h-104+0x34)
        # The full incoming private image agrees at this common interface.
        signature=(target,args,self.fcsr,self.cc,tuple(self.history),tuple(sorted(self.private.items())))
        self.calls.append(signature);effect=('HELPER',signature)
        self.history.append(('CALL_EFFECT',effect))
        for at in (0,4,8,12,16,20):self.private[self.r[29]+at]=('ABI_HOME',effect,at)
        for at in range(0x34,0x60,4):self.private[self.r[29]+at]=('EXPOSED_WORK',effect,at)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=('CALL_GPR',effect,j)
        for j in range(20):self.f[j]=('CALL_FPR',effect,j)
        self.fcsr=('CALL_FCSR',effect);self.cc=('CALL_CC',effect);self.hi=('CALL_HI',effect);self.lo=('CALL_LO',effect)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<180
            i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(4,5,20,21)or op==17 and rs==8:
                if op==17:predicate=self.cc if rt&1 else inverse(self.cc);likely=bool(rt&2)
                else:predicate=eq(self.r[rs],self.r[rt]);predicate=inverse(predicate)if op in(5,21)else predicate;likely=op in(20,21)
                take=self.choose(predicate)
                if take or not likely:self.execute(i+1)
                self.i=i+1+signed16(w)if take else i+2
            elif op==3:
                target=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(target);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        return self
    def observation(self):
        saved=tuple(self.r[j]for j in(*range(16,24),26,27,28,29,30,31))
        return self.private,self.history,self.calls,self.r[2],saved,self.f[20:],self.fcsr,self.cc,self.hi,self.lo,self.fp_events
def prove(original,raw):
    terminal=0;coverage=[set(),set()];records=[]
    for phase in(0,8):
        pending=deque([{}])
        while pending:
            choices=pending.popleft()
            try:a=Machine(original,choices,phase).run()
            except NeedChoice as e:
                for v in(False,True):pending.append({**choices,e.args[0]:v})
                continue
            try:b=Machine(raw,choices,phase).run()
            except NeedChoice as e:raise AssertionError(('Raw needs a different predicate',repr(e.args[0])[:120]))
            aa,bb=a.observation(),b.observation()
            if aa!=bb:
                fields=('private','public-history','calls','result','saved-GPR','preserved-FPR','FCSR','CC','HI','LO','FP-events')
                different=[fields[j]for j,(x,y)in enumerate(zip(aa,bb))if x!=y]
                detail={fields[j]:(repr(x)[:180],repr(y)[:180])for j,(x,y)in enumerate(zip(aa,bb))if x!=y}
                raise AssertionError(('Source correspondence',phase,len(choices),different,detail))
            terminal+=1;coverage[0]|=a.visits;coverage[1]|=b.visits;records.append(dict(phase=phase,predicates=len(choices),original_steps=a.steps,raw_steps=b.steps))
    assert all(seen==set(range(122))for seen in coverage)
    return terminal,records
def main():
    label='selected';obj=O/(label+'-make/src/game/generated_64120.c.o.compact');blob,refs=p.payload(obj,p.FN)
    original=struct.unpack('>122I',(O/'original-target.bin').read_bytes());raw=p.bound_blob(blob,refs,p.SYMBOLS)
    paths,records=prove(original,raw)
    row=dict(candidate=label,terminal_paths=paths,records=records,all_original_and_raw_122_words_covered=True,arbitrary_public_aliases_functional_memory=True,all_private_frame_words_and_public_history_equal=True,all_six_helper_words_and_full_private_call_image_equal=True,common_helper_with_arbitrary_public_and_exposed_workspace_ABI_effects=True,return_and_preserved_registers_and_modeled_FP_status_equal=True,finite_commutative_masked_FP_contract=True,raw_hardware_NaN_payload_or_trap_or_fault_PC_or_scratch_register_identity_claimed=False,source_installed=False,matching_credit=0)
    (O/'closed-source-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
