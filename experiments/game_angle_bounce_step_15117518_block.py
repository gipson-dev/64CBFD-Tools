from tools.experiments import game_angle_bounce_step_15117518_packet as target_packet
"""All-path observational proof for temporary roles and unescaped private spills.

Public reads are independent symbolic inputs at every ordered access. This is
stronger than a chosen alias pattern: paired ordered reads/writes and call
interfaces agree for every input stream, including any ordinary public aliases
consistent with that stream. The active private frame is disjoint from public
objects, its addresses do not escape, and qualified callees touch no private
float cells. FP arithmetic remains uninterpreted and ordered; no algebraic
identities, hidden-register observations, MMIO or fault-prefix claims are used.
"""
from collections import defaultdict
from dataclasses import dataclass
import hashlib,json,struct,subprocess
from tools.experiments import game_angle_bounce_step_15117518_compile as r
MASK=0xFFFFFFFF;SP=('SP',);RETURN=('ROOT_RETURN',)
SOUND='func_15114D24';ANGLE='func_15048A70'
def c(n):return('C',n&MASK)
def is_c(x):return isinstance(x,tuple)and x[0]=='C'
def signed(n):return(n^0x80000000)-0x80000000
def linear(*pairs):
    constant=0;terms=defaultdict(int)
    for coefficient,x in pairs:
        if is_c(x):constant+=coefficient*x[1]
        elif x[0]=='L':
            constant+=coefficient*x[1]
            for term,n in x[2]:terms[term]+=coefficient*n
        else:terms[x]+=coefficient
    for term in list(terms):terms[term]&=MASK
    names={term[1]for term in terms if term[0]in('HI','LO')}
    for name in names:
        hi,lo=('HI',name),('LO',name)
        if terms[hi]and terms[hi]==terms[lo]:terms[('SYM',name)]+=terms[hi];terms[hi]=terms[lo]=0
    terms={x:n&MASK for x,n in terms.items()if n&MASK};constant&=MASK
    if not terms:return c(constant)
    if constant==0 and len(terms)==1:
        term,n=next(iter(terms.items()))
        if n==1:return term
    return('L',constant,tuple(sorted(terms.items(),key=lambda x:repr(x[0]))))
def add(a,b):return linear((1,a),(1,b))
def subtract(a,b):return linear((1,a),(-1,b))
def sll(a,n):return linear((1<<n,a))
def sra(a,n):return c(signed(a[1])>>n)if is_c(a)else('SRA',a,n)
def eq(a,b):
    if a==b:return True
    if is_c(a)and is_c(b):return a[1]==b[1]
    return('EQ32',*sorted((a,b),key=repr))
def floating(v):return struct.unpack('>f',struct.pack('>I',v))[0]
def fp_pred(op,a,b):
    if is_c(a)and is_c(b):
        x,y=floating(a[1]),floating(b[1]);return{'eq':lambda:x==y,'lt':lambda:x<y,'le':lambda:x<=y}[op]()
    return('FCMP',op,a,b)
def offset(address):
    if address==SP:return 0
    if address[0]=='L'and address[2]==((SP,1),):return signed(address[1])
    return None
def direct_private_address(value):
    return value==SP or(value[0]=='L'and any(t==SP and n for t,n in value[2]))

