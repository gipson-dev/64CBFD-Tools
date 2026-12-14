"""Complete symbolic public-ABI proof with arbitrary ordered FP results/status.

Live stack storage is disjoint from public objects. Helpers may modify all
public memory, their pointed outputs, retained cursor/fresh outputs and argument
homes. They preserve callee-saved registers and do not make public behavior
depend on unpassed live S0/S1. Interrupted private state and hardware traps are
outside this proof; normalized instructions separately match retail literally.
"""
from tools.tests.game_transformed_quad_150cd59c_match_qualify import *
from dataclasses import dataclass
import itertools
SP=0x70000000;ACTOR=0x30000
BACKEND=SYMBOLS['func_151D5D60'];COPY=SYMBOLS['memcpy'];BUILD=SYMBOLS['func_150A8050'];POINT=SYMBOLS['func_150A7960']
U=lambda v:v&0xFFFFFFFF
imm=lambda w:((w&65535)^32768)-32768

@dataclass(frozen=True)
class Term:
    id:int

class Terms:
    def __init__(self):self.ids={};self.nodes={}
    def __call__(self,*key):
        if key not in self.ids:
            t=Term(len(self.ids));self.ids[key]=t;self.nodes[t.id]=key
        return self.ids[key]
    def node(self,t):return self.nodes[t.id]

