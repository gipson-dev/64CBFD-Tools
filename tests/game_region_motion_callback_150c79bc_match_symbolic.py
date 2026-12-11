"""Compare arbitrary scalar expressions and modeled opaque helper mutations.

The one unescaped private word is compared under its explicit 40/44 home
permutation. Dead caller-saved registers and raw fault prefixes are not claimed
identical. Public stores, predicates, calls, complete canonical private memory,
saved registers and all ordered FP expressions are compared on every path.
"""
from tools.tests.game_region_motion_callback_150c79bc_match_roles import *
from tools.tests.game_actor_effect_selector_15070f60_match_symbolic import add,operation,byte,pack,Symbolic as Prior
import itertools
COUNTS={0x1000D96C:3,0x1000DE1C:2,0x150ADA20:0,0x150489B0:1,0x15048A40:1,0x15179FE0:11}
U=lambda x:x&0xffffffff
S=lambda x:((x&65535)^32768)-32768

def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if a==0:return b
    if b==0:return a
    if isinstance(a,int):a,b=b,a
    if isinstance(b,int)and isinstance(a,tuple)and a[0]=='add'and isinstance(a[2],int):return add(a[1],U(a[2]+b))
    return('add',a,b)

class Symbolic(Prior):
    def __init__(self,words,choices,raw=False,phase=0):
        super().__init__(words,{},phase);self.choices=iter(choices);self.raw=raw;self.public_stores=[];self.path=[]
    def canonical(self,p):
        if self.raw and isinstance(p,int):
            if self.sp-32<=p<self.sp-28:return p+4
            if self.sp-28<=p<self.sp-24:return p-4
        return p
    def read(self,p,n=4):
        p=self.canonical(p)
        return pack([self.memory.get(add(p,i),('external_memory_byte',self.epoch,add(p,i)))for i in range(n)])
    def write(self,p,v,n=4):
        p=self.canonical(p)
        private=isinstance(p,int)and self.sp-256<=p and p+n<=self.sp+64
        if not private:self.public_stores.append((p,v,n))
        for i in range(n):self.memory[add(p,i)]=byte(v,8*(n-i-1))
    def execute(self,w,index):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63
        if op==0 and fn in(3,35,25,42):
            self.visited.add(index);a,b=self.r[rs],self.r[rt]
            if fn==3:
                sh=w>>6&31;self.r[rd]=U(((b^0x80000000)-0x80000000)>>sh)if isinstance(b,int)else('sra',b,sh)
            elif fn==35:self.r[rd]=U(a-b)if isinstance(a,int)and isinstance(b,int)else('subu',a,b)
            elif fn==25:
                self.lo=U(a*b)if isinstance(a,int)and isinstance(b,int)else('low_unsigned_product',a,b)
                self.hi=U((a*b)>>32)if isinstance(a,int)and isinstance(b,int)else('high_unsigned_product',a,b)
            else:self.r[rd]=('slt',a,b)
        elif op in(10,11):
            self.visited.add(index);self.r[rt]=('slti'if op==10 else'sltiu',self.r[rs],S(w&65535))
        elif op==17 and rs==20 and fn==32:
            self.visited.add(index);self.f[w>>6&31]=('cvt_s_w',self.f[w>>11&31])
        else:
            self.visited.add(index);imm=w&65535
            if op==0:
                if fn==0:self.r[rd]=operation('shl',self.r[rt],w>>6&31)
                elif fn==33:self.r[rd]=add(self.r[rs],self.r[rt])
                elif fn==37:self.r[rd]=operation('or',self.r[rs],self.r[rt])
                elif fn==27:self.hi=operation('modu',self.r[rs],self.r[rt]);self.lo=operation('divu',self.r[rs],self.r[rt])
                elif fn==16:self.r[rd]=self.hi
                elif fn==18:self.r[rd]=self.lo
                else:raise AssertionError(('Unsupported R instruction',index,hex(w)))
            elif op==9:self.r[rt]=add(self.r[rs],S(imm))
            elif op==12:self.r[rt]=operation('and',self.r[rs],imm)
            elif op==13:self.r[rt]=operation('or',self.r[rs],imm)
            elif op==15:self.r[rt]=imm<<16
            elif op in(35,36):self.r[rt]=self.read(add(self.r[rs],S(imm)),4 if op==35 else 1)
            elif op in(40,41,43):self.write(add(self.r[rs],S(imm)),self.r[rt],{40:1,41:2,43:4}[op])
            elif op==49:self.f[rt]=self.read(add(self.r[rs],S(imm)))
            elif op==57:self.write(add(self.r[rs],S(imm)),self.f[rt])
            elif op==17:
                fs=w>>11&31;ft=w>>16&31;fd=w>>6&31
                if rs==4:self.f[fs]=self.r[rt]
                elif rs==0:self.r[rt]=self.f[fs]
                elif rs==16 and fn in(0,2,13):self.f[fd]=('trunc_w_s',self.f[fs])if fn==13 else('add_s'if fn==0 else'mul_s',self.f[fs],self.f[ft])
                else:raise AssertionError(('Unsupported COP1',index,hex(w)))
            else:raise AssertionError(('Unsupported opcode',index,hex(w)))
        self.r[0]=0
    def call(self,t):
        n=len(self.calls);argc=COUNTS[t];a=tuple(self.r[4+i]if i<4 else self.read(self.r[29]+4*i)for i in range(argc))
        self.calls.append((t,a,tuple(sorted(self.memory.items(),key=repr))))
        # Helpers may change every external object and every outgoing argument
        # home, but never receive a pointer to the scalar's private spill word.
        self.memory={p:v for p,v in self.memory.items()if isinstance(p,int)and self.sp-256<=p<self.sp+64}
        for i in range(max(4,argc)):self.write(self.r[29]+4*i,('callee_argument_home',n,i))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('callee_GPR',n,i)
        self.f[:20]=[('callee_FPR',n,i)for i in range(20)];self.hi,self.lo=('callee_HI',n),('callee_LO',n)
        if t==0x150ADA20:self.r[2]=('integer_draw',n)
        if t in(0x150489B0,0x15048A40):self.f[0]=('trig_return',t,n,a)
        self.epoch+=1
    def run(self):
        i=0;steps=0
        while True:
            steps+=1;assert steps<256
            w=self.words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31
            if op==3:
                self.visited.add(i);self.r[31]=ENTRY+4*i+8;self.execute(self.words[i+1],i+1);self.call(((ENTRY+4*i)&0xf0000000)|((w&0x3ffffff)<<2));i+=2
            elif op in(1,4,5,20,21):
                self.visited.add(i);a,b=self.r[rs],self.r[rt]
                if op==1:predicate=('bgez',a);known=None
                else:
                    equal=op in(4,20);predicate=('eq'if equal else'ne',a,b)
                    known=(a==b)if a==b or isinstance(a,int)and isinstance(b,int)else None
                    if known is not None and not equal:known=not known
                take=known if known is not None else next(self.choices)
                self.branches.append((predicate,take));self.path.append((i,take))
                if op not in(20,21)or take:self.execute(self.words[i+1],i+1)
                i=i+1+S(w&65535)if take else i+2
            elif op==0 and(w&63)==8:
                self.visited.add(i);assert self.r[rs]==0xfeed0000;self.execute(self.words[i+1],i+1);break
            else:self.execute(w,i);i+=1
        assert self.r[29]==self.sp;return self
    def result(self):
        return(self.memory,self.public_stores,self.calls,self.branches,self.r[16:24],self.r[28:32],self.f[20:])

