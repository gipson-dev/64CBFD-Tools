"""Complete symbolic original/raw execution with common arbitrary ABI callbacks.

Known finite negations of the source constant270 are exact and repeated status
updates are idempotent. Both preserve-status and clear-current-cause models are
checked. This does not assert identical raw NEG counts or interrupted prefixes.
"""
from dataclasses import dataclass
import json,struct
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests import game_actor_corner_quad_1506e2cc_proof as base
ENTRY,MATRIX,BURST,PARTICLES=p.ENTRY,0x150a7960,0x151875e0,0x151700d8
SP=base.SP
@dataclass(frozen=True)
class Term:
    id:int
nodes={}
def term(value):
    if not isinstance(value,tuple):return value
    key=tuple(term(x)for x in value)
    if key not in nodes:nodes[key]=Term(len(nodes))
    return nodes[key]

class Machine(base.Machine):
    def __init__(self,words,gate,neg_status):
        super().__init__(words,gate);self.neg_status=neg_status;self.negations=0;self.exposed_outputs=()
    def load(self,address):
        if isinstance(address,int)and SP-224<=address<SP+40:return self.stack.get(address,('incoming-stack-word',address-SP))
        return term(('public-read',self.heap,address))
    def store(self,address,value):
        assert isinstance(address,int)and SP-224<=address<SP+40,('Own store outside frame',address)
        self.stack[address]=value
    def execute(self,index):
        word=self.words[index];op,fmt,fs,fd,fn=word>>26,word>>21&31,word>>11&31,word>>6&31,word&63
        if op==17 and fmt==16 and fn==7:
            self.coverage.add(index);assert self.f[fs]==0x43870000,('NEG operand is not the source finite extent',index,self.f[fs]);self.f[fd]=0xc3870000;self.negations+=1
            if self.neg_status=='clear-current-cause'and not(isinstance(self.csr,tuple)and self.csr[0]=='finite-exact-neg-clear-cause'):self.csr=('finite-exact-neg-clear-cause',self.csr)
            return
        super().execute(index)
    def helper(self,target):
        assert target in(MATRIX,BURST,PARTICLES)
        count=7 if target==MATRIX else 8 if target==BURST else 10
        args=tuple(self.r[4:8])+tuple(self.load(self.r[29]+4*i)for i in range(4,count))
        if target==BURST:args=(self.f[12],self.f[14],*args[2:])
        quad=tuple(self.load(args[0]+4*i)for i in range(12))if target==PARTICLES else()
        event=term(('ABI-call',target,args,quad,self.heap,self.csr,self.hi,self.lo));self.events.append(event);self.calls.append((target,args,quad));self.heap=term(('callback-public-memory',event))
        for i in range(4):self.store(self.r[29]+4*i,term(('callback-home',event,i)))
        if target==MATRIX:
            self.matrix_count+=1;self.exposed_outputs=args[4:]
            for i,address in enumerate(self.exposed_outputs):self.store(address,term(('matrix-output',event,i)))
        elif target==BURST:
            for i,address in enumerate(self.exposed_outputs):self.store(address,term(('retained-matrix-output-mutation',event,i)))
        else:
            for i in range(12):self.store(args[0]+4*i,term(('particle-pointed-word',event,i)))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=term(('ABI-volatile-GPR',event,i))
        for i in range(20):self.f[i]=term(('ABI-volatile-FPR',event,i))
        self.csr=term(('ABI-FCSR',event));self.hi=term(('ABI-HI',event));self.lo=term(('ABI-LO',event))
    def run(self):
        for _ in range(1000):
            i=self.pc;w=self.words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
            if op in(4,5,20,21):
                self.coverage.add(i);a,b=self.r[rs],self.r[rt]
                if rs==14 and rt==0:take=not self.gate;assert b==0
                else:
                    assert isinstance(a,int)and isinstance(b,int),('Unknown loop predicate',i,a,b)
                    take=(a==b)if op in(4,20)else(a!=b)
                if take or op in(4,5):self.execute(i+1)
                self.pc=i+1+base.imm(w)if take else i+2
            elif op==3:
                self.coverage.add(i);self.r[31]=ENTRY+4*i+8;self.execute(i+1);self.helper(((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2));self.pc=i+2
            elif op==0 and fn==8:
                self.coverage.add(i);answer=self.r[rs];self.execute(i+1);assert answer==('incoming-GPR',31);return self
            else:self.execute(i);self.pc+=1
        raise AssertionError('Nonterminating symbolic loop')

def raw_words(label):
    record=json.loads((p.O/(label+'-report.json')).read_bytes());path=p.R/record['raw_object'];assert p.sha(path)==record['raw_owner_sha256']and p.sha(p.O/(label+'-source.c'))==record['source_sha256']
    blob,refs=p.payload(path,p.FN);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};return p.bound_blob(blob,refs,symbols)
def prove(original,raw):
    coverage=[set(),set()];rows=[]
    for status in('preserve','clear-current-cause'):
        for gate in(False,True):
            a,b=[Machine(words,gate,status).run()for words in(original,raw)]
            for label,left,right in zip(('GPR','FPR','FCSR','HI','LO','physical own stack','public heap','ordered callback effects','helper arguments'),a.observation(),b.observation()):assert left==right,('Symbolic mismatch',status,gate,label)
            assert a.matrix_count==b.matrix_count==(4 if gate else 0)
            assert sum(t==BURST for t,_,_ in a.calls)==sum(t==BURST for t,_,_ in b.calls)==(4 if gate else 0)
            coverage[0]|=a.coverage;coverage[1]|=b.coverage;rows.append(dict(status_model=status,gate=gate,original_known_finite_NEGs=a.negations,raw_known_finite_NEGs=b.negations,all_observable_terms_equal=True))
    assert coverage==[set(range(len(original))),set(range(len(raw)))],('Coverage',coverage)
    return rows
def main():
    original=list(struct.unpack('>120I',(p.O/'original-target.bin').read_bytes()));rows=[]
    for label in('selected',):
        row=dict(label=label,paths=prove(original,raw_words(label)),source_installed=False,matching_credit=0);rows.append(row);print(json.dumps(row),flush=True)
    (p.O/'raw-symbolic-screen.json').write_text(json.dumps(dict(variants=rows,complete_physical_224_byte_frame=True,arbitrary_initial_registers_public_memory_and_callback_FP_status=True,callbacks_may_mutate_prior_escaped_matrix_outputs=True,finite_NEG_270_deduplication_explicitly_proved=True,raw_access_prefix_or_hardware_exception_parity_not_claimed=True,source_installed=False,matching_credit=0),indent=2)+'\n')
if __name__=='__main__':main()
