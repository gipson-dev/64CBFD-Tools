"""Loop-free symbolic transfer comparison, with explicit bounded FP/ABI assumptions.

No solver is required: compare every syntactic path after canonicalizing only
32-bit integer operations, byte stores/reloads, and finite FP multiplication
operand order. This over-approximates feasible paths, rather than sampling them.
It is not an FCSR, exception, timing, arbitrary alias, or hardware proof.
"""
from pathlib import Path
from dataclasses import dataclass,replace
from collections import Counter
import hashlib,json,struct
from tools.experiments.game_packed_oscillation_15115368_match import *
ENTRY=0x15115368;SINE=0x15047d60;STATE=0x60000;STACK=0x200000;RETURN=0x11000000
TICKS=0x800be9e4;RATE=0x800a2f90;RADIUS=0x800a2f94;PLAYER=0x800cc2d0
U=lambda n:n&0xffffffff;S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
def ordered(a,b):return (a,b)if repr(a)<=repr(b)else(b,a)
def extract(x,shift,width):
    if isinstance(x,int):return (x>>shift)&((1<<width)-1)
    if shift==0 and width==32:return x
    if isinstance(x,tuple)and x[0]=='join':
        size=len(x[1]);assert shift%8==0 and width%8==0
        begin=size-(shift+width)//8;return join(x[1][begin:begin+width//8])
    return ('extract',x,shift,width)
def join(parts):
    parts=tuple(parts)
    if len(parts)==1:return parts[0]
    if all(isinstance(v,int)for v in parts):
        n=0
        for v in parts:n=(n<<8)|v
        return n
    if all(isinstance(v,tuple)and v[0]=='extract'and v[3]==8 for v in parts):
        root=parts[0][1]
        if all(v[1]==root and v[2]==8*(len(parts)-i-1)for i,v in enumerate(parts)):
            return root if len(parts)==4 else extract(root,0,8*len(parts))
    return ('join',parts)
def sx(x,width):
    if isinstance(x,int):return U((x^(1<<(width-1)))-(1<<(width-1)))
    return ('sx',x,width)
def binary(op,a,b):
    if op in('add','and','or','mullo'):a,b=ordered(a,b)
    if isinstance(a,int)and isinstance(b,int):
        return {'add':lambda:U(a+b),'sub':lambda:U(a-b),'and':lambda:a&b,'or':lambda:a|b,'mullo':lambda:U(a*b),'sll':lambda:U(a<<b),'sra':lambda:U(S(a)>>b),'srl':lambda:a>>b}[op]()
    if op in('add','or'):
        if a==0:return b
        if b==0:return a
    if op=='and':
        if a==0 or b==0:return 0
        if a==0xffffffff:return b
        if b==0xffffffff:return a
    if op=='sub'and b==0:return a
    return(op,a,b)
def predicate(op,a,b):
    if op=='eq':
        a,b=ordered(a,b)
        if a==b:return True
        if isinstance(a,int)and isinstance(b,int):return a==b
        if a==0 and isinstance(b,tuple)and b[0]=='b2i':return negate(b[1])
        if b==0 and isinstance(a,tuple)and a[0]=='b2i':return negate(a[1])
    if op=='slt'and isinstance(a,int)and isinstance(b,int):return S(a)<S(b)
    return(op,a,b)
def negate(v):
    if isinstance(v,bool):return not v
    return v[1]if v[0]=='not'else('not',v)
def fp(op,a,b):
    # Only this commutation is used, under finite operands/canonical NaNs.
    if op=='fmul':a,b=ordered(a,b)
    return(op,a,b)
def memory():
    m={}
    for p,n in((STATE,0xa0),(STACK-128,256),(PLAYER,0x32),(TICKS,4),(RATE,8)):
        m.update({p+i:('byte',p+i)for i in range(n)})
    for p,w in((RATE,0x3f20c49c),(RADIUS,0x48742400)):
        for i in range(4):m[p+i]=(w>>(24-8*i))&255
    return m