def proof(original,raw):
    seen=set();paths=set()
    for phase in(0,8):
      for choices in itertools.product((False,True),repeat=8):
        a=Symbolic(original,choices,False,phase).run();b=Symbolic(raw,choices,True,phase).run()
        assert a.result()==b.result(),('Symbolic state mismatch',a.path,b.path,next((i for i,(x,y)in enumerate(zip(a.calls,b.calls))if x!=y),None))
        seen.update(a.visited);paths.add((phase,tuple(a.path)))
    assert seen==set(range(181)),sorted(set(range(181))-seen)
    return len(paths)

def main():
    dest=O/'symbolic-v25.json';assert not dest.exists()
    original=struct.unpack('>181I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS))
    count=proof(original,raw);controls=0
    for i in(13,23,38,44,55,78,92,104,111,116,123,125,129,139,158,174):
        bad=list(raw);bad[i]^=1
        try:proof(original,tuple(bad))
        except(AssertionError,KeyError,ValueError,StopIteration,ZeroDivisionError):controls+=1
        else:raise AssertionError(('Symbolic corruption not detected',i))
    result=dict(passed=True,words=181,frame=96,symbolic_paths=count,all181_words_structurally_compared_including_infeasible_unsigned_conversion_arm=True,all_public_stores_predicates_calls_argument_expressions_and_ordered_FP_expressions_equal=True,complete_private_memory_equal_under_explicit_unescaped_word_home_permutation=True,all_saved_registers_preserved=True,helpers_may_mutate_all_external_objects_and_outgoing_argument_homes=True,effective_instruction_controls=controls,raw_dead_register_or_literal_private_byte_or_fault_prefix_identity_not_claimed=True,hardware_FCSR_and_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
