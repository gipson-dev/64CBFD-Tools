"""Canonical def/use proof under live typed objects and opaque helper mutations.

This proves register allocation and private scheduling, not raw fault-prefix
identity, hardware FCSR, arbitrary invalid aliasing, or full helper internals.
"""
from tools.experiments.game_actor_effect_selector_15070f60_match import *
from dataclasses import dataclass
ENTRY=0x15070f60
RNG,FRNG,TRANSFORM,BURST,FACTORY,FIRST_EFFECT,SECOND_EFFECT=0x150ada20,0x150ada68,0x15143134,0x15102b38,0x151602c0,0x151d5404,0x151d5334
COUNTS={RNG:0,FRNG:0,TRANSFORM:3,BURST:14,FACTORY:11,FIRST_EFFECT:8,SECOND_EFFECT:7}
U=lambda x:x&0xffffffff
S=lambda x:(x&0x7fff)-(x&0x8000)


def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if a==0:return b
    if b==0:return a
    if isinstance(a,int):a,b=b,a
    if isinstance(b,int)and isinstance(a,tuple)and a[0]=='add':return add(a[1],U(a[2]+b))
    return('add',a,b)


def operation(name,a,b):
    if isinstance(a,int)and isinstance(b,int):
        return U({'and':lambda:a&b,'or':lambda:a|b,'shl':lambda:a<<b,'modu':lambda:a%b,'divu':lambda:a//b}[name]())
    if name=='or'and(a==0 or b==0):return b if a==0 else a
    return(name,a,b)


def byte(value,shift):
    if isinstance(value,int):return(value>>shift)&255
    if isinstance(value,tuple)and value[0]=='pack':return value[1][3-shift//8]
    return('byte',value,shift)


def pack(values):
    if all(isinstance(v,int)for v in values):return sum(v<<(8*(len(values)-i-1))for i,v in enumerate(values))
    if len(values)==4 and all(isinstance(v,tuple)and len(v)==3 and v[0]=='byte'and v[2]==24-i*8 for i,v in enumerate(values))and all(v[1]==values[0][1]for v in values):return values[0][1]
    if len(values)==1:return values[0]
    return('pack',tuple(values))


class Symbolic:
    def __init__(self,words,decisions,phase=0):
        self.words=words;self.decisions=decisions;self.sp=0x900000+phase
        self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[4]=('root_argument',);self.r[29]=self.sp;self.r[31]=0xfeed0000
        self.f=[('FPR',i)for i in range(32)];self.hi=('HI',);self.lo=('LO',)
        self.memory={self.sp+i:('initial_stack_byte',i)for i in range(-256,64)}
        self.epoch=0;self.published=set();self.calls=[];self.branches=[];self.visited=set()

    def read(self,p,n=4):
        values=[self.memory.get(add(p,i),('external_memory_byte',self.epoch,add(p,i)))for i in range(n)]
        return pack(values)

    def write(self,p,v,n=4):
        assert isinstance(p,int)and self.sp-256<=p and p+n<=self.sp+64,('Only private stack stores are supported',p)
        for i in range(n):self.memory[p+i]=byte(v,8*(n-i-1))

    def execute(self,w,index):
        self.visited.add(index);op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;imm=w&65535
        if op==0:
            fn=w&63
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
            elif rs==16 and(w&63)in(0,2,13):
                fn=w&63;self.f[fd]=('trunc_w_s',self.f[fs])if fn==13 else('add_s'if fn==0 else'mul_s',self.f[fs],self.f[ft])
            else:raise AssertionError(('Unsupported COP1',index,hex(w)))
        else:raise AssertionError(('Unsupported opcode',index,hex(w)))
        self.r[0]=0

    def call(self,target):
        n=len(self.calls);argc=COUNTS[target];a=tuple(self.r[4+i]if i<4 else self.read(self.r[29]+4*i)for i in range(argc))
        # Compare all private bytes at every external boundary, including every
        # initialized outgoing home and all uninitialized Header padding bytes.
        self.calls.append((target,a,tuple(sorted(self.memory.items()))))
        regions=[]
        if target==TRANSFORM:regions=[(a[0],12),(a[1],12)]
        elif target==BURST:regions=[(a[2],12),(a[3],12),(a[4],8),(a[8],12)]
        elif target==FACTORY:regions=[(a[0],6),(a[1],12)]
        elif target in(FIRST_EFFECT,SECOND_EFFECT):regions=[(a[0],12)]
        for p,size in regions:
            assert isinstance(p,int)and self.r[29]+56<=p and p+size<=self.sp,('Published live object outside frame',target,p,size)
            self.published.update(range(p,p+size))
        for p in self.published:self.memory[p]=('opaque_published_byte',n,p)
        for i in range(max(4,argc)):self.write(self.r[29]+4*i,('callee_argument_home',n,i))
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('callee_GPR',n,i)
        self.f[:20]=[('callee_FPR',n,i)for i in range(20)];self.hi,self.lo=('callee_HI',n),('callee_LO',n)
        if target==RNG:self.r[2]=('integer_draw',n)
        if target==FRNG:self.f[0]=('float_draw_bits',n)
        self.epoch+=1

    def run(self):
        i=0;steps=0
        while True:
            steps+=1;assert steps<256
            w=self.words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31
            if op==3:
                self.visited.add(i);self.r[31]=ENTRY+4*i+8;self.execute(self.words[i+1],i+1);self.call(((ENTRY+4*i)&0xf0000000)|((w&0x3ffffff)<<2));i+=2
            elif op in(4,20):
                self.visited.add(i);a,b=self.r[rs],self.r[rt];known=(a==b)if a==b or isinstance(a,int)and isinstance(b,int)else None
                take=known if known is not None else self.decisions[i];self.branches.append((i,op,tuple(sorted((a,b),key=repr)),take))
                if op==4 or take:self.execute(self.words[i+1],i+1)
                i=i+1+S(w&65535)if take else i+2
            elif op==0 and(w&63)==8:
                self.visited.add(i);assert self.r[rs]==0xfeed0000;self.execute(self.words[i+1],i+1);break
            else:self.execute(w,i);i+=1
        assert self.r[29]==self.sp
        return self

    def result(self):return self.memory,self.r,self.f,self.hi,self.lo,self.calls,self.branches


def proof(original,raw):
    cases=[{24:True},{24:False,29:True}]+[{24:False,29:False,47:a,61:b}for a in(False,True)for b in(False,True)]
    seen=set();count=0
    for phase in(0,8):
        for decisions in cases:
            a=Symbolic(original,decisions,phase).run();b=Symbolic(raw,decisions,phase).run()
            assert a.result()==b.result(),('Symbolic mismatch',phase,decisions,next((i for i,(x,y)in enumerate(zip(a.calls,b.calls))if x!=y),None))
            seen.update(a.visited);assert a.visited==b.visited;count+=1
    assert seen==set(range(180)),sorted(set(range(180))-seen)
    return count


def main():
    dest=O/'symbolic-v15.json';assert not dest.exists()and json.loads((O/'order-native-v13.json').read_bytes())['passed']
    original=tuple(struct.unpack('>180I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'candidate-v6-owner.o',FN),SYMBOLS));assert len(raw)==180
    count=proof(original,raw);rejects=0
    for i in(50,64,69,71,75,101,122,154):
        changed=list(raw);changed[i]^=1
        try:proof(original,tuple(changed))
        except(AssertionError,KeyError,ZeroDivisionError):rejects+=1
        else:raise AssertionError(('Symbolic control not detected',i))
    result=dict(passed=True,source='candidate-v6.c',source_SHA256=sha(O/'candidate-v6.c'),raw_SHA256=sha(O/'candidate-v6-owner.o'),words=180,frame=152,direct_words=sum(a==b for a,b in zip(original,raw)),symbolic_paths=count,all180_words_reached=True,all12_calls_exact_argument_expressions_and_complete_private_frame_at_each_boundary_equal=True,complete_final_private_memory_GPR_FPR_HI_LO_and_branch_expressions_equal=True,opaque_helpers_may_mutate_all_published_live_objects_and_all_external_memory=True,all_live_published_pointer_extents_pinned=True,valid_SDK_objects_disjoint_from_private_frame_precondition=True,FP_expression_order_preserved_without_algebraic_rewrites=True,effective_instruction_negative_controls=rejects,raw_fault_prefix_identity_hardware_FCSR_and_deep_helper_semantics_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