@dataclass
class Machine:
    code:tuple
    pc:int
    r:list
    f:list
    m:dict
    conditions:dict
    events:list
    visits:set
    fpcond:object=False
    lo:object=0
    calls:int=0
    steps:int=0
    havoc:bool=False
    def clone(self):return replace(self,r=self.r[:],f=self.f[:],m=dict(self.m),conditions=dict(self.conditions),events=self.events[:],visits=set(self.visits))
    def address(self,word):
        result=binary('add',self.r[(word>>21)&31],U(((word&65535)^32768)-32768));assert isinstance(result,int),('Symbolic address',result);return result
    def get(self,p,n):
        assert all(p+i in self.m for i in range(n)),('Unmapped symbolic read',hex(p),n)
        v=join(tuple(self.m[p+i]for i in range(n)))
        if not STACK-128<=p<STACK+128:self.events.append(('R',p,n,v))
        return v
    def put(self,p,n,v,record=True):
        assert all(p+i in self.m for i in range(n)),('Unmapped symbolic write',hex(p),n)
        for i in range(n):self.m[p+i]=extract(v,8*(n-i-1),8)
        if record and not STACK-128<=p<STACK+128:self.events.append(('W',p,n,extract(v,0,8*n)))
    def execute(self,index):
        w=self.code[index];self.visits.add(index);self.steps+=1;assert self.steps<500
        op,rs,rt,rd,sa,fun=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63;imm=((w&65535)^32768)-32768
        if op==0:
            if fun in(0,2,3):self.r[rd]=binary({0:'sll',2:'srl',3:'sra'}[fun],self.r[rt],sa)
            elif fun in(33,35,36,37):self.r[rd]=binary({33:'add',35:'sub',36:'and',37:'or'}[fun],self.r[rs],self.r[rt])
            elif fun==42:self.r[rd]=('b2i',predicate('slt',self.r[rs],self.r[rt]))
            elif fun==25:self.lo=binary('mullo',self.r[rs],self.r[rt])
            elif fun==18:self.r[rd]=self.lo
            else:raise AssertionError(('Unhandled SPECIAL',index,hex(w)))
        elif op==9:self.r[rt]=binary('add',self.r[rs],U(imm))
        elif op==12:self.r[rt]=binary('and',self.r[rs],w&65535)
        elif op==13:self.r[rt]=binary('or',self.r[rs],w&65535)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op in(32,33,35,36,37):
            n={32:1,33:2,35:4,36:1,37:2}[op];v=self.get(self.address(w),n);self.r[rt]=sx(v,n*8)if op in(32,33)else v
        elif op in(40,41,43):self.put(self.address(w),{40:1,41:2,43:4}[op],self.r[rt])
        elif op==49:self.f[rt]=self.get(self.address(w),4)
        elif op==57:self.put(self.address(w),4,self.f[rt])
        elif op==17:
            fs,ft,fd=(w>>11)&31,(w>>16)&31,(w>>6)&31
            if rs==4:self.f[fs]=self.r[ft]
            elif rs==20 and fun==32:self.f[fd]=('itof',self.f[fs])
            elif rs==16 and fun in(0,1,2):self.f[fd]=fp({0:'fadd',1:'fsub',2:'fmul'}[fun],self.f[fs],self.f[ft])
            elif rs==16 and fun==60:self.fpcond=('flt',self.f[fs],self.f[ft])
            else:raise AssertionError(('Unhandled COP1',index,hex(w)))
        else:raise AssertionError(('Unhandled op',index,hex(w)))
        self.r[0]=0
    def helper(self):
        arg=self.f[12];self.events.append(('CALL',SINE,arg));self.calls+=1
        if self.havoc:
            # Broader than real sinf: equally havoc caller fields and time.
            for p,n in((STATE+0x3c,4),(STATE+0x4f,1),(STATE+0x7c,12),(TICKS,4)):
                for i in range(n):self.m[p+i]=('helper_byte',self.calls,p+i,arg)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=('call_gpr',self.calls,reg,arg)
        for reg in range(20):self.f[reg]=('call_fpr',self.calls,reg,arg)
        for i in range(4):self.put(self.r[29]+4*i,4,('call_home',self.calls,i),False)
        self.f[0]=('sinf',arg)
    def branch(self,cond,index,target,likely):
        sign=True
        if isinstance(cond,tuple)and cond[0]=='not':cond=cond[1];sign=False
        if isinstance(cond,bool):choices=[cond==sign]
        elif cond in self.conditions:choices=[self.conditions[cond]==sign]
        else:choices=[False,True]
        out=[]
        for taken in choices:
            m=self.clone()
            if not isinstance(cond,bool):m.conditions[cond]=taken==sign
            if taken or not likely:m.execute(index+1)
            m.pc=target if taken else index+2;out.append(m)
        return out
