"""Small fail-closed symbolic R4300 executor for two scheduling regions.

Integer expressions are 32-bit; FP operations remain uninterpreted, ordered
functions of the exact instruction, operands and FP environment. A fresh,
unescaped caller-owned frame is separate from valid public objects/globals.
No FP arithmetic identity or register-allocation guess is built into it.
"""
from dataclasses import dataclass,field
from copy import deepcopy
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
class Rejected(Exception):pass
def require(ok,why):
    if not ok:raise Rejected(why)
def sym(name):return('symbol',name)
def addr(region,offset=0):return('address',region,offset)
def binary(op,a,b):
    if isinstance(a,int)and isinstance(b,int):
        if op=='add':return U(a+b)
        if op=='sub':return U(a-b)
        if op=='and':return U(a&b)
        if op=='or':return U(a|b)
        if op=='xor':return U(a^b)
        if op=='sll':return U(a<<(b&31))
        if op=='srl':return U(a)>>(b&31)
        if op=='sra':return U(S(a)>>(b&31))
        if op=='slt':return int(S(a)<S(b))
        if op=='sltu':return int(U(a)<U(b))
        raise Rejected(('Unknown integer operation',op))
    if op=='add':
        if a==0:return b
        if b==0:return a
        if isinstance(a,tuple)and a[0]=='address'and isinstance(b,int):return addr(a[1],a[2]+S(b))
        if isinstance(b,tuple)and b[0]=='address'and isinstance(a,int):return addr(b[1],b[2]+S(a))
    if op in('sll','srl','sra'):
        if a==0:return 0
        if b==0:return a
    if op in('and','or','xor'):
        if op=='and'and(a==0 or b==0):return 0
        if op in('or','xor')and a==0:return b
        if op in('or','xor')and b==0:return a
        if a==b:return 0 if op=='xor'else a
    if op in('add','and','or','xor')and repr(a)>repr(b):a,b=b,a
    return(op,a,b)
def byte(v,n):return(v>>(8*n))&255 if isinstance(v,int)else('byte',v,n)
def at(base,offset):return binary('add',base,U(offset))
def combine(values):
    if all(isinstance(v,int)for v in values):
        r=0
        for v in values:r=(r<<8)|v
        return r
    if len(values)==4 and all(isinstance(v,tuple)and v[0]=='byte'for v in values):
        if all(v[1]==values[0][1]and v[2]==3-i for i,v in enumerate(values)):return values[0][1]
    return('big-endian',tuple(values))
@dataclass
class Memory:
    frame:dict=field(default_factory=dict)
    public_writes:list=field(default_factory=list)
    trace:list=field(default_factory=list)
    def load(self,a,n):
        if isinstance(a,tuple)and a[:2]==('address','frame'):
            values=[self.frame.get(a[2]+i,('initial-frame-byte',a[2]+i))for i in range(n)];v=combine(values)
        else:v=('public-read',n,a)
        self.trace.append(('R',a,n,v));return v
    def store(self,a,v,n):
        self.trace.append(('W',a,n,v))
        if isinstance(a,tuple)and a[:2]==('address','frame'):
            for i in range(n):self.frame[a[2]+i]=byte(v,n-1-i)
        else:self.public_writes.append((a,n,v))
    def initialized(self,offset,n):return all(offset+i in self.frame for i in range(n))
    def signature(self):return self.frame,self.public_writes
