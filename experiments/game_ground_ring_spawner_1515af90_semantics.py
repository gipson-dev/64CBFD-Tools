"""Private ordinary-memory, nontrapping-FP proof of the complete ground spawner.

Public fields are stable between helpers, which may replace all public values.
All 48 bytes of each escaped query remain physically observable and may be
rewritten by any later helper. FP expression trees preserve operand order;
independent operations and per-address ordinary reads may be rescheduled.
No asynchronous-memory, MMIO, enabled-trap or fault-prefix claim is made.
"""
from collections import Counter
import itertools,json,struct,subprocess
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,s32,mask,signed,eq
from tools.experiments.game_registered_model_renderer_15157420_block import bit_and,bit_or
RNG,RF,SIN,QUERY,CREATE,COPY=0x150ADA20,0x150ADA68,0x151423D8,0x1504697C,0x151491F4,0x10022EC0
CONSTANTS=dict(zip(range(0x800A6420,0x800A6438,4),(0x3F360B61,0x44EDE000,0x46985800,0xC61C4000,0xC61C4000,0x3A83126F)))
class Ground(Symbolic):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[4]=('ARGUMENT_WORD',);self.initial=self.r[:];self.initial_f=self.f[:]
        self.fp=[];self.read_events=[];self.escaped={};self.literal_reads=[]
    def get(self,p,n,record=True):
        if p in CONSTANTS:
            assert n==4;self.literal_reads.append((p,4));return CONSTANTS[p]
        before=len(self.events);v=super().get(p,n,record)
        if len(self.events)>before:self.read_events.append(self.events.pop())
        return v
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt]
        if op==12:self.r[rt]=bit_and(a,w&65535)
        elif op==13:self.r[rt]=bit_or(a,w&65535)
        elif op==57:self.put(add(a,((w&65535)^32768)-32768),self.f[rt],4)
        elif op==0 and fn==37:self.r[rd]=bit_or(a,b)
        elif op==0 and fn in(2,3):self.r[rd]=((s32(b)if fn==3 else b)>>sh)&0xFFFFFFFF if isinstance(b,int)else('SRA'if fn==3 else'SRL',sh,b)
        elif op==17 and rs==16 and fn in(0,1,2):
            v=('FP',{0:'add.s',1:'sub.s',2:'mul.s'}[fn],self.f[rd],self.f[rt]);self.f[sh]=v;self.fp.append(v)
        elif op==17 and rs==16 and fn==13:
            v=('TRUNC_W_S',self.f[rd]);self.f[sh]=v;self.fp.append(v)
        else:super().instruction(w)
        self.r[0]=0
    def flush(self):
        self.events.append(('READS',tuple(sorted(Counter(self.read_events).items(),key=repr))))
        self.events.append(('FP',tuple(sorted(Counter(self.fp).items(),key=repr))))
        self.events.append(('LITERALS',tuple(sorted(Counter(self.literal_reads).items()))))
        self.read_events=[];self.fp=[];self.literal_reads=[]
    def call(self,target):
        count={RNG:0,RF:0,SIN:1,QUERY:4,CREATE:8,COPY:3}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        if target==QUERY:
            assert args[1]==0 and args[3]==add(args[0],12)
            assert args[0]in(('S',-100),('S',-148))
            self.escaped[args[0]]=48
        if target==COPY:
            assert args[1]==('S',-28)and args[2]==24
            payload=self.get(args[1],24,False)
        else:payload=None
        self.flush()
        observation=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
        self.events.append(('CALL',target,args,observation,payload));self.calls+=1
        for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
        self.epoch+=1;self.public={}
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RNG',self.calls)if target==RNG else('RETURN',self.calls)
        if target in(RF,SIN):self.f[0]=('RESULT_F',target,self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def run(self):
        steps=0
        while self.pc<len(self.words):
            steps+=1;assert steps<300
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==8:
                self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
                self.flush();return tuple(self.path),tuple(self.events)
            elif op in(4,5):
                a,b=self.r[rs],self.r[rt]
                if a==b or isinstance(a,int)and isinstance(b,int):taken=(a==b)if op==4 else(a!=b)
                else:
                    pred=('EQ'if op==4 else'NE',tuple(sorted((a,b),key=repr)));taken=next(self.choices);self.path.append((pred,taken))
                self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')
def compare(raw,truth):
    paths=set()
    for choices in itertools.product((False,True),repeat=4):
        a=Ground(raw,choices).run();b=Ground(truth,choices).run()
        for label,left,right in zip(('branches','observations'),a,b):
            if left!=right:
                at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))
                raise AssertionError((label,choices,at,repr(left[at:at+1])[:2400],repr(right[at:at+1])[:2400]))
        paths.add(repr(a[0]))
    return len(paths)
def inputs():
    obj=r.O/'replay-ground-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/('original-'+r.FN+'.s'))],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'typed-selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    a=tuple(r.bound_blob(rb,rr,syms));b=tuple(r.bound_blob(ob,orr,syms))
    assert len(a)==160 and len(b)==163 and struct.pack('>163I',*b)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
    return a,b,rb,rr,ob,orr