def run(words,havoc=False):
    r=[('incoming_gpr',i)for i in range(32)];r[0]=0;r[4]=STATE;r[29]=STACK;r[31]=RETURN
    initial=tuple(r)
    todo=[Machine(tuple(words),0,r,[('incoming_fpr',i)for i in range(32)],memory(),{},[],set(),havoc=havoc)];done={};covered=set();branches=set()
    while todo:
        m=todo.pop();i=m.pc;assert 0<=i<len(words),(i,len(words));w=words[i];op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31
        if op in(4,5,20,21):
            cond=predicate('eq',m.r[rs],m.r[rt]);cond=negate(cond)if op in(5,21)else cond;target=i+1+(((w&65535)^32768)-32768);assert target>i
            m.visits.add(i);branches.add(i);todo.extend(m.branch(cond,i,target,op in(20,21)));continue
        if op==17 and rs==8:
            cond=m.fpcond if rt&1 else negate(m.fpcond);target=i+1+(((w&65535)^32768)-32768);assert target>i
            m.visits.add(i);branches.add(i);todo.extend(m.branch(cond,i,target,bool(rt&2)));continue
        if op==2:
            m.visits.add(i);m.execute(i+1);address=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);m.pc=(address-ENTRY)//4;todo.append(m);continue
        if op==3:
            address=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);assert address==SINE
            m.visits.add(i);m.r[31]=ENTRY+4*i+8;m.execute(i+1);m.helper();m.pc=i+2;todo.append(m);continue
        if op==0 and w&63==8:
            assert rs==31 and m.r[31]==RETURN;m.visits.add(i);m.execute(i+1)
            assert m.r[29]==STACK
            saved=tuple((j,m.r[j])for j in(*range(16,24),26,27,28,29,30,31));assert all(v==initial[j]for j,v in saved)
            public=tuple(sorted((p,v)for p,v in m.m.items()if not STACK-128<=p<STACK+128));key=tuple(sorted(m.conditions.items(),key=repr));result=(public,tuple(m.events),saved,tuple(m.f[20:]));assert all(m.f[j]==('incoming_fpr',j)for j in range(20,32))
            assert key not in done or done[key]==result;done[key]=result;covered|=m.visits;continue
        m.execute(i);m.pc+=1;todo.append(m)
    return done,covered,branches
def compare(a,b,havoc=False):
    x,cx,bx=run(a,havoc);y,cy,by=run(b,havoc)
    if set(x)!=set(y):raise AssertionError(('Path predicate mismatch',len(x),len(y),len(set(x)-set(y)),len(set(y)-set(x))))
    for key in x:
        if x[key]!=y[key]:
            left,right=x[key],y[key]
            for j in range(4):
                if left[j]!=right[j]:
                    for k,(l,r)in enumerate(zip(left[j],right[j])):
                        if l!=r:raise AssertionError(('Transfer mismatch',j,k,repr(l)[:500],repr(r)[:500]))
                    raise AssertionError(('Different lengths',j,len(left[j]),len(right[j])))
    return dict(paths=len(x),original_covered_words=sorted(cx),raw_covered_words=sorted(cy),original_conditional_sites=len(bx),raw_conditional_sites=len(by),public_memory_and_ordered_events_and_saved_registers_equal=True)
def main():
    truth=list(struct.unpack('>150I',(O/'original-target.bin').read_bytes()));obj=O/'selected-v28-owner.o';blob,refs=payload(obj,'func_15115368');raw=bound_blob(blob,refs,{n:SYMBOLS[n]for rows in refs.values()for _,n in rows})
    rows={}
    for havoc in(False,True):rows['hostile'if havoc else'pure']=compare(truth,raw,havoc)
    negatives={}
    for label,index,mask in(('initial-flag',7,12),('height-output-offset',next(i for i,w in enumerate(raw)if w>>26==41),4),('clear-mask',next(i for i,w in enumerate(raw)if w>>26==12 and w&65535==0xff9e),1)):
        changed=list(raw);changed[index]^=mask
        try:compare(truth,changed)
        except AssertionError as e:negatives[label]=dict(rejected=True,reason=str(e)[:250])
        else:raise AssertionError(('Ineffective negative',label))
    report=dict(passed=True,model='Loop-free disjoint-object symbolic 32-bit transfer; canonical finite FP operation expressions',cases=rows,negative_controls=negatives,all_syntactic_paths_checked=True,no_solver_or_sampling_used=True,FP_assumptions='Finite player coordinates, actual constant pool, finite sinf result; opaque correctly rounded single operations, commutative finite multiply only; canonical NaNs.',excluded_claims=['hardware','FCSR','exceptions','timing','arbitrary address aliases','whole parent execution'],source_installed=False,matching_credit=0)
    p=O/'symbolic-v38.json';assert not p.exists();p.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='cases'}),flush=True)
if __name__=='__main__':main()
