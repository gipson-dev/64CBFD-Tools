"""Symbolic complete-leaf execution under the inspected value/pointer ABI.

All inputs are independent terms, including incoming saved registers and FP
environment. Live valid stack storage is disjoint from globals/public objects.
Helpers may change public memory, argument homes, pointed outputs and volatile
registers, but cannot inspect unpassed saved-register/return-address bytes.
Raw interrupted prefixes, physical fault addresses and hardware traps are out
of scope. The separately compared normalized stream is literally retail.
"""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_corner_quad_1506e2cc_programs import streams, ENTRY, MATRIX, PARTICLES, SYMBOLS
U=lambda n:n&0xffffffff
imm=lambda w:((w&65535)^32768)-32768
SP=0x70000000
def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if b==0:return a
    if isinstance(a,tuple)and a[0]=='add'and isinstance(a[2],int):return add(a[1],U(a[2]+b))
    return('add',a,b)

class Machine:
    def __init__(self,words,gate):
        self.words=words;self.gate=gate;self.r=[('incoming-GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=SP
        self.f=[('incoming-FPR',i)for i in range(32)];self.csr=('incoming-FCSR',);self.hi=('incoming-HI',);self.lo=('incoming-LO',)
        self.stack={};self.heap=('incoming-public-memory',);self.calls=[];self.events=[];self.coverage=set();self.pc=0;self.matrix_count=0
    def load(self,p):
        if isinstance(p,int)and SP-208<=p<SP+40:return self.stack.get(p,('incoming-stack-word',p-SP))
        return('public-read',self.heap,p)
    def store(self,p,v):
        assert isinstance(p,int)and SP-208<=p<SP+40,('Own store outside private frame',p)
        self.stack[p]=v
    def execute(self,i):
        self.coverage.add(i);w=self.words[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt];p=add(a,imm(w))
        if w==0:pass
        elif op==9:self.r[rt]=p
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==0 and fn==37:
            assert a==0 or b==0;self.r[rd]=a if b==0 else b
        elif op==35:self.r[rt]=self.load(p)
        elif op==43:self.store(p,b)
        elif op==49:self.f[rt]=self.load(p)
        elif op==57:self.store(p,self.f[rt])
        elif op==61:
            # o32 FR=0 pair representation, exactly as the qualified oracle.
            self.store(p,self.f[rt+1]);self.store(add(p,4),self.f[rt])
        elif op==53:self.f[rt+1]=self.load(p);self.f[rt]=self.load(add(p,4))
        elif op==17 and rs==4:self.f[rd]=b
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in(2,7):
            left,right=self.f[rd],self.f[rt]
            event=('ordered-FP',fn,left)if fn==7 else('ordered-FP',fn,left,right,self.csr)
            self.events.append(event);self.f[fd]=('FP-result',event)
            if fn!=7:self.csr=('FP-status',event)
        else:raise AssertionError(('Unsupported symbolic opcode',i,hex(w)))
        self.r[0]=0
    def helper(self,target):
        assert target in(MATRIX,PARTICLES)
        n=7 if target==MATRIX else 10
        args=tuple(self.r[4:8])+tuple(self.load(self.r[29]+4*i)for i in range(4,n))
        quad=tuple(self.load(args[0]+4*i)for i in range(12))if target==PARTICLES else()
        event=('ABI-call',target,args,quad,self.heap,self.csr,self.hi,self.lo)
        self.events.append(event);self.calls.append((target,args,quad))
        self.heap=('callback-public-memory',event)
        for i in range(4):self.store(self.r[29]+4*i,('callback-home',event,i))
        if target==MATRIX:
            self.matrix_count+=1
            for i,p in enumerate(args[4:]):self.store(p,('matrix-output',event,i))
        else:
            for i in range(12):self.store(args[0]+4*i,('particle-pointed-word',event,i))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('ABI-volatile-GPR',event,i)
        for i in range(20):self.f[i]=('ABI-volatile-FPR',event,i)
        self.csr=('ABI-FCSR',event);self.hi=('ABI-HI',event);self.lo=('ABI-LO',event)
    def run(self):
        for count in range(1000):
            i=self.pc;w=self.words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
            if op in(4,5,20,21):
                self.coverage.add(i);a,b=self.r[rs],self.r[rt]
                if rs==14 and rt==0:take=not self.gate;assert b==0
                else:
                    assert isinstance(a,int)and isinstance(b,int),('Unknown loop predicate',i,a,b)
                    take=(a==b)if op in(4,20)else(a!=b)
                if take or op in(4,5):self.execute(i+1)
                self.pc=i+1+imm(w)if take else i+2
            elif op==3:
                self.coverage.add(i);self.r[31]=ENTRY+i*4+8;self.execute(i+1)
                self.helper(((ENTRY+i*4+4)&0xf0000000)|((w&0x3ffffff)<<2));self.pc=i+2
            elif op==0 and fn==8:
                self.coverage.add(i);answer=self.r[rs];self.execute(i+1);assert answer==('incoming-GPR',31)
                return self
            else:self.execute(i);self.pc+=1
        raise AssertionError('Nonterminating symbolic loop')
    def observation(self):return(self.r,self.f,self.csr,self.hi,self.lo,self.stack,self.heap,self.events,self.calls)

def prove(a,b):
    coverage=[set(),set()];rows=[]
    for gate in(False,True):
        x,y=Machine(a,gate).run(),Machine(b,gate).run()
        for label,left,right in zip(('GPR','FPR','FCSR','HI','LO','physical own stack','public memory','ordered effects','helper arguments'),x.observation(),y.observation()):
            assert left==right,('Symbolic mismatch',gate,label)
        assert x.matrix_count==y.matrix_count==(4 if gate else 0)
        coverage[0]|=x.coverage;coverage[1]|=y.coverage
        rows.append(dict(gate=gate,matrix_calls=x.matrix_count,particle_calls=sum(t==PARTICLES for t,_,_ in x.calls),same_complete_final_registers_and_stack=True))
    assert coverage==[set(range(len(a))),set(range(len(b)))],('Coverage',coverage)
    return rows

def main():
    target_packet.prepare()
    original,raw,norm=streams();rows=prove(original,raw);assert norm==original
    controls=[]
    for label,i,mask in [('quad-base',4,4),('bound-register-cycle',47,1<<16),('save-old-register',8,1<<16),('global-base',5,4),('final-scale-operand',75,1<<16),('matrix-output-home',28,4),('matrix-target',41,1),('last-bound',66,1<<16)]:
        bad=list(raw);bad[i]^=mask
        try:prove(original,bad)
        except (AssertionError,IndexError,TypeError)as e:controls.append(dict(control=label,rejected=True,diagnostic=str(e)[:160]))
        else:raise AssertionError(('Ineffective control',label))
    q=dict(complete_symbolic_paths=rows,all104_original_and105_raw_words_covered=True,same208_byte_physical_frame=True,
      arbitrary_initial_register_and_FP_environment_terms=True,ordered_FP_operands_and_environment_equal=True,
      common_callbacks_havoc_public_memory_outputs_homes_volatile_registers_and_FP_environment=True,
      helper_value_and_pointed_storage_ABI_scope=True,raw_interrupted_prefixes_faults_and_unpassed_callee_private_storage_parity_claimed=False,
      original_normalized_literal_words_equal=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'semantic-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