class Model:
    def __init__(self,words,refs,side):
        assert len(words)in(145,150)and words[0]==0x27BDFFC0
        self.words,self.refs,self.side=tuple(words),refs,side;self.pc=0
        self.g=[('GPR',i)for i in range(32)];self.g[0]=c(0);self.g[29]=SP;self.g[31]=RETURN
        self.f=[('FPR',i)for i in range(32)];self.initial_g=tuple(self.g);self.initial_f=tuple(self.f)
        self.condition=('INITIAL_FP_CONDITION',);self.private={};self.events=[];self.math=[];self.reads=0;self.calls=0;self.steps=0;self.visited=set()
    def copy(self):
        n=object.__new__(Model);n.__dict__=dict(self.__dict__)
        for key in('g','f','events','math'):setattr(n,key,list(getattr(self,key)))
        n.private=dict(self.private);return n
    def load(self,address,size):
        at=offset(address)
        if at is not None and -64<=at and at+size<=0:
            assert size==4 and at%4==0 and at in self.private,('Private read before write',self.side,self.pc,at)
            return self.private[at]
        value=('READ',self.reads,size,address);self.reads+=1;self.events.append(('R',address,size,value));return value
    def store(self,address,size,value):
        at=offset(address)
        if at is not None and -64<=at and at+size<=0:
            assert size==4 and at%4==0;self.private[at]=value
        else:self.events.append(('W',address,size,value))
    def immediate(self,i,w,kind='LO'):
        refs=self.refs.get(i*4,[])
        if refs:
            assert len(refs)==1 and refs[0][0]=='R_MIPS_'+kind+'16',(i,refs)
            assert w&65535==0,(i,hex(w));return(kind,refs[0][1])
        imm=w&65535;return c(imm if kind=='HI'else(imm^32768)-32768)
    def execute(self,i):
        self.steps+=1;assert self.steps<2000;self.visited.add(i)
        w=self.words[i];op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31;shift=w>>6&31;fn=w&63
        if w==0:return
        if op==15:
            x=self.immediate(i,w,'HI');self.g[rt]=x if x[0]=='HI'else c(x[1]<<16)
        elif op==9:self.g[rt]=add(self.g[rs],self.immediate(i,w))
        elif op==0:
            if fn==0:self.g[rd]=sll(self.g[rt],shift)
            elif fn==3:self.g[rd]=sra(self.g[rt],shift)
            elif fn==33:self.g[rd]=add(self.g[rs],self.g[rt])
            elif fn==35:self.g[rd]=subtract(self.g[rs],self.g[rt])
            elif fn==37:
                a,b=self.g[rs],self.g[rt];self.g[rd]=a if b==c(0)else b if a==c(0)else('OR',*sorted((a,b),key=repr))
            else:raise AssertionError(('Unsupported SPECIAL',self.side,i,hex(w)))
        elif op in(33,35,49,43,57):
            address=add(self.g[rs],self.immediate(i,w));size=2 if op==33 else 4
            if op in(43,57):self.store(address,size,self.g[rt]if op==43 else self.f[rt])
            else:
                value=self.load(address,size)
                if op==33:value=('SEXT16',value)
                if op==49:self.f[rt]=value
                else:self.g[rt]=value
        elif op==17:
            if rs==4:self.f[rd]=self.g[rt]
            elif rs==0:self.g[rt]=self.f[rd]
            elif rs==20 and fn==32:
                a=self.f[rd];self.math.append(('CVT.S.W',a));self.f[shift]=('CVT.S.W',a)
            else:
                assert rs==16,(i,hex(w));a,b=self.f[rd],self.f[rt]
                if fn in(50,60,62):
                    name={50:'eq',60:'lt',62:'le'}[fn];self.condition=fp_pred(name,a,b);self.math.append(('CMP',name,a,b))
                elif fn==6:self.f[shift]=a
                elif fn in(5,7):
                    name='ABS'if fn==5 else'NEG';self.math.append((name,a))
                    self.f[shift]=c(a[1]&0x7FFFFFFF if fn==5 else a[1]^0x80000000)if is_c(a)else(name,a)
                elif fn in(0,1,2,3):
                    name={0:'ADD.S',1:'SUB.S',2:'MUL.S',3:'DIV.S'}[fn];self.math.append((name,a,b));self.f[shift]=(name,a,b)
                else:raise AssertionError(('Unsupported FP',self.side,i,hex(w)))
        else:raise AssertionError(('Unsupported instruction',self.side,i,hex(w)))
        self.g[0]=c(0)
    def delay(self,i):
        w=self.words[i];op=w>>26;assert op not in(2,3,4,5,20,21)and not(op==17 and w>>21&31==8)and not(op==0 and w&63==8)
        self.execute(i)
    def fork(self,boundary,truth):
        _,predicate,take_on,target,likely=boundary;take=truth==take_on;n=self.copy()
        if take or not likely:n.delay(n.pc+1)
        n.pc=target if take else n.pc+2;return n
    def advance(self):
        while True:
            assert 0<=self.pc<len(self.words),(self.side,self.pc);i=self.pc;self.visited.add(i);w=self.words[i];op=w>>26;rs,rt=w>>21&31,w>>16&31;fn=w&63
            if op in(4,5,20,21)or(op==17 and rs==8):
                predicate=self.condition if op==17 else eq(self.g[rs],self.g[rt]);take_on=bool(rt&1)if op==17 else op in(4,20);likely=bool(rt&2)if op==17 else op in(20,21)
                boundary=('BRANCH',predicate,take_on,i+1+((w&65535)^32768)-32768,likely)
                if isinstance(predicate,bool):self.__dict__=self.fork(boundary,predicate).__dict__;continue
                return boundary
            if op==3:
                refs=self.refs.get(i*4,[]);assert len(refs)==1 and refs[0][0]=='R_MIPS_26';name=refs[0][1];assert name in(SOUND,ANGLE)
                self.g[31]=('PC',self.side,i+2);self.delay(i+1);self.pc=i+2
                if name==ANGLE:args=tuple(self.f[i]for i in(12,14))
                else:
                    args=tuple(self.g[i]for i in range(4,8))+tuple(self.load(add(self.g[29],c(i)),4)for i in(16,20))
                    assert not any(direct_private_address(value)for value in args),'Private address escaped through an integer argument'
                return('CALL',name,args)
            if op==0 and fn==8:
                target=self.g[rs];self.delay(i+1);assert target==RETURN,('Unexpected return',self.side,target)
                assert all(self.g[j]==self.initial_g[j]for j in(*range(16,24),28,29,30))
                assert tuple(self.f[20:])==self.initial_f[20:]
                return('RETURN',self.f[0])
            self.execute(i);self.pc+=1
    def finish_call(self,name,args):
        self.calls+=1;k=self.calls
        for reg in(1,2,3,*range(4,16),24,25):self.g[reg]=('CALL_GPR',k,name,args,reg)
        for reg in range(20):self.f[reg]=('CALL_FPR',k,name,args,reg)
        # Qualified audio/angle interfaces cannot inspect the private floats.
        # Conservatively permit all24 bytes of outgoing integer homes to change.
        at=offset(self.g[29]);assert at==-64
        for i in range(0,24,4):self.private[at+i]=('CALL_HOME',k,name,args,i)
        self.condition=('CALL_FP_CONDITION',k,name,args)