class Machine:
    def __init__(self,words,gates,f):
        self.words=words;self.success,self.fresh,self.negative=gates;self.F=f
        self.r=[f('incoming-GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=SP;self.r[4]=ACTOR;self.r[5]=f('incoming-view-word')
        self.f=[f('incoming-FPR',i)for i in range(32)];self.csr=f('incoming-FCSR');self.condition=f('incoming-condition');self.hi=f('incoming-HI');self.lo=f('incoming-LO')
        self.before=self.r[:];self.before_f=self.f[:];self.stack={};self.heap=f('incoming-public-memory');self.trace=[];self.events=[];self.calls=[];self.seen=set();self.pc=0;self.cursor_slot=self.fresh_slot=None
    def add(self,a,b):
        if isinstance(a,int)and isinstance(b,int):return U(a+b)
        if a==0:return b
        if b==0:return a
        if isinstance(a,int):a,b=b,a
        if isinstance(b,int)and isinstance(a,Term):
            node=self.F.node(a)
            if node[0]=='add'and isinstance(node[2],int):return self.add(node[1],U(node[2]+b))
        return self.F('add',a,b)
    def shift(self,a,n,kind):
        if isinstance(a,int):return U(a<<n)if kind=='sll'else U((((a^0x80000000)-0x80000000)>>n))
        node=self.F.node(a)
        if kind=='sra'and n==16 and node[0]=='sll'and node[2]==16:
            value=node[1]
            return value if isinstance(value,Term)and self.F.node(value)[0]=='sx16'else self.F('sx16',value)
        if kind=='sll'and n==16 and node[0]=='sx16':return self.F('sll',node[1],16)
        return self.F(kind,a,n)
    def private(self,p):return isinstance(p,int)and SP-1024<=p<SP+512
    def read(self,p,n):
        value=self.stack.get((p,n),self.F('incoming-stack',p-SP,n))if self.private(p)else self.F('public-read',self.heap,p,n)
        self.trace.append(('R',p,n,value));return value
    def write(self,p,n,v):
        if isinstance(v,int):v&=(1<<(8*n))-1
        elif n<4 and not(n==1 and self.F.node(v)[0]in('nonzero-byte','byte-output')):v=self.F('low-bits',8*n,v)
        if self.private(p):self.stack[p,n]=v
        else:self.heap=self.F('public-store',self.heap,p,n,v)
        self.trace.append(('W',p,n,v))
    def fp(self,fn,a,b=0):
        event=self.F('ordered-FP',fn,a,b,self.csr);self.events.append(event);self.csr=self.F('FP-status',event)
        return self.F('FP-result',event)
    def execute(self,i):
        self.seen.add(i);w=self.words[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt];p=self.add(a,imm(w))
        if w==0:pass
        elif op==9:self.r[rt]=p
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==12:
            assert isinstance(a,int);self.r[rt]=a&(w&65535)
        elif op==10:
            assert isinstance(a,int);self.r[rt]=int((a^0x80000000)-0x80000000<imm(w))
        elif op==0 and fn in(0,3):self.r[rd]=self.shift(b,w>>6&31,'sll'if fn==0 else'sra')
        elif op==0 and fn==37:
            assert a==0 or b==0;self.r[rd]=a if b==0 else b
        elif op==0 and fn==33:self.r[rd]=self.add(a,b)
        elif op==0 and fn==25:
            assert isinstance(a,int)and isinstance(b,int);self.hi=U((a*b)>>32);self.lo=U(a*b)
        elif op==0 and fn==18:self.r[rd]=self.lo
        elif op in(35,36):self.r[rt]=self.read(p,4 if op==35 else 1)
        elif op in(43,41):self.write(p,4 if op==43 else 2,b)
        elif op==49:self.f[rt]=self.read(p,4)
        elif op==57:self.write(p,4,self.f[rt])
        elif op==61:self.write(p,4,self.f[rt+1]);self.write(self.add(p,4),4,self.f[rt])
        elif op==53:self.f[rt+1]=self.read(p,4);self.f[rt]=self.read(self.add(p,4),4)
        elif op==17 and rs==4:self.f[rd]=b
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,7,13):self.f[fd]=self.fp(fn,self.f[rd],self.f[rt]if fn==0 else 0)
        elif op==17 and rs==16 and fn==60:
            event=self.F('ordered-compare',fn,self.f[rd],self.f[rt],self.csr,self.negative);self.events.append(event);self.csr=self.F('FP-status',event);self.condition=self.negative
        else:raise AssertionError(('Unsupported symbolic opcode',i,hex(w)))
        self.r[0]=0
    def helper(self,t):
        counts={BACKEND:5,COPY:3,BUILD:4,POINT:7};assert t in counts
        n=counts[t];args=tuple(self.r[4:4+min(4,n)])+tuple(self.read(self.r[29]+4*i,4)for i in range(4,n))
        # Hash-consed finite DAG nodes keep all data/environment dependencies,
        # including the exact stack at every ABI boundary, without expanding it.
        context=(tuple((i,v)for i,v in enumerate(self.r)if i not in(16,17)),tuple(self.f),tuple(sorted(self.stack.items())),self.heap,self.csr,self.condition,self.hi,self.lo)
        event=self.F('ABI-call',t,args,context);self.events.append(event);self.calls.append((t,args))
        self.heap=self.F('callback-public-memory',event)
        if t==BACKEND:
            self.cursor_slot,self.fresh_slot=args[3:];assert self.private(self.cursor_slot)and self.private(self.fresh_slot)
            pointer=self.F('nonnull-public-pointer',event)if self.success else 0
            flag=self.F('nonzero-byte',event)if self.fresh else 0
            self.write(self.cursor_slot,4,pointer);self.write(self.fresh_slot,1,flag)
        else:
            # These addresses were supplied to the backend and remain live for
            # this function; an opaque provider may retain and update them.
            self.write(self.cursor_slot,4,self.F('public-pointer',event));self.write(self.fresh_slot,1,self.F('byte-output',event))
        if t==BUILD:
            for i in range(16):self.write(args[0]+4*i,4,self.F('matrix-output',event,i))
        if t==POINT:
            for i,p in enumerate(args[4:]):self.write(p,4,self.F('point-output',event,i))
        for i in range(4):self.write(self.r[29]+4*i,4,self.F('callback-home',event,i))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=self.F('callback-GPR',event,i)
        for i in range(20):self.f[i]=self.F('callback-FPR',event,i)
        self.csr=self.F('callback-FCSR',event);self.condition=self.F('callback-condition',event);self.hi=self.F('callback-HI',event);self.lo=self.F('callback-LO',event)
    def zero(self,a):
        if isinstance(a,int):return a==0
        assert self.F.node(a)[0]in('nonnull-public-pointer','nonzero-byte'),('Unknown branch input',a,self.F.node(a));return False
    def run(self):
        for count in range(1200):
            i=self.pc;w=self.words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
            if op in(4,5,20,21):
                self.seen.add(i);a,b=self.r[rs],self.r[rt]
                equal=self.zero(a)if b==0 else self.zero(b)if a==0 else a==b
                take=equal if op in(4,20)else not equal
                if take or op in(4,5):self.execute(i+1)
                self.pc=i+1+imm(w)if take else i+2
            elif op==17 and rs==8:
                self.seen.add(i);assert isinstance(self.condition,bool)and rt in(0,2)
                take=not self.condition
                if take or rt==0:self.execute(i+1)
                self.pc=i+1+imm(w)if take else i+2
            elif op==3:
                self.seen.add(i);self.r[31]=ENTRY+4*i+8;self.execute(i+1)
                self.helper(((ENTRY+4*i+4)&0xF0000000)|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and fn==8:
                self.seen.add(i);answer=self.r[rs];self.execute(i+1);assert answer==self.before[31]
                assert all(self.r[j]==self.before[j]for j in(*range(16,24),28,29,30,31))and self.f[20:]==self.before_f[20:]
                return self
            else:self.execute(i);self.pc+=1
        raise AssertionError('Nonterminating symbolic vertex loop')
    def observation(self):return self.r,self.f,self.csr,self.condition,self.hi,self.lo,self.stack,self.heap,self.trace,self.events,self.calls

def prove(original,raw):
    rows=[];cover=[set(),set()];total_terms=0
    for gates in itertools.product((False,True),repeat=3):
        f=Terms();a=Machine(original,gates,f).run();b=Machine(raw,gates,f).run()
        for name,x,y in zip(('GPR','FPR','FCSR','condition','HI','LO','physical own stack','public memory','ordered accesses','ordered FP/ABI events','physical helper arguments'),a.observation(),b.observation()):
            assert x==y,('Symbolic mismatch',gates,name)
        expect=4 if gates[0]else 0;assert sum(t==POINT for t,_ in a.calls)==sum(t==POINT for t,_ in b.calls)==expect
        cover[0]|=a.seen;cover[1]|=b.seen;total_terms+=len(f.ids)
        rows.append(dict(success=gates[0],fresh=gates[1],negative_motion=gates[2],point_calls=expect,complete_final_state_and_ordered_effects_equal=True))
    assert cover==[set(range(151)),set(range(151))],('Coverage missing',[sorted(set(range(151))-s)for s in cover])
    return rows,total_terms

def main():
    dest=O/'symbolic-v14.json';assert not dest.exists()and json.loads((O/'qualification-v12.json').read_bytes())['passed']
    original=struct.unpack('>151I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));assert normalized(raw)==original
    rows,terms=prove(original,raw);controls=0
    # Remove progress, change a real FP operand, or corrupt a concrete ABI home.
    for label,i,mask in (('wrong-fresh-home',15,1),('wrong-corner-sign',53,1),('wrong-matrix-offset',45,4),('wrong-helper',111,1),('wrong-loop-bound',124,1),('wrong-output-width',119,4),('wrong-return-slot',141,4)):
        bad=list(raw);bad[i]^=mask
        try:prove(original,tuple(bad))
        except AssertionError:controls+=1
        else:raise AssertionError(('Ineffective symbolic control',label))
    report=dict(passed=True,branch_combinations=8,all151_original_and_raw_words_visited=True,all_inputs_and_FP_environment_symbolic=True,ordered_FP_operations_parameterized_not_emulated=True,complete_final_GPR_FPR_FCSR_HILO_private_stack_public_memory_equal=True,ordered_accesses_calls_and_pointed_outputs_equal=True,callee_saved_ABI_proved=True,arbitrary_public_aliases_under_disjoint_live_stack_contract=True,opaque_retained_output_cursor_updates_allowed=True,helpers_do_not_depend_on_unpassed_live_S0_S1=True,raw_interrupted_private_state_or_hardware_traps_not_claimed=True,hash_consed_terms=terms,effective_controls=controls,rows=rows,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}),flush=True)
if __name__=='__main__':main()