@dataclass
class State:
    r:list=field(default_factory=lambda:[0]+[sym('r'+str(i))for i in range(1,32)])
    f:list=field(default_factory=lambda:[sym('f'+str(i))for i in range(32)])
    hi:object=field(default_factory=lambda:sym('hi'))
    lo:object=field(default_factory=lambda:sym('lo'))
    csr:object=field(default_factory=lambda:sym('csr'))
    memory:Memory=field(default_factory=Memory)
    fp_trace:list=field(default_factory=list)
    reads:list=field(default_factory=list)
    def copy(self):return deepcopy(self)
    def write(self,r,v):
        if r:self.r[r]=v
    def step(self,w,site=None,refs=None):
        op,rs,rt,rd,sa,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63;imm=((w&65535)^32768)-32768
        bindings=[]if refs is None else refs.get(site*4,[])
        def address():
            if bindings:
                require(len(bindings)==1 and bindings[0][0]=='R_MIPS_LO16',('Unexpected address binding',site,bindings));name=bindings[0][1]
                require(self.r[rs]==('HI16-address',name),('Unpaired HI/LO address',site,name,self.r[rs]));return addr('global:'+name)
            return at(self.r[rs],imm)
        if op==0:
            a,b=self.r[rs],self.r[rt]
            if fn in(0,2,3):self.write(rd,binary({0:'sll',2:'srl',3:'sra'}[fn],b,sa))
            elif fn in(33,35,36,37,38,42,43):self.write(rd,binary({33:'add',35:'sub',36:'and',37:'or',38:'xor',42:'slt',43:'sltu'}[fn],a,b))
            elif fn==25:
                x,y=sorted((a,b),key=repr)
                if isinstance(x,int)and isinstance(y,int):product=U(x)*U(y);self.hi,self.lo=U(product>>32),U(product)
                else:self.hi,self.lo=('unsigned-product-high',x,y),('unsigned-product-low',x,y)
            elif fn==16:self.write(rd,self.hi)
            elif fn==18:self.write(rd,self.lo)
            else:raise Rejected(('Unsupported non-control SPECIAL',site,hex(w)))
        elif op in(9,10,11,12,13,14):
            if op==9 and bindings:self.write(rt,address())
            else:self.write(rt,binary({9:'add',10:'slt',11:'sltu',12:'and',13:'or',14:'xor'}[op],self.r[rs],U(imm)if op in(9,10,11)else w&65535))
        elif op==15:
            if bindings:
                require(len(bindings)==1 and bindings[0][0]=='R_MIPS_HI16',('Unexpected HI binding',site,bindings));self.write(rt,('HI16-address',bindings[0][1]))
            else:self.write(rt,(w&65535)<<16)
        elif op in(32,33,35,36,37):
            n={32:1,33:2,35:4,36:1,37:2}[op];a=address();v=self.memory.load(a,n);self.reads.append((site,a,n))
            if op in(32,33):
                bits=8*n;v=U(((v&((1<<bits)-1))^(1<<(bits-1)))-(1<<(bits-1)))if isinstance(v,int)else('sign-extend',bits,v)
            self.write(rt,v)
        elif op in(40,41,43):self.memory.store(address(),self.r[rt],{40:1,41:2,43:4}[op])
        elif op==49:self.f[rt]=self.memory.load(address(),4)
        elif op==57:self.memory.store(address(),self.f[rt],4)
        elif op==17:
            if rs==4:self.f[rd]=self.r[rt]
            elif rs==0:self.write(rt,self.f[rd])
            elif rs==16 and fn==6:self.f[sa]=self.f[rd]
            elif rs in(16,20):
                require((rs,fn)in((16,0),(16,1),(16,2),(16,7),(16,13),(20,32)),('Unsupported symbolic FP',site,hex(w)))
                args=(self.f[rd],self.f[rt])if fn in(0,1,2)else(self.f[rd],)
                self.fp_trace.append((w,args,self.csr));self.f[sa]=('FP-result',rs,fn,args,self.csr);self.csr=('FP-environment',rs,fn,args,self.csr)
            else:raise Rejected(('Unsupported symbolic COP1',site,hex(w)))
        else:raise Rejected(('Unsupported non-control opcode',site,hex(w)))
        self.r[0]=0
def condition(state,w):
    op,rs,rt=w>>26,(w>>21)&31,(w>>16)&31;a,b=state.r[rs],state.r[rt]
    if op in(4,5,20,21):
        result=(a==b)if isinstance(a,int)and isinstance(b,int)else('equal',a,b)
        if op in(5,21):result=not result if isinstance(result,bool)else('not',result)
        return result
    if op in(6,22):return S(a)<=0 if isinstance(a,int)else('signed-le-zero',a)
    if op in(7,23):return S(a)>0 if isinstance(a,int)else('signed-gt-zero',a)
    if op==1:
        require(rt in(0,1,2,3),'Unsupported REGIMM');return(S(a)>=0 if rt&1 else S(a)<0)if isinstance(a,int)else('sign-test',rt&1,a)
    raise Rejected(('Unknown branch',hex(w)))
def substitute(value,needle,replacement):
    if value==needle:return replacement
    if isinstance(value,tuple):
        parts=tuple(substitute(x,needle,replacement)for x in value)
        if len(parts)==3 and parts[0]in('add','sub','and','or','xor','sll','srl','sra','slt','sltu'):return binary(*parts)
        if len(parts)==3 and parts[0]=='byte':return byte(parts[1],parts[2])
        if len(parts)==2 and parts[0]=='big-endian':return combine(parts[1])
        return parts
    if isinstance(value,list):return[substitute(x,needle,replacement)for x in value]
    if isinstance(value,dict):return{k:substitute(v,needle,replacement)for k,v in value.items()}
    return value
def restrict_angle(state,needle,angle):
    q=state.copy();q.r=substitute(q.r,needle,angle);q.f=substitute(q.f,needle,angle);q.memory.frame=substitute(q.memory.frame,needle,angle);q.memory.public_writes=substitute(q.memory.public_writes,needle,angle);q.memory.trace=[];q.fp_trace=[];q.reads=[];return q
def run_lookup(state,entry,code):
    pc=entry;end=state.r[31];steps=0
    while True:
        steps+=1;require(steps<512,'Lookup instruction bound exceeded');require(pc in code,('Unowned lookup PC',pc));w=code[pc];op,rs,rt,fn=w>>26,(w>>21)&31,(w>>16)&31,w&63
        if op in(1,4,5,6,7,20,21,22,23):
            take=condition(state,w);require(isinstance(take,bool),('Byte-domain branch not concrete',hex(pc),take));likely=op in(20,21,22,23)or op==1 and rt in(2,3)
            if take or not likely:state.step(code[pc+4])
            pc=pc+4+4*(((w&65535)^32768)-32768)if take else pc+8
        elif op in(2,3):
            target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
            if op==3:state.r[31]=pc+8
            state.step(code[pc+4]);require(target in code,('Unqualified nested lookup',hex(target)));pc=target
        elif op==0 and fn==8:
            target=state.r[rs];state.step(code[pc+4])
            if target==end:return steps
            require(isinstance(target,int)and target in code,('Unowned lookup return',target));pc=target
        else:state.step(w);pc+=4