def prove(raw,refs,original,original_refs):
    roots=(Model(raw,refs,'raw'),Model(original,original_refs,'original'));todo=[roots];leaves=branches=calls=math=reads=0
    while todo:
        a,b=todo.pop();x,y=a.advance(),b.advance()
        assert a.events==b.events,('Public ordered effects differ',x,y,a.events,b.events)
        assert a.math==b.math,('Ordered FP operations differ',x,y,a.math,b.math)
        math+=len(a.math);reads+=sum(e[0]=='R'for e in a.events);a.events.clear();b.events.clear();a.math.clear();b.math.clear()
        assert x[0]==y[0],('Control boundary differs',x,y)
        if x[0]=='BRANCH':
            assert x[1]==y[1],('Predicate differs',x,y);branches+=1
            for truth in(False,True):todo.append((a.fork(x,truth),b.fork(y,truth)))
        elif x[0]=='CALL':
            assert x==y,('Call ABI differs',x,y);calls+=1;a.finish_call(*x[1:]);b.finish_call(*y[1:]);todo.append((a,b))
        else:assert x==y,('Return differs',x,y);leaves+=1
    assert leaves and branches and calls
    return dict(overapproximated_return_paths=leaves,paired_branch_nodes=branches,paired_call_nodes=calls,ordered_FP_operations_checked=math,ordered_public_reads_checked=reads,raw_reached_words=len(roots[0].visited),retail_reached_words=len(roots[1].visited),raw_unreachable_indices=sorted(set(range(len(raw)))-roots[0].visited),retail_unreachable_indices=sorted(set(range(len(original)))-roots[1].visited))

def main():
    target_packet.prepare()
    original=r.O/'replay-original-target.o';p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(original),str(r.O/'original-func_15117518.s')],cwd=r.R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN);raw=struct.unpack('>145I',rb);truth=struct.unpack('>150I',ob)
    report=prove(raw,rr,truth,orr);controls=[]
    volume=raw.index(0x24065DC0)
    for label,index,xor in[('wrong-target-width',14,1<<6),('wrong-private-target-slot',34,0x10),('wrong-FP-product-input',10,1<<16),('wrong-sound-volume',volume,1),('omitted-private-damping-spill',7,raw[7])]:
        bad=list(raw);bad[index]^=xor
        try:prove(bad,rr,truth,orr)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective symbolic control',label))
    bad_refs={k:list(v)for k,v in rr.items()};assert bad_refs[12]==[('R_MIPS_HI16','D_800BE9E4')];bad_refs[12]=[('R_MIPS_HI16','D_800BE9E0')]
    try:prove(raw,bad_refs,truth,orr)
    except AssertionError:controls.append('wrong-HI-binding-with-same-current-high-literal')
    else:raise AssertionError('Ineffective binding control')
    q=dict(function=r.FN,phase='all-path-role-and-spill-qualification',raw_words=145,retail_words=150,raw_and_retail_frame=64,**report,ordered_public_reads_writes_calls_and_F0_equal=True,all_ordered_FP_operations_identical=True,all_private_reads_initialized=True,callee_saved_registers_and_SP_preserved=True,private_float_addresses_do_not_escape=True,known_helpers_qualified_separately=True,effective_controls=controls,source_SHA256=hashlib.sha256((r.O/'selected-source.c').read_bytes()).hexdigest(),script_SHA256=hashlib.sha256(__import__('pathlib').Path(__file__).read_bytes()).hexdigest(),scope='o32 interfaces and ordinary public memory disjoint from the unescaped active private frame; symbolic independent ordered public reads overapproximate any valid alias/input stream; no private-frame inspection, hidden-register observer, FCSR, MMIO or fault-prefix claim',guard_proposal_created=False,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-symbolic-role-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
